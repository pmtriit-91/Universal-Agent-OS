#!/usr/bin/env python3
"""Dependency-free apply, rollback, and failure-recovery fixtures."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
PROJECT_ROOT = ROOT.parent
TOOLS = ROOT / "_tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    ADMISSION_PROGRESS_LIMIT,
    validate_retirement_receipt,
)
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.test_certificate_capacity_compatibility import (
    append_legacy,
)

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-26T03:00:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 6, "max_source_test_lines": 260, "max_paths": 3}
ORACLE = {"oracle_id": "i1b", "kind": "tests", "reference": "tests/i1b", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "i1b-run", "kind": "test", "reference": "artifacts/i1b.json", "sha256": SHA_B, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}


def run(command: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    merged = os.environ.copy()
    merged["PYTHONDONTWRITEBYTECODE"] = "1"
    if env:
        merged.update(env)
    return subprocess.run(
        command,
        cwd=cwd,
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
        env=merged,
    )


def lifecycle(project: Path, *arguments: str, env: dict[str, str] | None = None) -> tuple[int, dict[str, Any]]:
    process = run(
        [sys.executable, ".agents/_tools/agent_os_lifecycle.py", *arguments],
        project,
        env,
    )
    try:
        payload = json.loads(process.stdout)
    except json.JSONDecodeError:
        payload = {"stdout": process.stdout, "stderr": process.stderr}
    return process.returncode, payload


def copy_agents(destination: Path) -> None:
    shutil.copytree(
        ROOT,
        destination,
        symlinks=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store", "_runtime"),
    )
    manifest_path = destination / "_manifest/base-release-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    relative = "_tools/lifecycle/test_update_transaction_integration.py"
    for entry in manifest["entries"]:
        if entry["path"] == relative:
            entry["sha256"] = hashlib.sha256((destination / relative).read_bytes()).hexdigest()
            break
    else:
        raise RuntimeError("update transaction integration test is missing from the release manifest")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def configured(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    (agent / "project/orchestration").mkdir(parents=True, exist_ok=True)
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 26, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=ORACLE)
    binding = {**{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
    return service, binding, authority


def seed_semantic_state(project: Path) -> None:
    service, binding, authority = configured(project / ".agents")
    nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
    graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": authority["authority_sha256"]})["graph"]
    plan = service.plan_state(f"graphs/{graph['graph_id']}.json", graph, SHA_A)["plan"]
    if not service.apply_state(plan, True, SHA_A).get("ok"):
        raise RuntimeError("semantic graph fixture apply failed")
    lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]
    attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    result = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")
    if not result.get("ok"):
        raise RuntimeError("semantic validation fixture apply failed")
    target = f"leases/{lease['lease_id']}.json"
    append_legacy(project / ".agents", "lease", lease, target, ADMISSION_PROGRESS_LIMIT)
    terminal = service.lease("expire", lease, observed_at="2026-08-26T04:00:00Z")
    if not terminal.get("ok") or terminal["lease"]["status"] != "expired":
        raise RuntimeError("terminal reserve fixture apply failed")
    archived = service.lease(
        "issue",
        [],
        binding=binding,
        holder_id="archive-worker",
        issued_at="2026-08-26T04:00:01Z",
        expires_at="2026-08-26T05:00:00Z",
    )["lease"]
    archived = service.lease("expire", archived, observed_at="2026-08-26T05:00:00Z")["lease"]
    retired = service.plan_retirement("lease", archived["lease_id"])
    if not retired.get("ok") or not service.apply_retirement(retired["plan"], True).get("ok"):
        raise RuntimeError("retirement history fixture apply failed")


def semantic_admission(project: Path) -> bool:
    agent = project / ".agents"
    shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
    service, _, authority = configured(agent)
    storage = agent / "project/orchestration"
    specs = (("graph", "graphs", "graph_id"), ("lease", "leases", "lease_id"), ("attempt", "attempts", "attempt_id"), ("validation", "validations", "validation_id"))
    records: dict[str, dict[str, Any]] = {}
    for kind, directory, _identifier in specs:
        paths = sorted((storage / directory).glob("*.json"))
        if len(paths) != 1:
            return False
        records[kind] = json.loads(paths[0].read_text(encoding="utf-8"))
    admitted = all(service._transactions.admitted_record(kind, records[kind]).get("ok") is True for kind, _directory, _identifier in specs)
    lineage = service._transactions.admitted_lineage(records["lease"], records["attempt"], records["validation"])
    certificates = list((storage / f"admissions/lease/{records['lease']['lease_id']}").glob("*.json"))
    history = list((storage / "history/lease").glob("lease-*"))
    if len(history) != 1:
        return False
    archived_record = json.loads((history[0] / "record.json").read_text(encoding="utf-8"))
    retirement = json.loads((history[0] / "retirement.json").read_text(encoding="utf-8"))
    archived_admissions = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((history[0] / "admissions").glob("*.json"))
    ]
    retirement_valid = not validate_retirement_receipt(
        retirement,
        record=archived_record,
        certificates=archived_admissions,
        authority=service._project_authority_snapshot(),
    )
    archived_id = archived_record["lease_id"]
    archived_absent = not (storage / f"leases/{archived_id}.json").exists() and not (
        storage / f"admissions/lease/{archived_id}"
    ).exists()
    return bool(
        authority.get("ok") is True
        and admitted
        and lineage.get("ok") is True
        and records["lease"]["status"] == "expired"
        and len(certificates) == ADMISSION_PHYSICAL_LIMIT
        and retirement_valid
        and archived_absent
    )


def init_target(path: Path) -> None:
    path.mkdir(parents=True)
    copy_agents(path / ".agents")
    (path / "AGENTS.md").write_text(
        "# Fixture bridge\n\nRead `.agents/AGENTS.md`.\n",
        encoding="utf-8",
    )
    (path / ".gitignore").write_text(
        ".agents/_runtime/\n**/__pycache__/\n**/*.pyc\n",
        encoding="utf-8",
    )
    preserved = path / ".agents" / "project" / "fixture-state.txt"
    preserved.parent.mkdir(parents=True, exist_ok=True)
    preserved.write_text("application-owned fixture\n", encoding="utf-8")
    seed_semantic_state(path)
    for command in (
        ["git", "init", "-b", "main"],
        ["git", "config", "user.name", "Agent OS Fixture"],
        ["git", "config", "user.email", "fixture@agent-os.invalid"],
        ["git", "add", "."],
        ["git", "commit", "-m", "fixture baseline"],
    ):
        process = run(command, path)
        if process.returncode != 0:
            raise RuntimeError(process.stderr or process.stdout)


def create_candidate(path: Path) -> None:
    packaged = run(
        [
            sys.executable,
            ".agents/_tools/package-release.py",
            "--destination",
            str(path),
            "--confirm",
        ],
        PROJECT_ROOT,
    )
    try:
        package_result = json.loads(packaged.stdout)
    except json.JSONDecodeError as exc:
        raise RuntimeError(packaged.stderr or packaged.stdout) from exc
    if packaged.returncode != 0 or package_result.get("ok") is not True:
        raise RuntimeError(packaged.stderr or packaged.stdout)
    readme = path / ".agents" / "README.md"
    readme.write_text(readme.read_text(encoding="utf-8") + "\ntransaction fixture release\n", encoding="utf-8")
    manifest_path = path / ".agents" / "_manifest" / "base-release-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    manifest["release_id"] = "transaction-fixture-release"
    manifest["provenance"] = {
        "status": "verified-release",
        "source_locator": "fixture:transaction-source",
        "source_commit": "a" * 40,
        "created_from_repository_head": "a" * 40,
    }
    readme_hash = hashlib.sha256(readme.read_bytes()).hexdigest()
    for entry in manifest["entries"]:
        if entry["path"] == "README.md":
            entry["sha256"] = readme_hash
            break
    else:
        raise RuntimeError("README.md is missing from the release manifest")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def protected_digest(project: Path) -> str:
    digest = hashlib.sha256()
    roots = (
        project / ".agents" / "project",
        project / ".agents" / "skills" / "project-memory",
        project / ".agents" / "skills" / "project-local",
    )
    for root in roots:
        if not root.exists():
            continue
        for file in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
            if file.is_file() or file.is_symlink():
                digest.update(file.relative_to(project / ".agents").as_posix().encode("utf-8"))
                digest.update(os.readlink(file).encode("utf-8") if file.is_symlink() else file.read_bytes())
    return digest.hexdigest()


def apply_and_rollback(target: Path, source: Path) -> bool:
    before = protected_digest(target)
    if not semantic_admission(target):
        return False
    code, plan = lifecycle(target, "plan-update", "--source", str(source / ".agents"))
    if code != 0 or not plan.get("ready_to_apply") or not plan.get("plan_id"):
        return False
    code, applied = lifecycle(
        target,
        "apply-update",
        "--source",
        str(source / ".agents"),
        "--plan-id",
        plan["plan_id"],
        "--confirm",
    )
    if code != 0 or not applied.get("ok") or before != protected_digest(target) or not semantic_admission(target):
        return False
    if "transaction fixture release" not in (target / ".agents" / "README.md").read_text(encoding="utf-8"):
        return False
    code, rolled_back = lifecycle(
        target,
        "rollback-update",
        "--transaction-id",
        applied["transaction_id"],
        "--confirm",
    )
    return bool(
        code == 0
        and rolled_back.get("ok")
        and before == protected_digest(target)
        and semantic_admission(target)
        and "transaction fixture release" not in (target / ".agents" / "README.md").read_text(encoding="utf-8")
    )


def injected_failure_rolls_back(target: Path, source: Path) -> bool:
    before = protected_digest(target)
    if not semantic_admission(target):
        return False
    original_readme = (target / ".agents" / "README.md").read_bytes()
    code, plan = lifecycle(target, "plan-update", "--source", str(source / ".agents"))
    if code != 0 or not plan.get("ready_to_apply"):
        return False
    code, failed = lifecycle(
        target,
        "apply-update",
        "--source",
        str(source / ".agents"),
        "--plan-id",
        plan["plan_id"],
        "--confirm",
        "--test-fail-after",
        "1",
        env={"AGENT_OS_TEST_MODE": "1"},
    )
    verify_code, verified = lifecycle(target, "verify-core")
    return bool(
        code == 2
        and failed.get("reason_codes") == ["UPDATE_APPLY_FAILED", "UPDATE_ROLLED_BACK"]
        and failed.get("rollback_core_ok") is True
        and before == protected_digest(target)
        and semantic_admission(target)
        and original_readme == (target / ".agents" / "README.md").read_bytes()
        and verify_code == 0
        and verified.get("ok") is True
    )


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="agent-os-update-transaction-") as temporary:
        base = Path(temporary)
        source = base / "source"
        target = base / "target"
        failure_target = base / "failure-target"
        create_candidate(source)
        init_target(target)
        init_target(failure_target)
        results = [
            {
                "id": "package-apply-explicit-rollback-preserves-live-history-admissions-retirement",
                "passed": apply_and_rollback(target, source),
            },
            {
                "id": "package-apply-failure-auto-rollback-preserves-live-history-admissions-retirement",
                "passed": injected_failure_rolls_back(failure_target, source),
            },
        ]
    passed = sum(1 for result in results if result["passed"])
    output = {"ok": passed == len(results), "passed": passed, "total": len(results), "results": results}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
