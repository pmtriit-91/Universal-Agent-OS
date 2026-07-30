#!/usr/bin/env python3
"""Transactional AOS-15 continuity catalog initialization, migration, and recovery."""

from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import subprocess
import tempfile
from collections.abc import Callable
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from agent_os_context_memory import (
    atomic_bytes,
    canonical_hash,
    decoded,
    encoded,
    iso_time,
    json_bytes,
    parse_time,
    receipt_hash,
    sha256_bytes,
)
from agent_os_continuity import (
    MAX_JSON_BYTES,
    doctor,
    generic_json_identity,
    load_json,
    revision_matches,
    validate_catalog_shape,
    validate_reference_shape,
)
from agent_os_paths import safe_join
from agent_os_transaction_lock import (
    TransactionLockError,
    TransactionLockHandle,
    acquire_transaction_lock,
    release_transaction_lock,
)

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
CATALOG_REL = "project/context/continuity.json"
PROJECTION_REL = "project/context/continuity-projection.json"
BACKUP_DIR_REL = "project/context/continuity-backups"
TRANSACTION_DIR_REL = "project/context/continuity-transactions"
BINDING_REL = "project/project-binding.json"
FINGERPRINT_REL = "project/adapter-fingerprint.json"
CORE_MANIFEST_REL = "_manifest/base-release-manifest.json"
REGISTRY_REL = "memory/continuity-record-types.json"
PROFILE_REL = "memory/continuity-recovery-profiles.json"
MIGRATION_REGISTRY_REL = "memory/continuity-migrations.json"

PLAN_ID = re.compile(r"^[0-9a-f]{24}$")
FULL_COMMIT = re.compile(r"^[0-9a-f]{40}$")
BACKUP_ID = re.compile(r"^continuity-backup-[0-9a-f]{24}$")
TRANSACTION_ID = re.compile(r"^continuity-tx-[0-9a-f]{24}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
OPERATIONS = {"initialize", "refresh", "migrate", "repair", "rollback"}
TARGETS = (CATALOG_REL, PROJECTION_REL)
MAX_PLAN_SECONDS = 3600

DEFAULT_SOURCE_PATHS = {
    ".agents/project/project-binding.json",
    ".agents/_manifest/base-release-manifest.json",
    ".agents/project/genesis.json",
    ".agents/project/context/context-manifest.json",
    "docs/roadmap.md",
    "docs/context/current-status.md",
    ".agents/project/context/active-tasks.json",
}

MIGRATION_REGISTRY_FIELDS = {
    "schema_version",
    "registry_id",
    "registry_version",
    "migrations",
}
MIGRATION_FIELDS = {
    "migration_id",
    "source_generation",
    "target_generation",
    "provider",
    "source_fields",
    "preserve_reference_bytes",
    "reject_unknown_fields",
    "requires_backup",
}
PLAN_FIELDS = {
    "schema_version",
    "plan_id",
    "status",
    "operation",
    "created_at",
    "expires_at",
    "git_head",
    "project_id",
    "binding_sha256",
    "adapter_fingerprint_sha256",
    "core_manifest_sha256",
    "record_type_registry_sha256",
    "recovery_profile_sha256",
    "migration_registry_sha256",
    "source_inventory",
    "source_inventory_sha256",
    "changes",
    "exact_diff",
    "metadata",
    "commit_created",
    "push_performed",
    "content_sha256",
}
CHANGE_FIELDS = {
    "path",
    "before_sha256",
    "after_sha256",
    "before_base64",
    "after_base64",
}
INVENTORY_FIELDS = {"path", "present", "sha256", "head_sha256", "clean"}
PLAN_METADATA_REQUIRED = {
    "transaction_id",
    "backup_id",
    "source_generation",
    "target_generation",
    "critical_set_before",
    "critical_set_after",
    "unknown_fields_sha256",
}
PLAN_METADATA_OPTIONAL = {
    "migration_id",
    "restored_backup_id",
    "rolled_back_transaction_id",
}
BACKUP_INDEX_FIELDS = {
    "schema_version",
    "backup_id",
    "project_id",
    "operation",
    "created_at",
    "git_head",
    "binding_sha256",
    "files",
    "raw_conversation_stored",
    "content_sha256",
}
BACKUP_FILE_FIELDS = {"path", "present", "sha256", "bytes", "storage_path"}
TRANSACTION_RECEIPT_FIELDS = {
    "schema_version",
    "transaction_id",
    "operation",
    "status",
    "project_id",
    "base_commit",
    "applied_at",
    "source_generation",
    "target_generation",
    "binding_sha256",
    "adapter_fingerprint_sha256",
    "record_type_registry_sha256",
    "recovery_profile_sha256",
    "migration_registry_sha256",
    "before_catalog_sha256",
    "after_catalog_sha256",
    "source_inventory_sha256",
    "critical_set_before",
    "critical_set_after",
    "unknown_fields_sha256",
    "backup",
    "semantic_completeness",
    "rollback_verified",
    "source_deleted",
    "owner_confirmation_performed",
    "raw_conversation_stored",
    "commit_created",
    "push_performed",
    "content_sha256",
}
BACKUP_REFERENCE_FIELDS = {"backup_id", "index_path", "index_sha256"}
SEMANTIC_FIELDS = {"topology_state", "authority_state", "reason_codes"}


def now_utc() -> datetime:
    return datetime.now(timezone.utc)


def read_bytes(path: Path) -> bytes | None:
    return path.read_bytes() if path.is_file() and not path.is_symlink() else None


def strict_document(content: bytes) -> Any:
    def unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        result: dict[str, Any] = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f"duplicate JSON key: {key}")
            result[key] = value
        return result

    def reject_constant(value: str) -> Any:
        raise ValueError(f"non-finite JSON number: {value}")

    if len(content) > MAX_JSON_BYTES:
        raise ValueError("JSON document exceeds the read boundary")
    return json.loads(
        content.decode("utf-8"),
        object_pairs_hook=unique_object,
        parse_constant=reject_constant,
    )


