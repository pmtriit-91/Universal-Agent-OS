"""Read-only planning and guarded atomic persistence for orchestration state."""

from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import tempfile
from collections.abc import Callable
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.attempts import (
    create_attempt,
    enforce_timeout,
    evaluate_usage,
    transition_attempt,
)
from multi_agent_orchestration.capacity import live_record_capacity
from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    ADMISSION_PROGRESS_LIMIT,
    IDENTIFIERS,
    LIVE_RECORD_LIMIT,
    admission_certificate_path,
    admitted_certificate,
    build_admission_certificate,
    canonical_bytes,
    classify_state_mutation_target,
    content_hash,
    document_bytes,
    validate_admission_certificate,
    validate_lease_generation_head,
    validate_record,
    validate_retirement_receipt,
    validate_state_mutation_target,
)
from multi_agent_orchestration.leases import (
    expire_lease,
    heartbeat_lease,
    issue_lease,
    reclaim_lease,
    renew_lease,
    revoke_lease,
)
from multi_agent_orchestration.retry import cancel_attempt, plan_retry, retry_policy
from multi_agent_orchestration.validation import build_validation

MAX_BYTES = 131072
SHA256 = re.compile(r"^[0-9a-f]{64}$")
GIT_HEAD = re.compile(r"^[0-9a-f]{40,64}$")
PLAN_ID_LENGTH = 24
_NONTERMINAL_ATTEMPTS = {"pending", "running", "blocked"}
_TERMINAL_ATTEMPTS = {"succeeded", "failed", "cancelled"}


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def _plural_identity_error(target: Any, document: Any) -> str | None:
    if not isinstance(target, str) or not isinstance(document, dict):
        return None
    parts = target.split("/")
    if len(parts) != 2 or not parts[1].endswith(".json"):
        return None
    kinds = {f"{kind}s": (kind, identifier) for kind, identifier in IDENTIFIERS.items()}
    matched = kinds.get(parts[0])
    if matched is None:
        return None
    _kind, identifier = matched
    return None if parts[1][:-5] == document.get(identifier) else "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"


def _state_mutation_target_error(
    target: Any,
    document: Any,
    *,
    kind: str | None = None,
) -> str | None:
    """Apply the shared strict grammar only when the target is state-owned/shaped."""
    identity_error = _plural_identity_error(target, document)
    if identity_error is not None:
        return identity_error
    classified = classify_state_mutation_target(target, kind=kind)
    if classified.get("classification") == "generic-non-state" and kind is None:
        return None
    resolved_kind = kind if kind in IDENTIFIERS else classified.get("kind")
    identifier = IDENTIFIERS.get(str(resolved_kind))
    record_id = document.get(identifier) if isinstance(document, dict) and identifier else None
    reasons = (
        validate_state_mutation_target(
            target,
            kind=str(resolved_kind),
            record_id=record_id,
        )
        if identifier is not None
        else ["ORCHESTRATION_STATE_TARGET_NONCANONICAL"]
    )
    return reasons[0] if reasons else None


