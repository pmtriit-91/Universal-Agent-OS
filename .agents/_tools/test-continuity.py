#!/usr/bin/env python3
"""Executable AOS-15 W3 adversarial fixtures for the read-only continuity doctor."""

from __future__ import annotations

import hashlib
import json
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any

from agent_os_continuity import (
    CATALOG_FIELDS,
    CORE_REGISTRY_REL,
    DEPENDENCY_FIELDS,
    PROFILE_REGISTRY_REL,
    REFERENCE_FIELDS,
    SOURCE_FIELDS,
    doctor,
    sha256_file,
)
from agent_os_continuity import ROOT as SOURCE_ROOT
from continuity_core.test_support import (
    PROJECT_ID,
    commit_all,
    derive,
    file_snapshot,
    git,
    has_code,
    make_fixture,
    reference,
    source,
    write_json,
)


def main() -> None:
    cases: list[tuple[str, bool]] = []
    baseline = derive()
    cases.append(
        (
            "baseline-complete-with-state-aware-genesis-missing",
            baseline.get("topology_state") == "complete"
            and baseline.get("authority_state") == "partial"
            and baseline.get("ok") is True,
        )
    )
    schema = json.loads(
        (SOURCE_ROOT / "core/contracts/continuity-catalog.schema.json").read_text(encoding="utf-8")
    )
    cases.append(
        (
            "schema-runtime-field-parity",
            set(schema["required"]) == CATALOG_FIELDS
            and set(schema["$defs"]["durableReference"]["required"]) == REFERENCE_FIELDS
            and set(schema["$defs"]["sourceReference"]["required"]) == SOURCE_FIELDS
            and set(schema["$defs"]["dependency"]["required"]) == DEPENDENCY_FIELDS,
        )
    )
    template = json.loads(
        (SOURCE_ROOT / "project-template/context/continuity.json").read_text(encoding="utf-8")
    )
    cases.append(
        (
            "template-core-contract-hash-parity",
            template["record_type_registry"]["registry_sha256"]
            == sha256_file(SOURCE_ROOT / CORE_REGISTRY_REL)
            and template["recovery_profile"]["profile_sha256"]
            == sha256_file(SOURCE_ROOT / PROFILE_REGISTRY_REL),
        )
    )
    with tempfile.TemporaryDirectory(prefix="agent-os-continuity-read-only-") as temporary:
        read_only_root, _ = make_fixture(Path(temporary))
        before = file_snapshot(read_only_root.parent)
        read_only_result = doctor(read_only_root)
        after = file_snapshot(read_only_root.parent)
        cases.append(
            (
                "doctor-is-byte-preserving-read-only",
                read_only_result.get("ok") is True and before == after,
            )
        )

    def duplicate_reference_id(root: Path, catalog: dict[str, Any]) -> None:
        duplicate = deepcopy(reference(catalog, "roadmap"))
        duplicate["record_id"] = "other-roadmap"
        catalog["references"].append(duplicate)

    cases.append(("C01-duplicate-reference-id", has_code(derive(duplicate_reference_id), "CONTINUITY_REFERENCE_ID_DUPLICATE")))

    def wrong_project(root: Path, catalog: dict[str, Any]) -> None:
        catalog["project_id"] = "other-project"

    cases.append(("C02-wrong-project", derive(wrong_project).get("topology_state") == "contaminated"))

    unsafe_paths = (
        "/absolute/roadmap.md",
        "../roadmap.md",
        "C:\\roadmap.md",
        "\\\\server\\share\\roadmap.md",
    )
    for index, unsafe in enumerate(unsafe_paths, start=1):
        def unsafe_path(root: Path, catalog: dict[str, Any], value: str = unsafe) -> None:
            reference(catalog, "roadmap")["source"]["path"] = value

        cases.append((f"C03-unsafe-path-{index}", derive(unsafe_path).get("topology_state") == "contaminated"))

    def symlink_escape(root: Path, catalog: dict[str, Any]) -> None:
        outside = root.parent.parent / "outside-continuity"
        outside.mkdir()
        outside.joinpath("roadmap.md").write_text("# Outside\n", encoding="utf-8")
        link = root.parent / "docs/escape.md"
        link.unlink(missing_ok=True)
        link.symlink_to(outside / "roadmap.md")
        reference(catalog, "roadmap")["source"]["path"] = "docs/escape.md"

    cases.append(("C03-symlink-path", derive(symlink_escape).get("topology_state") == "contaminated"))

    def missing_required(root: Path, catalog: dict[str, Any]) -> None:
        (root.parent / "docs/roadmap.md").unlink()

    cases.append(("C04-missing-required", derive(missing_required).get("topology_state") == "incomplete"))
    cases.append(("C05-state-aware-missing", baseline.get("authority_state") == "partial"))

    def payload_in_catalog(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "genesis")["value"] = {"problem": "forbidden"}

    cases.append(("C06-state-aware-payload", has_code(derive(payload_in_catalog), "CONTINUITY_CATALOG_FORBIDDEN_PAYLOAD")))

    def state_aware_source_appeared(root: Path, catalog: dict[str, Any]) -> None:
        write_json(root / "project/genesis.json", {"schema_version": 1, "project_id": PROJECT_ID})

    cases.append(("C07-null-hash-source-appeared", has_code(derive(state_aware_source_appeared), "CONTINUITY_STATE_AWARE_SOURCE_APPEARED")))

    def source_drift(root: Path, catalog: dict[str, Any]) -> None:
        (root.parent / "docs/roadmap.md").write_text("# Drifted roadmap\n", encoding="utf-8")

    cases.append(("C08-source-drift", has_code(derive(source_drift), "CONTINUITY_SOURCE_DRIFT")))

    def revision_drift(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "release")["record_revision"] = "9.2.0"

    cases.append(
        (
            "C08-record-revision-drift",
            has_code(derive(revision_drift), "CONTINUITY_RECORD_REVISION_MISMATCH"),
        )
    )

    def unknown_type(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "roadmap")["record_type"] = "unknown-record"

    cases.append(("C09-unknown-record-type", has_code(derive(unknown_type), "CONTINUITY_RECORD_TYPE_UNSUPPORTED")))

    def future_generation(root: Path, catalog: dict[str, Any]) -> None:
        catalog["schema_version"] = 99
        catalog["future_field"] = {"preserve": True}

    future = derive(future_generation)
    cases.append(
        (
            "C10-future-generation-preserved",
            future.get("state") == "UNSUPPORTED"
            and isinstance(future.get("preserved_catalog_sha256"), str),
        )
    )

    def dangling_dependency(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "roadmap")["dependencies"].append(
            {"relation": "requires", "target_reference_id": "missing-reference"}
        )

    cases.append(("C11-dangling-dependency", derive(dangling_dependency).get("topology_state") == "incomplete"))

    def dependency_cycle(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "roadmap")["dependencies"].append(
            {"relation": "requires", "target_reference_id": "current-status"}
        )
        reference(catalog, "current-status")["dependencies"].append(
            {"relation": "requires", "target_reference_id": "roadmap"}
        )

    cases.append(("C12-dependency-cycle", has_code(derive(dependency_cycle), "CONTINUITY_DEPENDENCY_CYCLE")))

    def cross_type_supersession(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "roadmap")["supersedes"].append("current-status")

    cases.append(("C13-cross-type-supersession", has_code(derive(cross_type_supersession), "CONTINUITY_SUPERSESSION_CROSS_TYPE")))

    def duplicate_successor(root: Path, catalog: dict[str, Any]) -> None:
        predecessor = deepcopy(reference(catalog, "roadmap"))
        predecessor["reference_id"] = "roadmap-old"
        predecessor["record_id"] = "roadmap-old"
        predecessor["lifecycle"] = "superseded"
        predecessor["requirement"] = "advisory"
        predecessor["retention_class"] = "critical-history"
        first = reference(catalog, "roadmap")
        first["supersedes"] = ["roadmap-old"]
        second = deepcopy(first)
        second["reference_id"] = "roadmap-successor-two"
        second["record_id"] = "roadmap-successor-two"
        catalog["references"].extend([predecessor, second])

    duplicate_successor_result = derive(duplicate_successor)
    cases.append(
        (
            "C14-duplicate-active-successor",
            has_code(duplicate_successor_result, "CONTINUITY_ACTIVE_SUCCESSOR_CONFLICT")
            and any(
                item.get("readiness") == "conflicting"
                for item in duplicate_successor_result.get("references", [])
                if item.get("reference_id") in {"roadmap", "roadmap-successor-two"}
            ),
        )
    )

    def archived_required(root: Path, catalog: dict[str, Any]) -> None:
        reference(catalog, "roadmap")["lifecycle"] = "archived"

    cases.append(("C15-required-reference-archived", derive(archived_required).get("topology_state") == "incomplete"))

    def invalid_handoff(root: Path, catalog: dict[str, Any]) -> None:
        project = root.parent
        commit = git(project, "rev-parse", "HEAD")
        path = "evidence/not-a-handoff.json"
        catalog["references"].append(
            source(
                "handoff",
                "handoff-receipt",
                "current-handoff",
                "handoff-fixture",
                path,
                hashlib.sha256(project.joinpath(path).read_bytes()).hexdigest(),
                commit,
                "handoff-receipt",
                2,
                revision=2,
                requirement="required",
                load_policy="just-in-time",
                provider="handoff-receipt-validator",
            )
        )

    invalid_handoff_result = derive(invalid_handoff)
    cases.append(("C16-invalid-handoff", has_code(invalid_handoff_result, "CONTINUITY_HANDOFF_INVALID_OR_TAMPERED")))
    cases.append(("C17-completion-verification-missing", has_code(invalid_handoff_result, "CONTINUITY_COMPLETION_VERIFICATION_MISSING")))

    def forbidden_secret(root: Path, catalog: dict[str, Any]) -> None:
        catalog["token"] = "secret=do-not-store"

    cases.append(("C18-forbidden-secret", has_code(derive(forbidden_secret), "CONTINUITY_CATALOG_FORBIDDEN_PAYLOAD")))

    def catalog_budget(root: Path, catalog: dict[str, Any]) -> None:
        profile_path = root / PROFILE_REGISTRY_REL
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
        profile["profiles"][0]["catalog_max_bytes"] = 4096
        write_json(profile_path, profile)
        catalog["recovery_profile"]["profile_sha256"] = sha256_file(profile_path)

    cases.append(("C19-catalog-budget", has_code(derive(catalog_budget), "CONTINUITY_CATALOG_BUDGET_EXCEEDED")))

    def projection_budget(root: Path, catalog: dict[str, Any]) -> None:
        profile_path = root / PROFILE_REGISTRY_REL
        profile = json.loads(profile_path.read_text(encoding="utf-8"))
        profile["profiles"][0]["projection_max_bytes"] = 512
        write_json(profile_path, profile)
        catalog["recovery_profile"]["profile_sha256"] = sha256_file(profile_path)

    cases.append(
        (
            "C19-projection-budget",
            has_code(derive(projection_budget), "CONTINUITY_PROJECTION_BUDGET_EXCEEDED"),
        )
    )

    def materialize_genesis(root: Path, catalog: dict[str, Any]) -> None:
        document = {
            "schema_version": 1,
            "project_id": PROJECT_ID,
            "document_id": "genesis-fixture-project",
            "revision": 1,
        }
        write_json(root / "project/genesis.json", document)
        commit = commit_all(root.parent, "fixture genesis")
        item = reference(catalog, "genesis")
        item["source"]["sha256"] = hashlib.sha256((root / "project/genesis.json").read_bytes()).hexdigest()
        item["source"]["git_commit"] = commit
        item["record_revision"] = 1

    independent = derive(materialize_genesis, genesis_state="confirmed", context_state="STALE")
    readiness = {item["reference_id"]: item["readiness"] for item in independent.get("references", [])}
    cases.append(
        (
            "C24-independent-provider-lifecycles",
            readiness.get("genesis") == "available" and readiness.get("context") == "stale",
        )
    )
    conflicting = derive(materialize_genesis, genesis_state="conflicting")
    conflicting_readiness = {
        item["reference_id"]: item["readiness"]
        for item in conflicting.get("references", [])
    }
    cases.append(
        (
            "C25-complete-topology-provider-conflicting",
            conflicting.get("topology_state") == "complete"
            and conflicting_readiness.get("genesis") == "conflicting",
        )
    )

    def registry_drift(root: Path, catalog: dict[str, Any]) -> None:
        path = root / CORE_REGISTRY_REL
        document = json.loads(path.read_text(encoding="utf-8"))
        document["registry_version"] = 2
        write_json(path, document)

    cases.append(("C27-registry-hash-drift", has_code(derive(registry_drift), "CONTINUITY_CORE_REGISTRY_DRIFT")))

    def extension_override(root: Path, catalog: dict[str, Any]) -> None:
        extension = json.loads((root / CORE_REGISTRY_REL).read_text(encoding="utf-8"))
        extension["registry_id"] = f"project.{PROJECT_ID}.types"
        extension["types"] = [deepcopy(extension["types"][4])]
        extension_path = root / "project/context/continuity-record-types.json"
        write_json(extension_path, extension)
        catalog["project_record_type_registry"] = {
            "path": ".agents/project/context/continuity-record-types.json",
            "registry_id": extension["registry_id"],
            "registry_version": extension["registry_version"],
            "registry_sha256": sha256_file(extension_path),
        }

    cases.append(("C28-extension-core-override", has_code(derive(extension_override), "CONTINUITY_EXTENSION_OVERRIDES_CORE")))

    def duplicate_identity(root: Path, catalog: dict[str, Any]) -> None:
        duplicate = deepcopy(reference(catalog, "roadmap"))
        duplicate["reference_id"] = "roadmap-duplicate-identity"
        catalog["references"].append(duplicate)

    duplicate_identity_result = derive(duplicate_identity)
    cases.append(
        (
            "C29-duplicate-identity-cardinality",
            has_code(duplicate_identity_result, "CONTINUITY_RECORD_IDENTITY_DUPLICATE")
            and has_code(duplicate_identity_result, "CONTINUITY_PROFILE_CARDINALITY_EXCEEDED"),
        )
    )

    def invalid_task_ledger(root: Path, catalog: dict[str, Any]) -> None:
        task_path = root / "project/context/active-tasks.json"
        write_json(
            task_path,
            {
                "schema_version": 1,
                "project_id": PROJECT_ID,
                "tasks": [{"id": "bad-task"}],
            },
        )
        commit = commit_all(root.parent, "invalid task ledger fixture")
        task_reference = reference(catalog, "tasks")
        task_reference["source"]["sha256"] = hashlib.sha256(task_path.read_bytes()).hexdigest()
        task_reference["source"]["git_commit"] = commit

    cases.append(
        (
            "provider-invalid-task-ledger-fails-closed",
            has_code(derive(invalid_task_ledger), "CONTINUITY_TASK_LEDGER_INVALID"),
        )
    )

    def missing_core_registry(root: Path, catalog: dict[str, Any]) -> None:
        (root / CORE_REGISTRY_REL).unlink()

    cases.append(
        (
            "missing-core-contract-returns-structured-error",
            has_code(derive(missing_core_registry), "CONTINUITY_CORE_CONTRACT_UNREADABLE"),
        )
    )

    failed = [case_id for case_id, passed in cases if not passed]
    output = {
        "ok": not failed,
        "executable_cases": len(cases),
        "non_executable_cases": 0,
        "cases": [{"id": case_id, "passed": passed} for case_id, passed in cases],
        "failed": failed,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
