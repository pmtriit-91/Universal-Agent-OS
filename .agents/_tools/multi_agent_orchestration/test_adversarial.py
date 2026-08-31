#!/usr/bin/env python3
"""Bounded adversarial concurrency and fail-closed orchestration matrix."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import (
    create_attempt,
    enforce_timeout,
    transition_attempt,
)
from multi_agent_orchestration.conflicts import detect_conflicts, plan_resolution
from multi_agent_orchestration.graph import derive_graph, derive_ready_set
from multi_agent_orchestration.leases import heartbeat_lease, issue_lease
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.validation import build_validation

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "c" * 64
HEAD = "d" * 40
T0 = "2026-08-23T10:00:00Z"
T1 = "2026-08-23T10:01:00Z"
T5 = "2026-08-23T10:05:00Z"
T6 = "2026-08-23T10:06:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def node(task_id: str, *depends_on: str) -> dict:
    return {"task_id": task_id, "task_sha256": SHA_A, "scope_sha256": SHA_A, "depends_on": list(depends_on)}


def main() -> int:
    cases: list[tuple[str, bool]] = []
    cycle = derive_graph("universal-agent-os", SHA_A, HEAD, 1, T0, [node("task_one", "task_two"), node("task_two", "task_one")])
    missing = derive_graph("universal-agent-os", SHA_A, HEAD, 1, T0, [node("task_one", "task_missing")])
    cases.append(("C01-cycle-fails-closed", has(cycle, "DEPENDENCY_CYCLE")))
    cases.append(("C02-missing-dependency-fails-closed", has(missing, "DEPENDENCY_MISSING")))
    graph = derive_graph("universal-agent-os", SHA_A, HEAD, 1, T0, [node("task_one")])["graph"]
    tampered_graph = deepcopy(graph)
    tampered_graph["generation"] = 2
    cases.append(("C03-tampered-ready-projection", has(derive_ready_set(tampered_graph, []), "GRAPH_RECORD_INVALID")))

    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_A, "authority_sha256": SHA_A}
    lease = issue_lease([], binding, "worker-one", T0, T5)["lease"]
    beat = heartbeat_lease(lease, 1, T1)["lease"]
    cases.append(("C04-active-lease-overlap", has(issue_lease([lease], binding, "worker-two", T1, T6), "LEASE_ACTIVE_OVERLAP")))
    cases.append(("C05-expired-lease-heartbeat", has(heartbeat_lease(lease, 1, T6), "LEASE_CLOCK_INVALID")))
    cases.append(("C06-duplicate-heartbeat", has(heartbeat_lease(beat, 1, T1), "LEASE_CLOCK_INVALID")))
    cases.append(("C07-stale-lease-generation", has(heartbeat_lease(lease, 2, T1), "LEASE_GENERATION_STALE")))

    budget = {"max_seconds": 60, "max_cases": 20, "max_source_test_lines": 420, "max_paths": 3}
    attempt = create_attempt(lease, budget, T0, SHA_A)["attempt"]
    running = transition_attempt(attempt, "running", T1)["attempt"]
    timed_out = enforce_timeout(running, T6)
    cases.append(("C08-invalid-attempt-transition", has(transition_attempt(attempt, "succeeded", T1), "ATTEMPT_TRANSITION_INVALID")))
    cases.append(("C09-timeout-is-terminal-failure", timed_out.get("ok") and timed_out["attempt"]["status"] == "failed" and timed_out["attempt"]["failure_reason"] == "BUDGET_TIMEOUT"))
    cases.append(("C10-terminal-attempt-immutable", has(transition_attempt(timed_out["attempt"], "running", T6), "ATTEMPT_TERMINAL")))

    oracle = {"oracle_id": "focused-tests", "kind": "test-suite", "reference": "tests/adversarial", "sha256": SHA_A}
    evidence_a = {"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_A, "git_commit": HEAD}
    evidence_b = {**evidence_a, "evidence_id": "run-two", "sha256": SHA_B}
    producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
    correlated = deepcopy(producer)
    independent = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
    cases.append(("C11-false-independence-rejected", has(build_validation(attempt, oracle, [evidence_a], producer, correlated, "independent", "pass"), "VALIDATOR_RELATION_MISMATCH")))
    cases.append(("C12-invalid-oracle-rejected", has(build_validation(attempt, {**oracle, "sha256": "bad"}, [evidence_a], producer, independent, "independent", "pass"), "VALIDATION_ORACLE_INVALID")))
    conflicts = detect_conflicts([evidence_a, evidence_b])["conflicts"]
    cases.append(("C13-conflicted-pass-rejected", has(build_validation(attempt, oracle, [evidence_a, evidence_b], producer, independent, "independent", "pass", conflicts=conflicts), "VALIDATION_CONFLICT_UNRESOLVED")))
    resolution = plan_resolution(conflicts, oracle)["plan"]
    cases.append(("C14-resolution-needs-new-evidence", resolution["status"] == "requires-evidence" and "obtain-clean-context-validation" in resolution["actions"] and "owner-decision-if-unresolved" in resolution["actions"] and "semantic-merge" not in resolution["actions"]))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        head = [HEAD]
        service = OrchestrationService(agent, lambda: head[0], lambda: datetime(2026, 8, 23, 10, tzinfo=timezone.utc))
        lease_target = f"leases/{lease['lease_id']}.json"
        plan = service._transactions.plan(lease_target, lease, SHA_A)["plan"]
        barrier = Barrier(2)

        def compete() -> dict:
            barrier.wait()
            return service._transactions.apply(plan, True, SHA_A)

        with ThreadPoolExecutor(max_workers=2) as pool:
            results = [future.result(timeout=10) for future in (pool.submit(compete), pool.submit(compete))]
        winners = [result for result in results if result.get("ok")]
        losers = [result for result in results if not result.get("ok")]
        loser_codes = {code for result in losers for code in result.get("reason_codes", [])}
        cases.append(("C15-concurrent-apply-single-winner", len(winners) == 1 and len(losers) == 1 and bool(loser_codes & {"TRANSACTION_LOCK_BUSY", "STALE_TARGET"})))

        attempt_target = f"attempts/{attempt['attempt_id']}.json"
        no_confirm = service._transactions.plan(attempt_target, attempt, SHA_A)["plan"]
        cases.append(("C16-write-confirmation-required", has(service._transactions.apply(no_confirm, False, SHA_A), "WRITE_CONFIRMATION_REQUIRED")))
        stale_head = service._transactions.plan(attempt_target, running, SHA_A)["plan"]
        head[0] = "e" * 40
        cases.append(("C17-stale-head-rejected", has(service._transactions.apply(stale_head, True, SHA_A), "STALE_GIT_HEAD")))
        head[0] = HEAD
        stale_state = service._transactions.plan(attempt_target, timed_out["attempt"], SHA_A)["plan"]
        cases.append(("C18-stale-state-rejected", has(service._transactions.apply(stale_state, True, SHA_B), "STALE_ORCHESTRATION_STATE")))
        tampered_plan = service._transactions.plan(attempt_target, attempt, SHA_A)["plan"]
        tampered_plan["input"]["target"] = "attempts/other.json"
        cases.append(("C19-plan-integrity-rejected", has(service._transactions.apply(tampered_plan, True, SHA_A), "PLAN_INTEGRITY_FAILED")))
        cases.append(("C20-race-keeps-target-valid", json.loads((agent / f"project/orchestration/{lease_target}").read_text()) == lease))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({
        "ok": not failed,
        "passed": len(cases) - len(failed),
        "total": len(cases),
        "failed": failed,
        "critical_failures_observed": 0 if not failed else len(failed),
        "evidence_envelope": "local deterministic and bounded thread-race matrix",
    }, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
