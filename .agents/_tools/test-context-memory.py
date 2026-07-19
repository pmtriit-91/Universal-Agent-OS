#!/usr/bin/env python3
"""Dependency-free AOS-11 Context Memory acceptance fixtures."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from agent_os_context_memory import (
    COLD_REL,
    HOT_REL,
    MANIFEST_REL,
    PROJECTION_REL,
    TASKS_REL,
    WARM_REL,
    ContextMemoryService,
    canonical_hash,
    json_bytes,
    receipt_hash,
    sha256_bytes,
)


ROOT = Path(__file__).resolve().parents[1]


def run(command: list[str], cwd: Path) -> None:
    result = subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=20, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr or result.stdout)


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def fixture(base: Path, clock: Callable[[], datetime] | None = None) -> ContextMemoryService:
    project = base / "fixture"
    agent_root = project / ".agents"
    (agent_root / "memory").mkdir(parents=True)
    shutil.copy2(ROOT / "memory" / "context-policy.json", agent_root / "memory" / "context-policy.json")
    write_json(
        agent_root / "project" / "project-binding.json",
        {
            "schema_version": 1,
            "project_id": "fixture-project",
            "repository": {"kind": "git", "root_markers": ["README.md"], "remote_aliases": ["fixture/context-memory"]},
            "commands": [],
            "context_entrypoints": [],
            "created_at": "2026-07-19T00:00:00Z",
            "last_verified_at": "2026-07-19T00:00:00Z",
            "last_verified_commit": None,
        },
    )
    write_json(agent_root / "_manifest" / "base-release-manifest.json", {"schema_version": 1, "release_id": "fixture"})
    (project / "README.md").write_text("# Fixture project\n", encoding="utf-8")
    (project / ".gitignore").write_text(".agents/_runtime/\n", encoding="utf-8")
    for command in (
        ["git", "init", "-b", "main"],
        ["git", "config", "user.name", "Context Fixture"],
        ["git", "config", "user.email", "context@agent-os.invalid"],
        ["git", "add", "."],
        ["git", "commit", "-m", "fixture baseline"],
    ):
        run(command, project)
    return ContextMemoryService(agent_root, now=clock or (lambda: datetime(2026, 7, 19, 9, 0, tzinfo=timezone.utc)))


def initialize(service: ContextMemoryService) -> None:
    planned = service.plan_initialize()
    if not planned.get("ok"):
        raise RuntimeError(planned)
    applied = service.apply(planned["plan"]["plan_id"], True)
    if not applied.get("ok"):
        raise RuntimeError(applied)


def evidence_proposal(identifier: str, tier: str, kind: str, authority: str, summary: str = "Verified fixture context.") -> dict[str, Any]:
    return {
        "id": identifier,
        "tier": tier,
        "kind": kind,
        "title": identifier.replace("-", " ").title(),
        "summary": summary,
        "authority": authority,
        "evidence": ["README.md"],
        "supersedes": [],
        "tags": ["fixture"],
    }


def apply_plan(service: ContextMemoryService, result: dict[str, Any]) -> dict[str, Any]:
    if not result.get("ok"):
        return result
    return service.apply(result["plan"]["plan_id"], True)


def case_initialize_read_only(base: Path) -> bool:
    service = fixture(base)
    planned = service.plan_initialize()
    return bool(planned.get("ok") and not service.path(MANIFEST_REL).exists() and service.path(f"_runtime/context-memory/plans/{planned['plan']['plan_id']}.json").is_file())


def case_fresh_recovery(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    applied = apply_plan(service, service.plan_upsert(evidence_proposal("current-state", "hot", "current-state", "git-evidence")))
    recovered = ContextMemoryService(service.root, now=service.now).load("hot")
    return bool(
        applied.get("ok")
        and recovered.get("ok")
        and recovered.get("authoritative") is True
        and [item.get("id") for item in recovered.get("records", [])] == ["current-state"]
        and recovered.get("raw_conversation_stored") is False
    )


def case_project_contamination(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    hot = service.document(HOT_REL, {})
    hot["project_id"] = "wrong-project"
    write_json(service.path(HOT_REL), hot)
    manifest = service.document(MANIFEST_REL, {})
    next(item for item in manifest["sources"] if item["tier"] == "hot")["content_sha256"] = sha256_bytes(service.path(HOT_REL).read_bytes())
    write_json(service.path(MANIFEST_REL), manifest)
    health = service.doctor()
    return health.get("state") == "DEGRADED" and "CONTEXT_STORE_CONTAMINATION_OR_TIER_MISMATCH" in health.get("reason_codes", [])


def case_repository_contamination(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    manifest = service.document(MANIFEST_REL, {})
    manifest["repository"]["remote_aliases"] = ["other/project"]
    write_json(service.path(MANIFEST_REL), manifest)
    health = service.doctor()
    return health.get("state") == "DEGRADED" and "CONTEXT_REPOSITORY_CONTAMINATION" in health.get("reason_codes", [])


def case_stale_source_loses_authority(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    service.path(HOT_REL).write_bytes(service.path(HOT_REL).read_bytes() + b"\n")
    health = service.doctor()
    loaded = service.load("hot")
    return health.get("state") == "STALE" and loaded.get("ok") and loaded.get("authoritative") is False and "CONTEXT_SOURCE_STALE" in health.get("reason_codes", [])


def case_ancestor_refresh_remains_fresh(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    marker = service.project_root / "unrelated.txt"
    marker.write_text("unrelated commit\n", encoding="utf-8")
    run(["git", "add", "unrelated.txt"], service.project_root)
    run(["git", "commit", "-m", "unrelated evidence-neutral change"], service.project_root)
    health = service.doctor()
    return health.get("state") == "FRESH" and health.get("refreshed_commit") != health.get("git_head")


def case_refresh_rebinds_evidence(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    proposal = evidence_proposal("refresh-record", "hot", "current-state", "git-evidence")
    if not apply_plan(service, service.plan_upsert(proposal)).get("ok"):
        return False
    (service.project_root / "README.md").write_text("# Fixture project\n\nUpdated evidence.\n", encoding="utf-8")
    if service.doctor().get("state") != "STALE":
        return False
    refreshed = apply_plan(service, service.plan_refresh())
    return bool(refreshed.get("ok") and service.doctor().get("state") == "FRESH")


def case_authority_conflict(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    conflict_path = "project/context/warm-conflict.json"
    conflict = {"schema_version": 1, "project_id": "fixture-project", "tier": "warm", "records": []}
    service.path(conflict_path).parent.mkdir(parents=True, exist_ok=True)
    service.path(conflict_path).write_bytes(json_bytes(conflict) + b"\n")
    manifest = service.document(MANIFEST_REL, {})
    manifest["sources"].append(
        {
            "id": "warm-conflict",
            "tier": "warm",
            "path": conflict_path,
            "owner": "application",
            "format": "context-store-json",
            "load_policy": "just-in-time",
            "authority": "project-decision",
            "content_sha256": sha256_bytes(service.path(conflict_path).read_bytes()),
            "canonical_keys": ["decisions"],
        }
    )
    write_json(service.path(MANIFEST_REL), manifest)
    health = service.doctor()
    return health.get("state") == "DEGRADED" and "CONTEXT_AUTHORITY_CONFLICT" in health.get("reason_codes", [])


def case_notebooklm_cold_only(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    manifest = service.document(MANIFEST_REL, {})
    hot = next(item for item in manifest["sources"] if item["tier"] == "hot")
    hot["connector"] = "notebooklm"
    write_json(service.path(MANIFEST_REL), manifest)
    health = service.doctor()
    return health.get("state") == "DEGRADED" and "NOTEBOOKLM_COLD_RESEARCH_ONLY" in health.get("reason_codes", [])


def case_raw_conversation_rejected(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    proposal = evidence_proposal("raw-memory", "hot", "current-state", "git-evidence")
    proposal["conversation"] = [{"role": "user", "content": "secret"}]
    result = service.plan_upsert(proposal)
    return not result.get("ok") and "CONTEXT_PROPOSAL_INVALID" in result.get("reason_codes", [])


def case_path_traversal_rejected(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    proposal = evidence_proposal("unsafe-evidence", "hot", "current-state", "git-evidence")
    proposal["evidence"] = ["../outside.txt"]
    result = service.plan_upsert(proposal)
    return not result.get("ok") and any(item.get("code") == "CONTEXT_EVIDENCE_PATH_UNSAFE" for item in result.get("errors", []))


def case_transaction_confirmation_and_apply(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("guardrail-one", "hot", "guardrail", "user-confirmed"))
    denied = service.apply(planned["plan"]["plan_id"], False)
    applied = service.apply(planned["plan"]["plan_id"], True)
    projection = service.path(PROJECTION_REL).read_text(encoding="utf-8")
    return bool(not denied.get("ok") and applied.get("ok") and "Guardrail One" in projection and "raw prompt" not in projection.lower())


def case_failure_rolls_back(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("rollback-record", "hot", "guardrail", "user-confirmed"))
    changes = planned["plan"]["changes"]
    before = {item["path"]: service.read_bytes(item["path"]) for item in changes}
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    try:
        failed = service.apply(planned["plan"]["plan_id"], True, test_fail_after=1)
    finally:
        os.environ.pop("AGENT_OS_TEST_MODE", None)
    return bool(
        not failed.get("ok")
        and failed.get("rollback_verified") is True
        and all(service.read_bytes(path) == content for path, content in before.items())
    )


def case_tampered_plan_rejected(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("tamper-record", "hot", "guardrail", "user-confirmed"))
    plan_path = service.path(f"_runtime/context-memory/plans/{planned['plan']['plan_id']}.json")
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    plan["operation"] = "compact"
    write_json(plan_path, plan)
    result = service.apply(planned["plan"]["plan_id"], True)
    return not result.get("ok") and "PLAN_NOT_FOUND_OR_TAMPERED" in result.get("reason_codes", [])


def case_expired_plan_rejected(base: Path) -> bool:
    clock = [datetime(2026, 7, 19, 9, 0, tzinfo=timezone.utc)]
    service = fixture(base, lambda: clock[0])
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("expired-record", "hot", "guardrail", "user-confirmed"))
    clock[0] += timedelta(hours=1)
    result = service.apply(planned["plan"]["plan_id"], True)
    return not result.get("ok") and "PLAN_EXPIRED" in result.get("reason_codes", [])


def case_stale_head_rejected(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("stale-head", "hot", "guardrail", "user-confirmed"))
    marker = service.project_root / "marker.txt"
    marker.write_text("new head\n", encoding="utf-8")
    run(["git", "add", "marker.txt"], service.project_root)
    run(["git", "commit", "-m", "advance head"], service.project_root)
    result = service.apply(planned["plan"]["plan_id"], True)
    return not result.get("ok") and "STALE_GIT_HEAD" in result.get("reason_codes", [])


def case_concurrent_lock(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    planned = service.plan_upsert(evidence_proposal("locked-record", "hot", "guardrail", "user-confirmed"))
    descriptor = service.acquire_lock()
    if descriptor is None:
        return False
    try:
        result = service.apply(planned["plan"]["plan_id"], True)
    finally:
        service.release_lock(descriptor)
    return not result.get("ok") and "TRANSACTION_BUSY" in result.get("reason_codes", [])


def case_task_overlap_blocked(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    first = {"id": "task-one", "title": "First task", "owner": "agent-a", "scope": ["src/**"], "evidence": ["README.md"]}
    second = {"id": "task-two", "title": "Second task", "owner": "agent-b", "scope": ["src/module/**"], "evidence": ["README.md"]}
    applied = apply_plan(service, service.plan_claim_task(first))
    blocked = service.plan_claim_task(second)
    return applied.get("ok") and not blocked.get("ok") and "TASK_SCOPE_CONFLICT" in blocked.get("reason_codes", [])


def case_concurrent_task_plan_invalidated(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    first = {"id": "parallel-one", "title": "Parallel first", "owner": "agent-a", "scope": ["src/**"], "evidence": ["README.md"]}
    second = {"id": "parallel-two", "title": "Parallel second", "owner": "agent-b", "scope": ["src/module/**"], "evidence": ["README.md"]}
    first_plan = service.plan_claim_task(first)
    second_plan = service.plan_claim_task(second)
    if not first_plan.get("ok") or not second_plan.get("ok"):
        return False
    applied = service.apply(first_plan["plan"]["plan_id"], True)
    rejected = service.apply(second_plan["plan"]["plan_id"], True)
    return applied.get("ok") and not rejected.get("ok") and "STALE_TARGET_HASH" in rejected.get("reason_codes", [])


def case_stale_task_blocks_handoff(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    claim = {"id": "handoff-task", "title": "Handoff task", "owner": "agent-a", "scope": ["src/**"], "evidence": ["README.md"]}
    if not apply_plan(service, service.plan_claim_task(claim)).get("ok"):
        return False
    run(["git", "add", ".agents/project/context", ".agents/skills/project-memory/SKILL.md"], service.project_root)
    run(["git", "commit", "-m", "advance after claim"], service.project_root)
    proposal = {
        "task_id": "handoff-task",
        "from_owner": "agent-a",
        "to_owner": "agent-b",
        "verified_outcomes": ["Fixture outcome verified."],
        "unresolved_risks": [],
        "next_action": "Continue fixture work.",
        "evidence": ["README.md"],
    }
    result = service.plan_handoff(proposal)
    return not result.get("ok") and "TASK_BASE_COMMIT_STALE" in result.get("reason_codes", [])


def case_handoff_receipt(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    claim = {"id": "live-handoff", "title": "Live handoff", "owner": "agent-a", "scope": ["src/**"], "evidence": ["README.md"]}
    if not apply_plan(service, service.plan_claim_task(claim)).get("ok"):
        return False
    proposal = {
        "task_id": "live-handoff",
        "from_owner": "agent-a",
        "to_owner": "agent-b",
        "verified_outcomes": ["Transaction verified."],
        "unresolved_risks": ["Fixture only."],
        "next_action": "Agent B continues.",
        "evidence": ["README.md"],
    }
    applied = apply_plan(service, service.plan_handoff(proposal))
    handoffs = service.list_handoffs().get("handoffs", [])
    tasks = service.list_tasks().get("tasks", [])
    task = next(item for item in tasks if item["id"] == "live-handoff")
    return bool(applied.get("ok") and len(handoffs) == 1 and handoffs[0]["content_sha256"] == receipt_hash(handoffs[0]) and task["owner"] == "agent-b")


def case_compaction_preserves_originals(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    for identifier in ("history-one", "history-two"):
        proposal = evidence_proposal(identifier, "cold", "historical", "historical")
        if not apply_plan(service, service.plan_upsert(proposal)).get("ok"):
            return False
    compact = {
        "record_ids": ["history-one", "history-two"],
        "summary": evidence_proposal("history-summary", "cold", "historical", "historical", "Summary preserves both historical records."),
    }
    planned = service.plan_compact(compact)
    applied = apply_plan(service, planned)
    records = service.document(COLD_REL, {}).get("records", [])
    by_id = {item["id"]: item for item in records}
    return bool(
        applied.get("ok")
        and len(records) == 3
        and by_id["history-one"]["status"] == "archived"
        and by_id["history-two"]["status"] == "archived"
        and by_id["history-summary"]["status"] == "active"
        and planned["plan"]["metadata"]["records_deleted"] == 0
    )


def case_active_decision_not_compacted(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    decision = evidence_proposal("decision-one", "warm", "decision", "project-decision")
    if not apply_plan(service, service.plan_upsert(decision)).get("ok"):
        return False
    compact = {
        "record_ids": ["decision-one"],
        "summary": evidence_proposal("decision-summary", "cold", "historical", "historical"),
    }
    result = service.plan_compact(compact)
    return not result.get("ok") and "COMPACTION_ONLY_ACTIVE_COLD_HISTORY_OR_RESEARCH" in result.get("reason_codes", [])


def case_projection_budget_and_no_cold(base: Path) -> bool:
    service = fixture(base)
    initialize(service)
    cold = evidence_proposal("notebook-research", "cold", "research", "research-only", "NotebookLM research is cold only.")
    hot = evidence_proposal("hot-guardrail", "hot", "guardrail", "user-confirmed", "Critical guardrail is loaded at boot.")
    if not apply_plan(service, service.plan_upsert(cold)).get("ok") or not apply_plan(service, service.plan_upsert(hot)).get("ok"):
        return False
    projection = service.path(PROJECTION_REL).read_bytes()
    maximum = service.document(MANIFEST_REL, {})["budgets"]["projection_max_bytes"]
    return len(projection) <= maximum and b"Hot Guardrail" in projection and b"Notebook Research" not in projection


CASES: list[tuple[str, Callable[[Path], bool]]] = [
    ("initialize-plan-is-read-only", case_initialize_read_only),
    ("fresh-agent-recovery", case_fresh_recovery),
    ("wrong-project-memory-blocked", case_project_contamination),
    ("wrong-repository-memory-blocked", case_repository_contamination),
    ("stale-memory-loses-authority", case_stale_source_loses_authority),
    ("ancestor-refresh-remains-fresh", case_ancestor_refresh_remains_fresh),
    ("refresh-rebinds-evidence", case_refresh_rebinds_evidence),
    ("same-rank-authority-conflict", case_authority_conflict),
    ("notebooklm-is-cold-research-only", case_notebooklm_cold_only),
    ("raw-conversation-rejected", case_raw_conversation_rejected),
    ("evidence-path-traversal-rejected", case_path_traversal_rejected),
    ("two-phase-confirmation-and-apply", case_transaction_confirmation_and_apply),
    ("partial-write-rolls-back", case_failure_rolls_back),
    ("tampered-plan-rejected", case_tampered_plan_rejected),
    ("expired-plan-rejected", case_expired_plan_rejected),
    ("stale-head-rejected", case_stale_head_rejected),
    ("concurrent-apply-lock", case_concurrent_lock),
    ("overlapping-task-scope-blocked", case_task_overlap_blocked),
    ("concurrent-task-plan-invalidated", case_concurrent_task_plan_invalidated),
    ("stale-task-base-blocks-handoff", case_stale_task_blocks_handoff),
    ("handoff-is-hash-verifiable", case_handoff_receipt),
    ("compaction-preserves-originals", case_compaction_preserves_originals),
    ("active-decision-not-compacted", case_active_decision_not_compacted),
    ("projection-budget-and-cold-exclusion", case_projection_budget_and_no_cold),
]


def main() -> None:
    results: list[dict[str, Any]] = []
    with tempfile.TemporaryDirectory(prefix="agent-os-context-memory-") as temporary:
        root = Path(temporary)
        for index, (identifier, check) in enumerate(CASES):
            case_root = root / f"{index:02d}-{identifier}"
            try:
                passed = bool(check(case_root))
                results.append({"id": identifier, "passed": passed})
            except Exception as exc:
                results.append({"id": identifier, "passed": False, "error": f"{exc.__class__.__name__}: {exc}"})
    passed = sum(1 for item in results if item["passed"])
    output = {"ok": passed == len(results), "passed": passed, "total": len(results), "results": results}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
