#!/usr/bin/env python3
"""AOS-15 W5 test shard: retention-archive."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from agent_os_context_memory import receipt_hash
from agent_os_continuity_portability import (
    ARCHIVE_DIR_AGENT_REL,
    ARCHIVE_FIELDS,
    EXPORT_FIELDS,
    POLICY_AGENT_REL,
    POLICY_FIELDS,
    PORTABILITY_PLAN_FIELDS,
    PORTABILITY_RECEIPT_FIELDS,
    RESTORE_BACKUP_FIELDS,
    RESTORE_PLAN_FIELDS,
    RESTORE_RECEIPT_FIELDS,
    ContinuityPortabilityService,
    artifact_id,
)
from test_continuity_portability_support import (
    SOURCE_ROOT,
    prepare_fixture,
    write_json,
)

SHARD_ID = 'retention-archive'
GROUPS = ('retention-archive',)
TIMEOUT_SECONDS = 120

def scenario_retention_policy_contract(cases: list[tuple[str, bool]]) -> None:
    policy = json.loads(
        (SOURCE_ROOT / POLICY_AGENT_REL).read_text(encoding="utf-8")
    )

    policy_schema = json.loads(
        (
            SOURCE_ROOT
            / "core/contracts/continuity-retention-policy.schema.json"
        ).read_text(encoding="utf-8")
    )

    cases.append(
        (
            "retention-policy-is-exact-and-privacy-safe",
            set(policy) == POLICY_FIELDS
            and set(policy_schema["required"]) == POLICY_FIELDS
            and {
                item["retention_class"] for item in policy["classes"]
            }
            == {
                "critical-active",
                "critical-history",
                "evidence",
                "operational",
                "advisory",
            }
            and policy["archive_original_required"] is True
            and policy["explicit_confirmation_required"] is True
            and policy["raw_conversation_allowed"] is False,
        )
    )


def scenario_retention_baseline_and_git_bounds(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-baseline-") as temporary:
        root = prepare_fixture(Path(temporary))
        service = ContinuityPortabilityService(root)
        preflight = service.preflight()
        retention = service.inspect_retention()
        head = service.head()
        tree = service.git_tree(head or "")
        with patch.object(
            service,
            "git_bytes_bounded",
            wraps=service.git_bytes_bounded,
        ) as git_bytes:
            binding_blob, binding_error = service.git_blob_at(
                head or "",
                ".agents/project/project-binding.json",
                tree if tree is not None else {},
            )
        ls_tree_calls = [
            call.args
            for call in git_bytes.call_args_list
            if "ls-tree" in call.args
        ]
        prefix_bound = service.populate_git_tree_prefixes(
            head or "",
            [".agents/project"],
            {},
            maximum_entries=1,
            maximum_output_bytes=1,
        )
        binding = next(
            item
            for item in retention["candidates"]
            if item["reference_id"] == "binding"
        )
        cases.extend(
            [
                (
                    "state-aware-missing-genesis-does-not-block-export-preflight",
                    preflight.get("ok") is True
                    and preflight["continuity_health"]["topology_state"] == "complete"
                    and preflight["continuity_health"]["authority_state"] == "partial",
                ),
                (
                    "critical-active-and-live-required-records-are-held",
                    binding["archive_eligible"] is False
                    and "RETENTION_CRITICAL_ACTIVE_HOLD"
                    in binding["hold_reasons"]
                    and "RETENTION_ACTIVE_AUTHORITY_HOLD"
                    in binding["hold_reasons"]
                    and binding["prune_eligible"] is False,
                ),
                (
                    "critical-active-selection-cannot-create-archive-plan",
                    service.plan_archive(["binding"]).get("reason_codes")
                    == ["RETENTION_SELECTION_HELD"],
                ),
                (
                    "malformed-archive-selection-fails-without-exception",
                    service.plan_archive([{}]).get("reason_codes")
                    == ["RETENTION_SELECTION_INVALID"]
                    and service.plan_archive(["binding", 7]).get(
                        "reason_codes"
                    )
                    == ["RETENTION_SELECTION_INVALID"],
                ),
                (
                    "Git-provenance-uses-bounded-literal-path-lookup",
                    binding_error is None
                    and binding_blob is not None
                    and len(ls_tree_calls) == 1
                    and ls_tree_calls[0][:5]
                    == (
                        "--literal-pathspecs",
                        "ls-tree",
                        "-z",
                        "--full-tree",
                        head,
                    )
                    and ls_tree_calls[0][-2:]
                    == ("--", ".agents/project/project-binding.json")
                    and "-r" not in ls_tree_calls[0],
                ),
                (
                    "scoped-Git-prefix-enumeration-has-output-and-entry-bounds",
                    prefix_bound
                    == "PORTABILITY_SOURCE_GIT_TREE_BOUND_EXCEEDED",
                ),
            ]
        )


def scenario_retention_traversal_bounds(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(
        prefix="aos15-w5-traversal-bounds-"
    ) as temporary:
        root = prepare_fixture(Path(temporary))
        service = ContinuityPortabilityService(root)
        policy_path = root / POLICY_AGENT_REL
        policy = json.loads(policy_path.read_text(encoding="utf-8"))
        policy["bounds"]["max_entries"] = 2
        write_json(policy_path, policy)

        handoff_root = root / "project/context/bounded-handoffs"
        handoff_root.mkdir()
        for index in range(3):
            (handoff_root / f"noise-{index}.tmp").write_bytes(b"noise")
        context_manifest_path = root / "project/context/context-manifest.json"
        context_manifest = json.loads(
            context_manifest_path.read_text(encoding="utf-8")
        )
        context_manifest["handoff_directory"] = (
            "project/context/bounded-handoffs"
        )
        write_json(context_manifest_path, context_manifest)
        context_issues = service.context_closure({}, "context-manifest")

        receipt_root = (
            root / "project/context/continuity-portability-receipts"
        )
        receipt_root.mkdir(parents=True, exist_ok=True)
        for index in range(3):
            (receipt_root / f"noise-{index}.tmp").write_bytes(b"noise")
        receipt_listing = service.list_receipts()

        recovery_root = root / "project/context/continuity-archives"
        recovery_root.mkdir(parents=True, exist_ok=True)
        for index in range(19):
            (recovery_root / f"empty-{index:02d}").mkdir()
        recovery_issues = service.recovery_closure({}, 1)
        cases.extend(
            [
                (
                    "handoff-and-receipt-scans-count-non-JSON-entries",
                    any(
                        issue.get("code")
                        == "PORTABILITY_ENTRY_BOUND_EXCEEDED"
                        for issue in context_issues
                    )
                    and receipt_listing.get("errors")
                    == [{"code": "PORTABILITY_RECEIPT_BOUND_EXCEEDED"}],
                ),
                (
                    "recovery-traversal-counts-empty-directories",
                    any(
                        issue.get("code")
                        == "PORTABILITY_ENTRY_BOUND_EXCEEDED"
                        for issue in recovery_issues
                    ),
                ),
            ]
        )


def scenario_archive_lifecycle_and_provenance(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-archive-") as temporary:
        root = prepare_fixture(Path(temporary), historical=True)
        service = ContinuityPortabilityService(root)
        source = root.parent / "docs/roadmap-history.md"
        source_before = source.read_bytes()
        candidate = next(
            item
            for item in service.inspect_retention()["candidates"]
            if item["reference_id"] == "roadmap-history"
        )
        planned = service.plan_archive(["roadmap-history"])
        denied = service.apply_portability(
            planned["plan"]["plan_id"],
            False,
            expected_operation="archive",
        )
        applied = service.apply_portability(
            planned["plan"]["plan_id"],
            True,
            expected_operation="archive",
        )
        archive_manifest = applied.get("artifact_manifest", {})
        archive_path = (
            root
            / "project/context/continuity-archives"
            / archive_manifest.get("archive_id", "missing")
        )
        cases.extend(
            [
                (
                    "critical-history-with-active-successor-is-archive-eligible",
                    candidate["archive_eligible"] is True
                    and candidate["successor_reference_ids"] == ["roadmap"]
                    and not candidate["hold_reasons"],
                ),
                (
                    "archive-requires-confirmation-and-preserves-original",
                    denied.get("reason_codes") == ["WRITE_CONFIRMATION_REQUIRED"]
                    and applied.get("ok") is True
                    and source.read_bytes() == source_before
                    and archive_manifest.get("source_deleted") is False,
                ),
                (
                    "archive-manifest-summary-and-storage-are-deterministic",
                    set(archive_manifest) == ARCHIVE_FIELDS
                    and archive_manifest["summary"]["inventory_sha256"]
                    == archive_manifest["inventory_sha256"]
                    and archive_manifest["summary"]["source_deleted"] is False
                    and (archive_path / "continuity-archive-manifest.json").is_file()
                    and service.validate_archive_manifest(archive_manifest) == [],
                ),
            ]
        )
        archive_receipt = applied["receipt"]
        archive_payload = next(
            archive_path / entry["storage_path"]
            for entry in archive_manifest["entries"]
        )
        archive_payload_before = archive_payload.read_bytes()
        receipt_listing = service.list_receipts()
        archive_payload.write_bytes(b"tampered archive payload")
        tampered_listing = service.list_receipts()
        archive_payload.write_bytes(archive_payload_before)
        redirected_receipt = deepcopy(archive_receipt)
        redirected_receipt["artifact_path"] = (
            f".agents/{ARCHIVE_DIR_AGENT_REL}/redirected"
        )
        redirected_receipt["content_sha256"] = receipt_hash(redirected_receipt)
        forged_archive = Path(temporary) / "forged-archive"
        shutil.copytree(archive_path, forged_archive)
        forged_manifest_path = (
            forged_archive / "continuity-archive-manifest.json"
        )
        forged_manifest = json.loads(
            forged_manifest_path.read_text(encoding="utf-8")
        )
        forged_manifest["catalog_sha256"] = "0" * 64
        forged_manifest["archive_id"] = artifact_id(
            forged_manifest,
            "continuity-archive-",
            "archive_id",
        )
        forged_manifest["content_sha256"] = receipt_hash(forged_manifest)
        write_json(forged_manifest_path, forged_manifest)
        forged_archive_result = service.inspect_archive(forged_archive)
        cases.extend(
            [
                (
                    "archive-receipt-reopens-durable-artifact",
                    archive_receipt["artifact_state"] == "durable-verified"
                    and receipt_listing.get("ok") is True
                    and service.validate_portability_receipt(archive_receipt) == [],
                ),
                (
                    "archive-receipt-detects-payload-loss-or-tamper",
                    tampered_listing.get("ok") is False
                    and any(
                        item.get("code")
                        == "PORTABILITY_RECEIPT_ARTIFACT_UNVERIFIABLE"
                        for item in tampered_listing.get("errors", [])
                    ),
                ),
                (
                    "rehash-cannot-redirect-durable-archive-receipt",
                    service.validate_portability_receipt(redirected_receipt)
                    == ["PORTABILITY_RECEIPT_INVALID"],
                ),
                (
                    "rehash-cannot-forge-archive-git-catalog-provenance",
                    forged_archive_result.get("ok") is False
                    and "RETENTION_ARCHIVE_GIT_AUTHORITY_MISMATCH"
                    in forged_archive_result.get("reason_codes", []),
                ),
            ]
        )


def scenario_schema_runtime_field_parity(cases: list[tuple[str, bool]]) -> None:
    policy_schema = json.loads(
        (
            SOURCE_ROOT
            / "core/contracts/continuity-retention-policy.schema.json"
        ).read_text(encoding="utf-8")
    )

    export_schema = json.loads(
        (
            SOURCE_ROOT / "core/contracts/continuity-export-manifest.schema.json"
        ).read_text(encoding="utf-8")
    )

    archive_schema = json.loads(
        (
            SOURCE_ROOT / "core/contracts/continuity-archive-manifest.schema.json"
        ).read_text(encoding="utf-8")
    )

    portability_plan_schema = json.loads(
        (
            SOURCE_ROOT / "core/contracts/continuity-portability-plan.schema.json"
        ).read_text(encoding="utf-8")
    )

    portability_receipt_schema = json.loads(
        (
            SOURCE_ROOT
            / "core/contracts/continuity-portability-receipt.schema.json"
        ).read_text(encoding="utf-8")
    )

    restore_plan_schema = json.loads(
        (
            SOURCE_ROOT / "core/contracts/continuity-restore-plan.schema.json"
        ).read_text(encoding="utf-8")
    )

    restore_receipt_schema = json.loads(
        (
            SOURCE_ROOT / "core/contracts/continuity-restore-receipt.schema.json"
        ).read_text(encoding="utf-8")
    )

    restore_backup_schema = json.loads(
        (
            SOURCE_ROOT
            / "core/contracts/continuity-restore-backup-index.schema.json"
        ).read_text(encoding="utf-8")
    )

    export_entry_schema = export_schema["$defs"]["entry"]

    archive_summary_schema = archive_schema["properties"]["summary"]

    cases.append(
        (
            "W5-schema-runtime-field-parity",
            set(policy_schema["required"]) == POLICY_FIELDS
            and set(export_schema["required"]) == EXPORT_FIELDS
            and set(archive_schema["required"]) == ARCHIVE_FIELDS
            and set(portability_plan_schema["required"]) == PORTABILITY_PLAN_FIELDS
            and set(portability_receipt_schema["required"])
            == PORTABILITY_RECEIPT_FIELDS
            and set(restore_plan_schema["required"]) == RESTORE_PLAN_FIELDS
            and set(restore_receipt_schema["required"])
            == RESTORE_RECEIPT_FIELDS
            and set(restore_backup_schema["required"])
            == RESTORE_BACKUP_FIELDS
            and set(export_entry_schema["required"])
            == {
                "entry_id",
                "canonical_path",
                "storage_path",
                "canonical_owner",
                "restore_mode",
                "present",
                "bytes",
                "sha256",
                "privacy_class",
                "retention_class",
                "reference_ids",
            }
            and export_entry_schema["properties"]["privacy_class"]["enum"]
            == ["public-metadata", "project-internal"]
            and bool(export_entry_schema.get("allOf"))
            and set(archive_summary_schema["required"])
            == {
                "reference_count",
                "entry_count",
                "total_bytes",
                "retention_classes",
                "predecessors",
                "successors",
                "holds",
                "inventory_sha256",
                "source_deleted",
            }
            and archive_schema["properties"]["reference_ids"]["maxItems"] == 2048
            and archive_schema["properties"]["entries"]["maxItems"] == 2048
            and archive_schema["properties"]["entry_count"]["maximum"] == 2048
            and archive_summary_schema["properties"]["reference_count"]["maximum"]
            == 2048
            and len(portability_plan_schema.get("allOf", [])) == 2
            and len(portability_receipt_schema.get("allOf", [])) == 2
            and "artifact_manifest"
            in portability_receipt_schema["properties"]
            and restore_plan_schema["properties"]["targets"]["maxItems"] == 2048
            and restore_plan_schema["properties"]["exact_diff"]["maxLength"]
            == 1048576
            and restore_backup_schema["properties"]["files"]["maxItems"] == 2048
            and restore_backup_schema["properties"]["files"]["items"]["properties"][
                "bytes"
            ]["maximum"]
            == 8388608,
        )
    )


SCENARIOS = (
    ('retention-policy-contract', ('retention-policy-is-exact-and-privacy-safe',), scenario_retention_policy_contract),
    ('retention-baseline-and-git-bounds', ('state-aware-missing-genesis-does-not-block-export-preflight', 'critical-active-and-live-required-records-are-held', 'critical-active-selection-cannot-create-archive-plan', 'malformed-archive-selection-fails-without-exception', 'Git-provenance-uses-bounded-literal-path-lookup', 'scoped-Git-prefix-enumeration-has-output-and-entry-bounds'), scenario_retention_baseline_and_git_bounds),
    ('retention-traversal-bounds', ('handoff-and-receipt-scans-count-non-JSON-entries', 'recovery-traversal-counts-empty-directories'), scenario_retention_traversal_bounds),
    ('archive-lifecycle-and-provenance', ('critical-history-with-active-successor-is-archive-eligible', 'archive-requires-confirmation-and-preserves-original', 'archive-manifest-summary-and-storage-are-deterministic', 'archive-receipt-reopens-durable-artifact', 'archive-receipt-detects-payload-loss-or-tamper', 'rehash-cannot-redirect-durable-archive-receipt', 'rehash-cannot-forge-archive-git-catalog-provenance'), scenario_archive_lifecycle_and_provenance),
    ('schema-runtime-field-parity', ('W5-schema-runtime-field-parity',), scenario_schema_runtime_field_parity),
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
