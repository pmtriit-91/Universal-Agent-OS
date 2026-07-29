#!/usr/bin/env python3
"""AOS-15 W5 test shard: export."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from copy import deepcopy
from pathlib import Path
from unittest.mock import patch

from agent_os_context_memory import canonical_hash, json_bytes, receipt_hash
from agent_os_continuity_portability import (
    EXPORT_FIELDS,
    ContinuityPortabilityService,
    artifact_entry_id,
)
from test_continuity_portability_support import (
    create_directory_redirect,
    prepare_fixture,
    rehash_export_inventory,
    rehash_manifest,
    remove_directory_redirect,
    write_json,
)

SHARD_ID = 'export'
GROUPS = ('export',)
TIMEOUT_SECONDS = 120

def scenario_export_bundle_integrity_and_adversarial_inputs(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-deterministic-") as temporary:
        root = prepare_fixture(Path(temporary), payload_mode="portable-bytes")
        service = ContinuityPortabilityService(root)
        first = service.build_export_manifest()
        second = service.build_export_manifest()
        destination = Path(temporary) / "bundle"
        planned = service.plan_export(destination)
        no_write_before_apply = not destination.exists()
        denied = service.apply_portability(
            planned["plan"]["plan_id"],
            False,
            expected_operation="export",
        )
        no_write_after_denial = not destination.exists()
        applied = service.apply_portability(
            planned["plan"]["plan_id"],
            True,
            expected_operation="export",
        )
        forged_export_receipt = deepcopy(applied["receipt"])
        forged_export_manifest = forged_export_receipt["artifact_manifest"]
        forged_export_manifest["binding_sha256"] = "0" * 64
        rehash_manifest(forged_export_manifest)
        forged_export_receipt["artifact_id"] = forged_export_manifest["bundle_id"]
        forged_export_receipt["artifact_path"] = (
            f"external-directory/{forged_export_manifest['bundle_id']}"
        )
        forged_export_receipt["manifest_sha256"] = hashlib.sha256(
            json_bytes(forged_export_manifest)
        ).hexdigest()
        forged_export_receipt["binding_sha256"] = "0" * 64
        forged_export_receipt["receipt_id"] = (
            "continuity-portability-"
            + canonical_hash(
                {
                    "plan_id": forged_export_receipt["plan_id"],
                    "operation": "export",
                    "artifact_id": forged_export_receipt["artifact_id"],
                    "applied_at": forged_export_receipt["applied_at"],
                }
            )[:24]
        )
        forged_export_receipt["content_sha256"] = receipt_hash(
            forged_export_receipt
        )
        inspected = service.inspect_bundle(destination)
        by_path = {
            item["canonical_path"]: item
            for item in inspected.get("manifest", {}).get("entries", [])
        }
        crlf_entry = by_path["docs/roadmap.md"]
        binary_entry = by_path["docs/context/current-status.md"]
        cases.extend(
            [
                (
                    "export-manifest-is-byte-deterministic-for-identical-state",
                    first.get("ok") is True
                    and second.get("ok") is True
                    and json_bytes(first["manifest"]) == json_bytes(second["manifest"]),
                ),
                (
                    "export-plan-is-reviewable-and-requires-confirmation",
                    no_write_before_apply
                    and denied.get("reason_codes") == ["WRITE_CONFIRMATION_REQUIRED"]
                    and no_write_after_denial,
                ),
                (
                    "export-publishes-strict-self-verifying-bundle",
                    applied.get("ok") is True
                    and inspected.get("ok") is True
                    and inspected.get("integrity_state") == "valid"
                    and inspected.get("authority_state")
                    == "unverified-until-restore"
                    and set(inspected["manifest"]) == EXPORT_FIELDS,
                ),
                (
                    "external-export-receipt-is-provenance-only",
                    applied["receipt"]["artifact_state"] == "external-unverified"
                    and applied["receipt"]["artifact_path"]
                    == (
                        "external-directory/"
                        f"{applied['receipt']['artifact_id']}"
                    )
                    and applied["receipt"]["artifact_manifest"]
                    == applied["artifact_manifest"]
                    and service.validate_portability_receipt(
                        applied["receipt"]
                    )
                    == [],
                ),
                (
                    "rehash-cannot-forge-export-receipt-contract-provenance",
                    service.validate_portability_receipt(
                        forged_export_receipt
                    )
                    == ["PORTABILITY_RECEIPT_ARTIFACT_UNVERIFIABLE"],
                ),
                (
                    "CRLF-and-binary-payloads-are-preserved-byte-for-byte",
                    (
                        destination / crlf_entry["storage_path"]
                    ).read_bytes()
                    == (root.parent / "docs/roadmap.md").read_bytes()
                    and (
                        destination / binary_entry["storage_path"]
                    ).read_bytes()
                    == (
                        root.parent / "docs/context/current-status.md"
                    ).read_bytes(),
                ),
                (
                    "existing-export-destination-is-never-overwritten",
                    service.plan_export(destination).get("reason_codes")
                    == ["PORTABILITY_DESTINATION_INVALID"],
                ),
            ]
        )


        tampered = Path(temporary) / "tampered"
        shutil.copytree(destination, tampered)
        tampered_manifest = json.loads(
            (tampered / "continuity-export-manifest.json").read_text(encoding="utf-8")
        )
        payload_entry = next(
            item for item in tampered_manifest["entries"] if item["present"]
        )
        (tampered / payload_entry["storage_path"]).write_bytes(b"tampered")
        cases.append(
            (
                "tampered-payload-is-rejected",
                "PORTABILITY_PAYLOAD_TAMPERED"
                in service.inspect_bundle(tampered).get("reason_codes", []),
            )
        )

        extra = Path(temporary) / "extra"
        shutil.copytree(destination, extra)
        (extra / "unexpected.bin").write_bytes(b"extra")
        cases.append(
            (
                "extra-bundle-file-is-rejected",
                "PORTABILITY_BUNDLE_FILE_SET_MISMATCH"
                in service.inspect_bundle(extra).get("reason_codes", []),
            )
        )

        redirect = Path(temporary) / "redirect"
        shutil.copytree(destination, redirect)
        redirect_path = redirect / "continuity-export-manifest.json"
        redirect_manifest = json.loads(redirect_path.read_text(encoding="utf-8"))
        redirect_entry = next(
            item for item in redirect_manifest["entries"] if item["present"]
        )
        redirect_entry["storage_path"] = "files/redirect.bin"
        rehash_manifest(redirect_manifest)
        write_json(redirect_path, redirect_manifest)
        cases.append(
            (
                "rehash-cannot-redirect-storage-path",
                "PORTABILITY_MANIFEST_ENTRY_INVALID"
                in service.inspect_bundle(redirect).get("reason_codes", []),
            )
        )

        traversal = Path(temporary) / "traversal"
        shutil.copytree(destination, traversal)
        traversal_path = traversal / "continuity-export-manifest.json"
        traversal_manifest = json.loads(traversal_path.read_text(encoding="utf-8"))
        traversal_entry = traversal_manifest["entries"][0]
        traversal_entry["canonical_path"] = "../outside"
        traversal_entry["entry_id"] = (
            "continuity-entry-"
            + canonical_hash(
                {
                    "canonical_path": "../outside",
                    "present": traversal_entry["present"],
                    "sha256": traversal_entry["sha256"],
                }
            )[:24]
        )
        traversal_entry["storage_path"] = (
            f"files/{traversal_entry['entry_id']}.bin"
            if traversal_entry["present"]
            else None
        )
        rehash_manifest(traversal_manifest)
        write_json(traversal_path, traversal_manifest)
        cases.append(
            (
                "traversal-path-is-rejected-even-after-rehash",
                "PORTABILITY_MANIFEST_ENTRY_PATH_INVALID"
                in service.inspect_bundle(traversal).get("reason_codes", []),
            )
        )

        for label, unsafe_path in (
            ("Windows-drive", "C:/outside"),
            ("UNC", "//server/share/outside"),
        ):
            unsafe = Path(temporary) / f"unsafe-{label}"
            shutil.copytree(destination, unsafe)
            unsafe_manifest_path = unsafe / "continuity-export-manifest.json"
            unsafe_manifest = json.loads(
                unsafe_manifest_path.read_text(encoding="utf-8")
            )
            unsafe_entry = unsafe_manifest["entries"][0]
            unsafe_entry["canonical_path"] = unsafe_path
            unsafe_entry["entry_id"] = (
                "continuity-entry-"
                + canonical_hash(
                    {
                        "canonical_path": unsafe_path,
                        "present": unsafe_entry["present"],
                        "sha256": unsafe_entry["sha256"],
                    }
                )[:24]
            )
            unsafe_entry["storage_path"] = (
                f"files/{unsafe_entry['entry_id']}.bin"
                if unsafe_entry["present"]
                else None
            )
            rehash_manifest(unsafe_manifest)
            write_json(unsafe_manifest_path, unsafe_manifest)
            cases.append(
                (
                    f"{label}-path-is-rejected-even-after-rehash",
                    "PORTABILITY_MANIFEST_ENTRY_PATH_INVALID"
                    in service.inspect_bundle(unsafe).get("reason_codes", []),
                )
            )

        if hasattr(os, "symlink"):
            symlinked = Path(temporary) / "symlinked"
            shutil.copytree(destination, symlinked)
            (symlinked / "linked").symlink_to(
                symlinked / "continuity-export-manifest.json"
            )
            cases.append(
                (
                    "bundle-symlink-is-rejected",
                    service.inspect_bundle(symlinked).get("reason_codes")
                    == ["PORTABILITY_BUNDLE_SYMLINK"],
                )
            )
            root_symlink = Path(temporary) / "bundle-root-link"
            root_redirected = create_directory_redirect(
                root_symlink,
                destination,
            )
            if root_redirected:
                root_symlink_supported = (
                    service.inspect_bundle(root_symlink).get("reason_codes")
                    == ["PORTABILITY_BUNDLE_ROOT_SYMLINK"]
                )
            else:
                root_symlink_supported = False
            remove_directory_redirect(root_symlink)
            cases.append(
                (
                    "bundle-root-symlink-is-rejected-before-resolve",
                    root_symlink_supported,
                )
            )

        injected = Path(temporary) / "injected"
        shutil.copytree(destination, injected)
        injected_manifest_path = injected / "continuity-export-manifest.json"
        injected_manifest = json.loads(
            injected_manifest_path.read_text(encoding="utf-8")
        )
        injected_payload = b"bundle-controlled content\n"
        injected_digest = hashlib.sha256(injected_payload).hexdigest()
        injected_id = artifact_entry_id(
            "docs/forged-by-bundle.md",
            True,
            injected_digest,
        )
        injected_entry = {
            "entry_id": injected_id,
            "canonical_path": "docs/forged-by-bundle.md",
            "storage_path": f"files/{injected_id}.bin",
            "canonical_owner": "application",
            "restore_mode": "replace",
            "present": True,
            "bytes": len(injected_payload),
            "sha256": injected_digest,
            "privacy_class": "project-internal",
            "retention_class": "advisory",
            "reference_ids": ["forged-self-consistent"],
        }
        injected_manifest["entries"].append(injected_entry)
        (injected / injected_entry["storage_path"]).write_bytes(injected_payload)
        rehash_export_inventory(injected_manifest)
        write_json(injected_manifest_path, injected_manifest)
        injected_result = service.inspect_bundle(injected)
        cases.append(
            (
                "self-consistent-injected-target-is-not-provider-authorized",
                "PORTABILITY_SOURCE_CLOSURE_MISMATCH"
                in injected_result.get("reason_codes", [])
                and not (root.parent / "docs/forged-by-bundle.md").exists(),
            )
        )

        omitted = Path(temporary) / "omitted"
        shutil.copytree(destination, omitted)
        omitted_manifest_path = omitted / "continuity-export-manifest.json"
        omitted_manifest = json.loads(
            omitted_manifest_path.read_text(encoding="utf-8")
        )
        omitted_entry = next(
            item
            for item in omitted_manifest["entries"]
            if item["present"] and item["restore_mode"] == "replace"
        )
        (omitted / omitted_entry["storage_path"]).unlink()
        omitted_manifest["entries"].remove(omitted_entry)
        rehash_export_inventory(omitted_manifest)
        write_json(omitted_manifest_path, omitted_manifest)
        cases.append(
            (
                "self-consistent-provider-omission-is-rejected",
                "PORTABILITY_SOURCE_CLOSURE_MISMATCH"
                in service.inspect_bundle(omitted).get("reason_codes", []),
            )
        )

        forged_catalog = Path(temporary) / "forged-catalog"
        shutil.copytree(destination, forged_catalog)
        forged_catalog_manifest_path = (
            forged_catalog / "continuity-export-manifest.json"
        )
        forged_catalog_manifest = json.loads(
            forged_catalog_manifest_path.read_text(encoding="utf-8")
        )
        catalog_entry = next(
            item
            for item in forged_catalog_manifest["entries"]
            if item["canonical_path"]
            == ".agents/project/context/continuity.json"
        )
        old_storage = forged_catalog / catalog_entry["storage_path"]
        forged_catalog_payload = old_storage.read_bytes() + b" "
        old_storage.unlink()
        catalog_entry["bytes"] = len(forged_catalog_payload)
        catalog_entry["sha256"] = hashlib.sha256(
            forged_catalog_payload
        ).hexdigest()
        catalog_entry["entry_id"] = artifact_entry_id(
            catalog_entry["canonical_path"],
            True,
            catalog_entry["sha256"],
        )
        catalog_entry["storage_path"] = (
            f"files/{catalog_entry['entry_id']}.bin"
        )
        (forged_catalog / catalog_entry["storage_path"]).write_bytes(
            forged_catalog_payload
        )
        forged_catalog_manifest["catalog"]["catalog_sha256"] = (
            catalog_entry["sha256"]
        )
        rehash_export_inventory(forged_catalog_manifest)
        write_json(forged_catalog_manifest_path, forged_catalog_manifest)
        cases.append(
            (
                "self-consistent-forged-catalog-is-rejected",
                bool(
                    {
                        "PORTABILITY_SOURCE_AUTHORITY_MISMATCH",
                        "PORTABILITY_SOURCE_CLOSURE_MISMATCH",
                    }
                    & set(
                        service.inspect_bundle(forged_catalog).get(
                            "reason_codes", []
                        )
                    )
                ),
            )
        )

        missing_verify = Path(temporary) / "missing-verify-only"
        shutil.copytree(destination, missing_verify)
        missing_verify_manifest_path = (
            missing_verify / "continuity-export-manifest.json"
        )
        missing_verify_manifest = json.loads(
            missing_verify_manifest_path.read_text(encoding="utf-8")
        )
        verify_entry = next(
            item
            for item in missing_verify_manifest["entries"]
            if item["present"] and item["restore_mode"] == "verify-only"
        )
        (missing_verify / verify_entry["storage_path"]).unlink()
        missing_verify_manifest["entries"].remove(verify_entry)
        rehash_export_inventory(missing_verify_manifest)
        write_json(missing_verify_manifest_path, missing_verify_manifest)
        cases.append(
            (
                "mandatory-verify-only-provider-entry-cannot-be-omitted",
                "PORTABILITY_SOURCE_CLOSURE_MISMATCH"
                in service.inspect_bundle(missing_verify).get(
                    "reason_codes", []
                ),
            )
        )

        oversized_manifest = Path(temporary) / "oversized-manifest"
        shutil.copytree(destination, oversized_manifest)
        (oversized_manifest / "continuity-export-manifest.json").write_bytes(
            b"x" * (1024 * 1024 + 1)
        )
        cases.append(
            (
                "oversized-manifest-is-rejected-before-unbounded-read",
                service.inspect_bundle(oversized_manifest).get("reason_codes")
                == ["PORTABILITY_MANIFEST_BOUND_EXCEEDED"],
            )
        )


def scenario_export_plan_and_lock_guards(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(prefix="aos15-w5-plan-guards-") as temporary:
        root = prepare_fixture(Path(temporary))
        service = ContinuityPortabilityService(root)
        destination = Path(temporary) / "bundle"
        planned = service.plan_export(destination)
        plan_path = service.plans / f"{planned['plan']['plan_id']}.json"
        tampered_plan = json.loads(plan_path.read_text(encoding="utf-8"))
        tampered_plan["destination"] = str(Path(temporary) / "redirected")
        tampered_plan["content_sha256"] = receipt_hash(tampered_plan)
        write_json(plan_path, tampered_plan)
        rejected = service.apply_portability(
            planned["plan"]["plan_id"],
            True,
            expected_operation="export",
        )
        cases.append(
            (
                "rehash-cannot-retarget-confirmed-export-plan",
                rejected.get("reason_codes") == ["PORTABILITY_PLAN_INVALID"]
                and not destination.exists()
                and not (Path(temporary) / "redirected").exists(),
            )
        )

        oversized_destination = Path(temporary) / "oversized-plan-bundle"
        oversized_plan = service.plan_export(oversized_destination)
        oversized_plan_path = (
            service.plans / f"{oversized_plan['plan']['plan_id']}.json"
        )
        oversized_plan_path.write_bytes(b"x" * (2 * 1024 * 1024 + 1))
        oversized_plan_result = service.apply_portability(
            oversized_plan["plan"]["plan_id"],
            True,
            expected_operation="export",
        )
        cases.append(
            (
                "oversized-plan-is-rejected-before-unbounded-read",
                oversized_plan_result.get("reason_codes")
                == ["PORTABILITY_PLAN_NOT_FOUND_OR_TAMPERED"]
                and not oversized_destination.exists(),
            )
        )

        fresh = service.plan_export(destination)
        locks, lock_error = service.acquire_domain_locks()
        try:
            busy = service.apply_portability(
                fresh["plan"]["plan_id"],
                True,
                expected_operation="export",
            )
        finally:
            if locks is not None:
                service.release_domain_locks(locks)
        cases.append(
            (
                "shared-portability-lock-rejects-concurrent-domain-apply",
                lock_error is None
                and busy.get("reason_codes") == ["PORTABILITY_TRANSACTION_BUSY"]
                and not destination.exists(),
            )
        )

        approved = Path(temporary) / "approved"
        redirected_parent = Path(temporary) / "redirected-parent"
        approved.mkdir()
        redirected_parent.mkdir()
        redirected_destination = approved / "bundle"
        symlink_plan = service.plan_export(redirected_destination)
        approved.rmdir()
        approved_redirected = create_directory_redirect(
            approved,
            redirected_parent,
        )
        if approved_redirected:
            symlink_result = service.apply_portability(
                symlink_plan["plan"]["plan_id"],
                True,
                expected_operation="export",
            )
            destination_symlink_guarded = (
                symlink_result.get("reason_codes")
                == ["PORTABILITY_DESTINATION_DRIFT"]
                and not (redirected_parent / "bundle").exists()
            )
        else:
            destination_symlink_guarded = False
        remove_directory_redirect(approved)
        cases.append(
            (
                "export-parent-symlink-drift-is-rejected-before-publish",
                destination_symlink_guarded,
            )
        )

        (root / "project/context/hot.json").unlink()
        missing = service.build_export_manifest()
        cases.append(
            (
                "missing-context-transitive-source-blocks-export",
                not missing.get("ok")
                and "PORTABILITY_CONTEXT_NOT_FRESH"
                in missing.get("reason_codes", []),
            )
        )


def scenario_export_and_archive_cleanup_recovery(cases: list[tuple[str, bool]]) -> None:
    with tempfile.TemporaryDirectory(
        prefix="aos15-w5-portability-cleanup-"
    ) as temporary:
        root = prepare_fixture(Path(temporary), historical=True)
        service = ContinuityPortabilityService(root)
        export_destination = Path(temporary) / "failed-export"
        export_plan = service.plan_export(export_destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            export_failure = service.apply_portability(
                export_plan["plan"]["plan_id"],
                True,
                expected_operation="export",
                test_fail_stage="after-receipt",
            )
        cleanup_failure_destination = Path(temporary) / "cleanup-failed-export"
        cleanup_failure_plan = service.plan_export(cleanup_failure_destination)
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            export_cleanup_failure = service.apply_portability(
                cleanup_failure_plan["plan"]["plan_id"],
                True,
                expected_operation="export",
                test_fail_stage="after-receipt",
                test_fail_receipt_cleanup=True,
            )
        receipt_root = root / "project/context/continuity-portability-receipts"
        orphan_receipts = [
            json.loads(path.read_text(encoding="utf-8"))
            for path in receipt_root.glob("*.json")
        ]
        export_orphan = next(
            (
                receipt
                for receipt in orphan_receipts
                if receipt.get("plan_id")
                == cleanup_failure_plan["plan"]["plan_id"]
            ),
            None,
        )
        export_cleanup_listing = service.list_receipts()
        export_failed_plan = json.loads(
            (
                service.plans
                / f"{cleanup_failure_plan['plan']['plan_id']}.json"
            ).read_text(encoding="utf-8")
        )
        archive_plan = service.plan_archive(["roadmap-history"])
        with patch.dict(
            os.environ, {"AGENT_OS_TEST_MODE": "1"}, clear=False
        ):
            archive_failure = service.apply_portability(
                archive_plan["plan"]["plan_id"],
                True,
                expected_operation="archive",
                test_fail_stage="after-receipt",
                test_fail_artifact_cleanup=True,
            )
        archive_destination = root / archive_plan["plan"]["destination"]
        cases.extend(
            [
                (
                    "post-publish-failure-removes-false-receipt-and-artifact",
                    export_failure.get("reason_codes")
                    == ["PORTABILITY_APPLY_FAILED_ROLLED_BACK"]
                    and export_failure.get("rollback_verified") is True
                    and export_failure.get("false_receipt_removed") is True
                    and export_failure.get("artifact_removed") is True
                    and not export_destination.exists(),
                ),
                (
                    "export-receipt-cleanup-failure-leaves-only-invalid-provisional-receipt",
                    export_cleanup_failure.get("reason_codes")
                    == ["PORTABILITY_APPLY_ROLLBACK_INCOMPLETE"]
                    and export_cleanup_failure.get("rollback_verified") is False
                    and export_cleanup_failure.get("false_receipt_removed") is False
                    and export_cleanup_failure.get("artifact_removed") is True
                    and not cleanup_failure_destination.exists()
                    and export_orphan is not None
                    and export_orphan.get("status") == "prepared"
                    and export_orphan.get("content_sha256")
                    == receipt_hash(export_orphan)
                    and service.validate_portability_receipt(export_orphan)
                    == ["PORTABILITY_RECEIPT_INVALID"]
                    and not any(
                        receipt.get("plan_id")
                        == cleanup_failure_plan["plan"]["plan_id"]
                        for receipt in export_cleanup_listing.get("receipts", [])
                    )
                    and any(
                        error.get("code") == "PORTABILITY_RECEIPT_INVALID"
                        for error in export_cleanup_listing.get("errors", [])
                    )
                    and export_failed_plan.get("status") == "failed"
                    and export_failed_plan.get("content_sha256")
                    == receipt_hash(export_failed_plan),
                ),
                (
                    "artifact-cleanup-failure-is-distinct-and-not-overclaimed",
                    archive_failure.get("reason_codes")
                    == ["PORTABILITY_APPLY_ROLLBACK_INCOMPLETE"]
                    and archive_failure.get("rollback_verified") is False
                    and archive_failure.get("false_receipt_removed") is True
                    and archive_failure.get("artifact_removed") is False
                    and archive_destination.is_dir(),
                ),
            ]
        )


def scenario_privacy_payload_fixtures(cases: list[tuple[str, bool]]) -> None:
    for mode, expected_code in (
        ("secret", "PORTABILITY_SECRET_DETECTED"),
        ("reasoning", "PORTABILITY_FORBIDDEN_TEXT_PAYLOAD"),
        ("raw-field", "PORTABILITY_FORBIDDEN_TEXT_PAYLOAD"),
    ):
        with tempfile.TemporaryDirectory(
            prefix=f"aos15-w5-privacy-{mode}-"
        ) as temporary:
            root = prepare_fixture(Path(temporary), payload_mode=mode)
            built = ContinuityPortabilityService(root).build_export_manifest()
            cases.append(
                (
                    f"{mode}-payload-is-blocked-before-export-plan",
                    not built.get("ok")
                    and expected_code in built.get("reason_codes", []),
                )
            )


def scenario_privacy_signature_matrix(cases: list[tuple[str, bool]]) -> None:
    privacy_matrix = (
        (b"password=hunter2\n", "notes.md", "PORTABILITY_SECRET_DETECTED"),
        (b"api_key: supersecret\n", "notes.yaml", "PORTABILITY_SECRET_DETECTED"),
        (
            b"access_token=abcdef0123456789\n",
            "notes.txt",
            "PORTABILITY_SECRET_DETECTED",
        ),
        (
            b'{"prompt":"private prompt"}\n',
            "record.json",
            "PORTABILITY_FORBIDDEN_STRUCTURED_PAYLOAD",
        ),
        (
            b'{"reasoning":"private trace"}\n',
            "record.json",
            "PORTABILITY_FORBIDDEN_STRUCTURED_PAYLOAD",
        ),
        (
            b"prompt: private prompt\n",
            "notes.md",
            "PORTABILITY_FORBIDDEN_TEXT_PAYLOAD",
        ),
        (
            b"reasoning: private trace\n",
            "notes.md",
            "PORTABILITY_FORBIDDEN_TEXT_PAYLOAD",
        ),
        (
            b"\x00password=hunter2\xff",
            "opaque.bin",
            "PORTABILITY_SECRET_DETECTED",
        ),
        (
            b"\x00prompt: private prompt\xff",
            "opaque.bin",
            "PORTABILITY_FORBIDDEN_TEXT_PAYLOAD",
        ),
    )

    cases.append(
        (
            "privacy-scanner-blocks-supported-secret-prompt-and-reasoning-signatures",
            all(
                ContinuityPortabilityService.privacy_error(payload, path)
                == expected
                for payload, path, expected in privacy_matrix
            ),
        )
    )


SCENARIOS = (
    ('export-bundle-integrity-and-adversarial-inputs', ('export-manifest-is-byte-deterministic-for-identical-state', 'export-plan-is-reviewable-and-requires-confirmation', 'export-publishes-strict-self-verifying-bundle', 'external-export-receipt-is-provenance-only', 'rehash-cannot-forge-export-receipt-contract-provenance', 'CRLF-and-binary-payloads-are-preserved-byte-for-byte', 'existing-export-destination-is-never-overwritten', 'tampered-payload-is-rejected', 'extra-bundle-file-is-rejected', 'rehash-cannot-redirect-storage-path', 'traversal-path-is-rejected-even-after-rehash', 'Windows-drive-path-is-rejected-even-after-rehash', 'UNC-path-is-rejected-even-after-rehash', 'bundle-symlink-is-rejected', 'bundle-root-symlink-is-rejected-before-resolve', 'self-consistent-injected-target-is-not-provider-authorized', 'self-consistent-provider-omission-is-rejected', 'self-consistent-forged-catalog-is-rejected', 'mandatory-verify-only-provider-entry-cannot-be-omitted', 'oversized-manifest-is-rejected-before-unbounded-read'), scenario_export_bundle_integrity_and_adversarial_inputs),
    ('export-plan-and-lock-guards', ('rehash-cannot-retarget-confirmed-export-plan', 'oversized-plan-is-rejected-before-unbounded-read', 'shared-portability-lock-rejects-concurrent-domain-apply', 'export-parent-symlink-drift-is-rejected-before-publish', 'missing-context-transitive-source-blocks-export'), scenario_export_plan_and_lock_guards),
    ('export-and-archive-cleanup-recovery', ('post-publish-failure-removes-false-receipt-and-artifact', 'export-receipt-cleanup-failure-leaves-only-invalid-provisional-receipt', 'artifact-cleanup-failure-is-distinct-and-not-overclaimed'), scenario_export_and_archive_cleanup_recovery),
    ('privacy-payload-fixtures', ('secret-payload-is-blocked-before-export-plan', 'reasoning-payload-is-blocked-before-export-plan', 'raw-field-payload-is-blocked-before-export-plan'), scenario_privacy_payload_fixtures),
    ('privacy-signature-matrix', ('privacy-scanner-blocks-supported-secret-prompt-and-reasoning-signatures',), scenario_privacy_signature_matrix),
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
