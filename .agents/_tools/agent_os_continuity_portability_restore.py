#!/usr/bin/env python3
"""Restore domain behavior for AOS-15 continuity portability.

This internal mixin owns bundle admission for restore, exact diff planning,
backup-before-write, transactional apply, rollback, and durable receipt validation.
It cannot authorize Core overwrite or trust a bundle as project authority.
"""

from __future__ import annotations

import difflib
import json
import os
import re
import secrets
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from typing import Any

from agent_os_context_memory import (
    ContextMemoryService,
    canonical_hash,
    iso_time,
    json_bytes,
    parse_time,
    receipt_hash,
    sha256_bytes,
)
from agent_os_continuity import (
    doctor as continuity_doctor,
)
from agent_os_continuity import (
    validate_catalog_shape,
    validate_reference_shape,
)
from agent_os_continuity_dependency_order import (
    DependencyOrderError,
    stable_dependency_order,
)
from agent_os_continuity_portability_export import (
    BUNDLE_ID,
    ENTRY_ID,
    EXPORT_MANIFEST_NAME,
)
from agent_os_continuity_portability_foundation import (
    FULL_COMMIT,
    RESTORE_BACKUP_DIR_AGENT_REL,
    artifact_id,
    read_regular_bounded,
    scan_tree_bounded,
)
from agent_os_continuity_transactions import strict_document
from agent_os_paths import portable_collision_key, portable_relative, safe_join

BACKUP_ID = re.compile(r"^continuity-restore-backup-[0-9a-f]{24}$")
RESTORE_RECEIPT_ID = re.compile(r"^continuity-restore-[0-9a-f]{24}$")
RESTORE_PLAN_FIELDS = {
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
    "retention_policy_sha256",
    "bundle",
    "targets",
    "target_inventory_sha256",
    "target_execution_order",
    "backup_id",
    "exact_diff",
    "commit_created",
    "push_performed",
    "content_sha256",
}
RESTORE_TARGET_FIELDS = {
    "entry_id",
    "path",
    "action",
    "before_sha256",
    "after_sha256",
    "bytes",
    "backup_required",
}
RESTORE_BACKUP_FIELDS = {
    "schema_version",
    "backup_id",
    "plan_id",
    "project_id",
    "created_at",
    "files",
    "raw_conversation_stored",
    "prompt_stored",
    "chain_of_thought_stored",
    "secret_stored",
    "content_sha256",
}
RESTORE_BACKUP_FILE_FIELDS = {
    "entry_id",
    "path",
    "present",
    "sha256",
    "bytes",
    "storage_path",
}
RESTORE_RECEIPT_FIELDS = {
    "schema_version",
    "receipt_id",
    "plan_id",
    "operation",
    "status",
    "project_id",
    "base_commit",
    "applied_at",
    "binding_sha256",
    "adapter_fingerprint_sha256",
    "core_manifest_sha256",
    "record_type_registry_sha256",
    "recovery_profile_sha256",
    "retention_policy_sha256",
    "bundle",
    "targets",
    "target_inventory_sha256",
    "target_execution_order",
    "backup",
    "post_apply",
    "backup_verified",
    "rollback_ready",
    "source_deleted",
    "core_overwritten",
    "owner_confirmation_performed",
    "raw_conversation_stored",
    "prompt_stored",
    "chain_of_thought_stored",
    "secret_stored",
    "commit_created",
    "push_performed",
    "content_sha256",
}

_PLAN_ID = re.compile(r"^[0-9a-f]{24}$")
_RECEIPT_DIR_AGENT_REL = "project/context/continuity-portability-receipts"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_CATALOG_PROJECT_REL = ".agents/project/context/continuity.json"


def _valid_hash(value: Any, *, nullable: bool = False) -> bool:
    return (nullable and value is None) or (
        isinstance(value, str) and _SHA256.fullmatch(value) is not None
    )


