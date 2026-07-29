#!/usr/bin/env python3
"""AOS-15 W5 test shard: restore."""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any
from unittest.mock import patch

from agent_os_context_memory import canonical_hash, receipt_hash
from agent_os_continuity_portability import (
    RESTORE_BACKUP_DIR_AGENT_REL,
    ContinuityPortabilityService,
    artifact_id,
)
from test_continuity_portability_support import (
    ReparseStat,
    create_directory_redirect,
    digest,
    export_bundle,
    prepare_fixture,
    rehash_manifest,
    rehash_restore_plan,
    remove_directory_redirect,
    write_json,
)

SHARD_ID = 'restore'
GROUPS = ('restore',)
TIMEOUT_SECONDS = 120

def scenario_restore_project_and_core_admission(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-c23-") as temporary:
        root = prepare_fixture(Path(temporary))
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        foreign = Path(temporary) / "foreign"
        shutil.copytree(destination, foreign)
        foreign_path = foreign / "continuity-export-manifest.json"
        foreign_manifest = json.loads(foreign_path.read_text(encoding="utf-8"))
        foreign_manifest["project_id"] = "foreign-project"
        rehash_manifest(foreign_manifest)
        write_json(foreign_path, foreign_manifest)
        inspected = service.inspect_bundle(foreign)
        restore = service.plan_restore(foreign)
        cases.append(
            (
                "C23-self-consistent-wrong-project-bundle-rejected-before-write",
                inspected.get("ok") is False
                and restore.get("reason_codes")
                == ["PORTABILITY_SOURCE_AUTHORITY_MISMATCH"]
                and not service.staging.joinpath(
                    foreign_manifest["bundle_id"]
                ).exists(),
            )
        )

        core_escalation = Path(temporary) / "core-escalation"
        shutil.copytree(destination, core_escalation)
        core_path = core_escalation / "continuity-export-manifest.json"
        core_manifest = json.loads(core_path.read_text(encoding="utf-8"))
        core_entry = next(
            item
            for item in core_manifest["entries"]
            if item["canonical_owner"] == "core"
        )
        core_entry["restore_mode"] = "replace"
        rehash_manifest(core_manifest)
        write_json(core_path, core_manifest)
        cases.append(
            (
                "bundle-cannot-self-authorize-Core-overwrite",
                "PORTABILITY_MANIFEST_ENTRY_INVALID"
                in service.inspect_bundle(core_escalation).get("reason_codes", []),
            )
        )


def scenario_restore_backup_root_symlink_guard(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(
        prefix="aos15-w5-backup-root-symlink-"
    ) as temporary:
        root = prepare_fixture(Path(temporary))
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        roadmap = root.parent / "docs/roadmap.md"
        roadmap.write_bytes(b"# drift before unsafe backup root\n")
        before = roadmap.read_bytes()
        planned = service.plan_restore(destination)
        backup_root = root / RESTORE_BACKUP_DIR_AGENT_REL
        redirected = Path(temporary) / "redirected-backups"
        redirected.mkdir()
        backup_redirected = create_directory_redirect(backup_root, redirected)
        if backup_redirected:
            rejected = service.apply_restore(
                planned["plan"]["plan_id"],
                True,
            )
            backup_root_guarded = (
                rejected.get("reason_codes")
                == ["PORTABILITY_RESTORE_BACKUP_ROOT_INVALID"]
                and roadmap.read_bytes() == before
                and not any(redirected.iterdir())
            )
        else:
            backup_root_guarded = False
        remove_directory_redirect(backup_root)
        cases.append(
            (
                "restore-backup-root-symlink-swap-is-rejected-before-write",
                backup_root_guarded,
            )
        )


def scenario_restore_backup_parent_reparse_guard(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(
        prefix="aos15-w5-backup-parent-reparse-"
    ) as temporary:
        root = prepare_fixture(Path(temporary))
        service = ContinuityPortabilityService(root)
        context_parent = service.root / "project/context"
        backup_root = service.root / RESTORE_BACKUP_DIR_AGENT_REL
        original_lstat = Path.lstat

        def modeled_parent_reparse(path: Path) -> os.stat_result | ReparseStat:
            details = original_lstat(path)
            if Path(path) == context_parent:
                return ReparseStat(details)
            return details

        with patch.object(Path, "lstat", modeled_parent_reparse):
            guarded_backup_root = service.verified_restore_backup_root(
                create=True
            )
        cases.append(
            (
                "restore-backup-parent-reparse-is-rejected-before-child-creation",
                guarded_backup_root is None and not backup_root.exists(),
            )
        )


def scenario_restore_target_parent_swap_guard(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(
        prefix="aos15-w5-restore-parent-swap-"
    ) as temporary:
        root = prepare_fixture(Path(temporary))
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        docs_root = root.parent / "docs"
        held_docs = root.parent / "docs-held"
        redirected_docs = Path(temporary) / "redirected-docs"
        redirected_docs.mkdir()
        roadmap = docs_root / "roadmap.md"
        roadmap.write_bytes(b"# drift before parent swap\n")
        drifted_bytes = roadmap.read_bytes()
        planned = service.plan_restore(destination)
        original_backup = service.create_restore_backup
        swap_performed = False

        def swap_after_backup(
            plan: dict[str, Any],
        ) -> tuple[dict[str, Any] | None, list[str]]:
            nonlocal swap_performed
            result = original_backup(plan)
            if result[0] is not None:
                docs_root.rename(held_docs)
                if create_directory_redirect(docs_root, redirected_docs):
                    swap_performed = True
                else:
                    held_docs.rename(docs_root)
            return result

        with patch.object(
            service,
            "create_restore_backup",
            side_effect=swap_after_backup,
        ):
            swapped_restore = service.apply_restore(
                planned["plan"]["plan_id"],
                True,
            )
        redirected_empty = not any(redirected_docs.iterdir())
        held_bytes = (held_docs / "roadmap.md").read_bytes()
        remove_directory_redirect(docs_root)
        if held_docs.exists() and not docs_root.exists():
            held_docs.rename(docs_root)
        swapped_failed_plan = json.loads(
            (
                service.plans / f"{planned['plan']['plan_id']}.json"
            ).read_text(encoding="utf-8")
        )
        cases.append(
            (
                "restore-target-parent-swap-is-rejected-without-external-write",
                swap_performed
                and swapped_restore.get("ok") is False
                and swapped_restore.get("reason_codes")
                == ["PORTABILITY_RESTORE_ROLLBACK_INCOMPLETE"]
                and swapped_restore.get("writes_started") is False
                and redirected_empty
                and held_bytes == drifted_bytes
                and swapped_failed_plan.get("status") == "failed"
                and swapped_failed_plan.get("content_sha256")
                == receipt_hash(swapped_failed_plan),
            )
        )


def scenario_restore_apply_receipt_and_drift(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-restore-") as temporary:
        root = prepare_fixture(Path(temporary))
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        roadmap = root.parent / "docs/roadmap.md"
        original = roadmap.read_bytes()
        roadmap.write_bytes(b"# drifted target\r\n")
        absent_genesis = root / "project/genesis.json"
        absent_genesis.write_bytes(b'{"unexpected":"must-not-be-deleted"}\n')
        planned = service.plan_restore(destination)
        no_delete_for_absent_entry = all(
            target["path"] != ".agents/project/genesis.json"
            for target in planned["plan"]["targets"]
        )
        absent_genesis.unlink()
        restored = service.apply_restore(planned["plan"]["plan_id"], True)
        receipt_listing = service.list_receipts()
        cases.append(
            (
                "restore-replaces-only-provider-authorized-application-targets",
                planned.get("ok") is True
                and no_delete_for_absent_entry
                and all(
                    target["path"].startswith(("docs/", ".agents/project/", ".agents/skills/project-"))
                    for target in planned["plan"]["targets"]
                )
                and restored.get("ok") is True
                and roadmap.read_bytes() == original
                and restored["receipt"]["core_overwritten"] is False
                and receipt_listing.get("ok") is True
                and len(receipt_listing.get("receipts", [])) == 2,
            )
        )
        restore_receipt = restored["receipt"]
        backup_index_path = root.parent / restore_receipt["backup"]["index_path"]
        backup_directory = backup_index_path.parent
        backup_index_before = backup_index_path.read_bytes()
        backup_index = json.loads(backup_index_before)
        present_backup = next(
            item for item in backup_index["files"] if item["present"]
        )
        backup_payload_path = backup_directory / present_backup["storage_path"]
        backup_payload_before = backup_payload_path.read_bytes()
        cases.append(
            (
                "successful-restore-keeps-durable-rollback-ready-backup",
                restore_receipt["rollback_ready"] is True
                and restore_receipt["backup"]["index_path"].startswith(
                    f".agents/{RESTORE_BACKUP_DIR_AGENT_REL}/"
                )
                and service.validate_restore_receipt(restore_receipt) == []
                and backup_index_path.is_file(),
            )
        )

        backup_payload_path.write_bytes(b"tampered backup")
        tampered_backup_validation = service.validate_restore_receipt(
            restore_receipt
        )
        backup_payload_path.write_bytes(backup_payload_before)
        backup_payload_path.unlink()
        missing_backup_validation = service.validate_restore_receipt(
            restore_receipt
        )
        backup_payload_path.write_bytes(backup_payload_before)
        extra_backup = backup_directory / "unexpected.bin"
        extra_backup.write_bytes(b"extra")
        extra_backup_validation = service.validate_restore_receipt(
            restore_receipt
        )
        extra_backup.unlink()
        redirected_backup_receipt = deepcopy(restore_receipt)
        redirected_backup_receipt["backup"]["index_path"] = (
            ".agents/project/context/continuity-restore-backups/"
            "continuity-restore-backup-000000000000000000000000/index.json"
        )
        redirected_backup_receipt["receipt_id"] = artifact_id(
            redirected_backup_receipt,
            "continuity-restore-",
            "receipt_id",
        )
        redirected_backup_receipt["content_sha256"] = receipt_hash(
            redirected_backup_receipt
        )
        wrong_binding_index = json.loads(backup_index_before)
        wrong_binding_index["project_id"] = "wrong-project"
        wrong_binding_index["content_sha256"] = receipt_hash(
            wrong_binding_index
        )
        write_json(backup_index_path, wrong_binding_index)
        wrong_binding_receipt = deepcopy(restore_receipt)
        wrong_binding_receipt["backup"]["index_sha256"] = digest(
            backup_index_path
        )
        wrong_binding_receipt["receipt_id"] = artifact_id(
            wrong_binding_receipt,
            "continuity-restore-",
            "receipt_id",
        )
        wrong_binding_receipt["content_sha256"] = receipt_hash(
            wrong_binding_receipt
        )
        wrong_binding_validation = service.validate_restore_receipt(
            wrong_binding_receipt
        )
        backup_index_path.write_bytes(backup_index_before)
        forged_contract_receipt = deepcopy(restore_receipt)
        forged_contract_receipt["binding_sha256"] = "0" * 64
        forged_contract_receipt["receipt_id"] = artifact_id(
            forged_contract_receipt,
            "continuity-restore-",
            "receipt_id",
        )
        forged_contract_receipt["content_sha256"] = receipt_hash(
            forged_contract_receipt
        )
        forged_contract_validation = service.validate_restore_receipt(
            forged_contract_receipt
        )
        foreign_index = json.loads(backup_index_before)
        foreign_index["project_id"] = "foreign-project"
        foreign_index["content_sha256"] = receipt_hash(foreign_index)
        write_json(backup_index_path, foreign_index)
        foreign_receipt = deepcopy(restore_receipt)
        foreign_receipt["project_id"] = "foreign-project"
        foreign_receipt["backup"]["index_sha256"] = digest(
            backup_index_path
        )
        foreign_receipt["receipt_id"] = artifact_id(
            foreign_receipt,
            "continuity-restore-",
            "receipt_id",
        )
        foreign_receipt["content_sha256"] = receipt_hash(foreign_receipt)
        foreign_validation = service.validate_restore_receipt(
            foreign_receipt
        )
        backup_index_path.write_bytes(backup_index_before)

        action_mismatch = deepcopy(restore_receipt)
        action_target = action_mismatch["targets"][0]
        action_target["action"] = (
            "replace"
            if action_target["before_sha256"] is None
            else "create"
        )
        action_mismatch["target_inventory_sha256"] = canonical_hash(
            action_mismatch["targets"]
        )
        action_mismatch["receipt_id"] = artifact_id(
            action_mismatch,
            "continuity-restore-",
            "receipt_id",
        )
        action_mismatch["content_sha256"] = receipt_hash(action_mismatch)
        duplicate_reasons = deepcopy(restore_receipt)
        duplicate_reasons["post_apply"]["reason_codes"] = [
            "CONTINUITY_AUTHORITY_PARTIAL",
            "CONTINUITY_AUTHORITY_PARTIAL",
        ]
        duplicate_reasons["receipt_id"] = artifact_id(
            duplicate_reasons,
            "continuity-restore-",
            "receipt_id",
        )
        duplicate_reasons["content_sha256"] = receipt_hash(
            duplicate_reasons
        )
        aggregate_overflow = deepcopy(restore_receipt)
        aggregate_overflow["targets"] = [
            {
                "entry_id": f"continuity-entry-{index:024x}",
                "path": f"docs/aggregate-{index:02d}.md",
                "action": "create",
                "before_sha256": None,
                "after_sha256": f"{index + 1:064x}",
                "bytes": 8388608,
            }
            for index in range(9)
        ]
        aggregate_overflow["target_inventory_sha256"] = canonical_hash(
            aggregate_overflow["targets"]
        )
        aggregate_overflow["receipt_id"] = artifact_id(
            aggregate_overflow,
            "continuity-restore-",
            "receipt_id",
        )
        aggregate_overflow["content_sha256"] = receipt_hash(
            aggregate_overflow
        )
        oversized_receipt_path = (
            root
            / "project/context/continuity-portability-receipts"
            / "oversized.json"
        )
        oversized_receipt_path.write_bytes(b"x" * (2 * 1024 * 1024 + 1))
        oversized_receipt_listing = service.list_receipts()
        oversized_receipt_path.unlink()
        cases.extend(
            [
                (
                    "restore-receipt-detects-tampered-or-missing-backup-payload",
                    tampered_backup_validation
                    == ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"]
                    and missing_backup_validation
                    == ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"],
                ),
                (
                    "restore-receipt-detects-extra-backup-file",
                    extra_backup_validation
                    == ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"],
                ),
                (
                    "rehash-cannot-redirect-restore-backup",
                    service.validate_restore_receipt(
                        redirected_backup_receipt
                    )
                    == ["PORTABILITY_RESTORE_RECEIPT_INVALID"],
                ),
                (
                    "rehash-cannot-change-restore-backup-project-binding",
                    wrong_binding_validation
                    == ["PORTABILITY_RESTORE_RECEIPT_BACKUP_UNVERIFIABLE"],
                ),
                (
                    "restore-receipt-binds-project-and-contracts-to-exact-Git",
                    forged_contract_validation
                    == [
                        "PORTABILITY_RESTORE_RECEIPT_PROVENANCE_UNVERIFIABLE"
                    ]
                    and foreign_validation
                    == [
                        "PORTABILITY_RESTORE_RECEIPT_PROVENANCE_UNVERIFIABLE"
                    ],
                ),
                (
                    "restore-receipt-enforces-action-reason-and-byte-bounds",
                    service.validate_restore_receipt(action_mismatch)
                    == ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
                    and service.validate_restore_receipt(duplicate_reasons)
                    == ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
                    and service.validate_restore_receipt(aggregate_overflow)
                    == ["PORTABILITY_RESTORE_RECEIPT_INVALID"],
                ),
                (
                    "receipt-listing-rejects-oversized-input-before-read",
                    oversized_receipt_listing.get("ok") is False
                    and oversized_receipt_listing.get("errors")
                    == [{"code": "PORTABILITY_RECEIPT_BOUND_EXCEEDED"}],
                ),
            ]
        )

        roadmap.write_bytes(b"# first drift\n")
        stale = service.plan_restore(destination)
        traversal_plan = deepcopy(stale["plan"])
        traversal_plan["targets"][0]["path"] = "../escape"
        rehash_restore_plan(traversal_plan)
        write_json(
            service.plans / f"{traversal_plan['plan_id']}.json",
            traversal_plan,
        )
        traversal_result = service.apply_restore(
            traversal_plan["plan_id"],
            True,
        )
        cases.append(
            (
                "rehashed-restore-target-traversal-fails-closed",
                traversal_result.get("reason_codes")
                == ["PORTABILITY_RESTORE_TARGETS_INVALID"]
                and roadmap.read_bytes() == b"# first drift\n",
            )
        )
        roadmap.write_bytes(b"# second drift\n")
        stale_result = service.apply_restore(stale["plan"]["plan_id"], True)
        cases.append(
            (
                "restore-plan-rejects-target-drift-before-write",
                stale_result.get("reason_codes")
                == ["PORTABILITY_RESTORE_TARGETS_INVALID"]
                and roadmap.read_bytes() == b"# second drift\n",
            )
        )


def scenario_restore_rollback_and_failure_injection(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-rollback-") as temporary:
        root = prepare_fixture(Path(temporary))
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        targets = [
            root.parent / "docs/roadmap.md",
            root.parent / "docs/context/current-status.md",
        ]
        for target in targets:
            target.write_bytes(b"password=hunter2\n")
        privacy_backup_plan = service.plan_restore(destination)
        privacy_before = [target.read_bytes() for target in targets]
        privacy_backup_result = service.apply_restore(
            privacy_backup_plan["plan"]["plan_id"],
            True,
        )
        cases.append(
            (
                "restore-backup-rejects-supported-sensitive-before-image",
                privacy_backup_result.get("reason_codes")
                == ["PORTABILITY_RESTORE_BACKUP_FAILED"]
                and [target.read_bytes() for target in targets] == privacy_before,
            )
        )

        for target in targets:
            target.write_bytes(b"drift before restore\n")
        before = [target.read_bytes() for target in targets]
        planned = service.plan_restore(destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            failed = service.apply_restore(
                planned["plan"]["plan_id"],
                True,
                test_fail_after=1,
            )
        cases.append(
            (
                "partial-restore-rolls-back-byte-for-byte",
                failed.get("reason_codes")
                == ["PORTABILITY_RESTORE_FAILED_ROLLED_BACK"]
                and failed.get("rollback_verified") is True
                and [target.read_bytes() for target in targets] == before,
            )
        )

        retry_plan = service.plan_restore(destination)
        retry = service.apply_restore(
            retry_plan["plan"]["plan_id"],
            True,
        )
        cases.append(
            (
                "successful-rollback-allows-identical-restore-retry",
                retry_plan.get("ok") is True
                and retry_plan["plan"]["backup_id"]
                != planned["plan"]["backup_id"]
                and retry.get("ok") is True
                and service.validate_restore_receipt(retry["receipt"]) == [],
            )
        )

        for target in targets:
            target.write_bytes(b"drift before post-receipt restore\n")
        before_after_receipt = [target.read_bytes() for target in targets]
        planned_after_receipt = service.plan_restore(destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            after_receipt = service.apply_restore(
                planned_after_receipt["plan"]["plan_id"],
                True,
                test_fail_stage="after-receipt",
            )
        cases.append(
            (
                "post-receipt-failure-removes-false-receipt-and-rolls-back",
                after_receipt.get("reason_codes")
                == ["PORTABILITY_RESTORE_FAILED_ROLLED_BACK"]
                and after_receipt.get("rollback_verified") is True
                and after_receipt.get("false_receipt_removed") is True
                and [target.read_bytes() for target in targets]
                == before_after_receipt,
            )
        )

        for target in targets:
            target.write_bytes(b"drift before receipt cleanup failure\n")
        before_cleanup_failure = [target.read_bytes() for target in targets]
        cleanup_plan = service.plan_restore(destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            cleanup_failure = service.apply_restore(
                cleanup_plan["plan"]["plan_id"],
                True,
                test_fail_stage="after-receipt",
                test_fail_receipt_cleanup=True,
            )
        restore_orphan = next(
            (
                json.loads(path.read_text(encoding="utf-8"))
                for path in (
                    root / "project/context/continuity-portability-receipts"
                ).glob("*.json")
                if json.loads(path.read_text(encoding="utf-8")).get("plan_id")
                == cleanup_plan["plan"]["plan_id"]
            ),
            None,
        )
        restore_cleanup_listing = service.list_receipts()
        restore_failed_plan = json.loads(
            (
                service.plans / f"{cleanup_plan['plan']['plan_id']}.json"
            ).read_text(encoding="utf-8")
        )
        cases.append(
            (
                "restore-receipt-cleanup-failure-leaves-only-invalid-provisional-receipt",
                cleanup_failure.get("reason_codes")
                == ["PORTABILITY_RESTORE_ROLLBACK_INCOMPLETE"]
                and cleanup_failure.get("rollback_verified") is False
                and cleanup_failure.get("false_receipt_removed") is False
                and [target.read_bytes() for target in targets]
                == before_cleanup_failure
                and restore_orphan is not None
                and restore_orphan.get("status") == "prepared"
                and restore_orphan.get("content_sha256")
                == receipt_hash(restore_orphan)
                and service.validate_restore_receipt(restore_orphan)
                == ["PORTABILITY_RESTORE_RECEIPT_INVALID"]
                and not any(
                    receipt.get("plan_id") == cleanup_plan["plan"]["plan_id"]
                    for receipt in restore_cleanup_listing.get("receipts", [])
                )
                and any(
                    error.get("code") == "PORTABILITY_RESTORE_RECEIPT_INVALID"
                    for error in restore_cleanup_listing.get("errors", [])
                )
                and restore_failed_plan.get("status") == "failed"
                and restore_failed_plan.get("content_sha256")
                == receipt_hash(restore_failed_plan),
            )
        )

        for target in targets:
            target.write_bytes(b"drift before incomplete rollback\n")
        incomplete_plan = service.plan_restore(destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ), patch.object(service, "restore_backup", return_value=False):
            incomplete = service.apply_restore(
                incomplete_plan["plan"]["plan_id"],
                True,
                test_fail_after=1,
            )
        cases.append(
            (
                "incomplete-rollback-has-distinct-fail-closed-reason",
                incomplete.get("reason_codes")
                == ["PORTABILITY_RESTORE_ROLLBACK_INCOMPLETE"]
                and incomplete.get("rollback_verified") is False
                and incomplete.get("writes_started") is True,
            )
        )


def scenario_restore_diff_output_bound(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-bounded-diff-") as temporary:
        root = prepare_fixture(Path(temporary), payload_mode="portable-bytes")
        destination = Path(temporary) / "bundle"
        service, _applied = export_bundle(root, destination)
        binary_target = root.parent / "docs/context/current-status.md"
        binary_target.write_bytes(b"\x00" + b"x" * 70000)
        bounded_plan = service.plan_restore(destination)
        cases.append(
            (
                "binary-and-large-restore-diff-is-hash-summary-bounded",
                bounded_plan.get("ok") is True
                and "Binary/large payload:"
                in bounded_plan["plan"]["exact_diff"]
                and len(
                    bounded_plan["plan"]["exact_diff"].encode("utf-8")
                )
                <= 1024 * 1024,
            )
        )


SCENARIOS = (
    ('restore-project-and-core-admission', ('C23-self-consistent-wrong-project-bundle-rejected-before-write', 'bundle-cannot-self-authorize-Core-overwrite'), scenario_restore_project_and_core_admission),
    ('restore-backup-root-symlink-guard', ('restore-backup-root-symlink-swap-is-rejected-before-write',), scenario_restore_backup_root_symlink_guard),
    ('restore-backup-parent-reparse-guard', ('restore-backup-parent-reparse-is-rejected-before-child-creation',), scenario_restore_backup_parent_reparse_guard),
    ('restore-target-parent-swap-guard', ('restore-target-parent-swap-is-rejected-without-external-write',), scenario_restore_target_parent_swap_guard),
    ('restore-apply-receipt-and-drift', ('restore-replaces-only-provider-authorized-application-targets', 'successful-restore-keeps-durable-rollback-ready-backup', 'restore-receipt-detects-tampered-or-missing-backup-payload', 'restore-receipt-detects-extra-backup-file', 'rehash-cannot-redirect-restore-backup', 'rehash-cannot-change-restore-backup-project-binding', 'restore-receipt-binds-project-and-contracts-to-exact-Git', 'restore-receipt-enforces-action-reason-and-byte-bounds', 'receipt-listing-rejects-oversized-input-before-read', 'rehashed-restore-target-traversal-fails-closed', 'restore-plan-rejects-target-drift-before-write'), scenario_restore_apply_receipt_and_drift),
    ('restore-rollback-and-failure-injection', ('restore-backup-rejects-supported-sensitive-before-image', 'partial-restore-rolls-back-byte-for-byte', 'successful-rollback-allows-identical-restore-retry', 'post-receipt-failure-removes-false-receipt-and-rolls-back', 'restore-receipt-cleanup-failure-leaves-only-invalid-provisional-receipt', 'incomplete-rollback-has-distinct-fail-closed-reason'), scenario_restore_rollback_and_failure_injection),
    ('restore-diff-output-bound', ('binary-and-large-restore-diff-is-hash-summary-bounded',), scenario_restore_diff_output_bound),
)


if __name__ == "__main__":
    raise SystemExit(
        subprocess.call(
            [
                sys.executable,
                str(Path(__file__).with_name("test-continuity-portability.py")),
                "--shard",
                SHARD_ID,
                *sys.argv[1:],
            ]
        )
    )
