"""Fail-closed interrupted transaction and orphan state recovery."""

from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Callable
from copy import deepcopy
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.attempts import transition_attempt
from multi_agent_orchestration.contracts import (
    LIVE_RECORD_LIMIT,
    canonical_bytes,
    classify_state_mutation_target,
    content_hash,
    state_record_kind,
    validate_record,
    validate_state_mutation_preflight,
)
from multi_agent_orchestration.leases import expire_lease
from multi_agent_orchestration.transactions import MAX_BYTES, _atomic, _json_bytes

TXID = re.compile(r"^[0-9a-f]{24}$")
INDEX_FIELDS = {"schema_version", "transaction_id", "plan_id", "plan_sha256", "target", "before_sha256", "after_sha256", "existed", "content_sha256"}
ADMISSION_INDEX_FIELDS = {"schema_version", "transaction_id", "target", "record_sha256", "certificate_path", "certificate_sha256", "content_sha256"}
ADMISSION_PATH = re.compile(r"^admissions/(graph|lease|attempt|validation)/[^/]+/admission-[0-9a-f]{24}\.json$")
CONFLICT_REASON = "RECOVERY_NONCANONICAL_STATE_CONFLICT"


def _fail(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _noncanonical_state_target(target: Any) -> bool:
    return (
        classify_state_mutation_target(target).get("classification")
        == "noncanonical-state"
    )


def _singular_identity_conflict(target: Any, candidate: bytes | None) -> bool:
    """Reject malformed identity only for canonical singular candidate bytes."""
    if (
        candidate is None
        or classify_state_mutation_target(target).get("classification")
        != "canonical-singular"
    ):
        return False
    try:
        document = json.loads(candidate.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return True
    return not isinstance(document, dict) or bool(
        validate_state_mutation_preflight(target, document)
    )


def _load(path: Path) -> Any:
    if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def _target(storage: Path, relative: Any) -> Path | None:
    if not storage.is_dir() or storage.is_symlink() or not isinstance(relative, str) or not relative or "\\" in relative:
        return None
    path = Path(relative)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        return None
    cursor = storage
    for index, part in enumerate(path.parts):
        cursor /= part
        if cursor.is_symlink() or cursor.exists() and index < len(path.parts) - 1 and not cursor.is_dir():
            return None
    return cursor


def _current(path: Path) -> tuple[bytes | None, str | None] | None:
    if path.is_symlink() or path.exists() and not path.is_file():
        return None
    if not path.exists():
        return None, None
    try:
        if path.stat().st_size > MAX_BYTES:
            return None
        value = path.read_bytes()
    except OSError:
        return None
    return value, _hash(value)


def _index(storage: Path, runtime: Path, transaction_id: str) -> tuple[Path, dict[str, Any], bytes | None] | tuple[None, str, None]:
    if TXID.fullmatch(transaction_id) is None or runtime.is_symlink():
        return None, "RECOVERY_PATH_UNSAFE", None
    directory = runtime / "transactions" / transaction_id
    if directory.is_symlink() or not directory.is_dir():
        return None, "RECOVERY_TRANSACTION_NOT_FOUND", None
    if (directory / "receipt.json").exists() or (directory / "recovery-receipt.json").exists():
        return None, "RECOVERY_ALREADY_TERMINAL", None
    index = _load(directory / "backup-index.json")
    if not isinstance(index, dict) or set(index) != INDEX_FIELDS:
        return None, "RECOVERY_INDEX_INVALID", None
    try:
        intact = index.get("schema_version") == 1 and index.get("transaction_id") == transaction_id and index.get("content_sha256") == content_hash(index)
    except (TypeError, ValueError):
        intact = False
    before, after = index.get("before_sha256"), index.get("after_sha256")
    if not intact or not re.fullmatch(r"[0-9a-f]{24}", str(index.get("plan_id"))) or not re.fullmatch(r"[0-9a-f]{64}", str(index.get("plan_sha256"))) or not re.fullmatch(r"[0-9a-f]{64}", str(after)) or (before is not None and not re.fullmatch(r"[0-9a-f]{64}", str(before))) or index.get("existed") is not (before is not None):
        return None, "RECOVERY_INDEX_INVALID", None
    target = _target(storage, index.get("target"))
    if target is None:
        return None, "RECOVERY_PATH_UNSAFE", None
    backup_path = directory / "backup.bin"
    backup: bytes | None = None
    if before is not None:
        if not backup_path.is_file() or backup_path.is_symlink() or backup_path.stat().st_size > MAX_BYTES:
            return None, "RECOVERY_BACKUP_INVALID", None
        backup = backup_path.read_bytes()
        if _hash(backup) != before:
            return None, "RECOVERY_BACKUP_INVALID", None
    elif backup_path.exists():
        return None, "RECOVERY_BACKUP_INVALID", None
    return target, index, backup


def _admission_journal(storage: Path, directory: Path, index: dict[str, Any]) -> tuple[dict[str, Any] | None, tuple[bytes | None, str | None] | None, str | None]:
    path = directory / "admission-index.json"
    if not path.exists() and not path.is_symlink():
        return None, None, None
    admission = _load(path)
    if not isinstance(admission, dict) or set(admission) != ADMISSION_INDEX_FIELDS:
        return None, None, "RECOVERY_ADMISSION_INDEX_INVALID"
    try:
        intact = admission.get("schema_version") == 1 and admission.get("transaction_id") == index.get("transaction_id") and admission.get("target") == index.get("target") and admission.get("record_sha256") == index.get("after_sha256") and admission.get("content_sha256") == content_hash(admission)
    except (TypeError, ValueError):
        intact = False
    certificate_path = admission.get("certificate_path")
    certificate_sha256 = admission.get("certificate_sha256")
    if not intact or ADMISSION_PATH.fullmatch(str(certificate_path)) is None or re.fullmatch(r"[0-9a-f]{64}", str(certificate_sha256)) is None:
        return None, None, "RECOVERY_ADMISSION_INDEX_INVALID"
    certificate_target = _target(storage, certificate_path)
    certificate = _current(certificate_target) if certificate_target is not None else None
    if certificate_target is None or certificate is None:
        return None, None, "RECOVERY_PATH_UNSAFE"
    return admission, certificate, None


def _journal_binding(index: dict[str, Any], admission: dict[str, Any], current: tuple[bytes | None, str | None], backup: bytes | None) -> bool:
    kind = state_record_kind(index.get("target"))
    parts = Path(admission["certificate_path"]).parts
    identifier = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}.get(str(kind))
    candidate = current[0] if current[1] == index.get("after_sha256") else backup
    if kind is None or identifier is None or len(parts) != 4 or parts[1] != kind:
        return False
    if candidate is None:
        return candidate is None and index.get("before_sha256") is None and current[1] == index.get("before_sha256")
    try:
        document = json.loads(candidate.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return False
    return not validate_record(str(kind), document) and document.get(identifier) == parts[2]


def plan_recovery(storage_root: Path, runtime_root: Path, transaction_id: str, *, admission_validator: Callable[[str, bytes], dict[str, Any]] | None = None) -> dict[str, Any]:
    storage, runtime = Path(storage_root), Path(runtime_root)
    target, index, backup = _index(storage, runtime, transaction_id)
    if target is None:
        return _fail(str(index))
    if _noncanonical_state_target(index.get("target")):
        return _fail("RECOVERY_NONCANONICAL_STATE_CONFLICT")
    directory = runtime / "transactions" / transaction_id
    admission, certificate, admission_error = _admission_journal(storage, directory, index)
    if admission_error is not None:
        return _fail(admission_error)
    current = _current(target)
    if current is None:
        return _fail("RECOVERY_PATH_UNSAFE")
    if admission is not None and not _journal_binding(index, admission, current, backup):
        return _fail("RECOVERY_ADMISSION_INDEX_INVALID")
    before, after = index["before_sha256"], index["after_sha256"]
    certificate_sha256 = certificate[1] if certificate is not None else None
    if admission is not None and certificate_sha256 not in {None, admission["certificate_sha256"]}:
        return _fail("RECOVERY_STATE_CONFLICT")
    if admission is not None and certificate_sha256 is None and before is not None:
        if admission_validator is None or backup is None:
            return _fail("RECOVERY_ADMISSION_AUTHORITY_UNAVAILABLE")
        prior = admission_validator(index["target"], backup)
        if not prior.get("ok"):
            return _fail("RECOVERY_STATE_CONFLICT")
    if current[1] == after and admission is not None and certificate_sha256 == admission["certificate_sha256"]:
        if admission_validator is None or current[0] is None:
            return _fail("RECOVERY_ADMISSION_AUTHORITY_UNAVAILABLE")
        admitted = admission_validator(index["target"], current[0])
        if not admitted.get("ok"):
            return _fail("RECOVERY_STATE_CONFLICT")
        action = "finalize"
    elif current[1] == after and admission is None and admission_validator is not None and current[0] is not None:
        admitted = admission_validator(index["target"], current[0])
        if admitted.get("ok"):
            action = "finalize"
        elif admitted.get("certificate_state_present") is True:
            return _fail("RECOVERY_STATE_CONFLICT")
        else:
            action = "restore" if before is not None else "delete"
    elif current[1] == after:
        action = "restore" if before is not None else "delete"
    elif current[1] == before:
        if admission is not None and certificate_sha256 is not None:
            return _fail("RECOVERY_STATE_CONFLICT")
        action = "noop"
    else:
        return _fail("RECOVERY_STATE_CONFLICT")
    candidates = [current[0], backup] if action == "restore" else [current[0]]
    if any(_singular_identity_conflict(index["target"], item) for item in candidates):
        return _fail("RECOVERY_NONCANONICAL_STATE_CONFLICT")
    inputs = {"operation": "recover-interrupted-orchestration-transaction", "transaction_id": transaction_id, "target": index["target"], "index_sha256": _hash((directory / "backup-index.json").read_bytes()), "admission_index_sha256": None if admission is None else _hash((directory / "admission-index.json").read_bytes()), "certificate_path": None if admission is None else admission["certificate_path"], "certificate_sha256": None if admission is None else admission["certificate_sha256"], "current_sha256": current[1], "before_sha256": before, "after_sha256": after, "backup_sha256": None if backup is None else _hash(backup), "action": action}
    plan_id = _hash(canonical_bytes(inputs))[:24]
    plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
    plan["content_sha256"] = content_hash(plan)
    return {"ok": True, "plan": plan}


def recovery_candidate(storage_root: Path, runtime_root: Path, plan: Any, *, admission_validator: Callable[[str, bytes], dict[str, Any]] | None = None) -> dict[str, Any]:
    if not _valid_plan(plan):
        return _fail("RECOVERY_PLAN_INVALID")
    if _noncanonical_state_target(plan["input"].get("target")):
        return _fail("RECOVERY_NONCANONICAL_STATE_CONFLICT")
    current = plan_recovery(storage_root, runtime_root, plan["input"].get("transaction_id", ""), admission_validator=admission_validator)
    if not current.get("ok"):
        return current if CONFLICT_REASON in current.get("reason_codes", []) else _fail("RECOVERY_PLAN_STALE")
    if current.get("plan") != plan:
        return _fail("RECOVERY_PLAN_STALE")
    action = plan["input"]["action"]
    if action != "restore":
        return {"ok": True, "action": action, "target": plan["input"]["target"], "document": None}
    target, _index_document, backup = _index(Path(storage_root), Path(runtime_root), plan["input"]["transaction_id"])
    if target is None or backup is None:
        return _fail("RECOVERY_BACKUP_INVALID")
    try:
        document = json.loads(backup.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        return _fail("RECOVERY_SEMANTIC_DOCUMENT_INVALID")
    if not isinstance(document, dict) or state_record_kind(plan["input"]["target"]) is None:
        return _fail("RECOVERY_SEMANTIC_DOCUMENT_INVALID")
    admitted = admission_validator(plan["input"]["target"], backup) if admission_validator is not None else {"ok": False}
    return {"ok": True, "action": action, "target": plan["input"]["target"], "document": document, "document_admitted": admitted.get("ok") is True}


def _valid_plan(plan: Any) -> bool:
    if not isinstance(plan, dict) or set(plan) != {"schema_version", "plan_id", "status", "input", "content_sha256"} or plan.get("schema_version") != 1 or plan.get("status") != "pending-approval":
        return False
    try:
        return plan["content_sha256"] == content_hash(plan) and plan["plan_id"] == _hash(canonical_bytes(plan["input"]))[:24]
    except (KeyError, TypeError, ValueError):
        return False


def apply_recovery(storage_root: Path, runtime_root: Path, plan: Any, confirm: bool, *, semantic_validator: Callable[[str, bytes | None], dict[str, Any]] | None = None, admission_validator: Callable[[str, bytes], dict[str, Any]] | None = None) -> dict[str, Any]:
    if not confirm:
        return _fail("WRITE_CONFIRMATION_REQUIRED")
    if not _valid_plan(plan):
        return _fail("RECOVERY_PLAN_INVALID")
    if _noncanonical_state_target(plan["input"].get("target")):
        return _fail("RECOVERY_NONCANONICAL_STATE_CONFLICT")
    current = plan_recovery(storage_root, runtime_root, plan["input"].get("transaction_id", ""), admission_validator=admission_validator)
    if not current.get("ok"):
        return current if CONFLICT_REASON in current.get("reason_codes", []) else _fail("RECOVERY_PLAN_STALE")
    if current.get("plan") != plan:
        return _fail("RECOVERY_PLAN_STALE")
    runtime = Path(runtime_root)
    try:
        lock = acquire_transaction_lock(runtime / "apply.lock", f"orchestration-recovery:{plan['plan_id']}")
    except TransactionLockError as error:
        return _fail(error.reason_code)
    completed: tuple[Path, str, str | None, bytes | None] | None = None
    try:
        current = plan_recovery(storage_root, runtime, plan["input"]["transaction_id"], admission_validator=admission_validator)
        if not current.get("ok"):
            return current if CONFLICT_REASON in current.get("reason_codes", []) else _fail("RECOVERY_PLAN_STALE")
        if current.get("plan") != plan:
            return _fail("RECOVERY_PLAN_STALE")
        target, index, backup = _index(Path(storage_root), runtime, plan["input"]["transaction_id"])
        action = plan["input"]["action"]
        if action == "restore" and target is not None and backup is not None:
            _atomic(target, backup)
        elif action == "delete" and target is not None:
            target.unlink(missing_ok=True)
        expected = index["after_sha256"] if action == "finalize" and isinstance(index, dict) else index["before_sha256"] if isinstance(index, dict) else None
        if target is None or _current(target) is None or _current(target)[1] != expected:
            return _fail("RECOVERY_VERIFY_FAILED")
        recovered = _current(target)
        restored = None if expected is None or recovered is None else recovered[0]
        directory = runtime / "transactions" / plan["input"]["transaction_id"]
        completed = directory, action, expected, restored
    finally:
        release_transaction_lock(lock)
    if completed is None:
        return _fail("RECOVERY_VERIFY_FAILED")
    directory, action, expected, restored = completed
    semantic = semantic_validator(plan["input"]["target"], restored) if semantic_validator is not None else {"ok": True, "state": "not-evaluated", "reason_codes": ["RECOVERY_BYTE_RESTORATION_ONLY"]}
    semantic_state = semantic.get("state") if semantic.get("state") in {"not-applicable", "not-evaluated"} else "admitted" if semantic.get("ok") else "rejected"
    outcome = "durable-pair-preserved" if action == "finalize" else "prior-state-preserved" if action == "noop" else "prior-state-restored"
    receipt = {"schema_version": 1, "transaction_id": plan["input"]["transaction_id"], "recovery_plan_id": plan["plan_id"], "recovery_plan_sha256": plan["content_sha256"], "status": "finalized" if action == "finalize" else "restored", "action": action, "target": plan["input"]["target"], "restored_sha256": expected, "membership_outcome": outcome, "semantic_re_admission": semantic_state, "semantic_reason_codes": semantic.get("reason_codes", [])}
    if action == "finalize" and plan["input"]["certificate_path"] is not None:
        receipt["admission"] = {"certificate_path": plan["input"]["certificate_path"], "certificate_sha256": plan["input"]["certificate_sha256"], "admission_index_sha256": plan["input"]["admission_index_sha256"]}
    receipt["content_sha256"] = content_hash(receipt)
    _atomic(directory / "recovery-receipt.json", _json_bytes(receipt))
    return {"ok": True, "receipt": receipt}


def _time(value: Any) -> datetime | None:
    try:
        result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return result if result.tzinfo is not None else None
    except (AttributeError, ValueError):
        return None


def recover_orphans(leases: Any, attempts: Any, observed_at: str) -> dict[str, Any]:
    observed = _time(observed_at)
    if not isinstance(leases, list) or not isinstance(attempts, list) or len(leases) > LIVE_RECORD_LIMIT + 1 or len(attempts) > LIVE_RECORD_LIMIT + 1 or observed is None or any(validate_record("lease", item) for item in leases) or any(validate_record("attempt", item) for item in attempts):
        return _fail("RECOVERY_RECORD_INVALID")
    if len({item["lease_id"] for item in leases}) != len(leases) or len({item["attempt_id"] for item in attempts}) != len(attempts):
        return _fail("RECOVERY_RECORD_INVALID")
    recovered_leases = deepcopy(leases)
    for index, lease in enumerate(recovered_leases):
        expires = _time(lease["expires_at"])
        if lease["status"] == "active" and expires is not None and observed >= expires:
            result = expire_lease(lease, observed_at)
            if not result.get("ok"):
                return _fail("RECOVERY_RECORD_INVALID")
            recovered_leases[index] = result["lease"]
    lease_map = {item["lease_id"]: item for item in recovered_leases}
    recovered_attempts = deepcopy(attempts)
    for index, attempt in enumerate(recovered_attempts):
        lease = lease_map.get(attempt["lease_id"])
        terminal = attempt["status"] in {"failed", "cancelled", "succeeded"}
        bound = lease is not None and lease["project_id"] == attempt["project_id"] and lease["task_id"] == attempt["task_id"] and lease["generation"] == attempt["generation"] and lease["status"] == "active"
        if not terminal and not bound:
            target = "cancelled" if attempt["status"] == "pending" else "failed"
            result = transition_attempt(attempt, target, observed_at, reason="ORPHANED_LEASE")
            if not result.get("ok"):
                return _fail("RECOVERY_RECORD_INVALID")
            recovered_attempts[index] = result["attempt"]
    return {"ok": True, "reason_codes": ["RECOVERY_VALID"], "leases": recovered_leases, "attempts": recovered_attempts}