def _valid_time(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = parse_time(value)
    except (TypeError, ValueError):
        return False
    return parsed.tzinfo is not None and parsed.utcoffset() is not None


def _has_portable_path_collision(items: list[Any]) -> bool:
    collision_paths: dict[str, str] = {}
    for item in items:
        if not isinstance(item, dict):
            continue
        path = item.get("path")
        if not isinstance(path, str) or not 1 <= len(path) <= 512:
            continue
        try:
            collision_key = portable_collision_key(path, canonical=True)
        except ValueError:
            continue
        colliding_path = collision_paths.get(collision_key)
        if colliding_path is not None and colliding_path != path:
            return True
        collision_paths[collision_key] = path
    return False


class ContinuityRestoreMixin:
    def restore_target_execution_order(
        self,
        staged_path: Path,
        manifest: dict[str, Any],
        targets: list[dict[str, Any]],
    ) -> tuple[list[str] | None, list[str]]:
        policy, policy_errors = self.policy()
        if policy is None:
            return None, policy_errors
        catalog_entries = [
            entry
            for entry in manifest.get("entries", [])
            if isinstance(entry, dict)
            and entry.get("canonical_path") == _CATALOG_PROJECT_REL
            and entry.get("present") is True
            and entry.get("reference_ids") == ["continuity-catalog"]
        ]
        if len(catalog_entries) != 1:
            return None, ["PORTABILITY_RESTORE_CATALOG_INVALID"]
        catalog_entry = catalog_entries[0]
        storage_path = catalog_entry.get("storage_path")
        if (
            not isinstance(storage_path, str)
            or catalog_entry.get("sha256")
            != manifest.get("catalog", {}).get("catalog_sha256")
        ):
            return None, ["PORTABILITY_RESTORE_CATALOG_INVALID"]
        try:
            payload, _payload_error = read_regular_bounded(
                safe_join(staged_path, storage_path, canonical=True),
                policy["bounds"]["max_file_bytes"],
            )
            catalog = strict_document(payload) if payload is not None else None
        except (UnicodeDecodeError, json.JSONDecodeError, RecursionError, ValueError):
            return None, ["PORTABILITY_RESTORE_CATALOG_INVALID"]
        if (
            payload is None
            or sha256_bytes(payload) != catalog_entry.get("sha256")
            or not isinstance(catalog, dict)
            or catalog.get("project_id") != manifest.get("project_id")
            or catalog.get("schema_version")
            != manifest.get("catalog", {}).get("schema_version")
            or catalog.get("catalog_revision")
            != manifest.get("catalog", {}).get("catalog_revision")
            or catalog.get("record_type_registry")
            != manifest.get("record_type_registry")
            or catalog.get("recovery_profile") != manifest.get("recovery_profile")
            or validate_catalog_shape(catalog)
        ):
            return None, ["PORTABILITY_RESTORE_CATALOG_INVALID"]
        references = catalog.get("references")
        if not isinstance(references, list) or any(
            validate_reference_shape(reference, index)
            for index, reference in enumerate(references)
        ):
            return None, ["PORTABILITY_RESTORE_CATALOG_INVALID"]
        known_references = {
            reference["reference_id"]
            for reference in references
            if isinstance(reference, dict)
            and isinstance(reference.get("reference_id"), str)
        }
        entry_by_id = {
            entry.get("entry_id"): entry
            for entry in manifest.get("entries", [])
            if isinstance(entry, dict)
        }
        order_targets = []
        for target in targets:
            entry = entry_by_id.get(target.get("entry_id"))
            if not isinstance(entry, dict):
                return None, ["PORTABILITY_RESTORE_DEPENDENCY_ORDER_INVALID"]
            order_targets.append(
                {
                    "entry_id": target["entry_id"],
                    "path": target["path"],
                    "reference_ids": [
                        reference_id
                        for reference_id in entry.get("reference_ids", [])
                        if reference_id in known_references
                    ],
                }
            )
        try:
            return stable_dependency_order(references, order_targets), []
        except DependencyOrderError as error:
            return None, [error.reason_code]

    def restore_compatibility(
        self, manifest: dict[str, Any]
    ) -> list[dict[str, Any]]:
        contracts = self.contract_hashes()
        binding = self.binding()
        if contracts is None:
            return [{"code": "PORTABILITY_CONTRACTS_UNAVAILABLE"}]
        issues: list[dict[str, Any]] = []
        if manifest.get("project_id") != binding.get("project_id"):
            issues.append(
                {
                    "code": "PORTABILITY_PROJECT_CONTAMINATION",
                    "bundle_project_id": manifest.get("project_id"),
                    "target_project_id": binding.get("project_id"),
                }
            )
            return issues
        contract_pairs = {
            "binding_sha256": manifest.get("binding_sha256"),
            "adapter_fingerprint_sha256": manifest.get(
                "adapter_fingerprint_sha256"
            ),
            "core_manifest_sha256": manifest.get("core_manifest_sha256"),
            "record_type_registry_sha256": manifest.get(
                "record_type_registry", {}
            ).get("registry_sha256"),
            "recovery_profile_sha256": manifest.get(
                "recovery_profile", {}
            ).get("profile_sha256"),
            "retention_policy_sha256": manifest.get(
                "retention_policy", {}
            ).get("policy_sha256"),
        }
        for field, expected in contract_pairs.items():
            if contracts[field] != expected:
                issues.append(
                    {
                        "code": "PORTABILITY_COMPATIBILITY_MISMATCH",
                        "field": field,
                    }
                )
        for entry in manifest["entries"]:
            if entry["restore_mode"] != "verify-only" or not entry["present"]:
                continue
            target = self.project_path(entry["canonical_path"])
            content, _content_error = read_regular_bounded(
                target,
                entry["bytes"],
            )
            if (
                content is None
                or len(content) != entry["bytes"]
                or sha256_bytes(content) != entry["sha256"]
            ):
                issues.append(
                    {
                        "code": "PORTABILITY_VERIFY_ONLY_TARGET_MISMATCH",
                        "path": entry["canonical_path"],
                    }
                )
        return issues

    def stage_bundle(
        self,
        source: Path,
        manifest: dict[str, Any],
        manifest_sha256: str,
    ) -> dict[str, Any]:
        staging_root = self.verified_owned_directory(
            "_runtime/continuity-portability/staging",
            create=True,
        )
        if staging_root is None:
            return {"ok": False, "reason_codes": ["PORTABILITY_RUNTIME_UNSAFE"]}
        destination = staging_root / manifest["bundle_id"]
        if destination.exists():
            existing = self.inspect_bundle(destination)
            if (
                existing.get("ok")
                and existing.get("manifest_sha256") == manifest_sha256
                and existing.get("manifest", {}).get("inventory_sha256")
                == manifest["inventory_sha256"]
            ):
                return {
                    "ok": True,
                    "staged_path": destination,
                }
            return {
                "ok": False,
                "reason_codes": ["PORTABILITY_STAGING_CONFLICT"],
            }
        temporary = self._create_scoped_temp_directory(
            self.root,
            "_runtime/continuity-portability/staging",
            prefix=f".{manifest['bundle_id']}.",
            suffix=".staging",
        )
        if temporary is None:
            return {
                "ok": False,
                "reason_codes": ["PORTABILITY_STAGING_FAILED"],
                "error": "unsafe portability staging directory",
            }
        temporary_relative = (
            f"_runtime/continuity-portability/staging/{temporary.name}"
        )
        try:
            policy, policy_errors = self.policy()
            if policy is None:
                raise ValueError(f"retention policy invalid: {policy_errors}")
            bounds_by_name = {
                EXPORT_MANIFEST_NAME: policy["bounds"]["max_manifest_bytes"],
                **{
                    entry["storage_path"]: entry["bytes"]
                    for entry in manifest["entries"]
                    if entry["present"]
                },
            }
            for name, maximum in bounds_by_name.items():
                payload, _payload_error = read_regular_bounded(
                    safe_join(source, name, canonical=True),
                    maximum,
                )
                if payload is None:
                    raise ValueError(f"bundle payload disappeared: {name}")
                self._atomic_scoped_bytes(
                    self.root,
                    f"{temporary_relative}/{name}",
                    payload,
                    create_parents=True,
                )
            verified = self.inspect_bundle(temporary)
            if (
                not verified.get("ok")
                or verified.get("manifest_sha256") != manifest_sha256
            ):
                raise ValueError(
                    f"staged bundle failed verification: {verified.get('reason_codes')}"
                )
            if (
                self.verified_owned_directory(
                    "_runtime/continuity-portability/staging",
                    create=False,
                )
                != staging_root
                or temporary.parent != staging_root
            ):
                raise ValueError("portability staging root changed")
            if not self._rename_scoped_directory(
                self.root,
                "_runtime/continuity-portability/staging",
                temporary.name,
                destination.name,
            ):
                raise ValueError("portability staging destination changed")
            return {"ok": True, "staged_path": destination}
        except Exception as exc:
            try:
                self._remove_scoped_tree(self.root, temporary_relative)
            except (OSError, ValueError):
                pass
            return {
                "ok": False,
                "reason_codes": ["PORTABILITY_STAGING_FAILED"],
                "error": str(exc)[:480],
            }

    def render_restore_diff(
        self,
        targets: list[dict[str, Any]],
        bundle: Path,
        manifest: dict[str, Any],
    ) -> str:
        entries = {item["entry_id"]: item for item in manifest["entries"]}
        policy, policy_errors = self.policy()
        if policy is None:
            raise ValueError(f"retention policy invalid: {policy_errors}")
        maximum = policy["bounds"]["max_manifest_bytes"]
        parts: list[str] = []
        summaries: list[str] = []
        for target in targets:
            target_path = self.project_path(target["path"])
            before_content, before_error = read_regular_bounded(
                target_path,
                policy["bounds"]["max_file_bytes"],
            )
            if target_path.exists() and before_content is None:
                raise ValueError(f"unreadable restore target: {before_error}")
            before = before_content or b""
            entry = entries[target["entry_id"]]
            after, _after_error = read_regular_bounded(
                safe_join(bundle, entry["storage_path"], canonical=True),
                entry["bytes"],
            )
            if after is None:
                raise ValueError(f"missing staged payload: {entry['entry_id']}")
            summary = (
                f"Binary/large payload: {target['path']} "
                f"before={target['before_sha256']} "
                f"after={target['after_sha256']} bytes={target['bytes']}\n"
            )
            summaries.append(summary)
            try:
                before_text = before.decode("utf-8")
                after_text = after.decode("utf-8")
                textual = "\x00" not in before_text and "\x00" not in after_text
            except UnicodeDecodeError:
                textual = False
                before_text = ""
                after_text = ""
            if textual and len(before) + len(after) <= 65536:
                parts.append(
                    "".join(
                        difflib.unified_diff(
                            before_text.splitlines(keepends=True),
                            after_text.splitlines(keepends=True),
                            fromfile=f"a/{target['path']}",
                            tofile=f"b/{target['path']}",
                        )
                    )
                )
            else:
                parts.append(summary)
        result = "".join(parts)
        if len(result.encode("utf-8")) > maximum:
            result = "".join(summaries)
        if len(result.encode("utf-8")) > maximum:
            raise ValueError("restore diff exceeds bounded review surface")
        return result

    def plan_restore(
        self,
        source: str | Path,
        expiry_seconds: int = 900,
    ) -> dict[str, Any]:
        if not 60 <= expiry_seconds <= 3600:
            return {"ok": False, "reason_codes": ["PORTABILITY_PLAN_EXPIRY_INVALID"]}
        inspected = self.inspect_bundle(source)
        if not inspected.get("ok"):
            return inspected
        manifest = inspected["manifest"]
        compatibility = self.restore_compatibility(manifest)
        if compatibility:
            return {
                "ok": False,
                "reason_codes": list(
                    dict.fromkeys(item["code"] for item in compatibility)
                ),
                "issues": compatibility,
            }
        source_path = Path(inspected["bundle_path"])
        staged = self.stage_bundle(
            source_path,
            manifest,
            inspected["manifest_sha256"],
        )
        if not staged.get("ok"):
            return staged
        staged_path: Path = staged["staged_path"]
        policy, policy_errors = self.policy()
        if policy is None:
            return {"ok": False, "reason_codes": policy_errors}
        targets: list[dict[str, Any]] = []
        for entry in manifest["entries"]:
            if entry["restore_mode"] != "replace" or not entry["present"]:
                continue
            target_path = self.project_path(entry["canonical_path"])
            before, before_error = read_regular_bounded(
                target_path,
                policy["bounds"]["max_file_bytes"],
            )
            if target_path.exists() and before is None:
                return {
                    "ok": False,
                    "reason_codes": [
                        (
                            "PORTABILITY_RESTORE_TARGET_BOUND_EXCEEDED"
                            if before_error == "PORTABILITY_FILE_BOUND_EXCEEDED"
                            else "PORTABILITY_RESTORE_TARGET_INVALID"
                        )
                    ],
                }
            if before is not None and sha256_bytes(before) == entry["sha256"]:
                continue
            targets.append(
                {
                    "entry_id": entry["entry_id"],
                    "path": entry["canonical_path"],
                    "action": "create" if before is None else "replace",
                    "before_sha256": (
                        sha256_bytes(before) if before is not None else None
                    ),
                    "after_sha256": entry["sha256"],
                    "bytes": entry["bytes"],
                    "backup_required": True,
                }
            )
        targets = sorted(targets, key=lambda item: item["path"])
        if not targets:
            return {
                "ok": False,
                "reason_codes": ["PORTABILITY_RESTORE_NO_CHANGES"],
                "bundle": {
                    "bundle_id": manifest["bundle_id"],
                    "integrity_state": "valid",
                    "compatibility_state": "compatible",
                },
            }
        target_execution_order, order_errors = self.restore_target_execution_order(
            staged_path,
            manifest,
            targets,
        )
        if target_execution_order is None:
            return {"ok": False, "reason_codes": order_errors}
        contracts = self.contract_hashes()
        head = self.head()
        binding = self.binding()
        if contracts is None or head is None or not binding.get("project_id"):
            return {"ok": False, "reason_codes": ["PORTABILITY_PREFLIGHT_INVALID"]}
        bundle_reference = {
            "bundle_id": manifest["bundle_id"],
            "staged_path": staged_path.relative_to(self.root).as_posix(),
            "manifest_sha256": inspected["manifest_sha256"],
            "inventory_sha256": manifest["inventory_sha256"],
        }
        created = self.now()
        backup_id = f"continuity-restore-backup-{secrets.token_hex(12)}"
        try:
            exact_diff = self.render_restore_diff(
                targets,
                staged_path,
                manifest,
            )
        except ValueError:
            return {
                "ok": False,
                "reason_codes": ["PORTABILITY_RESTORE_DIFF_BOUND_EXCEEDED"],
            }
        plan: dict[str, Any] = {
            "schema_version": 1,
            "plan_id": "",
            "status": "pending-approval",
            "operation": "restore",
            "created_at": iso_time(created),
            "expires_at": iso_time(created + timedelta(seconds=expiry_seconds)),
            "git_head": head,
            "project_id": binding["project_id"],
            **contracts,
            "bundle": bundle_reference,
            "targets": targets,
            "target_inventory_sha256": canonical_hash(targets),
            "target_execution_order": target_execution_order,
            "backup_id": backup_id,
            "exact_diff": exact_diff,
            "commit_created": False,
            "push_performed": False,
        }
        plan["plan_id"] = canonical_hash(
            {
                key: value
                for key, value in plan.items()
                if key not in {"plan_id", "content_sha256"}
            }
        )[:24]
        plan["content_sha256"] = receipt_hash(plan)
        errors = self.validate_restore_plan(plan, plan["plan_id"])
        if errors:
            return {"ok": False, "reason_codes": errors}
        plan_root = self.verified_owned_directory(
            "_runtime/continuity-portability/plans",
            create=True,
        )
        if plan_root is None:
            return {"ok": False, "reason_codes": ["PORTABILITY_RUNTIME_UNSAFE"]}
        try:
            self._atomic_scoped_bytes(
                self.root,
                f"_runtime/continuity-portability/plans/{plan['plan_id']}.json",
                json_bytes(plan),
                create_parents=True,
            )
        except (OSError, ValueError):
            return {"ok": False, "reason_codes": ["PORTABILITY_RUNTIME_UNSAFE"]}
        return {
            "ok": True,
            "plan": plan,
            "bundle": {
                "bundle_id": manifest["bundle_id"],
                "integrity_state": "valid",
                "compatibility_state": "compatible",
            },
        }

    def validate_restore_plan(self, plan: Any, plan_id: str) -> list[str]:
        policy, policy_errors = self.policy()
        if policy is None:
            return policy_errors
        if not isinstance(plan, dict) or set(plan) != RESTORE_PLAN_FIELDS:
            return ["PORTABILITY_RESTORE_PLAN_FIELDS_INVALID"]
        try:
            created = parse_time(str(plan.get("created_at")))
            expires = parse_time(str(plan.get("expires_at")))
        except (TypeError, ValueError):
            return ["PORTABILITY_RESTORE_PLAN_INVALID"]
        expected_id = canonical_hash(
            {
                key: value
                for key, value in plan.items()
                if key not in {"plan_id", "content_sha256"}
            }
        )[:24]
        if (
            plan.get("schema_version") != 1
            or plan.get("plan_id") != plan_id
            or _PLAN_ID.fullmatch(plan_id) is None
            or expected_id != plan_id
            or plan.get("status") != "pending-approval"
            or plan.get("operation") != "restore"
            or not _valid_time(plan.get("created_at"))
            or not _valid_time(plan.get("expires_at"))
            or expires <= created
            or not 60 <= (expires - created).total_seconds() <= 3600
            or not isinstance(plan.get("git_head"), str)
            or FULL_COMMIT.fullmatch(plan["git_head"]) is None
            or not isinstance(plan.get("project_id"), str)
            or not 1 <= len(plan["project_id"]) <= 128
            or any(
                not _valid_hash(plan.get(field))
                for field in (
                    "binding_sha256",
                    "adapter_fingerprint_sha256",
                    "core_manifest_sha256",
                    "record_type_registry_sha256",
                    "recovery_profile_sha256",
                    "retention_policy_sha256",
                    "target_inventory_sha256",
                )
            )
            or plan.get("commit_created") is not False
            or plan.get("push_performed") is not False
            or not isinstance(plan.get("exact_diff"), str)
            or len(plan["exact_diff"].encode("utf-8"))
            > policy["bounds"]["max_manifest_bytes"]
            or plan.get("content_sha256") != receipt_hash(plan)
        ):
            return ["PORTABILITY_RESTORE_PLAN_INVALID"]
        bundle_ref = plan.get("bundle")
        if (
            not isinstance(bundle_ref, dict)
            or set(bundle_ref)
            != {
                "bundle_id",
                "staged_path",
                "manifest_sha256",
                "inventory_sha256",
            }
            or not isinstance(bundle_ref.get("bundle_id"), str)
            or BUNDLE_ID.fullmatch(bundle_ref["bundle_id"]) is None
            or bundle_ref.get("staged_path")
            != f"_runtime/continuity-portability/staging/{bundle_ref['bundle_id']}"
            or not _valid_hash(bundle_ref.get("manifest_sha256"))
            or not _valid_hash(bundle_ref.get("inventory_sha256"))
        ):
            return ["PORTABILITY_RESTORE_PLAN_BUNDLE_INVALID"]
        try:
            staged_path = self.agent_path(bundle_ref["staged_path"])
        except ValueError:
            return ["PORTABILITY_RESTORE_PLAN_BUNDLE_INVALID"]
        inspected = self.inspect_bundle(staged_path)
        if (
            not inspected.get("ok")
            or inspected.get("manifest_sha256") != bundle_ref["manifest_sha256"]
            or inspected.get("manifest", {}).get("inventory_sha256")
            != bundle_ref["inventory_sha256"]
        ):
            return ["PORTABILITY_RESTORE_PLAN_BUNDLE_INVALID"]
        manifest = inspected["manifest"]
        entry_by_id = {entry["entry_id"]: entry for entry in manifest["entries"]}
        targets = plan.get("targets")
        if (
            not isinstance(targets, list)
            or not 1 <= len(targets) <= policy["bounds"]["max_entries"]
        ):
            return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
        if _has_portable_path_collision(targets):
            return ["PORTABILITY_RESTORE_TARGET_PATH_COLLISION"]
        paths: list[str] = []
        total_bytes = 0
        for target in targets:
            if not isinstance(target, dict) or set(target) != RESTORE_TARGET_FIELDS:
                return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
            entry = entry_by_id.get(target.get("entry_id"))
            path = target.get("path")
            if not isinstance(path, str) or not 1 <= len(path) <= 512:
                return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
            try:
                target_path = self.project_path(path)
            except ValueError:
                return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
            before, before_error = read_regular_bounded(
                target_path,
                policy["bounds"]["max_file_bytes"],
            )
            if target_path.exists() and before is None:
                return [
                    (
                        "PORTABILITY_RESTORE_TARGET_BOUND_EXCEEDED"
                        if before_error == "PORTABILITY_FILE_BOUND_EXCEEDED"
                        else "PORTABILITY_RESTORE_TARGETS_INVALID"
                    )
                ]
            before_sha = sha256_bytes(before) if before is not None else None
            if (
                entry is None
                or entry["restore_mode"] != "replace"
                or not entry["present"]
                or path != entry["canonical_path"]
                or path in paths
                or target.get("action")
                != ("create" if target.get("before_sha256") is None else "replace")
                or not _valid_hash(target.get("before_sha256"), nullable=True)
                or target.get("before_sha256") != before_sha
                or target.get("after_sha256") != entry["sha256"]
                or target.get("bytes") != entry["bytes"]
                or target.get("backup_required") is not True
            ):
                return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
            paths.append(path)
            total_bytes += target["bytes"]
        if (
            paths != sorted(paths)
            or total_bytes > policy["bounds"]["max_total_bytes"]
        ):
            return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
        try:
            exact_diff = self.render_restore_diff(targets, staged_path, manifest)
        except ValueError:
            return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
        if (
            plan.get("target_inventory_sha256") != canonical_hash(targets)
            or BACKUP_ID.fullmatch(str(plan.get("backup_id"))) is None
            or plan.get("exact_diff") != exact_diff
        ):
            return ["PORTABILITY_RESTORE_TARGETS_INVALID"]
        expected_order, order_errors = self.restore_target_execution_order(
            staged_path,
            manifest,
            targets,
        )
        if expected_order is None:
            return order_errors
        if plan.get("target_execution_order") != expected_order:
            return ["PORTABILITY_RESTORE_DEPENDENCY_ORDER_INVALID"]
        return []

    def validate_restore_backup_index(
        self,
        index: Any,
        plan: dict[str, Any],
        backup_path: Path,
    ) -> list[str]:
        policy, policy_errors = self.policy()
        if policy is None:
            return policy_errors
        backup_root = self.verified_restore_backup_root()
        if (
            backup_root is None
            or backup_path.parent != backup_root
            or backup_path.name != str(plan.get("backup_id", ""))
            or self._safe_directory_stat(backup_path) is None
            or not backup_path.is_dir()
        ):
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        if not isinstance(index, dict) or set(index) != RESTORE_BACKUP_FIELDS:
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        if (
            index.get("schema_version") != 1
            or index.get("backup_id") != plan.get("backup_id")
            or BACKUP_ID.fullmatch(str(index.get("backup_id", ""))) is None
            or index.get("plan_id") != plan.get("plan_id")
            or index.get("project_id") != plan.get("project_id")
            or not _valid_time(index.get("created_at"))
            or index.get("raw_conversation_stored") is not False
            or index.get("prompt_stored") is not False
            or index.get("chain_of_thought_stored") is not False
            or index.get("secret_stored") is not False
            or index.get("content_sha256") != receipt_hash(index)
        ):
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        files = index.get("files")
        if (
            not isinstance(files, list)
            or not 1 <= len(files) <= policy["bounds"]["max_entries"]
            or len(files) != len(plan.get("targets", []))
        ):
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        if _has_portable_path_collision(files):
            return ["PORTABILITY_RESTORE_BACKUP_PATH_COLLISION"]
        target_by_id = {
            item["entry_id"]: item for item in plan.get("targets", [])
        }
        paths: list[str] = []
        storage_paths: set[str] = set()
        total_bytes = 0
        for item in files:
            if (
                not isinstance(item, dict)
                or set(item) != RESTORE_BACKUP_FILE_FIELDS
            ):
                return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
            path = item.get("path")
            if not isinstance(path, str) or not 1 <= len(path) <= 512:
                return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
            target = target_by_id.get(item.get("entry_id"))
            present = item.get("present")
            digest = item.get("sha256")
            size = item.get("bytes")
            storage_path = item.get("storage_path")
            if (
                target is None
                or item.get("path") != target["path"]
                or item["path"] in paths
                or ENTRY_ID.fullmatch(str(item.get("entry_id", ""))) is None
                or type(present) is not bool
                or type(size) is not int
                or not 0 <= size <= policy["bounds"]["max_file_bytes"]
                or digest != target.get("before_sha256")
                or present is not (target.get("before_sha256") is not None)
            ):
                return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
            if present:
                expected_storage = f"files/{item['entry_id']}.bin"
                payload, _payload_error = read_regular_bounded(
                    safe_join(backup_path, expected_storage, canonical=True),
                    size,
                )
                if (
                    storage_path != expected_storage
                    or storage_path in storage_paths
                    or not _valid_hash(digest)
                    or payload is None
                    or len(payload) != size
                    or sha256_bytes(payload) != digest
                ):
                    return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
                storage_paths.add(storage_path)
            elif digest is not None or size != 0 or storage_path is not None:
                return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
            paths.append(item["path"])
            total_bytes += size
        if (
            paths != sorted(paths)
            or total_bytes > policy["bounds"]["max_total_bytes"]
        ):
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        expected_files = {"index.json", *storage_paths}
        files, _visited, scan_error, _error_path = scan_tree_bounded(
            backup_path,
            policy["bounds"]["max_entries"] * 2 + 16,
        )
        if scan_error is not None:
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        actual_files = {
            path.relative_to(backup_path).as_posix() for path in files
        }
        if actual_files != expected_files:
            return ["PORTABILITY_RESTORE_BACKUP_INVALID"]
        return []

    def create_restore_backup(
        self,
        plan: dict[str, Any],
    ) -> tuple[dict[str, Any] | None, list[str]]:
        backup_root = self.verified_restore_backup_root(create=True)
        if backup_root is None:
            return None, ["PORTABILITY_RESTORE_BACKUP_ROOT_INVALID"]
        backup_path = backup_root / plan["backup_id"]
        if backup_path.exists() or self.path_is_link_like(backup_path):
            return None, ["PORTABILITY_RESTORE_BACKUP_EXISTS"]
        backup_relative = f"{RESTORE_BACKUP_DIR_AGENT_REL}/{plan['backup_id']}"
        policy, policy_errors = self.policy()
        if policy is None:
            return None, policy_errors
        files: list[dict[str, Any]] = []
        try:
            created_backup = self._create_scoped_directory(
                self.root,
                backup_relative,
                create_parents=True,
            )
            if (
                created_backup != backup_path
                or
                self.verified_restore_backup_root() != backup_root
                or self._safe_directory_stat(backup_path) is None
                or not backup_path.is_dir()
            ):
                raise ValueError("restore backup root changed during creation")
            for target in plan["targets"]:
                target_path = self.project_path(target["path"])
                content, content_error = read_regular_bounded(
                    target_path,
                    policy["bounds"]["max_file_bytes"],
                )
                if target_path.exists() and content is None:
                    raise ValueError(f"backup target unreadable: {content_error}")
                content_sha256 = (
                    sha256_bytes(content) if content is not None else None
                )
                if content_sha256 != target["before_sha256"]:
                    raise ValueError("restore target changed before backup")
                if content is not None:
                    privacy_error = self.privacy_error(content, target["path"])
                    if privacy_error:
                        raise ValueError(
                            f"backup target privacy gate failed: {privacy_error}"
                        )
                present = content is not None
                storage_path = (
                    f"files/{target['entry_id']}.bin" if present else None
                )
                if content is not None:
                    self._atomic_scoped_bytes(
                        self.root,
                        f"{backup_relative}/{storage_path}",
                        content,
                        create_parents=True,
                    )
                files.append(
                    {
                        "entry_id": target["entry_id"],
                        "path": target["path"],
                        "present": present,
                        "sha256": content_sha256,
                        "bytes": len(content) if content is not None else 0,
                        "storage_path": storage_path,
                    }
                )
            index: dict[str, Any] = {
                "schema_version": 1,
                "backup_id": plan["backup_id"],
                "plan_id": plan["plan_id"],
                "project_id": plan["project_id"],
                "created_at": iso_time(self.now()),
                "files": files,
                "raw_conversation_stored": False,
                "prompt_stored": False,
                "chain_of_thought_stored": False,
                "secret_stored": False,
            }
            index["content_sha256"] = receipt_hash(index)
            self._atomic_scoped_bytes(
                self.root,
                f"{backup_relative}/index.json",
                json_bytes(index),
                create_parents=True,
            )
            validation = self.validate_restore_backup_index(
                index,
                plan,
                backup_path,
            )
            if validation:
                raise ValueError(f"backup validation failed: {validation}")
            return index, []
        except Exception:
            try:
                self._remove_scoped_tree(self.root, backup_relative)
            except (OSError, ValueError):
                pass
            return None, ["PORTABILITY_RESTORE_BACKUP_FAILED"]

    def restore_backup(
        self,
        plan: dict[str, Any],
        index: dict[str, Any],
    ) -> bool:
        backup_root = self.verified_restore_backup_root()
        if backup_root is None:
            return False
        backup_path = backup_root / plan["backup_id"]
        if self.validate_restore_backup_index(index, plan, backup_path):
            return False
        target_by_id = {
            target["entry_id"]: target for target in plan["targets"]
        }
        indexed_by_id = {item["entry_id"]: item for item in index["files"]}
        ok = True
        for entry_id in reversed(plan["target_execution_order"]):
            item = indexed_by_id[entry_id]
            if (
                self.verified_restore_backup_root() != backup_root
                or self._safe_directory_stat(backup_path) is None
                or not backup_path.is_dir()
            ):
                return False
            try:
                target = target_by_id[item["entry_id"]]
                current, current_error = self._read_scoped_regular(
                    self.project_root,
                    item["path"],
                    max(item["bytes"], target["bytes"], 1),
                )
                current_sha256 = (
                    sha256_bytes(current) if current is not None else None
                )
                if current_sha256 == item["sha256"]:
                    if (
                        current is not None
                        or current_error == "PORTABILITY_FILE_NOT_FOUND"
                    ):
                        continue
                if (
                    current is None
                    or current_error is not None
                    or current_sha256 != target["after_sha256"]
                ):
                    ok = False
                    continue
                if item["present"]:
                    content, _content_error = read_regular_bounded(
                        safe_join(
                            backup_path,
                            item["storage_path"],
                            canonical=True,
                        ),
                        item["bytes"],
                    )
                    if content is None or sha256_bytes(content) != item["sha256"]:
                        ok = False
                        continue
                    self._atomic_scoped_bytes(
                        self.project_root,
                        item["path"],
                        content,
                        create_parents=False,
                        expected_before_sha256=target["after_sha256"],
                    )
                else:
                    if not self._unlink_scoped_file(
                        self.project_root,
                        item["path"],
                        expected_before_sha256=target["after_sha256"],
                    ):
                        ok = False
            except (OSError, ValueError):
                ok = False
        for item in index["files"]:
            try:
                content, _content_error = self._read_scoped_regular(
                    self.project_root,
                    item["path"],
                    max(item["bytes"], 1),
                )
            except (OSError, ValueError):
                content = None
            digest = sha256_bytes(content) if content is not None else None
            if digest != item["sha256"]:
                ok = False
        return ok

    def build_restore_receipt(
        self,
        plan: dict[str, Any],
        manifest: dict[str, Any],
        backup_index: dict[str, Any],
        context_health: dict[str, Any],
        continuity_health: dict[str, Any],
    ) -> dict[str, Any]:
        targets = [
            {
                key: target[key]
                for key in (
                    "entry_id",
                    "path",
                    "action",
                    "before_sha256",
                    "after_sha256",
                    "bytes",
                )
            }
            for target in plan["targets"]
        ]
        receipt: dict[str, Any] = {
            "schema_version": 1,
            "receipt_id": "",
            "plan_id": plan["plan_id"],
            "operation": "restore",
            "status": "applied",
            "project_id": plan["project_id"],
            "base_commit": plan["git_head"],
            "applied_at": iso_time(self.now()),
            "binding_sha256": plan["binding_sha256"],
            "adapter_fingerprint_sha256": plan[
                "adapter_fingerprint_sha256"
            ],
            "core_manifest_sha256": plan["core_manifest_sha256"],
            "record_type_registry_sha256": plan[
                "record_type_registry_sha256"
            ],
            "recovery_profile_sha256": plan["recovery_profile_sha256"],
            "retention_policy_sha256": plan["retention_policy_sha256"],
            "bundle": {
                "bundle_id": manifest["bundle_id"],
                "manifest_sha256": plan["bundle"]["manifest_sha256"],
                "inventory_sha256": manifest["inventory_sha256"],
            },
            "targets": targets,
            "target_inventory_sha256": canonical_hash(targets),
            "target_execution_order": list(plan["target_execution_order"]),
            "backup": {
                "backup_id": plan["backup_id"],
                "index_path": (
                    f".agents/{RESTORE_BACKUP_DIR_AGENT_REL}/"
                    f"{plan['backup_id']}/index.json"
                ),
                "index_sha256": sha256_bytes(json_bytes(backup_index)),
            },
            "post_apply": {
                "context_memory_state": context_health["state"],
                "continuity_topology_state": continuity_health[
                    "topology_state"
                ],
                "continuity_authority_state": continuity_health[
                    "authority_state"
                ],
                "reason_codes": continuity_health.get("reason_codes", []),
            },
            "backup_verified": True,
            "rollback_ready": True,
            "source_deleted": False,
            "core_overwritten": False,
            "owner_confirmation_performed": False,
            "raw_conversation_stored": False,
            "prompt_stored": False,
            "chain_of_thought_stored": False,
            "secret_stored": False,
            "commit_created": False,
            "push_performed": False,
        }
        receipt["receipt_id"] = artifact_id(
            receipt,
            "continuity-restore-",
            "receipt_id",
        )
        receipt["content_sha256"] = receipt_hash(receipt)
        return receipt

    def apply_restore(
        self,
        plan_id: str,
        confirm: bool,
        *,
        test_fail_after: int = 0,
        test_fail_stage: str | None = None,
        test_fail_receipt_cleanup: bool = False,
    ) -> dict[str, Any]:
        if not confirm:
            return {
                "ok": False,
                "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"],
            }
        if _PLAN_ID.fullmatch(plan_id or "") is None:
            return {"ok": False, "reason_codes": ["PORTABILITY__PLAN_ID_INVALID"]}
        acquired, lock_error = self.acquire_domain_locks()
        if acquired is None:
            return {
                "ok": False,
                "reason_codes": [lock_error or "PORTABILITY_TRANSACTION_BUSY"],
            }
        backup_index: dict[str, Any] | None = None
        receipt_path: Path | None = None
        receipt_relative: str | None = None
        prepared_receipt_content: bytes | None = None
        final_receipt_content: bytes | None = None
        plan: dict[str, Any] | None = None
        plan_relative = f"_runtime/continuity-portability/plans/{plan_id}.json"
        plan_root = self.verified_owned_directory(
            "_runtime/continuity-portability/plans",
            create=False,
        )
        if plan_root is None:
            self.release_domain_locks(acquired)
            return {"ok": False, "reason_codes": ["PORTABILITY_RUNTIME_UNSAFE"]}
        plan_path = plan_root / f"{plan_id}.json"
        writes_started = False
        try:
            policy, policy_errors = self.policy()
            if policy is None:
                return {"ok": False, "reason_codes": policy_errors}
            content, _plan_error = self._read_scoped_regular(
                self.root,
                plan_relative,
                policy["bounds"]["max_manifest_bytes"] * 2,
            )
            if content is None:
                return {
                    "ok": False,
                    "reason_codes": ["PORTABILITY_PLAN_NOT_FOUND_OR_TAMPERED"],
                }
            try:
                loaded = strict_document(content)
            except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
                return {
                    "ok": False,
                    "reason_codes": ["PORTABILITY_PLAN_NOT_FOUND_OR_TAMPERED"],
                }
            if not isinstance(loaded, dict) or loaded.get("status") != "pending-approval":
                return {
                    "ok": False,
                    "reason_codes": ["PORTABILITY_PLAN_NOT_PENDING"],
                }
            plan = loaded
            errors = self.validate_restore_plan(plan, plan_id)
            if errors:
                return {"ok": False, "reason_codes": errors}
            if self.now() > parse_time(plan["expires_at"]):
                return {"ok": False, "reason_codes": ["PORTABILITY_PLAN_EXPIRED"]}
            contracts = self.contract_hashes()
            if (
                self.head() != plan["git_head"]
                or self.binding().get("project_id") != plan["project_id"]
                or contracts is None
                or any(
                    contracts[field] != plan[field]
                    for field in contracts
                )
            ):
                return {
                    "ok": False,
                    "reason_codes": ["PORTABILITY_PLAN_ENVIRONMENT_DRIFT"],
                }
            staged_path = self.agent_path(plan["bundle"]["staged_path"])
            inspected = self.inspect_bundle(staged_path)
            if not inspected.get("ok"):
                return inspected
            manifest = inspected["manifest"]
            compatibility = self.restore_compatibility(manifest)
            if compatibility:
                return {
                    "ok": False,
                    "reason_codes": list(
                        dict.fromkeys(item["code"] for item in compatibility)
                    ),
                    "issues": compatibility,
                }
            backup_index, backup_errors = self.create_restore_backup(plan)
            if backup_index is None:
                return {"ok": False, "reason_codes": backup_errors}
            entry_by_id = {
                entry["entry_id"]: entry for entry in manifest["entries"]
            }
            target_by_id = {
                target["entry_id"]: target for target in plan["targets"]
            }
            for index, entry_id in enumerate(
                plan["target_execution_order"], start=1
            ):
                target = target_by_id[entry_id]
                entry = entry_by_id[entry_id]
                payload, _payload_error = read_regular_bounded(
                    safe_join(
                        staged_path,
                        entry["storage_path"],
                        canonical=True,
                    ),
                    target["bytes"],
                )
                if (
                    payload is None
                    or len(payload) != target["bytes"]
                    or sha256_bytes(payload) != target["after_sha256"]
                ):
                    raise RuntimeError("staged restore payload drift")
                self._atomic_scoped_bytes(
                    self.project_root,
                    target["path"],
                    payload,
                    create_parents=False,
                    expected_before_sha256=target["before_sha256"],
                )
                writes_started = True
                if (
                    test_fail_after == index
                    and os.environ.get("AGENT_OS_TEST_MODE") == "1"
                ):
                    raise RuntimeError(f"injected restore failure after write {index}")
            for target in plan["targets"]:
                payload, _payload_error = self._read_scoped_regular(
                    self.project_root,
                    target["path"],
                    target["bytes"],
                )
                if (
                    payload is None
                    or len(payload) != target["bytes"]
                    or sha256_bytes(payload) != target["after_sha256"]
                ):
                    raise RuntimeError("post-restore byte verification failed")
            context_health = ContextMemoryService(self.root, now=self.now).doctor()
            continuity_health = continuity_doctor(self.root)
            required_unavailable = [
                item
                for item in continuity_health.get("references", [])
                if item.get("lifecycle") == "active"
                and item.get("requirement") == "required"
                and item.get("readiness") != "available"
            ]
            if (
                context_health.get("state") != "FRESH"
                or continuity_health.get("topology_state") != "complete"
                or continuity_health.get("authority_state")
                not in {"available", "partial"}
                or required_unavailable
            ):
                raise RuntimeError("post-restore authority doctors failed")
            receipt = self.build_restore_receipt(
                plan,
                manifest,
                backup_index,
                context_health,
                continuity_health,
            )
            receipt_root = self.verified_owned_directory(
                _RECEIPT_DIR_AGENT_REL,
                create=True,
            )
            if receipt_root is None:
                raise RuntimeError("unsafe portability receipt root")
            receipt_path = receipt_root / f"{receipt['receipt_id']}.json"
            receipt_relative = (
                f"{_RECEIPT_DIR_AGENT_REL}/{receipt['receipt_id']}.json"
            )
            prepared_receipt = deepcopy(receipt)
            prepared_receipt["status"] = "prepared"
            prepared_receipt["content_sha256"] = receipt_hash(prepared_receipt)
            prepared_receipt_content = json_bytes(prepared_receipt)
            final_receipt_content = json_bytes(receipt)
            self._atomic_scoped_bytes(
                self.root,
                receipt_relative,
                prepared_receipt_content,
                create_parents=True,
            )
            if (
                test_fail_stage == "after-receipt"
                and os.environ.get("AGENT_OS_TEST_MODE") == "1"
            ):
                raise RuntimeError("injected restore failure after receipt")
            plan["status"] = "applied"
            plan["content_sha256"] = receipt_hash(plan)
            self._atomic_scoped_bytes(
                self.root,
                plan_relative,
                json_bytes(plan),
            )
            self._commit_scoped_bytes(
                self.root,
                receipt_relative,
                final_receipt_content,
            )
            return {
                "ok": True,
                "receipt": receipt,
                "context_health": context_health,
                "continuity_health": continuity_health,
            }
        except Exception as exc:
            receipt_removed = True
            if (
                receipt_path is not None
                and receipt_relative is not None
                and prepared_receipt_content is not None
            ):
                try:
                    current_receipt, _receipt_error = self._read_scoped_regular(
                        self.root,
                        receipt_relative,
                        max(
                            len(prepared_receipt_content),
                            len(final_receipt_content or b""),
                        ),
                    )
                    if _receipt_error == "PORTABILITY_FILE_NOT_FOUND":
                        receipt_removed = True
                    elif current_receipt is None:
                        receipt_removed = False
                    elif current_receipt != prepared_receipt_content:
                        receipt_removed = False
                    elif (
                        test_fail_receipt_cleanup
                        and os.environ.get("AGENT_OS_TEST_MODE") == "1"
                    ):
                        receipt_removed = False
                    else:
                        receipt_removed = self._unlink_scoped_file(
                            self.root,
                            receipt_relative,
                            expected_before_sha256=sha256_bytes(
                                prepared_receipt_content
                            ),
                        )
                except (OSError, ValueError):
                    receipt_removed = False
            bytes_restored = (
                backup_index is not None
                and plan is not None
                and self.restore_backup(plan, backup_index)
            )
            plan_failed_recorded = plan is None
            if plan is not None:
                plan["status"] = "failed"
                plan["content_sha256"] = receipt_hash(plan)
                failed_content = json_bytes(plan)
                try:
                    self._atomic_scoped_bytes(
                        self.root,
                        plan_relative,
                        failed_content,
                    )
                    persisted, _persist_error = self._read_scoped_regular(
                        self.root,
                        plan_relative,
                        len(failed_content),
                    )
                    plan_failed_recorded = persisted == failed_content
                except (OSError, ValueError):
                    plan_failed_recorded = False
            rollback_verified = (
                receipt_removed and bytes_restored and plan_failed_recorded
            )
            reason_code = (
                "PORTABILITY_RESTORE_FAILED_ROLLED_BACK"
                if rollback_verified
                else "PORTABILITY_RESTORE_ROLLBACK_INCOMPLETE"
            )
            return {
                "ok": False,
                "reason_codes": [reason_code],
                "rollback_verified": rollback_verified,
                "writes_started": writes_started,
                "false_receipt_removed": (
                    receipt_removed
                ),
                "failed_plan_recorded": plan_failed_recorded,
                "error": str(exc)[:480],
            }
        finally:
            self.release_domain_locks(acquired)

    def validate_restore_receipt(self, receipt: Any) -> list[str]:
        policy, policy_errors = self.policy()
        if policy is None:
            return policy_errors
        if not isinstance(receipt, dict) or set(receipt) != RESTORE_RECEIPT_FIELDS:
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        try:
            receipt_bytes = json_bytes(receipt)
            expected_id = artifact_id(
                receipt,
                "continuity-restore-",
                "receipt_id",
            )
            content_hash_valid = (
                receipt.get("content_sha256") == receipt_hash(receipt)
            )
        except (TypeError, ValueError):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        if (
            len(receipt_bytes) > policy["bounds"]["max_manifest_bytes"] * 2
            or receipt.get("schema_version") != 1
            or receipt.get("receipt_id") != expected_id
            or RESTORE_RECEIPT_ID.fullmatch(str(receipt.get("receipt_id", "")))
            is None
            or _PLAN_ID.fullmatch(str(receipt.get("plan_id", ""))) is None
            or receipt.get("operation") != "restore"
            or receipt.get("status") != "applied"
            or not isinstance(receipt.get("project_id"), str)
            or not 1 <= len(receipt["project_id"]) <= 128
            or FULL_COMMIT.fullmatch(str(receipt.get("base_commit", ""))) is None
            or not _valid_time(receipt.get("applied_at"))
            or any(
                not _valid_hash(receipt.get(field))
                for field in (
                    "binding_sha256",
                    "adapter_fingerprint_sha256",
                    "core_manifest_sha256",
                    "record_type_registry_sha256",
                    "recovery_profile_sha256",
                    "retention_policy_sha256",
                    "target_inventory_sha256",
                )
            )
            or receipt.get("backup_verified") is not True
            or receipt.get("rollback_ready") is not True
            or any(
                receipt.get(field) is not False
                for field in (
                    "source_deleted",
                    "core_overwritten",
                    "owner_confirmation_performed",
                    "raw_conversation_stored",
                    "prompt_stored",
                    "chain_of_thought_stored",
                    "secret_stored",
                    "commit_created",
                    "push_performed",
                )
            )
            or not content_hash_valid
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        contract_fields = (
            "binding_sha256",
            "adapter_fingerprint_sha256",
            "core_manifest_sha256",
            "record_type_registry_sha256",
            "recovery_profile_sha256",
            "retention_policy_sha256",
        )
        if not self.validate_git_contract_provenance(
            receipt["base_commit"],
            receipt["project_id"],
            {field: receipt[field] for field in contract_fields},
        ):
            return [
                "PORTABILITY_RESTORE_RECEIPT_PROVENANCE_UNVERIFIABLE"
            ]
        bundle = receipt.get("bundle")
        backup = receipt.get("backup")
        post_apply = receipt.get("post_apply")
        reason_codes = (
            post_apply.get("reason_codes")
            if isinstance(post_apply, dict)
            else None
        )
        if (
            not isinstance(bundle, dict)
            or set(bundle)
            != {"bundle_id", "manifest_sha256", "inventory_sha256"}
            or BUNDLE_ID.fullmatch(str(bundle.get("bundle_id", ""))) is None
            or not _valid_hash(bundle.get("manifest_sha256"))
            or not _valid_hash(bundle.get("inventory_sha256"))
            or not isinstance(backup, dict)
            or set(backup) != {"backup_id", "index_path", "index_sha256"}
            or BACKUP_ID.fullmatch(str(backup.get("backup_id", ""))) is None
            or backup.get("index_path")
            != (
                f".agents/{RESTORE_BACKUP_DIR_AGENT_REL}/"
                f"{backup.get('backup_id')}/index.json"
            )
            or not _valid_hash(backup.get("index_sha256"))
            or not isinstance(post_apply, dict)
            or set(post_apply)
            != {
                "context_memory_state",
                "continuity_topology_state",
                "continuity_authority_state",
                "reason_codes",
            }
            or post_apply.get("context_memory_state") != "FRESH"
            or post_apply.get("continuity_topology_state") != "complete"
            or post_apply.get("continuity_authority_state")
            not in {"available", "partial"}
            or not isinstance(reason_codes, list)
            or len(reason_codes) > policy["bounds"]["max_entries"]
            or len(reason_codes) != len(set(reason_codes))
            or any(
                not isinstance(code, str) or not 1 <= len(code) <= 128
                for code in reason_codes
            )
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        targets = receipt.get("targets")
        receipt_target_fields = RESTORE_TARGET_FIELDS - {"backup_required"}
        if (
            not isinstance(targets, list)
            or not 1 <= len(targets) <= policy["bounds"]["max_entries"]
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        if _has_portable_path_collision(targets):
            return ["PORTABILITY_RESTORE_RECEIPT_TARGET_PATH_COLLISION"]
        paths: list[str] = []
        total_bytes = 0
        for target in targets:
            if not isinstance(target, dict):
                return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
            try:
                canonical_target = portable_relative(
                    str(target.get("path", "")),
                    canonical=True,
                )
            except ValueError:
                return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
            if (
                not isinstance(target, dict)
                or set(target) != receipt_target_fields
                or ENTRY_ID.fullmatch(str(target.get("entry_id", ""))) is None
                or not isinstance(target.get("path"), str)
                or not 1 <= len(target["path"]) <= 512
                or canonical_target != target.get("path")
                or self.derived_owner_mode(canonical_target)
                != ("application", "replace")
                or target["path"] in paths
                or target.get("action")
                != (
                    "create"
                    if target.get("before_sha256") is None
                    else "replace"
                )
                or not _valid_hash(target.get("before_sha256"), nullable=True)
                or not _valid_hash(target.get("after_sha256"))
                or type(target.get("bytes")) is not int
                or not 0 <= target["bytes"] <= policy["bounds"]["max_file_bytes"]
            ):
                return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
            paths.append(target["path"])
            total_bytes += target["bytes"]
        if (
            paths != sorted(paths)
            or receipt.get("target_inventory_sha256") != canonical_hash(targets)
            or total_bytes > policy["bounds"]["max_total_bytes"]
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        target_ids = [target["entry_id"] for target in targets]
        execution_order = receipt.get("target_execution_order")
        if (
            not isinstance(execution_order, list)
            or len(execution_order) != len(target_ids)
            or any(
                not isinstance(entry_id, str)
                or ENTRY_ID.fullmatch(entry_id) is None
                for entry_id in execution_order
            )
            or len(execution_order) != len(set(execution_order))
            or set(execution_order) != set(target_ids)
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
        try:
            index_path = self.project_path(backup["index_path"])
            backup_path = index_path.parent
        except ValueError:
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        backup_root = self.verified_restore_backup_root()
        if (
            backup_root is None
            or backup_path.parent != backup_root
            or backup_path.name != backup["backup_id"]
            or self._safe_directory_stat(backup_path) is None
            or not backup_path.is_dir()
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        raw_index, index_error = read_regular_bounded(
            index_path,
            policy["bounds"]["max_manifest_bytes"],
        )
        if (
            raw_index is None
            or index_error is not None
            or sha256_bytes(raw_index) != backup["index_sha256"]
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        try:
            index = strict_document(raw_index)
        except (UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        plan_targets = [
            {**target, "backup_required": True}
            for target in targets
        ]
        plan_reference = {
            "backup_id": backup["backup_id"],
            "plan_id": receipt["plan_id"],
            "project_id": receipt["project_id"],
            "targets": plan_targets,
        }
        if self.validate_restore_backup_index(
            index,
            plan_reference,
            backup_path,
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        indexed_by_id = {
            item["entry_id"]: item for item in index["files"]
        }
        if any(
            indexed_by_id.get(target["entry_id"], {}).get("sha256")
            != target["before_sha256"]
            or indexed_by_id.get(target["entry_id"], {}).get("present")
            is (target["before_sha256"] is None)
            for target in targets
        ):
            return ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
        return []
