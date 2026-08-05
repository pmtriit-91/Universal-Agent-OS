#!/usr/bin/env python3
"""Transactional AOS-15 continuity catalog initialization, migration, and recovery."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_os_context_memory import (
    atomic_bytes,
    decoded,
    iso_time,
    json_bytes,
    parse_time,
    receipt_hash,
    sha256_bytes,
)
from agent_os_continuity import (
    MAX_JSON_BYTES,  # noqa: F401 - public facade re-export
    doctor,
    load_json,
)
from agent_os_paths import safe_join
from agent_os_transaction_lock import (
    TransactionLockError,
    TransactionLockHandle,
    acquire_transaction_lock,
    release_transaction_lock,
)
from continuity_transactions.catalog_initialization import CatalogInitializationMixin
from continuity_transactions.catalog_inventory import CatalogInventoryMixin
from continuity_transactions.contracts import (
    BACKUP_DIR_REL,
    BACKUP_FILE_FIELDS,  # noqa: F401 - public facade re-export
    BACKUP_ID,
    BACKUP_INDEX_FIELDS,  # noqa: F401 - public facade re-export
    BACKUP_REFERENCE_FIELDS,  # noqa: F401 - public facade re-export
    BINDING_REL,
    CATALOG_REL,
    CHANGE_FIELDS,  # noqa: F401 - public facade re-export
    CORE_MANIFEST_REL,
    DEFAULT_ROOT,
    DEFAULT_SOURCE_PATHS,  # noqa: F401 - public facade re-export
    FINGERPRINT_REL,
    FULL_COMMIT,
    INVENTORY_FIELDS,  # noqa: F401 - public facade re-export
    MIGRATION_FIELDS,  # noqa: F401 - public facade re-export
    MIGRATION_REGISTRY_FIELDS,  # noqa: F401 - public facade re-export
    MIGRATION_REGISTRY_REL,
    PLAN_FIELDS,  # noqa: F401 - public facade re-export
    PLAN_ID,
    PLAN_METADATA_OPTIONAL,  # noqa: F401 - public facade re-export
    PLAN_METADATA_REQUIRED,  # noqa: F401 - public facade re-export
    PROFILE_REL,
    PROJECTION_REL,
    REGISTRY_REL,
    SEMANTIC_FIELDS,  # noqa: F401 - public facade re-export
    SHA256,  # noqa: F401 - public facade re-export
    TARGETS,
    TRANSACTION_DIR_REL,
    TRANSACTION_ID,
    TRANSACTION_RECEIPT_FIELDS,  # noqa: F401 - public facade re-export
    strict_document,
)
from continuity_transactions.plan_validation import PlanValidationMixin
from continuity_transactions.receipt_validation import ReceiptValidationMixin
from continuity_transactions.transition_planning import TransitionPlanningMixin


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def read_bytes(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() and not path.is_symlink() else None


# fmt: off
class ContinuityTransactionService(
    TransitionPlanningMixin,
    CatalogInitializationMixin,
    CatalogInventoryMixin,
    ReceiptValidationMixin,
    PlanValidationMixin,
):
    def __init__(
        self,
        agent_root: Path = DEFAULT_ROOT,
        now: Callable[[], datetime] = now_utc,
    ):
        self.root = agent_root.resolve()
        self.project_root = self.root.parent
        self.runtime = self.root / "_runtime" / "continuity"
        self.plans = self.runtime / "plans"
        self.lock_path = self.runtime / "apply.lock"
        self.now = now

    def path(self, relative: str) -> Path:
        return safe_join(self.root, relative)

    def project_path(self, relative: str) -> Path:
        return safe_join(self.project_root, relative)

    def target_bytes(self, relative: str) -> bytes | None:
        return read_bytes(self.path(relative))

    def git(self, *arguments: str, text: bool = False) -> subprocess.CompletedProcess[Any] | None:
        try:
            return subprocess.run(
                ["git", *arguments],
                cwd=self.project_root,
                capture_output=True,
                text=text,
                timeout=10,
                check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None

    def head(self) -> str | None:
        result = self.git("rev-parse", "HEAD", text=True)
        value = result.stdout.strip() if result is not None and result.returncode == 0 else ""
        return value if FULL_COMMIT.fullmatch(value) else None

    def git_blob(self, commit: str, relative: str) -> bytes | None:
        result = self.git("cat-file", "blob", f"{commit}:{relative}")
        return result.stdout if result is not None and result.returncode == 0 else None

    def git_path_clean(self, relative: str) -> bool:
        for arguments in (
            ("diff", "--quiet", "--no-ext-diff", "--", relative),
            ("diff", "--cached", "--quiet", "--no-ext-diff", "--", relative),
        ):
            result = self.git(*arguments)
            if result is None or result.returncode != 0:
                return False
        return True

    def contract_hashes(self) -> dict[str, str] | None:
        paths = {
            "binding_sha256": BINDING_REL,
            "adapter_fingerprint_sha256": FINGERPRINT_REL,
            "core_manifest_sha256": CORE_MANIFEST_REL,
            "record_type_registry_sha256": REGISTRY_REL,
            "recovery_profile_sha256": PROFILE_REL,
            "migration_registry_sha256": MIGRATION_REGISTRY_REL,
        }
        result: dict[str, str] = {}
        for field, relative in paths.items():
            content = self.target_bytes(relative)
            if content is None:
                return None
            result[field] = sha256_bytes(content)
        return result

    def binding(self) -> dict[str, Any]:
        try:
            document = load_json(self.path(BINDING_REL))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return {}
        return document if isinstance(document, dict) else {}

    def backup_index(self, backup_id: str) -> tuple[dict[str, Any] | None, list[str]]:
        if not BACKUP_ID.fullmatch(backup_id):
            return None, ["CONTINUITY_BACKUP_ID_INVALID"]
        index_path = self.path(f"{BACKUP_DIR_REL}/{backup_id}/index.json")
        content = read_bytes(index_path)
        if content is None:
            return None, ["CONTINUITY_BACKUP_NOT_FOUND"]
        try:
            index = strict_document(content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return None, ["CONTINUITY_BACKUP_INDEX_INVALID"]
        validation_errors = self.validate_backup_index(index, backup_id)
        if validation_errors:
            return None, validation_errors
        return index, []

    def backup_contents(self, backup_id: str) -> tuple[dict[str, bytes | None] | None, list[str]]:
        index, errors = self.backup_index(backup_id)
        if errors or index is None:
            return None, errors
        result: dict[str, bytes | None] = {}
        for item in index["files"]:
            relative = item.get("path")
            if item["present"]:
                storage_path = item.get("storage_path")
                content = read_bytes(self.path(storage_path))
                if (
                    content is None
                    or sha256_bytes(content) != item.get("sha256")
                    or len(content) != item.get("bytes")
                ):
                    return None, ["CONTINUITY_BACKUP_CONTENT_INVALID"]
                result[relative] = content
            else:
                if item.get("sha256") is not None or item.get("storage_path") is not None or item.get("bytes") != 0:
                    return None, ["CONTINUITY_BACKUP_INDEX_INVALID"]
                result[relative] = None
        return result, []

    def plan_repair(self, backup_id: str | None = None) -> dict[str, Any]:
        health = doctor(self.root)
        if health.get("topology_state") == "contaminated":
            return {"ok": False, "reason_codes": ["CONTINUITY_REPAIR_CONTAMINATED_BLOCKED"]}
        if backup_id is None:
            if health.get("topology_state") in {"complete", "incomplete"}:
                return self.plan_refresh("repair")
            return {"ok": False, "reason_codes": ["CONTINUITY_REPAIR_BACKUP_REQUIRED"]}
        desired, errors = self.backup_contents(backup_id)
        if errors or desired is None:
            return {"ok": False, "reason_codes": errors}
        catalog_content = desired.get(CATALOG_REL)
        if catalog_content is None:
            return {"ok": False, "reason_codes": ["CONTINUITY_REPAIR_BACKUP_CATALOG_MISSING"]}
        try:
            catalog = strict_document(catalog_content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return {"ok": False, "reason_codes": ["CONTINUITY_REPAIR_BACKUP_CATALOG_INVALID"]}
        if not isinstance(catalog, dict):
            return {"ok": False, "reason_codes": ["CONTINUITY_REPAIR_BACKUP_CATALOG_INVALID"]}
        projection, _health, projection_errors = self.projection_for(catalog)
        if projection_errors or projection is None:
            return {"ok": False, "reason_codes": projection_errors}
        desired[PROJECTION_REL] = projection
        before = None
        current = self.target_bytes(CATALOG_REL)
        if current is not None:
            try:
                before = strict_document(current)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                before = None
        return self.create_plan(
            "repair",
            desired,
            before_catalog=before,
            after_catalog=catalog,
            source_paths=self.catalog_source_paths(catalog),
            metadata={"restored_backup_id": backup_id},
        )

    def transaction_receipt(self, transaction_id: str) -> tuple[dict[str, Any] | None, list[str]]:
        if not TRANSACTION_ID.fullmatch(transaction_id):
            return None, ["CONTINUITY_TRANSACTION_ID_INVALID"]
        content = read_bytes(self.path(f"{TRANSACTION_DIR_REL}/{transaction_id}.json"))
        if content is None:
            return None, ["CONTINUITY_TRANSACTION_NOT_FOUND"]
        try:
            receipt = strict_document(content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return None, ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        validation_errors = self.validate_transaction_receipt(receipt, transaction_id)
        if validation_errors:
            return None, validation_errors
        return receipt, []

    def plan_rollback(self, transaction_id: str) -> dict[str, Any]:
        receipt, errors = self.transaction_receipt(transaction_id)
        if errors or receipt is None:
            return {"ok": False, "reason_codes": errors}
        backup = receipt.get("backup")
        if not isinstance(backup, dict):
            return {"ok": False, "reason_codes": ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]}
        desired, backup_errors = self.backup_contents(str(backup.get("backup_id", "")))
        if backup_errors or desired is None:
            return {"ok": False, "reason_codes": backup_errors}
        before = None
        after = None
        current = self.target_bytes(CATALOG_REL)
        if current is not None:
            try:
                before = strict_document(current)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                before = None
        restored = desired.get(CATALOG_REL)
        if restored is not None:
            try:
                after = strict_document(restored)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                return {"ok": False, "reason_codes": ["CONTINUITY_ROLLBACK_CATALOG_INVALID"]}
        return self.create_plan(
            "rollback",
            desired,
            before_catalog=before,
            after_catalog=after,
            source_paths=self.catalog_source_paths(after),
            metadata={"rolled_back_transaction_id": transaction_id},
        )

    def acquire_lock(self) -> TransactionLockHandle:
        self.runtime.mkdir(parents=True, exist_ok=True)
        return acquire_transaction_lock(self.lock_path, "continuity-apply")

    def release_lock(self, handle: TransactionLockHandle) -> None:
        release_transaction_lock(handle)

    def verify_change_hashes(self, changes: list[dict[str, Any]], *, after: bool) -> bool:
        field = "after_sha256" if after else "before_sha256"
        for change in changes:
            content = self.target_bytes(str(change.get("path")))
            actual = sha256_bytes(content) if content is not None else None
            if actual != change.get(field):
                return False
        return True

    def restore_changes(self, changes: list[dict[str, Any]]) -> bool:
        ok = True
        for change in reversed(changes):
            path = self.path(str(change["path"]))
            content = decoded(change.get("before_base64"))
            try:
                if content is None:
                    path.unlink(missing_ok=True)
                else:
                    atomic_bytes(path, content)
            except OSError:
                ok = False
        return ok and self.verify_change_hashes(changes, after=False)

    def create_backup(
        self,
        plan: dict[str, Any],
    ) -> tuple[dict[str, Any] | None, list[str]]:
        backup_id = str(plan.get("metadata", {}).get("backup_id", ""))
        if not BACKUP_ID.fullmatch(backup_id):
            return None, ["CONTINUITY_BACKUP_ID_INVALID"]
        directory_rel = f"{BACKUP_DIR_REL}/{backup_id}"
        directory = self.path(directory_rel)
        if directory.exists():
            return None, ["CONTINUITY_BACKUP_ALREADY_EXISTS"]
        files: list[dict[str, Any]] = []
        storage_names = {
            CATALOG_REL: "catalog.bin",
            PROJECTION_REL: "projection.bin",
        }
        for relative in TARGETS:
            content = self.target_bytes(relative)
            storage_path = f"{directory_rel}/{storage_names[relative]}" if content is not None else None
            if content is not None:
                atomic_bytes(self.path(str(storage_path)), content)
            files.append(
                {
                    "path": relative,
                    "present": content is not None,
                    "sha256": sha256_bytes(content) if content is not None else None,
                    "bytes": len(content) if content is not None else 0,
                    "storage_path": storage_path,
                }
            )
        index = {
            "schema_version": 1,
            "backup_id": backup_id,
            "project_id": plan["project_id"],
            "operation": plan["operation"],
            "created_at": iso_time(self.now()),
            "git_head": plan["git_head"],
            "binding_sha256": plan["binding_sha256"],
            "files": files,
            "raw_conversation_stored": False,
        }
        index["content_sha256"] = receipt_hash(index)
        index_path = f"{directory_rel}/index.json"
        atomic_bytes(self.path(index_path), json_bytes(index))
        restored, errors = self.backup_contents(backup_id)
        if errors or restored is None:
            return None, errors or ["CONTINUITY_BACKUP_VERIFICATION_FAILED"]
        return {
            "backup_id": backup_id,
            "index_path": index_path,
            "index_sha256": sha256_bytes(self.path(index_path).read_bytes()),
        }, []

    def apply(
        self,
        plan_id: str,
        confirm: bool,
        *,
        test_fail_after: int = 0,
    ) -> dict[str, Any]:
        if not confirm:
            return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
        if not PLAN_ID.fullmatch(plan_id or ""):
            return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_ID_INVALID"]}
        try:
            lock = self.acquire_lock()
        except TransactionLockError as error:
            reason_codes = [error.reason_code]
            if error.reason_code == "TRANSACTION_LOCK_BUSY":
                reason_codes.insert(0, "CONTINUITY_TRANSACTION_BUSY")
            return {"ok": False, "reason_codes": reason_codes}
        try:
            plan_path = self.plans / f"{plan_id}.json"
            try:
                plan = load_json(plan_path)
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
                plan = None
            validation_errors = self.validate_plan(plan, plan_id)
            if validation_errors:
                return {"ok": False, "reason_codes": validation_errors}
            try:
                expired = self.now() > parse_time(str(plan.get("expires_at")))
            except ValueError:
                expired = True
            if expired:
                return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_EXPIRED"]}
            if self.head() != plan.get("git_head"):
                return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_STALE_HEAD"]}
            contracts = self.contract_hashes()
            contract_fields = (
                "binding_sha256",
                "adapter_fingerprint_sha256",
                "core_manifest_sha256",
                "record_type_registry_sha256",
                "recovery_profile_sha256",
                "migration_registry_sha256",
            )
            if contracts is None or any(contracts.get(field) != plan.get(field) for field in contract_fields):
                return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_CORE_OR_BINDING_DRIFT"]}
            inventory_paths = {
                str(item.get("path"))
                for item in plan.get("source_inventory", [])
                if isinstance(item, dict) and isinstance(item.get("path"), str)
            }
            _inventory, inventory_hash = self.source_inventory(inventory_paths)
            if inventory_hash != plan.get("source_inventory_sha256"):
                return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_SOURCE_DRIFT"]}
            changes = plan.get("changes") if isinstance(plan.get("changes"), list) else []
            if not changes or not self.verify_change_hashes(changes, after=False):
                return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_TARGET_DRIFT"]}
            backup, backup_errors = self.create_backup(plan)
            if backup_errors or backup is None:
                return {"ok": False, "reason_codes": backup_errors}
            receipt_path: Path | None = None
            receipt_created = False
            try:
                ordered = sorted(changes, key=lambda item: item.get("path") == CATALOG_REL)
                for index, change in enumerate(ordered, start=1):
                    path = self.path(str(change["path"]))
                    content = decoded(change.get("after_base64"))
                    if content is None:
                        path.unlink(missing_ok=True)
                    else:
                        atomic_bytes(path, content)
                    injected = test_fail_after or int(os.environ.get("AGENT_OS_CONTINUITY_FAIL_AFTER", "0"))
                    if os.environ.get("AGENT_OS_TEST_MODE") == "1" and injected == index:
                        raise RuntimeError(f"injected continuity failure after write {index}")
                if not self.verify_change_hashes(changes, after=True):
                    raise RuntimeError("post-apply byte verification failed")
                health = doctor(self.root)
                if plan["operation"] == "rollback" and self.target_bytes(CATALOG_REL) is None:
                    if health.get("state") != "UNCONFIGURED":
                        raise RuntimeError("rollback did not restore unconfigured state")
                elif health.get("topology_state") != "complete":
                    raise RuntimeError("post-apply continuity doctor failed")
                metadata = plan.get("metadata", {})
                transaction_id = str(metadata.get("transaction_id", ""))
                if not TRANSACTION_ID.fullmatch(transaction_id):
                    raise RuntimeError("transaction id invalid")
                after_catalog = self.target_bytes(CATALOG_REL)
                receipt = {
                    "schema_version": 1,
                    "transaction_id": transaction_id,
                    "operation": plan["operation"],
                    "status": "applied",
                    "project_id": plan["project_id"],
                    "base_commit": plan["git_head"],
                    "applied_at": iso_time(self.now()),
                    "source_generation": metadata.get("source_generation"),
                    "target_generation": metadata.get("target_generation"),
                    "binding_sha256": plan["binding_sha256"],
                    "adapter_fingerprint_sha256": plan["adapter_fingerprint_sha256"],
                    "record_type_registry_sha256": plan["record_type_registry_sha256"],
                    "recovery_profile_sha256": plan["recovery_profile_sha256"],
                    "migration_registry_sha256": plan["migration_registry_sha256"],
                    "before_catalog_sha256": next(
                        (item.get("before_sha256") for item in changes if item.get("path") == CATALOG_REL),
                        sha256_bytes(after_catalog) if after_catalog is not None else None,
                    ),
                    "after_catalog_sha256": sha256_bytes(after_catalog) if after_catalog is not None else None,
                    "source_inventory_sha256": plan["source_inventory_sha256"],
                    "critical_set_before": metadata.get("critical_set_before", []),
                    "critical_set_after": metadata.get("critical_set_after", []),
                    "unknown_fields_sha256": metadata.get("unknown_fields_sha256"),
                    "backup": backup,
                    "semantic_completeness": {
                        "topology_state": health.get("topology_state", "unconfigured"),
                        "authority_state": health.get("authority_state", "unavailable"),
                        "reason_codes": list(dict.fromkeys(health.get("reason_codes", []))),
                    },
                    "rollback_verified": self.backup_contents(backup["backup_id"])[0] is not None,
                    "source_deleted": False,
                    "owner_confirmation_performed": False,
                    "raw_conversation_stored": False,
                    "commit_created": False,
                    "push_performed": False,
                }
                receipt["content_sha256"] = receipt_hash(receipt)
                receipt_path = self.path(f"{TRANSACTION_DIR_REL}/{transaction_id}.json")
                if receipt_path.exists():
                    raise RuntimeError("transaction receipt already exists")
                atomic_bytes(receipt_path, json_bytes(receipt))
                receipt_created = True
                injected = test_fail_after or int(
                    os.environ.get("AGENT_OS_CONTINUITY_FAIL_AFTER", "0")
                )
                if (
                    os.environ.get("AGENT_OS_TEST_MODE") == "1"
                    and injected == len(ordered) + 1
                ):
                    raise RuntimeError("injected continuity failure after receipt write")
                verified_receipt, receipt_errors = self.transaction_receipt(transaction_id)
                if receipt_errors or verified_receipt is None:
                    raise RuntimeError("transaction receipt verification failed")
                plan["status"] = "applied"
                plan["content_sha256"] = receipt_hash(plan)
                atomic_bytes(plan_path, json_bytes(plan))
                return {
                    "ok": True,
                    "receipt": receipt,
                    "health": health,
                    "backup": backup,
                }
            except Exception as exc:
                rollback_verified = self.restore_changes(changes)
                receipt_cleanup_verified = True
                if receipt_created and receipt_path is not None:
                    try:
                        receipt_path.unlink()
                        receipt_cleanup_verified = not receipt_path.exists()
                    except OSError:
                        receipt_cleanup_verified = False
                plan["status"] = "failed"
                plan["content_sha256"] = receipt_hash(plan)
                plan_failure_recorded = True
                try:
                    atomic_bytes(plan_path, json_bytes(plan))
                except OSError:
                    plan_failure_recorded = False
                recovery_complete = (
                    rollback_verified
                    and receipt_cleanup_verified
                    and plan_failure_recorded
                )
                return {
                    "ok": False,
                    "reason_codes": [
                        (
                            "CONTINUITY_APPLY_FAILED_ROLLED_BACK"
                            if recovery_complete
                            else "CONTINUITY_APPLY_FAILED_RECOVERY_INCOMPLETE"
                        )
                    ],
                    "error": str(exc)[:240],
                    "rollback_verified": rollback_verified,
                    "receipt_cleanup_verified": receipt_cleanup_verified,
                    "plan_failure_recorded": plan_failure_recorded,
                    "backup": backup,
                }
        finally:
            self.release_lock(lock)

    def list_transactions(self) -> dict[str, Any]:
        directory = self.path(TRANSACTION_DIR_REL)
        receipts: list[dict[str, Any]] = []
        errors: list[dict[str, str]] = []
        if directory.is_dir() and not directory.is_symlink():
            for path in sorted(directory.glob("continuity-tx-*.json")):
                receipt, receipt_errors = self.transaction_receipt(path.stem)
                if receipt is not None:
                    receipts.append(receipt)
                else:
                    errors.append({"transaction_id": path.stem, "code": receipt_errors[0]})
        return {
            "ok": not errors,
            "transactions": receipts,
            "errors": errors,
            "raw_conversation_stored": False,
        }


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal Agent OS continuity transaction engine")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("plan-initialize")
    commands.add_parser("plan-refresh")
    commands.add_parser("plan-migrate")
    repair = commands.add_parser("plan-repair")
    repair.add_argument("--backup")
    rollback = commands.add_parser("plan-rollback")
    rollback.add_argument("--transaction", required=True)
    apply = commands.add_parser("apply")
    apply.add_argument("--plan", required=True)
    apply.add_argument("--confirm", action="store_true")
    commands.add_parser("transactions")
    args = parser.parse_args()
    service = ContinuityTransactionService()
    if args.command == "plan-initialize":
        result = service.plan_initialize()
    elif args.command == "plan-refresh":
        result = service.plan_refresh()
    elif args.command == "plan-migrate":
        result = service.plan_migrate()
    elif args.command == "plan-repair":
        result = service.plan_repair(args.backup)
    elif args.command == "plan-rollback":
        result = service.plan_rollback(args.transaction)
    elif args.command == "apply":
        result = service.apply(args.plan, args.confirm)
    else:
        result = service.list_transactions()
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
