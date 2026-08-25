"""Read-only planning and guarded atomic persistence for orchestration state."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
from typing import Any

from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.contracts import canonical_bytes, content_hash, validate_record
from multi_agent_orchestration.leases import (
    expire_lease,
    heartbeat_lease,
    issue_lease,
    reclaim_lease,
    renew_lease,
    revoke_lease,
)

MAX_BYTES = 131072
SHA256 = re.compile(r"^[0-9a-f]{64}$")
GIT_HEAD = re.compile(r"^[0-9a-f]{40,64}$")
PLAN_ID_LENGTH = 24


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _hash(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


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
    ) -> None:
        self.storage = Path(storage_root)
        self.runtime = Path(runtime_root)
        self.head_reader = head_reader
        self.now = now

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

    def _lease_inventory(self) -> tuple[list[tuple[str, dict[str, Any]]], str | None]:
        if not self.storage.is_dir() or self.storage.is_symlink():
            return [], "TRANSACTION_PATH_UNSAFE"
        candidates: list[tuple[str, Path]] = []
        legacy = self.storage / "lease.json"
        if legacy.exists():
            candidates.append(("lease.json", legacy))
        directory = self.storage / "leases"
        if directory.exists():
            if directory.is_symlink() or not directory.is_dir():
                return [], "TRANSACTION_PATH_UNSAFE"
            candidates.extend((f"leases/{path.name}", path) for path in sorted(directory.iterdir()) if path.name.endswith(".json"))
        if len(candidates) > 256:
            return [], "LEASE_INPUT_INVALID"
        records: list[tuple[str, dict[str, Any]]] = []
        for relative, path in candidates:
            current = self._current(path)
            if current is None or current[0] is None:
                return [], "LEASE_ADMISSION_STATE_INVALID"
            try:
                document = json.loads(current[0].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return [], "LEASE_ADMISSION_STATE_INVALID"
            if validate_record("lease", document):
                return [], "LEASE_ADMISSION_STATE_INVALID"
            records.append((relative, document))
        if len({record["lease_id"] for _, record in records}) != len(records):
            return [], "LEASE_ADMISSION_STATE_INVALID"
        return records, None

    def _commit_lease(self, operation: str, relative: str, document: dict[str, Any]) -> dict[str, Any]:
        target = self._target(relative)
        current = self._current(target) if target is not None else None
        if target is None or current is None:
            return _failure("TRANSACTION_TARGET_UNSAFE")
        before, before_sha256 = current
        after = _json_bytes(document)
        after_sha256 = _hash(after)
        transaction_id = secrets.token_hex(12)
        seed = {"operation": f"canonical-lease-{operation}", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "lease_id": document["lease_id"]}
        plan_id, plan_sha256 = _hash(canonical_bytes(seed))[:24], _hash(canonical_bytes(seed))
        directory = self.runtime / "transactions" / transaction_id
        directory.mkdir(parents=True)
        index = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "existed": before is not None}
        index["content_sha256"] = content_hash(index)
        if before is not None:
            _atomic(directory / "backup.bin", before)
        _atomic(directory / "backup-index.json", _json_bytes(index))
        try:
            _atomic(target, after)
            if self._current(target) != (after, after_sha256):
                raise OSError("post-write verification failed")
        except OSError:
            if before is None:
                target.unlink(missing_ok=True)
            else:
                _atomic(target, before)
            receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "status": "rolled-back", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "applied_at": self.now().isoformat().replace("+00:00", "Z")}
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "receipt.json", _json_bytes(receipt))
            return _failure("APPLY_FAILED_ROLLED_BACK")
        receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan_id, "plan_sha256": plan_sha256, "status": "applied", "target": relative, "before_sha256": before_sha256, "after_sha256": after_sha256, "applied_at": self.now().isoformat().replace("+00:00", "Z")}
        receipt["content_sha256"] = content_hash(receipt)
        _atomic(directory / "receipt.json", _json_bytes(receipt))
        return {"ok": True}

    def mutate_lease(self, operation: str, lease_or_existing: Any, request: dict[str, Any]) -> dict[str, Any]:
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
            inventory, error = self._lease_inventory()
            if error is not None:
                return _failure(error)
            leases = [record for _, record in inventory]
            if operation == "issue":
                result = issue_lease(leases, request.get("binding"), request.get("holder_id"), request.get("issued_at"), request.get("expires_at"))
                relative = f"leases/{result['lease']['lease_id']}.json" if result.get("ok") else ""
            else:
                lease_id = lease_or_existing.get("lease_id") if isinstance(lease_or_existing, dict) else None
                matched = next(((relative, record) for relative, record in inventory if record["lease_id"] == lease_id), None)
                if matched is None:
                    return _failure("LEASE_NOT_ADMITTED")
                relative, canonical = matched
                transitions = {
                    "heartbeat": lambda: heartbeat_lease(canonical, request.get("generation"), request.get("heartbeat_at")),
                    "renew": lambda: renew_lease(canonical, request.get("generation"), request.get("renewed_at"), request.get("new_expires_at")),
                    "expire": lambda: expire_lease(canonical, request.get("observed_at")),
                    "revoke": lambda: revoke_lease(canonical, request.get("generation"), request.get("revoked_at")),
                }
                if operation == "reclaim":
                    checked = reclaim_lease(canonical, request.get("holder_id"), request.get("issued_at"), request.get("expires_at"))
                    if not checked.get("ok"):
                        return checked
                    binding = {field: canonical[field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256", "authority_sha256")}
                    result = issue_lease(leases, binding, request.get("holder_id"), request.get("issued_at"), request.get("expires_at"))
                    relative = f"leases/{result['lease']['lease_id']}.json" if result.get("ok") else ""
                else:
                    result = transitions[operation]()
            if not result.get("ok"):
                return result
            committed = self._commit_lease(operation, relative, result["lease"])
            return result if committed.get("ok") else committed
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
    ) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        validated, error = self._validate(plan)
        if validated is None:
            return _failure(error or "PLAN_INTEGRITY_FAILED")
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
            directory = self.runtime / "transactions" / transaction_id
            directory.mkdir(parents=True)
            inputs = validated["input"]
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
            status, rollback_verified, failure = "applied", None, None
            try:
                if test_fail_stage == "after-backup" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after backup")
                _atomic(target, _json_bytes(inputs["document"]))
                if test_fail_stage == "after-replace" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after replace")
                if self._current(target) != (_json_bytes(inputs["document"]), inputs["after_sha256"]):
                    raise OSError("post-write verification failed")
            except OSError as caught:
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
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "receipt.json", _json_bytes(receipt))
            if status != "applied":
                return {"ok": False, "reason_codes": ["APPLY_FAILED_ROLLED_BACK"], "receipt": receipt}
            return {"ok": True, "receipt": receipt}
        finally:
            release_transaction_lock(lock)