def _atomic(path: Path, value: bytes) -> None:
    temporary: Path | None = None
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
            handle.write(value)
            handle.flush()
            os.fsync(handle.fileno())
            temporary = Path(handle.name)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _timestamp(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except (AttributeError, ValueError):
        return None


class OrchestrationTransactions:
    """Plan one JSON replacement without writes, then apply it under guards."""

    def __init__(
        self,
        storage_root: Path,
        runtime_root: Path,
        head_reader: Callable[[], str | None],
        now: Callable[[], datetime] = _now,
        authority_reader: Callable[[], dict[str, Any]] | None = None,
    ) -> None:
        self.storage = Path(storage_root)
        self.runtime = Path(runtime_root)
        self.head_reader = head_reader
        self.now = now
        self.authority_reader = authority_reader
        self.live_record_limit = LIVE_RECORD_LIMIT

    def _target(self, relative: Any) -> Path | None:
        if not isinstance(relative, str) or not relative or "\\" in relative:
            return None
        candidate = Path(relative)
        if candidate.is_absolute() or any(part in {"", ".", ".."} for part in candidate.parts):
            return None
        if not self.storage.is_dir() or self.storage.is_symlink():
            return None
        cursor = self.storage
        for index, part in enumerate(candidate.parts):
            cursor /= part
            if cursor.is_symlink():
                return None
            if cursor.exists() and index < len(candidate.parts) - 1 and not cursor.is_dir():
                return None
        return cursor

    def _current(self, target: Path) -> tuple[bytes | None, str | None] | None:
        if target.is_symlink() or target.exists() and not target.is_file():
            return None
        if not target.exists():
            return None, None
        try:
            if target.stat().st_size > MAX_BYTES:
                return None
            raw = target.read_bytes()
        except OSError:
            return None
        return raw, _hash(raw)

    def _authority(self) -> dict[str, Any] | None:
        authority = self.authority_reader() if self.authority_reader is not None else None
        fields = ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")
        return authority if isinstance(authority, dict) and authority.get("available") is True and all(authority.get(field) is not None for field in fields) else None

    def _runtime_ready(self) -> bool:
        if self.runtime.is_symlink() or self.runtime.exists() and not self.runtime.is_dir() or self.runtime.parent.is_symlink():
            return False
        self.runtime.mkdir(parents=True, exist_ok=True)
        return True

    def _certificates(self, kind: str, record_id: Any) -> tuple[list[dict[str, Any]], str | None]:
        if not isinstance(record_id, str):
            return [], "ADMISSION_CERTIFICATE_STATE_INVALID"
        directory = self._target(f"admissions/{kind}/{record_id}")
        if directory is None:
            return [], "TRANSACTION_PATH_UNSAFE"
        if not directory.exists():
            return [], None
        if directory.is_symlink() or not directory.is_dir():
            return [], "TRANSACTION_PATH_UNSAFE"
        paths = sorted(directory.iterdir())
        if len(paths) > ADMISSION_PHYSICAL_LIMIT or any(path.is_symlink() or not path.is_file() or path.suffix != ".json" or path.stat().st_size > MAX_BYTES for path in paths):
            return [], "ADMISSION_CERTIFICATE_STATE_INVALID"
        certificates: list[dict[str, Any]] = []
        for path in paths:
            try:
                certificate = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                return [], "ADMISSION_CERTIFICATE_STATE_INVALID"
            expected = admission_certificate_path(certificate)
            if expected != str(path.relative_to(self.storage)) or validate_admission_certificate(certificate):
                return [], "ADMISSION_CERTIFICATE_STATE_INVALID"
            certificates.append(certificate)
        return certificates, None

    def _admission(self, kind: str, target: str, record: dict[str, Any], authority: dict[str, Any]) -> dict[str, Any]:
        identifier = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}[kind]
        certificates, error = self._certificates(kind, record.get(identifier))
        return _failure(error) if error is not None else admitted_certificate(certificates, target, record, authority)

    def admission_context(self, kind: str, target: str, record: Any) -> dict[str, Any]:
        authority = self._authority()
        if authority is None or not isinstance(record, dict):
            return _failure("ADMISSION_AUTHORITY_UNAVAILABLE")
        admitted = self._admission(kind, target, record, authority)
        if not admitted.get("ok"):
            return admitted
        return {"ok": True, "context_authority_sha256": admitted["certificate"]["context_authority_sha256"]}

    def _record_inventory(self, kind: str, identifier: str) -> tuple[list[tuple[str, dict[str, Any]]], str | None]:
        if not self.storage.is_dir() or self.storage.is_symlink():
            return [], "TRANSACTION_PATH_UNSAFE"
        candidates: list[tuple[str, Path]] = []
        legacy = self.storage / f"{kind}.json"
        if legacy.exists():
            candidates.append((f"{kind}.json", legacy))
        directory = self.storage / f"{kind}s"
        if directory.exists():
            if directory.is_symlink() or not directory.is_dir():
                return [], "TRANSACTION_PATH_UNSAFE"
            candidates.extend((f"{kind}s/{path.name}", path) for path in sorted(directory.iterdir()) if path.name.endswith(".json"))
        if len(candidates) > self.live_record_limit + 1:
            return [], "LEGACY_INVENTORY_CONFLICT"
        if not candidates:
            return [], None
        legacy_overflow = len(candidates) == self.live_record_limit + 1
        invalid = "LEGACY_INVENTORY_CONFLICT" if legacy_overflow else f"{kind.upper()}_ADMISSION_STATE_INVALID"
        authority = self._authority()
        if authority is None:
            return [], invalid
        records: list[tuple[str, dict[str, Any]]] = []
        for relative, path in candidates:
            current = self._current(path)
            if current is None or current[0] is None:
                return [], invalid
            try:
                document = json.loads(current[0].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return [], invalid
            identity_error = _plural_identity_error(relative, document)
            if identity_error is not None:
                return [], identity_error
            if validate_record(kind, document):
                return [], invalid
            if not self._admission(kind, relative, document, authority).get("ok"):
                return [], invalid
            records.append((relative, document))
        if len({record[identifier] for _, record in records}) != len(records):
            return [], "LEGACY_INVENTORY_CONFLICT" if legacy_overflow else "LIVE_INVENTORY_CONFLICT"
        return records, None

    def _exact_record(
        self,
        kind: str,
        identifier: str,
        record_id: Any,
        *,
        expected: Any = None,
        required: bool = True,
    ) -> tuple[tuple[str, dict[str, Any]] | None, str | None]:
        if not isinstance(record_id, str) or not self.storage.is_dir() or self.storage.is_symlink():
            return None, f"{kind.upper()}_NOT_ADMITTED" if required else None
        candidates: list[tuple[str, dict[str, Any]]] = []
        for relative in (f"{kind}.json", f"{kind}s/{record_id}.json"):
            path = self._target(relative)
            if path is None:
                return None, "TRANSACTION_PATH_UNSAFE"
            current = self._current(path)
            if current is None:
                return None, "TRANSACTION_PATH_UNSAFE"
            if current[0] is None:
                continue
            try:
                document = json.loads(current[0].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return None, f"{kind.upper()}_ADMISSION_STATE_INVALID"
            identity_error = _plural_identity_error(relative, document)
            if identity_error is not None:
                return None, identity_error
            if validate_record(kind, document):
                return None, f"{kind.upper()}_ADMISSION_STATE_INVALID"
            if document.get(identifier) == record_id:
                candidates.append((relative, document))
        if len(candidates) > 1:
            return None, "LIVE_INVENTORY_CONFLICT"
        history, history_error = self._history_bundle(kind, record_id)
        if history_error is not None:
            return None, history_error
        if history is not None:
            return None, "ORCHESTRATION_RECORD_RETIRED"
        if not candidates:
            return None, f"{kind.upper()}_NOT_ADMITTED" if required else None
        authority = self._authority()
        if authority is None or not self._admission(kind, candidates[0][0], candidates[0][1], authority).get("ok"):
            return None, f"{kind.upper()}_ADMISSION_STATE_INVALID"
        matched = candidates[0]
        if expected is not None and matched[1] != expected:
            return None, f"{kind.upper()}_NOT_ADMITTED"
        return matched, None

    def _history_bundle(self, kind: str, record_id: str) -> tuple[dict[str, Any] | None, str | None]:
        directory = self._target(f"history/{kind}/{record_id}")
        if directory is None:
            return None, "TRANSACTION_PATH_UNSAFE"
        if not directory.exists():
            return None, None
        if directory.is_symlink() or not directory.is_dir() or {path.name for path in directory.iterdir()} != {"record.json", "admissions", "retirement.json"}:
            return None, "HISTORY_BUNDLE_INVALID"
        record_state = self._current(directory / "record.json")
        receipt_state = self._current(directory / "retirement.json")
        archive = directory / "admissions"
        if record_state is None or record_state[0] is None or receipt_state is None or receipt_state[0] is None or archive.is_symlink() or not archive.is_dir():
            return None, "HISTORY_BUNDLE_INVALID"
        paths = sorted(archive.iterdir())
        if not 1 <= len(paths) <= ADMISSION_PHYSICAL_LIMIT or any(path.is_symlink() or not path.is_file() or path.suffix != ".json" or path.stat().st_size > MAX_BYTES for path in paths):
            return None, "HISTORY_BUNDLE_INVALID"
        try:
            record = json.loads(record_state[0].decode("utf-8"))
            receipt = json.loads(receipt_state[0].decode("utf-8"))
            certificates = [json.loads(path.read_text(encoding="utf-8")) for path in paths]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None, "HISTORY_BUNDLE_INVALID"
        identifier = IDENTIFIERS.get(kind)
        authority = self._authority()
        names_valid = all(isinstance(certificate, dict) and path.name == f"{certificate.get('certificate_id')}.json" for path, certificate in zip(paths, certificates))
        if identifier is None or authority is None or not names_valid or validate_record(kind, record) or record.get(identifier) != record_id or validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=authority) or receipt.get("record_kind") != kind or receipt.get("record_id") != record_id:
            return None, "HISTORY_BUNDLE_INVALID"
        return {"record": record, "certificates": certificates, "retirement": receipt}, None

    def _lease_generation_floor(self, task_id: Any) -> tuple[int | None, str | None]:
        if not isinstance(task_id, str):
            return None, "LEASE_GENERATION_HEAD_INVALID"
        evidence = self._target(f"history/indexes/lease-generation-evidence/{task_id}")
        pending = self._target(f"history/indexes/lease-generation-evidence/{task_id}/pending.json")
        head_path = self._target(f"history/indexes/lease-generation/{task_id}.json")
        if evidence is None or pending is None or head_path is None:
            return None, "TRANSACTION_PATH_UNSAFE"
        pending_state = self._current(pending)
        head_state = self._current(head_path)
        if pending_state is None or head_state is None:
            return None, "TRANSACTION_PATH_UNSAFE"
        if pending_state[0] is not None:
            return None, "LEASE_GENERATION_UPDATE_PENDING"
        if head_state[0] is None:
            return (None, "LEASE_GENERATION_HEAD_MISSING") if evidence.exists() else (0, None)
        try:
            head = json.loads(head_state[0].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, "LEASE_GENERATION_HEAD_INVALID"
        retirement_id = head.get("retirement_id") if isinstance(head, dict) else None
        anchor_path = self._target(f"history/indexes/lease-generation-evidence/{task_id}/{retirement_id}.json")
        anchor_state = self._current(anchor_path) if anchor_path is not None else None
        if anchor_state is None or anchor_state[0] is None:
            return None, "LEASE_GENERATION_HEAD_INVALID"
        try:
            anchor = json.loads(anchor_state[0].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, "LEASE_GENERATION_HEAD_INVALID"
        fields = {"schema_version", "project_id", "task_id", "record_id", "retirement_id", "retirement_sha256", "head_sha256", "content_sha256"}
        if not isinstance(anchor, dict) or set(anchor) != fields or anchor.get("schema_version") != 1 or anchor.get("content_sha256") != content_hash(anchor) or anchor.get("project_id") != head.get("project_id") or anchor.get("task_id") != task_id or anchor.get("retirement_id") != retirement_id or anchor.get("retirement_sha256") != head.get("retirement_sha256") or anchor.get("head_sha256") != head_state[1]:
            return None, "LEASE_GENERATION_HEAD_INVALID"
        history, error = self._history_bundle("lease", anchor.get("record_id"))
        authority = self._authority()
        if error is not None or history is None or authority is None or validate_lease_generation_head(head, retirement=history["retirement"], record=history["record"], authority=authority):
            return None, "LEASE_GENERATION_HEAD_INVALID"
        return head["maximum_generation"], None

    def lease_dependents(self, lease: dict[str, Any]) -> dict[str, Any]:
        inventory, error = self._record_inventory("attempt", "attempt_id")
        if error is not None:
            return _failure("RETIREMENT_DEPENDENCY_STATE_INVALID")
        matching = sorted(record["attempt_id"] for _, record in inventory if all(record.get(field) == lease.get(field) for field in ("project_id", "task_id", "lease_id", "generation")))
        return _failure("RETIREMENT_DEPENDENCY_LIVE") if matching else {"ok": True, "reason_codes": ["RETIREMENT_DEPENDENCIES_CLEAR"]}

    @staticmethod
    def _operation_class(operation: str, kind: str, prior: dict[str, Any] | None, document: dict[str, Any]) -> str | None:
        if prior is None:
            first = {
                "graph": {"replace-orchestration-json"},
                "lease": {"canonical-lease-issue", "canonical-lease-reclaim"},
                "attempt": {"canonical-attempt-create", "canonical-attempt-retry"},
                "validation": {"canonical-validation-construct"},
            }
            return "progress" if operation in first.get(kind, set()) else None
        if kind == "graph":
            return "progress" if operation == "replace-orchestration-json" else None
        before_status, after_status = prior.get("status"), document.get("status")
        if kind == "lease" and before_status == "active":
            progress = {"canonical-lease-heartbeat", "canonical-lease-renew"}
            terminal = {"canonical-lease-expire": "expired", "canonical-lease-revoke": "revoked"}
            if operation in progress and after_status == "active":
                return "progress"
            if terminal.get(operation) == after_status:
                return "terminalization"
        if kind == "attempt" and before_status in _NONTERMINAL_ATTEMPTS:
            if operation == "canonical-attempt-transition" and after_status in _NONTERMINAL_ATTEMPTS:
                return "progress"
            terminal = operation == "canonical-attempt-transition" and after_status in _TERMINAL_ATTEMPTS
            terminal = terminal or operation == "canonical-attempt-timeout" and after_status == "failed"
            terminal = terminal or operation == "canonical-attempt-cancel" and after_status == "cancelled"
            if terminal:
                return "terminalization"
        return None

    def _prepare_certificate(self, operation: str, kind: str, relative: str, document: dict[str, Any], before: bytes | None, transaction_id: str, plan_id: str, context_authority_sha256: str) -> dict[str, Any]:
        identifier = IDENTIFIERS.get(kind)
        if identifier is None:
            return _failure("ADMISSION_INPUT_INVALID")
        target_error = _state_mutation_target_error(relative, document, kind=kind)
        if target_error is not None:
            return _failure(target_error)
        authority = self._authority()
        if authority is None:
            return _failure("ADMISSION_AUTHORITY_UNAVAILABLE")
        if SHA256.fullmatch(str(context_authority_sha256)) is None:
            return _failure("ADMISSION_INPUT_INVALID")
        certificates, error = self._certificates(kind, document.get(identifier))
        if error is not None:
            return _failure(error)
        previous = None
        prior = None
        if certificates:
            try:
                prior = json.loads(before.decode("utf-8")) if before is not None else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                prior = None
            admitted = self._admission(kind, relative, prior, authority) if isinstance(prior, dict) else _failure("ADMISSION_CERTIFICATE_STATE_INVALID")
            if not admitted.get("ok"):
                return _failure("ADMISSION_CERTIFICATE_STATE_INVALID")
            previous = admitted["certificate"]["content_sha256"]
        elif before is not None:
            try:
                prior = json.loads(before.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                prior = None
            if isinstance(prior, dict) and prior.get(identifier) == document.get(identifier):
                return _failure("ADMISSION_CERTIFICATE_STATE_INVALID")
        if before is not None and before == document_bytes(document):
            return {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"], "disposition": "unchanged"}
        operation_class = self._operation_class(operation, kind, prior, document)
        if operation_class is None:
            return _failure("ADMISSION_OPERATION_CLASS_REQUIRED")
        count = len(certificates)
        if operation_class == "progress" and count >= ADMISSION_PROGRESS_LIMIT:
            return _failure("ADMISSION_PROGRESS_CAPACITY_EXHAUSTED")
        if operation_class == "terminalization" and count >= ADMISSION_PHYSICAL_LIMIT:
            return _failure("ADMISSION_TERMINAL_RESERVE_EXHAUSTED")
        built = build_admission_certificate(kind, relative, document, authority, operation=operation, transaction_id=transaction_id, plan_id=plan_id, context_authority_sha256=context_authority_sha256, admission_sequence=len(certificates) + 1, previous_certificate_sha256=previous, admitted_at=self.now().isoformat().replace("+00:00", "Z"))
        if not built.get("ok"):
            return built
        return {**built, "lineage": certificates}

    def _commit_certificate(self, prepared: dict[str, Any], target: Path, record: dict[str, Any], authority: dict[str, Any]) -> None:
        certificate = prepared["certificate"]
        raw = document_bytes(certificate)
        if target.exists():
            raise OSError("certificate target already exists")
        _atomic(target, raw)
        current = self._current(target)
        if current != (raw, _hash(raw)) or not admitted_certificate([*prepared["lineage"], certificate], certificate["target"], record, authority).get("ok"):
            raise OSError("certificate verification failed")

    def _commit_record(self, operation: str, kind: str, identifier: str, relative: str, document: dict[str, Any], context_authority_sha256: str) -> dict[str, Any]:
        target_error = _state_mutation_target_error(relative, document, kind=kind)
        if target_error is not None:
            return _failure(target_error)
        target = self._target(relative)
        current = self._current(target) if target is not None else None
        if target is None or current is None:
            return _failure("TRANSACTION_TARGET_UNSAFE")
        before, before_sha256 = current
        after = _json_bytes(document)
        after_sha256 = _hash(after)
        if before is None:
            inventory, error = self._record_inventory(kind, identifier)
            if error is not None:
                return _failure(error)
            capacity = live_record_capacity(kind, inventory, self.live_record_limit)
            if not capacity.get("ok"):
                return capacity
        transaction_id = secrets.token_hex(12)
        seed = {"operation": f"canonical-{kind}-{operation}", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, identifier: document[identifier]}
        plan_id, plan_sha256 = _hash(canonical_bytes(seed))[:24], _hash(canonical_bytes(seed))
        prepared = self._prepare_certificate(f"canonical-{kind}-{operation}", kind, relative, document, before, transaction_id, plan_id, context_authority_sha256)
        if not prepared.get("ok"):
            return prepared
        if prepared.get("disposition") == "unchanged":
            return {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}
        certificate = prepared["certificate"]
        certificate_target = self._target(prepared["path"])
        authority = self._authority()
        if certificate_target is None or authority is None:
            return _failure("TRANSACTION_TARGET_UNSAFE")
        directory = self.runtime / "transactions" / transaction_id
        directory.mkdir(parents=True)
        index = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "existed": before is not None}
        index["content_sha256"] = content_hash(index)
        if before is not None:
            _atomic(directory / "backup.bin", before)
        _atomic(directory / "backup-index.json", _json_bytes(index))
        admission_index = {"schema_version": 1, "transaction_id": transaction_id, "target": relative, "record_sha256": after_sha256, "certificate_path": prepared["path"], "certificate_sha256": _hash(document_bytes(certificate))}
        admission_index["content_sha256"] = content_hash(admission_index)
        _atomic(directory / "admission-index.json", _json_bytes(admission_index))
        try:
            _atomic(target, after)
            if self._current(target) != (after, after_sha256):
                raise OSError("post-write verification failed")
            self._commit_certificate(prepared, certificate_target, document, authority)
        except OSError:
            if self._current(certificate_target) == (document_bytes(certificate), _hash(document_bytes(certificate))):
                certificate_target.unlink()
            if before is None:
                target.unlink(missing_ok=True)
            else:
                _atomic(target, before)
            receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "status": "rolled-back", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "applied_at": self.now().isoformat().replace("+00:00", "Z")}
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "receipt.json", _json_bytes(receipt))
            return _failure("APPLY_FAILED_ROLLED_BACK")
        receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "status": "applied", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "admission": {"kind": kind, "record_id": document[identifier], "certificate_id": certificate["certificate_id"], "certificate_path": prepared["path"], "certificate_sha256": admission_index["certificate_sha256"]}, "applied_at": self.now().isoformat().replace("+00:00", "Z")}
        receipt["content_sha256"] = content_hash(receipt)
        _atomic(directory / "receipt.json", _json_bytes(receipt))
        return {"ok": True}

    def _admitted_context_locked(self, kind: str, target: str, record: dict[str, Any]) -> dict[str, Any]:
        authority = self._authority()
        if authority is None:
            return _failure("ADMISSION_AUTHORITY_UNAVAILABLE")
        admitted = self._admission(kind, target, record, authority)
        if not admitted.get("ok"):
            return admitted
        return {"ok": True, "context_authority_sha256": admitted["certificate"]["context_authority_sha256"]}

    def mutate_lease(self, operation: str, lease_or_existing: Any, request: dict[str, Any], context_authority_sha256: str | None) -> dict[str, Any]:
        if self.storage.is_symlink() or self.storage.parent.is_symlink() or self.storage.parent.exists() and not self.storage.parent.is_dir():
            return _failure("TRANSACTION_PATH_UNSAFE")
        self.storage.mkdir(parents=True, exist_ok=True)
        if self.runtime.is_symlink() or self.runtime.exists() and not self.runtime.is_dir() or self.runtime.parent.is_symlink():
            return _failure("TRANSACTION_PATH_UNSAFE")
        self.runtime.mkdir(parents=True, exist_ok=True)
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration-lease:{operation}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            commit_authority_sha256 = context_authority_sha256
            if operation == "issue":
                inventory, error = self._record_inventory("lease", "lease_id")
                if error is not None:
                    return _failure(error)
                capacity = live_record_capacity("lease", inventory, self.live_record_limit)
                if not capacity.get("ok"):
                    return capacity
                leases = [record for _, record in inventory]
                floor, head_error = self._lease_generation_floor(request.get("binding", {}).get("task_id") if isinstance(request.get("binding"), dict) else None)
                if head_error is not None:
                    return _failure(head_error)
                result = issue_lease(leases, request.get("binding"), request.get("holder_id"), request.get("issued_at"), request.get("expires_at"), floor or 0)
                relative = f"leases/{result['lease']['lease_id']}.json" if result.get("ok") else ""
            else:
                record_id = lease_or_existing.get("lease_id") if isinstance(lease_or_existing, dict) else None
                matched, error = self._exact_record("lease", "lease_id", record_id, expected=lease_or_existing)
                if operation == "reclaim" and error == "ORCHESTRATION_RECORD_RETIRED":
                    history, history_error = self._history_bundle("lease", record_id)
                    if history_error is not None or history is None or history["record"] != lease_or_existing:
                        return _failure(history_error or "LEASE_NOT_ADMITTED")
                    matched, error = (history["retirement"]["original_target"], history["record"]), None
                if error is not None:
                    return _failure(error)
                relative, canonical = matched
                if operation in {"expire", "revoke"}:
                    context = self._admitted_context_locked("lease", relative, canonical)
                    if not context.get("ok"):
                        return context
                    commit_authority_sha256 = context["context_authority_sha256"]
                transitions = {
                    "heartbeat": lambda: heartbeat_lease(canonical, request.get("generation"), request.get("heartbeat_at")),
                    "renew": lambda: renew_lease(canonical, request.get("generation"), request.get("renewed_at"), request.get("new_expires_at")),
                    "expire": lambda: expire_lease(canonical, request.get("observed_at")),
                    "revoke": lambda: revoke_lease(canonical, request.get("generation"), request.get("revoked_at")),
                }
                if operation == "reclaim":
                    inventory, error = self._record_inventory("lease", "lease_id")
                    if error is not None:
                        return _failure(error)
                    checked = reclaim_lease(canonical, request.get("holder_id"), request.get("issued_at"), request.get("expires_at"))
                    if not checked.get("ok"):
                        return checked
                    capacity = live_record_capacity("lease", inventory, self.live_record_limit)
                    if not capacity.get("ok"):
                        return capacity
                    leases = [record for _, record in inventory]
                    binding = {field: canonical[field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256", "authority_sha256")}
                    floor, head_error = self._lease_generation_floor(canonical.get("task_id"))
                    if head_error is not None:
                        return _failure(head_error)
                    result = issue_lease(leases, binding, request.get("holder_id"), request.get("issued_at"), request.get("expires_at"), floor or 0)
                    relative = f"leases/{result['lease']['lease_id']}.json" if result.get("ok") else ""
                else:
                    result = transitions[operation]()
            if not result.get("ok"):
                return result
            if not isinstance(commit_authority_sha256, str):
                return _failure("LEASE_CONTEXT_AUTHORITY_REQUIRED")
            committed = self._commit_record(operation, "lease", "lease_id", relative, result["lease"], commit_authority_sha256)
            return committed if committed.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"] else result if committed.get("ok") else committed
        finally:
            release_transaction_lock(lock)

    def admitted_lineage(self, lease: Any, attempt: Any = None, validation: Any = None) -> dict[str, Any]:
        if not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure("LEASE_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", "orchestration:verify-lineage")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            lease_id = lease.get("lease_id") if isinstance(lease, dict) else None
            _matched, error = self._exact_record("lease", "lease_id", lease_id, expected=lease)
            if error is not None:
                return _failure(error)
            for kind, identifier, record in (("attempt", "attempt_id", attempt), ("validation", "validation_id", validation)):
                if record is None:
                    continue
                record_id = record.get(identifier) if isinstance(record, dict) else None
                _matched, error = self._exact_record(kind, identifier, record_id, expected=record)
                if error is not None:
                    return _failure(error)
            return {"ok": True, "reason_codes": ["CANONICAL_LINEAGE_ADMITTED"]}
        finally:
            release_transaction_lock(lock)

    def admitted_lease_for_attempt(self, attempt: Any) -> dict[str, Any]:
        if not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure("ATTEMPT_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", "orchestration:attempt-lease-lineage")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            attempt_id = attempt.get("attempt_id") if isinstance(attempt, dict) else None
            matched, error = self._exact_record("attempt", "attempt_id", attempt_id, expected=attempt)
            if error is not None:
                return _failure(error)
            source = matched[1]
            lease_match, error = self._exact_record("lease", "lease_id", source.get("lease_id"))
            if error is not None:
                return _failure("ATTEMPT_LINEAGE_NOT_ADMITTED" if error == "LEASE_NOT_ADMITTED" else error)
            bound = lease_match[1]
            valid = all(bound.get(field) == source.get(field) for field in ("project_id", "task_id", "lease_id", "generation"))
            return {"ok": True, "lease": bound} if valid else _failure("ATTEMPT_LINEAGE_NOT_ADMITTED")
        finally:
            release_transaction_lock(lock)

    def admitted_lease_for_record(self, kind: str, record: Any, *, require_record: bool = True) -> dict[str, Any]:
        if kind not in {"attempt", "validation"} or not isinstance(record, dict) or not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure(f"{kind.upper()}_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration:{kind}-lease-binding")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            source = record
            if require_record:
                identifier = f"{kind}_id"
                matched, error = self._exact_record(kind, identifier, record.get(identifier), expected=record)
                if error is not None:
                    return _failure(error)
                source = matched[1]
            if kind == "validation":
                matched, error = self._exact_record("attempt", "attempt_id", source.get("attempt_id"))
                if error is not None:
                    return _failure("VALIDATION_LINEAGE_NOT_ADMITTED" if error == "ATTEMPT_NOT_ADMITTED" else error)
                attempt = matched[1]
                if not all(attempt.get(field) == source.get(field) for field in ("project_id", "task_id")):
                    return _failure("VALIDATION_LINEAGE_NOT_ADMITTED")
                source = attempt
            matched, error = self._exact_record("lease", "lease_id", source.get("lease_id"))
            if error is not None:
                return _failure(f"{kind.upper()}_LINEAGE_NOT_ADMITTED" if error == "LEASE_NOT_ADMITTED" else error)
            bound = matched[1]
            valid = all(bound.get(field) == source.get(field) for field in ("project_id", "task_id", "lease_id", "generation"))
            return {"ok": True, "lease": bound} if valid else _failure(f"{kind.upper()}_LINEAGE_NOT_ADMITTED")
        finally:
            release_transaction_lock(lock)

    def mutate_attempt(self, operation: str, attempt_or_lease: Any, request: dict[str, Any], context_authority_sha256: str | None) -> dict[str, Any]:
        if self.storage.is_symlink() or self.storage.parent.is_symlink() or self.storage.parent.exists() and not self.storage.parent.is_dir():
            return _failure("TRANSACTION_PATH_UNSAFE")
        self.storage.mkdir(parents=True, exist_ok=True)
        if self.runtime.is_symlink() or self.runtime.exists() and not self.runtime.is_dir() or self.runtime.parent.is_symlink():
            return _failure("TRANSACTION_PATH_UNSAFE")
        self.runtime.mkdir(parents=True, exist_ok=True)
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration-attempt:{operation}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            lease = attempt_or_lease if operation == "create" else request.get("lease")
            lease_id = lease.get("lease_id") if isinstance(lease, dict) else None
            lease_match, error = self._exact_record("lease", "lease_id", lease_id, expected=lease)
            if error is not None:
                return _failure(error)
            lease = lease_match[1]
            commit_authority_sha256 = context_authority_sha256
            if operation == "create":
                result = create_attempt(lease, request.get("budget"), request.get("created_at"), request.get("evidence_tuple_sha256"))
            else:
                record_id = attempt_or_lease.get("attempt_id") if isinstance(attempt_or_lease, dict) else None
                matched, error = self._exact_record("attempt", "attempt_id", record_id, expected=attempt_or_lease)
                if operation == "retry" and error == "ORCHESTRATION_RECORD_RETIRED":
                    history, history_error = self._history_bundle("attempt", record_id)
                    if history_error is not None:
                        return _failure(history_error)
                    if history is None or history.get("record") != attempt_or_lease:
                        return _failure("RETRY_PREDECESSOR_INVALID")
                    matched, error = (f"history/attempt/{record_id}/record.json", history["record"]), None
                if error is not None:
                    return _failure(error)
                relative, canonical = matched
                cleanup = operation in {"timeout", "cancel"} or operation == "transition" and request.get("target") in {"failed", "cancelled"}
                if cleanup:
                    context = self._admitted_context_locked("attempt", relative, canonical)
                    if not context.get("ok"):
                        return context
                    commit_authority_sha256 = context["context_authority_sha256"]
                operations = {
                    "transition": lambda: transition_attempt(canonical, request.get("target"), request.get("observed_at"), reason=request.get("reason"), evidence_refs=request.get("evidence_refs")),
                    "usage": lambda: evaluate_usage(canonical, request.get("usage")),
                    "timeout": lambda: enforce_timeout(canonical, request.get("observed_at")),
                    "cancel": lambda: cancel_attempt(canonical, request.get("cancelled_at"), request.get("reason")),
                    "retry-policy": lambda: {"ok": True, "reason_codes": ["RETRY_POLICY_VALID"], "policy": retry_policy(canonical)},
                    "retry": lambda: plan_retry(canonical, lease, request.get("created_at"), request.get("evidence_tuple_sha256"), request.get("reason")),
                }
                result = operations[operation]()
            if not result.get("ok") or operation in {"usage", "retry-policy"}:
                return result
            record = result["attempt"]
            existing, error = self._exact_record("attempt", "attempt_id", record["attempt_id"], required=False)
            if error is not None:
                return _failure(error)
            if operation in {"create", "retry"} and existing is not None:
                return _failure("ATTEMPT_ALREADY_ADMITTED")
            relative = existing[0] if existing is not None else f"attempts/{record['attempt_id']}.json"
            if not isinstance(commit_authority_sha256, str):
                return _failure("ATTEMPT_CONTEXT_AUTHORITY_REQUIRED")
            committed = self._commit_record(operation, "attempt", "attempt_id", relative, record, commit_authority_sha256)
            return committed if committed.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"] else result if committed.get("ok") else committed
        finally:
            release_transaction_lock(lock)

    def construct_validation(self, attempt: Any, request: dict[str, Any], context_authority_sha256: str | None = None) -> dict[str, Any]:
        if not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure("ATTEMPT_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", "orchestration-validation:construct")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            attempt_id = attempt.get("attempt_id") if isinstance(attempt, dict) else None
            matched, error = self._exact_record("attempt", "attempt_id", attempt_id, expected=attempt)
            if error is not None:
                return _failure(error)
            commit_authority_sha256 = context_authority_sha256
            if request.get("disposition") in {"fail", "escalate"}:
                context = self._admitted_context_locked("attempt", matched[0], matched[1])
                if not context.get("ok"):
                    return context
                commit_authority_sha256 = context["context_authority_sha256"]
            result = build_validation(matched[1], request.get("oracle"), request.get("evidence"), request.get("producer_profile"), request.get("validator_profile"), request.get("claimed_relation"), request.get("disposition"), reason_codes=request.get("reason_codes"), conflicts=request.get("conflicts"))
            if not result.get("ok"):
                return result
            record = result["validation"]
            existing, error = self._exact_record("validation", "validation_id", record["validation_id"], required=False)
            if error is not None:
                return _failure(error)
            if existing is not None:
                return {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]} if existing[1] == record else _failure("VALIDATION_ID_CONFLICT")
            if not isinstance(commit_authority_sha256, str):
                return _failure("VALIDATION_CONTEXT_AUTHORITY_REQUIRED")
            committed = self._commit_record("construct", "validation", "validation_id", f"validations/{record['validation_id']}.json", record, commit_authority_sha256)
            return committed if committed.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"] else result if committed.get("ok") else committed
        finally:
            release_transaction_lock(lock)

    def admitted_state(self, kind: str, target: str, record: Any) -> dict[str, Any]:
        identifiers = {"lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
        if kind not in identifiers or not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure(f"{kind.upper()}_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration:verify-{kind}-state")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            record_id = record.get(identifiers[kind]) if isinstance(record, dict) else None
            matched, error = self._exact_record(kind, identifiers[kind], record_id, expected=record)
            if error is not None:
                return _failure(error)
            if matched[0] != target:
                return _failure(f"{kind.upper()}_NOT_ADMITTED")
            attempt = record if kind == "attempt" else None
            if kind == "validation":
                attempt_match, error = self._exact_record("attempt", "attempt_id", record.get("attempt_id"))
                if error is not None:
                    return _failure("VALIDATION_LINEAGE_NOT_ADMITTED" if error == "ATTEMPT_NOT_ADMITTED" else error)
                attempt_match = attempt_match[1]
                if not all(attempt_match.get(field) == record.get(field) for field in ("project_id", "task_id")):
                    return _failure("VALIDATION_LINEAGE_NOT_ADMITTED")
                attempt = attempt_match
            if attempt is not None:
                bound, error = self._exact_record("lease", "lease_id", attempt.get("lease_id"))
                if error is not None:
                    return _failure(f"{kind.upper()}_LINEAGE_NOT_ADMITTED" if error == "LEASE_NOT_ADMITTED" else error)
                if not all(bound[1].get(field) == attempt.get(field) for field in ("project_id", "task_id", "lease_id", "generation")):
                    return _failure(f"{kind.upper()}_LINEAGE_NOT_ADMITTED")
            return {"ok": True, "reason_codes": [f"{kind.upper()}_STATE_ADMITTED"]}
        finally:
            release_transaction_lock(lock)

    def admitted_record(self, kind: str, record: Any) -> dict[str, Any]:
        identifiers = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
        if kind not in identifiers or not self.storage.is_dir() or self.storage.is_symlink() or not self._runtime_ready():
            return _failure(f"{kind.upper()}_NOT_ADMITTED")
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration:verify-{kind}-record")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            record_id = record.get(identifiers[kind]) if isinstance(record, dict) else None
            _matched, error = self._exact_record(kind, identifiers[kind], record_id, expected=record)
            return _failure(error) if error is not None else {"ok": True, "reason_codes": [f"{kind.upper()}_RECORD_ADMITTED"]}
        finally:
            release_transaction_lock(lock)

    def plan(
        self,
        target: str,
        document: Any,
        state_sha256: str,
        expiry_seconds: int = 900,
    ) -> dict[str, Any]:
        path, head = self._target(target), self.head_reader()
        if path is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        if not isinstance(document, dict):
            return _failure("TRANSACTION_DOCUMENT_INVALID")
        target_error = _state_mutation_target_error(target, document)
        if target_error is not None:
            return _failure(target_error)
        try:
            after = _json_bytes(document)
        except (TypeError, ValueError):
            return _failure("TRANSACTION_DOCUMENT_INVALID")
        if len(after) > MAX_BYTES:
            return _failure("TRANSACTION_DOCUMENT_OVERSIZED")
        current = self._current(path)
        if current is None:
            return _failure("TRANSACTION_TARGET_UNSAFE")
        if GIT_HEAD.fullmatch(str(head)) is None:
            return _failure("GIT_HEAD_UNAVAILABLE")
        if SHA256.fullmatch(str(state_sha256)) is None or not 60 <= expiry_seconds <= 3600:
            return _failure("TRANSACTION_GUARD_INVALID")
        created = self.now()
        inputs = {
            "operation": "replace-orchestration-json",
            "target": target,
            "git_head": head,
            "state_sha256": state_sha256,
            "before_sha256": current[1],
            "after_sha256": _hash(after),
            "document": document,
            "created_at": created.isoformat().replace("+00:00", "Z"),
            "expires_at": (created + timedelta(seconds=expiry_seconds)).isoformat().replace("+00:00", "Z"),
        }
        plan_id = _hash(canonical_bytes(inputs))[:PLAN_ID_LENGTH]
        plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    def _validate(self, plan: Any) -> tuple[dict[str, Any] | None, str | None]:
        if not isinstance(plan, dict) or set(plan) != {"schema_version", "plan_id", "status", "input", "content_sha256"}:
            return None, "PLAN_INTEGRITY_FAILED"
        inputs = plan.get("input")
        expected = {"operation", "target", "git_head", "state_sha256", "before_sha256", "after_sha256", "document", "created_at", "expires_at"}
        if plan.get("schema_version") != 1 or plan.get("status") != "pending-approval" or not isinstance(inputs, dict) or set(inputs) != expected or inputs.get("operation") != "replace-orchestration-json":
            return None, "PLAN_INTEGRITY_FAILED"
        try:
            intact = plan.get("content_sha256") == content_hash(plan) and plan.get("plan_id") == _hash(canonical_bytes(inputs))[:PLAN_ID_LENGTH]
            after = _json_bytes(inputs.get("document"))
        except (TypeError, ValueError):
            return None, "PLAN_INTEGRITY_FAILED"
        if not intact:
            return None, "PLAN_INTEGRITY_FAILED"
        path = self._target(inputs["target"])
        expires = _timestamp(inputs.get("expires_at"))
        target_error = _state_mutation_target_error(inputs.get("target"), inputs.get("document"))
        if target_error is not None:
            return None, target_error
        if (
            path is None
            or not isinstance(inputs.get("document"), dict)
            or len(after) > MAX_BYTES
            or _hash(after) != inputs.get("after_sha256")
            or GIT_HEAD.fullmatch(str(inputs.get("git_head"))) is None
            or SHA256.fullmatch(str(inputs.get("state_sha256"))) is None
            or inputs.get("before_sha256") is not None and SHA256.fullmatch(str(inputs.get("before_sha256"))) is None
            or expires is None
        ):
            return None, "PLAN_INTEGRITY_FAILED"
        if self.now() > expires:
            return None, "PLAN_EXPIRED"
        return plan, None

    def _guards(self, plan: dict[str, Any], state_sha256: str) -> tuple[Path | None, bytes | None, str | None]:
        inputs = plan["input"]
        if self.head_reader() != inputs["git_head"]:
            return None, None, "STALE_GIT_HEAD"
        if state_sha256 != inputs["state_sha256"]:
            return None, None, "STALE_ORCHESTRATION_STATE"
        target = self._target(inputs["target"])
        current = self._current(target) if target is not None else None
        if target is None or current is None:
            return None, None, "TRANSACTION_TARGET_UNSAFE"
        if current[1] != inputs["before_sha256"]:
            return None, None, "STALE_TARGET"
        return target, current[0], None

    def apply(
        self,
        plan: Any,
        confirm: bool,
        state_sha256: str,
        *,
        test_fail_stage: str | None = None,
        admission: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        validated, error = self._validate(plan)
        if validated is None:
            return _failure(error or "PLAN_INTEGRITY_FAILED")
        if admission is not None:
            identifiers = {
                "graph": "graph_id",
                "lease": "lease_id",
                "attempt": "attempt_id",
                "validation": "validation_id",
            }
            kind = admission.get("kind") if isinstance(admission, dict) else None
            identifier = identifiers.get(str(kind))
            document = validated["input"]["document"]
            if (
                not isinstance(admission, dict)
                or set(admission) != {"kind", "record_id", "context_authority_sha256"}
                or identifier is None
                or document.get(identifier) != admission.get("record_id")
            ):
                return _failure("ADMISSION_INPUT_INVALID")
            target_error = _state_mutation_target_error(
                validated["input"]["target"], document, kind=str(kind)
            )
            if target_error is not None:
                return _failure(target_error)
        target, before, error = self._guards(validated, state_sha256)
        if target is None:
            return _failure(error or "TRANSACTION_GUARD_FAILED")
        if self.runtime.is_symlink() or self.runtime.exists() and not self.runtime.is_dir() or self.runtime.parent.is_symlink():
            return _failure("TRANSACTION_PATH_UNSAFE")
        self.runtime.mkdir(parents=True, exist_ok=True)
        try:
            lock = acquire_transaction_lock(self.runtime / "apply.lock", f"orchestration:{validated['plan_id']}")
        except TransactionLockError as lock_error:
            return _failure(lock_error.reason_code)
        try:
            target, before, error = self._guards(validated, state_sha256)
            if target is None:
                return _failure(error or "TRANSACTION_GUARD_FAILED")
            transaction_id = secrets.token_hex(12)
            inputs = validated["input"]
            prepared = None
            certificate_target = None
            authority = None
            if admission is not None:
                identifiers = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
                kind = admission.get("kind")
                identifier = identifiers.get(str(kind))
                document = inputs["document"]
                prepared = self._prepare_certificate("replace-orchestration-json", str(kind), inputs["target"], document, before, transaction_id, validated["plan_id"], admission["context_authority_sha256"])
                if not prepared.get("ok"):
                    return prepared
                if prepared.get("disposition") == "unchanged":
                    return {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}
                certificate_target = self._target(prepared["path"])
                authority = self._authority()
                if certificate_target is None or authority is None:
                    return _failure("TRANSACTION_TARGET_UNSAFE")
                if kind == "graph" and before is None:
                    inventory, inventory_error = self._record_inventory("graph", "graph_id")
                    if inventory_error is not None:
                        return _failure(inventory_error)
                    capacity = live_record_capacity("graph", inventory, self.live_record_limit)
                    if not capacity.get("ok"):
                        return capacity
            directory = self.runtime / "transactions" / transaction_id
            directory.mkdir(parents=True)
            index = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": validated["plan_id"],
                "plan_sha256": validated["content_sha256"],
                "target": inputs["target"],
                "before_sha256": inputs["before_sha256"],
                "after_sha256": inputs["after_sha256"],
                "existed": before is not None,
            }
            index["content_sha256"] = content_hash(index)
            if before is not None:
                _atomic(directory / "backup.bin", before)
            _atomic(directory / "backup-index.json", _json_bytes(index))
            if prepared is not None:
                certificate = prepared["certificate"]
                admission_index = {"schema_version": 1, "transaction_id": transaction_id, "target": inputs["target"], "record_sha256": inputs["after_sha256"], "certificate_path": prepared["path"], "certificate_sha256": _hash(document_bytes(certificate))}
                admission_index["content_sha256"] = content_hash(admission_index)
                _atomic(directory / "admission-index.json", _json_bytes(admission_index))
            status, rollback_verified, failure = "applied", None, None
            try:
                if test_fail_stage == "after-backup" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after backup")
                _atomic(target, _json_bytes(inputs["document"]))
                if test_fail_stage == "after-replace" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after replace")
                if self._current(target) != (_json_bytes(inputs["document"]), inputs["after_sha256"]):
                    raise OSError("post-write verification failed")
                if prepared is not None and certificate_target is not None and authority is not None:
                    self._commit_certificate(prepared, certificate_target, inputs["document"], authority)
                    if test_fail_stage == "after-certificate" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                        raise OSError("injected failure after certificate")
            except OSError as caught:
                if prepared is not None and certificate_target is not None:
                    certificate_raw = document_bytes(prepared["certificate"])
                    if self._current(certificate_target) == (certificate_raw, _hash(certificate_raw)):
                        certificate_target.unlink()
                if before is None:
                    target.unlink(missing_ok=True)
                    rollback_verified = not target.exists()
                else:
                    _atomic(target, before)
                    rollback_verified = self._current(target) == (before, inputs["before_sha256"])
                status, failure = "rolled-back", str(caught)
            receipt = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": validated["plan_id"],
                "plan_sha256": validated["content_sha256"],
                "status": status,
                "target": inputs["target"],
                "git_head": inputs["git_head"],
                "state_sha256": inputs["state_sha256"],
                "before_sha256": inputs["before_sha256"],
                "after_sha256": inputs["after_sha256"],
                "backup_index_sha256": _hash((directory / "backup-index.json").read_bytes()),
                "applied_at": self.now().isoformat().replace("+00:00", "Z"),
            }
            if failure is not None:
                receipt.update(error=failure, rollback_verified=rollback_verified)
            elif prepared is not None:
                receipt["admission"] = {
                    "kind": admission["kind"],
                    "record_id": admission["record_id"],
                    "certificate_id": prepared["certificate"]["certificate_id"],
                    "certificate_path": prepared["path"],
                    "certificate_sha256": _hash(document_bytes(prepared["certificate"])),
                }
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "receipt.json", _json_bytes(receipt))
            if status != "applied":
                return {"ok": False, "reason_codes": ["APPLY_FAILED_ROLLED_BACK"], "receipt": receipt}
            return {"ok": True, "receipt": receipt}
        finally:
            release_transaction_lock(lock)