class ContinuityTransactionService:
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

    @staticmethod
    def valid_time(value: Any) -> bool:
        if not isinstance(value, str):
            return False
        try:
            parsed = parse_time(value)
        except (TypeError, ValueError):
            return False
        return parsed.tzinfo is not None and parsed.utcoffset() is not None

    @staticmethod
    def valid_hash(value: Any, *, nullable: bool = False) -> bool:
        return (nullable and value is None) or (
            isinstance(value, str) and SHA256.fullmatch(value) is not None
        )

    @staticmethod
    def valid_generation(value: Any) -> bool:
        return value is None or (type(value) is int and value >= 0)

    @staticmethod
    def valid_critical_set(value: Any) -> bool:
        return (
            isinstance(value, list)
            and len(value) <= 1024
            and len(value) == len(set(value))
            and all(isinstance(item, str) and 1 <= len(item) <= 128 for item in value)
        )

    @staticmethod
    def render_exact_diff(changes: list[dict[str, Any]]) -> str:
        result = ""
        for change in changes:
            before = decoded(change.get("before_base64"))
            after = decoded(change.get("after_base64"))
            before_lines = (before or b"").decode(
                "utf-8", errors="replace"
            ).splitlines(keepends=True)
            after_lines = (after or b"").decode(
                "utf-8", errors="replace"
            ).splitlines(keepends=True)
            result += "".join(
                difflib.unified_diff(
                    before_lines,
                    after_lines,
                    fromfile=f"a/.agents/{change['path']}",
                    tofile=f"b/.agents/{change['path']}",
                )
            )
        return result

    def validate_plan(self, plan: Any, plan_id: str) -> list[str]:
        if not isinstance(plan, dict) or set(plan) != PLAN_FIELDS:
            return ["CONTINUITY_PLAN_FIELDS_INVALID"]
        expected_plan_id = canonical_hash(
            {
                key: value
                for key, value in plan.items()
                if key not in {"plan_id", "content_sha256"}
            }
        )[:24]
        try:
            created_at = parse_time(str(plan.get("created_at")))
            expires_at = parse_time(str(plan.get("expires_at")))
        except (TypeError, ValueError):
            return ["CONTINUITY_PLAN_INVALID"]
        if (
            plan.get("schema_version") != 1
            or plan.get("plan_id") != plan_id
            or not PLAN_ID.fullmatch(plan_id)
            or expected_plan_id != plan_id
            or plan.get("status") != "pending-approval"
            or plan.get("operation") not in OPERATIONS
            or not self.valid_time(plan.get("created_at"))
            or not self.valid_time(plan.get("expires_at"))
            or expires_at <= created_at
            or (expires_at - created_at).total_seconds() > MAX_PLAN_SECONDS
            or not isinstance(plan.get("git_head"), str)
            or FULL_COMMIT.fullmatch(plan["git_head"]) is None
            or plan.get("project_id") != self.binding().get("project_id")
            or plan.get("commit_created") is not False
            or plan.get("push_performed") is not False
            or plan.get("content_sha256") != receipt_hash(plan)
        ):
            return ["CONTINUITY_PLAN_INVALID"]
        for field in (
            "binding_sha256",
            "adapter_fingerprint_sha256",
            "core_manifest_sha256",
            "record_type_registry_sha256",
            "recovery_profile_sha256",
            "migration_registry_sha256",
            "source_inventory_sha256",
        ):
            if not self.valid_hash(plan.get(field)):
                return ["CONTINUITY_PLAN_INVALID"]
        inventory = plan.get("source_inventory")
        if not isinstance(inventory, list) or len(inventory) > 2048:
            return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
        inventory_paths: set[str] = set()
        for item in inventory:
            if not isinstance(item, dict) or set(item) != INVENTORY_FIELDS:
                return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
            relative = item.get("path")
            if not isinstance(relative, str) or relative in inventory_paths:
                return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
            try:
                self.project_path(relative)
            except ValueError:
                return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
            inventory_paths.add(relative)
            if (
                type(item.get("present")) is not bool
                or type(item.get("clean")) is not bool
                or not self.valid_hash(item.get("sha256"), nullable=True)
                or not self.valid_hash(item.get("head_sha256"), nullable=True)
            ):
                return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
        if canonical_hash(inventory) != plan.get("source_inventory_sha256"):
            return ["CONTINUITY_PLAN_INVENTORY_INVALID"]
        changes = plan.get("changes")
        if not isinstance(changes, list) or not 1 <= len(changes) <= len(TARGETS):
            return ["CONTINUITY_PLAN_CHANGES_INVALID"]
        change_paths: set[str] = set()
        for change in changes:
            if not isinstance(change, dict) or set(change) != CHANGE_FIELDS:
                return ["CONTINUITY_PLAN_CHANGES_INVALID"]
            relative = change.get("path")
            if relative not in TARGETS or relative in change_paths:
                return ["CONTINUITY_PLAN_CHANGES_INVALID"]
            change_paths.add(relative)
            try:
                before = decoded(change.get("before_base64"))
                after = decoded(change.get("after_base64"))
            except (TypeError, ValueError):
                return ["CONTINUITY_PLAN_CHANGES_INVALID"]
            if (
                not self.valid_hash(change.get("before_sha256"), nullable=True)
                or not self.valid_hash(change.get("after_sha256"), nullable=True)
                or (sha256_bytes(before) if before is not None else None)
                != change.get("before_sha256")
                or (sha256_bytes(after) if after is not None else None)
                != change.get("after_sha256")
                or before == after
            ):
                return ["CONTINUITY_PLAN_CHANGES_INVALID"]
        if plan.get("exact_diff") != self.render_exact_diff(changes):
            return ["CONTINUITY_PLAN_INVALID"]
        metadata = plan.get("metadata")
        if (
            not isinstance(metadata, dict)
            or not PLAN_METADATA_REQUIRED <= set(metadata)
            or set(metadata) - PLAN_METADATA_REQUIRED - PLAN_METADATA_OPTIONAL
        ):
            return ["CONTINUITY_PLAN_METADATA_INVALID"]
        if (
            not TRANSACTION_ID.fullmatch(str(metadata.get("transaction_id", "")))
            or not BACKUP_ID.fullmatch(str(metadata.get("backup_id", "")))
            or not self.valid_generation(metadata.get("source_generation"))
            or not self.valid_generation(metadata.get("target_generation"))
            or not self.valid_critical_set(metadata.get("critical_set_before"))
            or not self.valid_critical_set(metadata.get("critical_set_after"))
            or not self.valid_hash(metadata.get("unknown_fields_sha256"), nullable=True)
        ):
            return ["CONTINUITY_PLAN_METADATA_INVALID"]
        optional_patterns = {
            "migration_id": re.compile(r"^[a-z0-9][a-z0-9-]{0,127}$"),
            "restored_backup_id": BACKUP_ID,
            "rolled_back_transaction_id": TRANSACTION_ID,
        }
        if any(
            field in metadata
            and (
                not isinstance(metadata[field], str)
                or pattern.fullmatch(metadata[field]) is None
            )
            for field, pattern in optional_patterns.items()
        ):
            return ["CONTINUITY_PLAN_METADATA_INVALID"]
        allowed_optional = {
            "initialize": set(),
            "refresh": set(),
            "migrate": {"migration_id"},
            "repair": {"restored_backup_id"},
            "rollback": {"rolled_back_transaction_id"},
        }[plan["operation"]]
        if (set(metadata) & PLAN_METADATA_OPTIONAL) - allowed_optional:
            return ["CONTINUITY_PLAN_METADATA_INVALID"]
        before_catalog: Any = None
        after_catalog: Any = None
        current_catalog = self.target_bytes(CATALOG_REL)
        if current_catalog is not None:
            try:
                before_catalog = strict_document(current_catalog)
                after_catalog = deepcopy(before_catalog)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                before_catalog = None
                after_catalog = None
        catalog_change = next(
            (change for change in changes if change["path"] == CATALOG_REL),
            None,
        )
        if catalog_change is not None:
            try:
                before_content = decoded(catalog_change["before_base64"])
                after_content = decoded(catalog_change["after_base64"])
                before_catalog = (
                    strict_document(before_content) if before_content is not None else None
                )
                after_catalog = (
                    strict_document(after_content) if after_content is not None else None
                )
            except (
                TypeError,
                UnicodeDecodeError,
                json.JSONDecodeError,
                ValueError,
            ):
                return ["CONTINUITY_PLAN_CHANGES_INVALID"]
        if (
            metadata["source_generation"]
            != (
                before_catalog.get("schema_version")
                if isinstance(before_catalog, dict)
                else None
            )
            or metadata["target_generation"]
            != (
                after_catalog.get("schema_version")
                if isinstance(after_catalog, dict)
                else None
            )
            or metadata["critical_set_before"] != self.critical_set(before_catalog)
            or metadata["critical_set_after"] != self.critical_set(after_catalog)
            or inventory_paths != self.catalog_source_paths(after_catalog)
        ):
            return ["CONTINUITY_PLAN_METADATA_INVALID"]
        return []

    def validate_backup_index(self, index: Any, backup_id: str) -> list[str]:
        contracts = self.contract_hashes() or {}
        if not isinstance(index, dict) or set(index) != BACKUP_INDEX_FIELDS:
            return ["CONTINUITY_BACKUP_INDEX_INVALID"]
        if (
            index.get("schema_version") != 1
            or index.get("backup_id") != backup_id
            or not BACKUP_ID.fullmatch(backup_id)
            or index.get("project_id") != self.binding().get("project_id")
            or index.get("operation") not in OPERATIONS
            or not self.valid_time(index.get("created_at"))
            or not isinstance(index.get("git_head"), str)
            or FULL_COMMIT.fullmatch(index["git_head"]) is None
            or index.get("binding_sha256") != contracts.get("binding_sha256")
            or index.get("raw_conversation_stored") is not False
            or index.get("content_sha256") != receipt_hash(index)
        ):
            return ["CONTINUITY_BACKUP_INDEX_INVALID"]
        files = index.get("files")
        if not isinstance(files, list) or len(files) != len(TARGETS):
            return ["CONTINUITY_BACKUP_INDEX_INVALID"]
        by_path: dict[str, dict[str, Any]] = {}
        for item in files:
            if not isinstance(item, dict) or set(item) != BACKUP_FILE_FIELDS:
                return ["CONTINUITY_BACKUP_INDEX_INVALID"]
            relative = item.get("path")
            if relative not in TARGETS or relative in by_path:
                return ["CONTINUITY_BACKUP_INDEX_INVALID"]
            by_path[relative] = item
            expected_storage = {
                CATALOG_REL: f"{BACKUP_DIR_REL}/{backup_id}/catalog.bin",
                PROJECTION_REL: f"{BACKUP_DIR_REL}/{backup_id}/projection.bin",
            }[relative]
            present = item.get("present")
            if type(present) is not bool or type(item.get("bytes")) is not int:
                return ["CONTINUITY_BACKUP_INDEX_INVALID"]
            if present:
                if (
                    not self.valid_hash(item.get("sha256"))
                    or not 0 <= item["bytes"] <= MAX_JSON_BYTES
                    or item.get("storage_path") != expected_storage
                ):
                    return ["CONTINUITY_BACKUP_INDEX_INVALID"]
            elif (
                item.get("sha256") is not None
                or item.get("bytes") != 0
                or item.get("storage_path") is not None
            ):
                return ["CONTINUITY_BACKUP_INDEX_INVALID"]
        return []

    def validate_transaction_receipt(
        self,
        receipt: Any,
        transaction_id: str,
    ) -> list[str]:
        if not isinstance(receipt, dict) or set(receipt) != TRANSACTION_RECEIPT_FIELDS:
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        hashes = (
            "binding_sha256",
            "adapter_fingerprint_sha256",
            "record_type_registry_sha256",
            "recovery_profile_sha256",
            "migration_registry_sha256",
            "source_inventory_sha256",
        )
        if (
            receipt.get("schema_version") != 1
            or receipt.get("transaction_id") != transaction_id
            or not TRANSACTION_ID.fullmatch(transaction_id)
            or receipt.get("operation") not in OPERATIONS
            or receipt.get("status") != "applied"
            or receipt.get("project_id") != self.binding().get("project_id")
            or not isinstance(receipt.get("base_commit"), str)
            or FULL_COMMIT.fullmatch(receipt["base_commit"]) is None
            or not self.valid_time(receipt.get("applied_at"))
            or not self.valid_generation(receipt.get("source_generation"))
            or not self.valid_generation(receipt.get("target_generation"))
            or any(not self.valid_hash(receipt.get(field)) for field in hashes)
            or not self.valid_hash(receipt.get("before_catalog_sha256"), nullable=True)
            or not self.valid_hash(receipt.get("after_catalog_sha256"), nullable=True)
            or not self.valid_hash(receipt.get("unknown_fields_sha256"), nullable=True)
            or not self.valid_critical_set(receipt.get("critical_set_before"))
            or not self.valid_critical_set(receipt.get("critical_set_after"))
            or type(receipt.get("rollback_verified")) is not bool
            or receipt.get("source_deleted") is not False
            or receipt.get("owner_confirmation_performed") is not False
            or receipt.get("raw_conversation_stored") is not False
            or receipt.get("commit_created") is not False
            or receipt.get("push_performed") is not False
            or receipt.get("content_sha256") != receipt_hash(receipt)
        ):
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        backup = receipt.get("backup")
        if not isinstance(backup, dict) or set(backup) != BACKUP_REFERENCE_FIELDS:
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        backup_id = str(backup.get("backup_id", ""))
        expected_index = f"{BACKUP_DIR_REL}/{backup_id}/index.json"
        if (
            not BACKUP_ID.fullmatch(backup_id)
            or backup.get("index_path") != expected_index
            or not self.valid_hash(backup.get("index_sha256"))
        ):
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        index_content = read_bytes(self.path(expected_index))
        if (
            index_content is None
            or sha256_bytes(index_content) != backup["index_sha256"]
        ):
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        index, index_errors = self.backup_index(backup_id)
        if index_errors or index is None:
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        semantic = receipt.get("semantic_completeness")
        if (
            not isinstance(semantic, dict)
            or set(semantic) != SEMANTIC_FIELDS
            or semantic.get("topology_state")
            not in {"complete", "incomplete", "corrupt", "contaminated", "unsupported", "unconfigured"}
            or semantic.get("authority_state") not in {"available", "partial", "unavailable"}
            or not isinstance(semantic.get("reason_codes"), list)
            or len(semantic["reason_codes"]) > 256
            or len(semantic["reason_codes"]) != len(set(semantic["reason_codes"]))
            or any(not isinstance(item, str) or not item for item in semantic["reason_codes"])
        ):
            return ["CONTINUITY_TRANSACTION_RECEIPT_INVALID"]
        return []

    def migration_registry(self) -> tuple[dict[tuple[int, int], dict[str, Any]], list[str]]:
        errors: list[str] = []
        try:
            document = load_json(self.path(MIGRATION_REGISTRY_REL))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return {}, ["CONTINUITY_MIGRATION_REGISTRY_UNREADABLE"]
        if not isinstance(document, dict) or set(document) != MIGRATION_REGISTRY_FIELDS:
            return {}, ["CONTINUITY_MIGRATION_REGISTRY_FIELDS_INVALID"]
        if (
            document.get("schema_version") != 1
            or document.get("registry_id") != "universal-continuity-migrations"
            or type(document.get("registry_version")) is not int
            or document["registry_version"] < 1
        ):
            errors.append("CONTINUITY_MIGRATION_REGISTRY_INVALID")
        migrations = document.get("migrations")
        if not isinstance(migrations, list) or len(migrations) > 64:
            return {}, [*errors, "CONTINUITY_MIGRATION_REGISTRY_INVALID"]
        by_generation: dict[tuple[int, int], dict[str, Any]] = {}
        for entry in migrations:
            if not isinstance(entry, dict) or set(entry) != MIGRATION_FIELDS:
                errors.append("CONTINUITY_MIGRATION_ENTRY_INVALID")
                continue
            source = entry.get("source_generation")
            target = entry.get("target_generation")
            fields = entry.get("source_fields")
            key = (source, target)
            if (
                type(source) is not int
                or type(target) is not int
                or source < 0
                or target <= source
                or key in by_generation
                or not isinstance(entry.get("migration_id"), str)
                or entry.get("provider") != "builtin:continuity-catalog-draft-v0-to-v1"
                or not isinstance(fields, list)
                or not fields
                or len(fields) != len(set(fields))
                or any(not isinstance(item, str) or not item for item in fields)
                or entry.get("preserve_reference_bytes") is not True
                or entry.get("reject_unknown_fields") is not True
                or entry.get("requires_backup") is not True
            ):
                errors.append("CONTINUITY_MIGRATION_ENTRY_INVALID")
                continue
            by_generation[key] = entry
        return by_generation, errors

    def source_inventory(self, paths: set[str]) -> tuple[list[dict[str, Any]], str]:
        head = self.head()
        entries: list[dict[str, Any]] = []
        for relative in sorted(paths):
            path = self.project_path(relative)
            current = read_bytes(path)
            committed = self.git_blob(head, relative) if head else None
            entries.append(
                {
                    "path": relative,
                    "present": current is not None,
                    "sha256": sha256_bytes(current) if current is not None else None,
                    "head_sha256": sha256_bytes(committed) if committed is not None else None,
                    "clean": self.git_path_clean(relative),
                }
            )
        return entries, canonical_hash(entries)

    @staticmethod
    def critical_set(catalog: Any) -> list[str]:
        if not isinstance(catalog, dict) or not isinstance(catalog.get("references"), list):
            return []
        return sorted(
            {
                str(item.get("reference_id"))
                for item in catalog["references"]
                if isinstance(item, dict)
                and item.get("requirement") != "advisory"
                and item.get("lifecycle") == "active"
                and isinstance(item.get("reference_id"), str)
            }
        )

    @staticmethod
    def catalog_source_paths(catalog: Any) -> set[str]:
        paths = set(DEFAULT_SOURCE_PATHS)
        if not isinstance(catalog, dict):
            return paths
        for reference in catalog.get("references", []):
            if not isinstance(reference, dict):
                continue
            source = reference.get("source")
            if isinstance(source, dict) and isinstance(source.get("path"), str):
                paths.add(source["path"])
        extension = catalog.get("project_record_type_registry")
        if isinstance(extension, dict) and isinstance(extension.get("path"), str):
            paths.add(extension["path"])
        return paths

    def head_document(self, relative: str) -> tuple[bytes | None, Any]:
        head = self.head()
        content = self.git_blob(head, relative) if head else None
        if content is None:
            return None, None
        try:
            return content, strict_document(content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return content, None

    def source_descriptor(
        self,
        relative: str,
        schema_id: str | None,
        schema_version: int | None,
        *,
        missing_allowed: bool = False,
    ) -> tuple[dict[str, Any] | None, Any, list[str]]:
        content, document = self.head_document(relative)
        if content is None:
            if missing_allowed:
                return {
                    "path": relative,
                    "sha256": None,
                    "git_commit": None,
                    "schema_id": schema_id,
                    "schema_version": schema_version,
                }, None, []
            return None, None, ["CONTINUITY_REQUIRED_SOURCE_NOT_COMMITTED"]
        if schema_id is not None and not isinstance(document, dict):
            return None, None, ["CONTINUITY_SOURCE_DOCUMENT_INVALID"]
        return {
            "path": relative,
            "sha256": sha256_bytes(content),
            "git_commit": self.head(),
            "schema_id": schema_id,
            "schema_version": schema_version,
        }, document, []

    def initial_catalog(self) -> tuple[dict[str, Any] | None, list[str]]:
        binding = self.binding()
        project_id = binding.get("project_id")
        if not isinstance(project_id, str) or not project_id:
            return None, ["PROJECT_BINDING_REQUIRED"]
        timestamp = iso_time(self.now())
        registry = self.path(REGISTRY_REL)
        profile = self.path(PROFILE_REL)
        if not registry.is_file() or not profile.is_file():
            return None, ["CONTINUITY_CORE_CONTRACT_UNREADABLE"]

        definitions = [
            {
                "reference_id": "project-binding",
                "record_type": "project-binding",
                "profile_role": "project-binding",
                "path": ".agents/project/project-binding.json",
                "schema_id": "project-binding",
                "schema_version": 1,
                "record_id": project_id,
                "record_revision": None,
                "requirement": "required",
                "load_policy": "boot",
                "authority_provider": "binding-doctor",
                "dependencies": [],
                "retention_class": "critical-active",
            },
            {
                "reference_id": "agent-os-release",
                "record_type": "agent-os-release",
                "profile_role": "agent-os-release",
                "path": ".agents/_manifest/base-release-manifest.json",
                "schema_id": "base-release-manifest",
                "schema_version": 1,
                "identity": "release_id",
                "revision": "agent_os_version",
                "requirement": "required",
                "load_policy": "boot",
                "authority_provider": "core-manifest-validator",
                "dependencies": [{"relation": "requires", "target_reference_id": "project-binding"}],
                "retention_class": "critical-active",
            },
            {
                "reference_id": "project-genesis",
                "record_type": "project-genesis",
                "profile_role": "project-genesis",
                "path": ".agents/project/genesis.json",
                "schema_id": "project-genesis",
                "schema_version": 1,
                "record_id": "project-genesis",
                "record_revision": None,
                "requirement": "state-aware",
                "load_policy": "boot",
                "authority_provider": "genesis-doctor",
                "dependencies": [{"relation": "requires", "target_reference_id": "project-binding"}],
                "retention_class": "critical-active",
                "missing_allowed": True,
            },
            {
                "reference_id": "context-manifest",
                "record_type": "context-manifest",
                "profile_role": "context-manifest",
                "path": ".agents/project/context/context-manifest.json",
                "schema_id": "context-manifest",
                "schema_version": 1,
                "identity": "project_id",
                "revision": "refreshed_commit",
                "requirement": "required",
                "load_policy": "boot",
                "authority_provider": "context-memory-doctor",
                "dependencies": [{"relation": "requires", "target_reference_id": "project-binding"}],
                "retention_class": "critical-active",
            },
            {
                "reference_id": "roadmap",
                "record_type": "roadmap",
                "profile_role": "roadmap",
                "path": "docs/roadmap.md",
                "schema_id": None,
                "schema_version": None,
                "record_id": "master-roadmap",
                "requirement": "required",
                "load_policy": "just-in-time",
                "authority_provider": "governance-document-validator",
                "dependencies": [{"relation": "requires", "target_reference_id": "project-binding"}],
                "retention_class": "critical-active",
            },
            {
                "reference_id": "current-status",
                "record_type": "current-status",
                "profile_role": "current-status",
                "path": "docs/context/current-status.md",
                "schema_id": None,
                "schema_version": None,
                "record_id": "current-status",
                "requirement": "required",
                "load_policy": "boot",
                "authority_provider": "governance-document-validator",
                "dependencies": [{"relation": "generated-from", "target_reference_id": "roadmap"}],
                "retention_class": "critical-active",
            },
            {
                "reference_id": "active-task-ledger",
                "record_type": "active-task-ledger",
                "profile_role": "active-task-ledger",
                "path": ".agents/project/context/active-tasks.json",
                "schema_id": "active-task-ledger",
                "schema_version": 1,
                "identity": "project_id",
                "record_revision": None,
                "requirement": "required",
                "load_policy": "boot",
                "authority_provider": "task-ledger-validator",
                "dependencies": [{"relation": "requires", "target_reference_id": "context-manifest"}],
                "retention_class": "critical-active",
            },
        ]
        references: list[dict[str, Any]] = []
        errors: list[str] = []
        for definition in definitions:
            source, document, source_errors = self.source_descriptor(
                definition["path"],
                definition["schema_id"],
                definition["schema_version"],
                missing_allowed=bool(definition.get("missing_allowed")),
            )
            errors.extend(source_errors)
            if source is None:
                continue
            content_hash = source.get("sha256")
            record_id = definition.get("record_id")
            if record_id is None and isinstance(document, dict):
                record_id = document.get(definition.get("identity"))
            revision = definition.get("record_revision")
            if "record_revision" not in definition:
                revision = (
                    document.get(definition.get("revision"))
                    if isinstance(document, dict) and definition.get("revision")
                    else content_hash
                )
            if not isinstance(record_id, str) or not record_id:
                errors.append("CONTINUITY_INITIAL_REFERENCE_IDENTITY_INVALID")
                continue
            references.append(
                {
                    "reference_id": definition["reference_id"],
                    "record_type": definition["record_type"],
                    "profile_role": definition["profile_role"],
                    "record_id": record_id,
                    "record_revision": revision,
                    "requirement": definition["requirement"],
                    "lifecycle": "active",
                    "load_policy": definition["load_policy"],
                    "authority_provider": definition["authority_provider"],
                    "source": source,
                    "dependencies": definition["dependencies"],
                    "supersedes": [],
                    "retention_class": definition["retention_class"],
                    "privacy_class": "project-internal",
                    "created_at": timestamp,
                    "updated_at": timestamp,
                }
            )
        if errors:
            return None, list(dict.fromkeys(errors))
        return {
            "schema_version": 1,
            "project_id": project_id,
            "catalog_id": f"continuity-{project_id}",
            "catalog_revision": 1,
            "record_type_registry": {
                "registry_id": "universal-continuity-record-types",
                "registry_version": 1,
                "registry_sha256": sha256_bytes(registry.read_bytes()),
            },
            "recovery_profile": {
                "profile_id": "universal-project-continuity",
                "profile_version": 1,
                "profile_sha256": sha256_bytes(profile.read_bytes()),
            },
            "references": references,
            "created_at": timestamp,
            "updated_at": timestamp,
        }, []

    def validate_target(self, catalog: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
        shape_errors = validate_catalog_shape(catalog)
        for index, reference in enumerate(catalog.get("references", [])):
            shape_errors.extend(validate_reference_shape(reference, index))
        if shape_errors:
            return None, list(dict.fromkeys(item["code"] for item in shape_errors))
        with tempfile.TemporaryDirectory(prefix="agent-os-continuity-") as directory:
            target = Path(directory) / "continuity.json"
            target.write_bytes(json_bytes(catalog))
            health = doctor(self.root, target)
        if health.get("topology_state") != "complete":
            return None, list(
                dict.fromkeys(
                    [
                        *health.get("reason_codes", []),
                        "CONTINUITY_TARGET_NOT_SEMANTICALLY_COMPLETE",
                    ]
                )
            )
        return health, []

    def projection_for(self, catalog: dict[str, Any]) -> tuple[bytes | None, dict[str, Any] | None, list[str]]:
        health, errors = self.validate_target(catalog)
        if errors or health is None:
            return None, None, errors
        projection = health.get("projection_preview")
        if not isinstance(projection, dict) or not projection:
            return None, None, ["CONTINUITY_PROJECTION_UNAVAILABLE"]
        return json_bytes(projection), health, []

    def refresh_catalog(self, catalog: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
        if catalog.get("schema_version") != 1:
            return None, ["CONTINUITY_GENERATION_UNSUPPORTED"]
        updated = deepcopy(catalog)
        timestamp = iso_time(self.now())
        try:
            registry_document = load_json(self.path(REGISTRY_REL))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return None, ["CONTINUITY_CORE_CONTRACT_UNREADABLE"]
        type_contracts = {
            item.get("record_type"): item
            for item in registry_document.get("types", [])
            if isinstance(item, dict) and isinstance(item.get("record_type"), str)
        }
        updated["record_type_registry"]["registry_sha256"] = sha256_bytes(self.path(REGISTRY_REL).read_bytes())
        updated["recovery_profile"]["profile_sha256"] = sha256_bytes(self.path(PROFILE_REL).read_bytes())
        errors: list[str] = []
        for reference in updated.get("references", []):
            contract = type_contracts.get(reference.get("record_type"))
            if not isinstance(contract, dict):
                errors.append("CONTINUITY_RECORD_TYPE_UNSUPPORTED")
                continue
            source = reference.get("source", {})
            descriptor, document, source_errors = self.source_descriptor(
                str(source.get("path", "")),
                source.get("schema_id"),
                source.get("schema_version"),
                missing_allowed=(
                    reference.get("requirement") == "state-aware"
                    and contract.get("missing_state_allowed") is True
                ),
            )
            errors.extend(source_errors)
            if descriptor is None:
                continue
            before = deepcopy(reference)
            reference["source"] = descriptor
            identity = generic_json_identity(document, str(contract.get("identity_rule", "")))
            if identity is not None:
                reference["record_id"] = identity
            rule = str(contract.get("revision_rule", ""))
            if rule.startswith("json-field:") and isinstance(document, dict):
                reference["record_revision"] = document.get(rule.split(":", 1)[1])
            elif rule == "catalog-field:record_revision" and descriptor.get("sha256") is not None:
                reference["record_revision"] = descriptor["sha256"]
            elif rule == "constant:null":
                reference["record_revision"] = None
            if reference != before:
                reference["updated_at"] = timestamp
        if errors:
            return None, list(dict.fromkeys(errors))
        if updated == catalog:
            return None, ["NO_CHANGES"]
        updated["catalog_revision"] = catalog["catalog_revision"] + 1
        updated["updated_at"] = timestamp
        return updated, []

    def migrate_catalog(self, source: dict[str, Any]) -> tuple[dict[str, Any] | None, list[str]]:
        source_generation = source.get("schema_version")
        migrations, registry_errors = self.migration_registry()
        if registry_errors:
            return None, registry_errors
        entry = migrations.get((source_generation, 1))
        if entry is None:
            return None, ["CONTINUITY_MIGRATION_NOT_REGISTERED"]
        expected_fields = set(entry["source_fields"])
        actual_fields = set(source)
        if actual_fields != expected_fields:
            return None, ["CONTINUITY_MIGRATION_UNKNOWN_FIELDS_UNSUPPORTED"]
        references = source.get("references")
        if not isinstance(references, list):
            return None, ["CONTINUITY_MIGRATION_SOURCE_INVALID"]
        reference_errors = [
            error
            for index, reference in enumerate(references)
            for error in validate_reference_shape(reference, index)
        ]
        if reference_errors:
            return None, list(dict.fromkeys(item["code"] for item in reference_errors))
        target = deepcopy(source)
        target["schema_version"] = 1
        target["catalog_revision"] = 1
        target["record_type_registry"]["registry_sha256"] = sha256_bytes(self.path(REGISTRY_REL).read_bytes())
        target["recovery_profile"]["profile_sha256"] = sha256_bytes(self.path(PROFILE_REL).read_bytes())
        target["updated_at"] = iso_time(self.now())
        if self.critical_set(source) != self.critical_set(target):
            return None, ["CONTINUITY_MIGRATION_CRITICAL_SET_DRIFT"]
        return target, []

    def change_set(
        self,
        desired: dict[str, bytes | None],
    ) -> tuple[list[dict[str, Any]], str]:
        changes: list[dict[str, Any]] = []
        for relative in sorted(desired):
            before = self.target_bytes(relative)
            after = desired[relative]
            if before == after:
                continue
            changes.append(
                {
                    "path": relative,
                    "before_sha256": sha256_bytes(before) if before is not None else None,
                    "after_sha256": sha256_bytes(after) if after is not None else None,
                    "before_base64": encoded(before),
                    "after_base64": encoded(after),
                }
            )
        return changes, self.render_exact_diff(changes)

    def create_plan(
        self,
        operation: str,
        desired: dict[str, bytes | None],
        *,
        before_catalog: Any,
        after_catalog: Any,
        source_paths: set[str],
        metadata: dict[str, Any] | None = None,
        expiry_seconds: int = 900,
    ) -> dict[str, Any]:
        if operation not in OPERATIONS or not 60 <= expiry_seconds <= MAX_PLAN_SECONDS:
            return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_ARGUMENT_INVALID"]}
        head = self.head()
        contracts = self.contract_hashes()
        binding = self.binding()
        project_id = binding.get("project_id")
        if not head or contracts is None or not isinstance(project_id, str) or not project_id:
            return {"ok": False, "reason_codes": ["CONTINUITY_PLAN_ENVIRONMENT_INVALID"]}
        changes, exact_diff = self.change_set(desired)
        if not changes:
            return {"ok": False, "reason_codes": ["NO_CHANGES"]}
        inventory, inventory_hash = self.source_inventory(source_paths)
        created = self.now()
        seed = {
            "operation": operation,
            "head": head,
            "project_id": project_id,
            "created_at": iso_time(created),
            "changes": [(item["path"], item["before_sha256"], item["after_sha256"]) for item in changes],
        }
        transaction_id = f"continuity-tx-{canonical_hash(seed)[:24]}"
        backup_id = f"continuity-backup-{canonical_hash({**seed, 'backup': True})[:24]}"
        plan = {
            "schema_version": 1,
            "plan_id": "",
            "status": "pending-approval",
            "operation": operation,
            "created_at": iso_time(created),
            "expires_at": iso_time(created + timedelta(seconds=expiry_seconds)),
            "git_head": head,
            "project_id": project_id,
            **contracts,
            "source_inventory": inventory,
            "source_inventory_sha256": inventory_hash,
            "changes": changes,
            "exact_diff": exact_diff,
            "metadata": {
                **(metadata or {}),
                "transaction_id": transaction_id,
                "backup_id": backup_id,
                "source_generation": before_catalog.get("schema_version") if isinstance(before_catalog, dict) else None,
                "target_generation": after_catalog.get("schema_version") if isinstance(after_catalog, dict) else None,
                "critical_set_before": self.critical_set(before_catalog),
                "critical_set_after": self.critical_set(after_catalog),
                "unknown_fields_sha256": None,
            },
            "commit_created": False,
            "push_performed": False,
        }
        plan["plan_id"] = canonical_hash(
            {key: value for key, value in plan.items() if key not in {"plan_id", "content_sha256"}}
        )[:24]
        plan["content_sha256"] = receipt_hash(plan)
        self.plans.mkdir(parents=True, exist_ok=True)
        atomic_bytes(self.plans / f"{plan['plan_id']}.json", json_bytes(plan))
        return {"ok": True, "plan": plan}

    def plan_initialize(self) -> dict[str, Any]:
        if self.target_bytes(CATALOG_REL) is not None:
            return {"ok": False, "reason_codes": ["CONTINUITY_ALREADY_CONFIGURED"]}
        catalog, errors = self.initial_catalog()
        if errors or catalog is None:
            return {"ok": False, "reason_codes": errors}
        projection, _health, projection_errors = self.projection_for(catalog)
        if projection_errors or projection is None:
            return {"ok": False, "reason_codes": projection_errors}
        return self.create_plan(
            "initialize",
            {CATALOG_REL: json_bytes(catalog), PROJECTION_REL: projection},
            before_catalog=None,
            after_catalog=catalog,
            source_paths=self.catalog_source_paths(catalog),
        )

    def plan_refresh(self, operation: str = "refresh") -> dict[str, Any]:
        content = self.target_bytes(CATALOG_REL)
        if content is None:
            return {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_MISSING"]}
        try:
            catalog = strict_document(content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_INVALID_JSON"]}
        if not isinstance(catalog, dict):
            return {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_NOT_OBJECT"]}
        updated, errors = self.refresh_catalog(catalog)
        if errors or updated is None:
            return {"ok": False, "reason_codes": errors}
        projection, _health, projection_errors = self.projection_for(updated)
        if projection_errors or projection is None:
            return {"ok": False, "reason_codes": projection_errors}
        return self.create_plan(
            operation,
            {CATALOG_REL: json_bytes(updated), PROJECTION_REL: projection},
            before_catalog=catalog,
            after_catalog=updated,
            source_paths=self.catalog_source_paths(updated),
        )

    def plan_migrate(self) -> dict[str, Any]:
        content = self.target_bytes(CATALOG_REL)
        if content is None:
            return {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_MISSING"]}
        try:
            source = strict_document(content)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_INVALID_JSON"]}
        if not isinstance(source, dict):
            return {"ok": False, "reason_codes": ["CONTINUITY_MIGRATION_SOURCE_INVALID"]}
        target, errors = self.migrate_catalog(source)
        if errors or target is None:
            return {"ok": False, "reason_codes": errors}
        projection, _health, projection_errors = self.projection_for(target)
        if projection_errors or projection is None:
            return {"ok": False, "reason_codes": projection_errors}
        return self.create_plan(
            "migrate",
            {CATALOG_REL: json_bytes(target), PROJECTION_REL: projection},
            before_catalog=source,
            after_catalog=target,
            source_paths=self.catalog_source_paths(target),
            metadata={"migration_id": "continuity-catalog-draft-v0-to-v1"},
        )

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
