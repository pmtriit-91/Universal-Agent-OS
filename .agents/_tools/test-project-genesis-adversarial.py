#!/usr/bin/env python3
"""AOS-14 W5 adversarial Project Genesis and release-selection fixtures."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from pathlib import Path
from typing import Any

from agent_os_genesis import BINDING_REF, sha256_file
from agent_os_genesis_transactions import GenesisService
from agent_os_lifecycle import collect_release_entries, expected_adapter_digests
from project_genesis.adversarial_support import (
    fixture,
    reissue,
    run_lifecycle_case,
    write_json,
)

ROOT = Path(__file__).resolve().parents[1]
CORPUS = ROOT / "evals" / "project-genesis-adversarial.json"
STAMP = "2026-07-23T00:00:00Z"


def git(project: Path, *arguments: str) -> None:
    process = subprocess.run(
        ["git", *arguments],
        cwd=project,
        capture_output=True,
        text=True,
        timeout=20,
        check=False,
    )
    if process.returncode != 0:
        raise RuntimeError(process.stderr)


def install_verified_binding(root: Path, project_id: str) -> None:
    binding = {
        "schema_version": 1,
        "project_id": project_id,
        "repository": {"kind": "git", "root_markers": ["README.md"], "remote_aliases": []},
        "commands": [],
        "context_entrypoints": [],
        "created_at": STAMP,
        "last_verified_at": STAMP,
        "last_verified_commit": None,
    }
    write_json(root / "project/project-binding.json", binding)
    write_json(
        root / "project/adapter-fingerprint.json",
        {
            "schema_version": 1,
            "project_id": project_id,
            "binding_schema_version": 1,
            "algorithm": "sha256",
            "digests": expected_adapter_digests(binding),
            "verified_at": STAMP,
            "verified_commit": None,
        },
    )


def transaction_fixture(base: Path, project_id: str) -> tuple[Path, GenesisService]:
    project = base / project_id
    root = project / ".agents"
    root.joinpath("project").mkdir(parents=True)
    project.joinpath("README.md").write_text("# Genesis transaction fixture\n", encoding="utf-8")
    install_verified_binding(root, project_id)
    write_json(root / "_manifest/base-release-manifest.json", {"schema_version": 1, "entries": []})
    template = json.loads((ROOT / "project-template/genesis.json").read_text(encoding="utf-8"))
    write_json(root / "project-template/genesis.json", template)
    git(project, "init", "-q")
    git(project, "config", "user.email", "fixture@example.invalid")
    git(project, "config", "user.name", "Genesis Fixture")
    git(project, "add", ".")
    git(project, "commit", "-qm", "fixture baseline")
    return root, GenesisService(root)


def run_transaction_case(case: dict[str, Any]) -> bool:
    with tempfile.TemporaryDirectory(prefix="agent-os-genesis-transaction-") as temporary:
        identifier = case["id"]
        migration_cases = {
            "migration-apply-is-not-confirmation",
            "migration-plan-stale",
            "migration-partial-write",
            "projection-nonconfirmed-disclosure",
            "initializer-materializes-binding",
        }
        if identifier in migration_cases:
            root, service = transaction_fixture(Path(temporary), "transaction-fixture")
            plan_result = service.plan_migration()
            if not plan_result.get("ok"):
                return False
            plan = plan_result["plan"]
            if identifier == "initializer-materializes-binding":
                template = json.loads((root / "project-template/genesis.json").read_text(encoding="utf-8"))
                after = plan["after_document"]
                return (
                    case["expected_reason"] in plan_result.get("reason_codes", [])
                    and after["project_id"] == "transaction-fixture"
                    and after["document_id"] == "genesis-transaction-fixture"
                    and after["claims"]["identity"][0]["evidence"][0]["ref"] == BINDING_REF
                    and after != template
                    and plan["template"]["bytes_copied"] is False
                )
            if identifier == "migration-plan-stale":
                binding = json.loads((root / "project/project-binding.json").read_text(encoding="utf-8"))
                binding["last_verified_at"] = "2026-07-23T00:00:01Z"
                write_json(root / "project/project-binding.json", binding)
                result = service.apply_migration(plan["plan_id"], True)
                return (
                    not result.get("ok")
                    and case["expected_reason"] in result.get("reason_codes", [])
                    and not (root / "project/genesis.json").exists()
                )
            if identifier == "migration-partial-write":
                previous = os.environ.get("AGENT_OS_TEST_MODE")
                os.environ["AGENT_OS_TEST_MODE"] = "1"
                try:
                    result = service.apply_migration(plan["plan_id"], True, test_fail_after_write=True)
                finally:
                    if previous is None:
                        os.environ.pop("AGENT_OS_TEST_MODE", None)
                    else:
                        os.environ["AGENT_OS_TEST_MODE"] = previous
                return (
                    not result.get("ok")
                    and case["expected_reason"] in result.get("reason_codes", [])
                    and result.get("receipt", {}).get("rollback_verified") is True
                    and not (root / "project/genesis.json").exists()
                    and not (root / "project/genesis-projection.json").exists()
                )
            result = service.apply_migration(plan["plan_id"], True)
            if not result.get("ok"):
                return False
            if identifier == "migration-apply-is-not-confirmation":
                document = json.loads((root / "project/genesis.json").read_text(encoding="utf-8"))
                authorities = {
                    claim["authority"]
                    for history in document["claims"].values()
                    for claim in history
                }
                return (
                    case["expected_reason"] in result.get("reason_codes", [])
                    and result.get("health", {}).get("state") == "draft"
                    and result.get("receipt", {}).get("semantic_confirmation_performed") is False
                    and "user-confirmed" not in authorities
                    and not (root / "project/genesis-confirmations").exists()
                )
            projection = json.loads((root / "project/genesis-projection.json").read_text(encoding="utf-8"))
            status = service.projection_status()
            return (
                case["expected_reason"] in status.get("reason_codes", [])
                and status.get("projection_valid") is True
                and status.get("nonconfirmed_claims_disclosed") is False
                and projection.get("claims") == {}
            )
        if identifier == "projection-source-drift":
            root, document = fixture(Path(temporary))
            install_verified_binding(root, document["project_id"])
            document["claims"]["identity"][0]["evidence"][0]["sha256"] = sha256_file(
                root / "project/project-binding.json"
            )
            reissue(root, document)
            write_json(root / "project/genesis.json", document)
            project = root.parent
            git(project, "init", "-q")
            git(project, "config", "core.autocrlf", "false")
            git(project, "config", "user.email", "fixture@example.invalid")
            git(project, "config", "user.name", "Genesis Fixture")
            git(project, "add", ".")
            git(project, "commit", "-qm", "confirmed Genesis baseline")
            service = GenesisService(root)
            projection_plan = service.plan_projection()
            if not projection_plan.get("ok"):
                return False
            projection_apply = service.apply_projection(projection_plan["plan"]["plan_id"], True)
            if not projection_apply.get("ok"):
                return False
            document["revision"] += 1
            reissue(root, document)
            write_json(root / "project/genesis.json", document)
            status = service.projection_status()
            return (
                not status.get("ok")
                and case["expected_reason"] in status.get("reason_codes", [])
                and status.get("claims") == {}
            )
        return False


def release_selection_cases() -> list[dict[str, Any]]:
    with tempfile.TemporaryDirectory(prefix="agent-os-genesis-purity-") as temporary:
        root = Path(temporary) / ".agents"
        policy = json.loads((ROOT / "core/contracts/ownership-policy.json").read_text(encoding="utf-8"))
        write_json(root / "core/contracts/ownership-policy.json", policy)
        write_json(root / "project/genesis.json", {"project_id": "consumer-private-project", "private_marker": "consumer-only-genesis"})
        write_json(
            root / "project/genesis-confirmations/confirm-private.json",
            {"receipt_id": "confirm-private", "private_marker": "consumer-only-confirmation"},
        )
        write_json(root / "project-template/genesis.json", {"project_id": "unbound-consumer", "claims": {}})
        entries, unclassified = collect_release_entries(root)
        selected_content = b"".join(
            (root / relative).read_bytes()
            for relative, entry in entries.items()
            if entry.get("type") == "file"
        )
        return [
            {
                "id": "actual-genesis-excluded",
                "passed": "project/genesis.json" not in entries and not unclassified,
            },
            {
                "id": "actual-confirmation-ledger-excluded",
                "passed": "project/genesis-confirmations/confirm-private.json" not in entries and not unclassified,
            },
            {
                "id": "unbound-template-release-owned-without-private-bytes",
                "passed": (
                    "project-template/genesis.json" in entries
                    and entries["project-template/genesis.json"].get("type") == "file"
                    and b"consumer-only-genesis" not in selected_content
                    and b"consumer-only-confirmation" not in selected_content
                ),
            },
        ]


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    cases = corpus.get("cases", []) if isinstance(corpus, dict) else []
    identifiers = [case.get("id") for case in cases if isinstance(case, dict)]
    corpus_ok = bool(corpus.get("schema_version") == 1 and cases and len(identifiers) == len(set(identifiers)))
    results: list[dict[str, Any]] = []
    for case in cases:
        if case.get("executable"):
            passed = (
                run_lifecycle_case(case)
                if case.get("kind") == "lifecycle"
                else run_transaction_case(case)
            )
            results.append({"id": case.get("id"), "kind": case.get("kind"), "executable": True, "passed": passed})
        else:
            specified = bool(
                case.get("kind") in {"migration-contract", "projection-contract"}
                and case.get("expected_reason")
                and case.get("acceptance")
            )
            results.append(
                {
                    "id": case.get("id"),
                    "kind": case.get("kind"),
                    "executable": False,
                    "non_executable_specified": specified,
                }
            )
    results.extend({**item, "kind": "release-selection", "executable": True} for item in release_selection_cases())
    executable = [item for item in results if item["executable"]]
    specifications = [item for item in results if not item["executable"]]
    ok = (
        corpus_ok
        and all(item["passed"] for item in executable)
        and all(item["non_executable_specified"] for item in specifications)
    )
    output = {
        "ok": ok,
        "passed": sum(1 for item in executable if item["passed"]),
        "total": len(executable),
        "non_executable_specified": sum(
            1 for item in specifications if item["non_executable_specified"]
        ),
        "non_executable_total": len(specifications),
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if ok else 2)


if __name__ == "__main__":
    main()
