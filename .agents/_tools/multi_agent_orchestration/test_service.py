#!/usr/bin/env python3
"""Focused parity and one-way-boundary checks for the canonical service."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.assignment import recommend_assignment
from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.capacity import admit_capacity
from multi_agent_orchestration.graph import derive_graph, derive_ready_set
from multi_agent_orchestration.leases import heartbeat_lease, issue_lease
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.validation import build_validation

SHA_A, SHA_B = "a" * 64, "b" * 64
COMMIT = "c" * 40
T0, T1, T2, T3 = "2026-08-23T01:00:00Z", "2026-08-23T01:01:00Z", "2026-08-23T01:02:00Z", "2026-08-23T01:03:00Z"


def authority_inputs() -> tuple[dict, dict, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": COMMIT, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
    return snapshot, ledger, registry, oracle


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service = OrchestrationService(agent, lambda: COMMIT, lambda: __import__("datetime").datetime(2026, 8, 23, 1, tzinfo=__import__("datetime").timezone.utc))
        snapshot, ledger, registry, authority_oracle = authority_inputs()
        context = {"authoritative": True, "freshness_state": "FRESH", "git_head": COMMIT, "task_ids": ["task_one"]}
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=authority_oracle)
        cases.append(("C00-canonical-current-task-authority", authority.get("ok") is True))
        cases.append(("C00b-false-current-commit-rejected", service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit="e" * 40, capability_id="standard_feature", acceptance_oracle=authority_oracle).get("reason_codes") == ["SERVICE_CURRENT_COMMIT_MISMATCH"]))
        checkpoint_context = {**context, "git_head": "f" * 40}
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, checkpoint_context)
        cases.append(("C00c-valid-claim-checkpoint-currentness", service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=authority_oracle).get("ok") is True))
        stale_context = {**context, "authoritative": False, "freshness_state": "STALE"}
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, stale_context)
        cases.append(("C00d-nonfresh-context-rejected", service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=authority_oracle).get("reason_codes") == ["SERVICE_CONTEXT_NOT_FRESH"]))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        synthetic_ledger = {**ledger, "tasks": [{**ledger["tasks"][0], "id": "task_two"}]}
        cases.append(("C00e-caller-synthetic-ledger-cannot-restore-authority", "TASK_NOT_ACTIVE" in service.evaluate_authority(snapshot, synthetic_ledger, registry, task_id="task_two", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=authority_oracle).get("reason_codes", [])))
        binding = {**{key: authority["bindings"][key] for key in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
        nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
        direct_graph = derive_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, nodes)
        facade_graph = service.build_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, nodes, authorities_by_task={"task_one": binding["authority_sha256"]})
        cases.append(("C01-graph-parity", facade_graph == direct_graph))
        cases.append(("C02-ready-parity", service.ready_set(facade_graph["graph"], []) == derive_ready_set(direct_graph["graph"], [])))
        need = {"paths": 2, "source_test_lines": 200, "cases": 12, "seconds": 60, "concurrency": 1}
        envelope = {"max_paths": 5, "max_source_test_lines": 420, "max_cases": 18, "max_seconds": 300, "max_concurrency": 2, "allocated_concurrency": 0}
        cases.append(("C03-capacity-parity", service.admit(need, envelope) == admit_capacity(need, envelope)))
        assignment_need = {"required_capabilities": ["python"], "preferred_capabilities": ["tests"], "minimum_capacity": 1, "maximum_cost_units": 2}
        candidates = [{"candidate_id": "worker-one", "capabilities": ["python", "tests"], "available": True, "capacity_remaining": 2, "confidence": "high", "cost_units": 1}]
        cases.append(("C04-assignment-parity", service.assign(assignment_need, candidates) == recommend_assignment(assignment_need, candidates)))
        direct_lease = issue_lease([], binding, "worker-one", T0, "2026-08-23T01:10:00Z")
        facade_lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-23T01:10:00Z")
        cases.append(("C05-lease-issue-parity", facade_lease == direct_lease))
        cases.append(("C06-lease-transition-parity", service.lease("heartbeat", facade_lease["lease"], generation=1, heartbeat_at=T1) == heartbeat_lease(direct_lease["lease"], 1, T1)))
        budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}
        direct_attempt = create_attempt(direct_lease["lease"], budget, T0, SHA_A)
        facade_attempt = service.attempt("create", facade_lease["lease"], budget=budget, created_at=T0, evidence_tuple_sha256=SHA_A, predecessor_attempt_id=None, retry_reason=None)
        cases.append(("C07-attempt-create-parity", facade_attempt == direct_attempt))
        successor_id = "attempt-" + "d" * 24
        cases.append(("C07b-direct-successor-create-blocked", service.attempt("create", facade_lease["lease"], budget=budget, created_at=T1, evidence_tuple_sha256=SHA_B, predecessor_attempt_id=successor_id, retry_reason="bypass canonical retry").get("reason_codes") == ["ATTEMPT_INITIAL_CREATE_ONLY"]))
        cases.append(("C07c-direct-predecessor-marker-blocked", service.attempt("create", facade_lease["lease"], budget=budget, created_at=T1, evidence_tuple_sha256=SHA_B, predecessor_attempt_id=successor_id).get("reason_codes") == ["ATTEMPT_INITIAL_CREATE_ONLY"]))
        cases.append(("C07d-direct-retry-marker-blocked", service.attempt("create", facade_lease["lease"], budget=budget, created_at=T1, evidence_tuple_sha256=SHA_B, retry_reason="bypass canonical retry").get("reason_codes") == ["ATTEMPT_INITIAL_CREATE_ONLY"]))
        running_attempt = service.attempt("transition", facade_attempt["attempt"], lease=facade_lease["lease"], target="running", observed_at=T1)["attempt"]
        failed_attempt = service.attempt("transition", running_attempt, lease=facade_lease["lease"], target="failed", observed_at=T2, reason="bounded failure")["attempt"]
        canonical_retry = service.attempt("retry", failed_attempt, lease=facade_lease["lease"], created_at=T3, evidence_tuple_sha256=SHA_B, reason="new bounded evidence tuple")
        cases.append(("C07e-canonical-retry-creates-bound-successor", canonical_retry.get("ok") and canonical_retry["attempt"]["predecessor_attempt_id"] == failed_attempt["attempt_id"] and canonical_retry["attempt"]["retry_reason"] == "new bounded evidence tuple"))
        cases.append(("C07f-canonical-retry-rejects-unchanged-tuple", service.attempt("retry", failed_attempt, lease=facade_lease["lease"], created_at=T3, evidence_tuple_sha256=SHA_A, reason="same evidence tuple").get("reason_codes") == ["RETRY_EVIDENCE_TUPLE_UNCHANGED"]))
        cases.append(("C08-attempt-transition-parity", service.attempt("transition", facade_attempt["attempt"], lease=facade_lease["lease"], target="running", observed_at=T1) == transition_attempt(direct_attempt["attempt"], "running", T1)))
        cases.append(("C09-unsupported-fails-closed", service.lease("unknown", {})["reason_codes"] == ["LEASE_OPERATION_UNSUPPORTED"] and service.attempt("unknown", {})["reason_codes"] == ["ATTEMPT_OPERATION_UNSUPPORTED"]))
        oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": COMMIT}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        cases.append(("C10-validation-parity", service.validate(direct_attempt["attempt"], oracle, evidence, producer, validator, "independent", "pass") == build_validation(direct_attempt["attempt"], oracle, evidence, producer, validator, "independent", "pass")))
        conflicting = {**evidence[0], "evidence_id": "run-two", "sha256": SHA_A}
        cases.append(("C10b-conflict-set-must-match-canonical-scan", service.validate(direct_attempt["attempt"], oracle, [*evidence, conflicting], producer, validator, "independent", "pass", conflicts=[]).get("reason_codes") == ["VALIDATION_CONFLICT_SET_MISMATCH"]))
        merged = service.evidence("merge", [evidence])
        detected = service.evidence("detect-conflicts", evidence)
        cases.append(("C11-evidence-surface", merged.get("ok") and detected.get("ok") and service.evidence("unknown", {})["reason_codes"] == ["EVIDENCE_OPERATION_UNSUPPORTED"]))
        state_plan = service.plan_state("graph.json", facade_graph["graph"], SHA_A)
        cases.append(("C12-transaction-surface", state_plan.get("ok") and service.apply_state(state_plan["plan"], False, SHA_A)["reason_codes"] == ["WRITE_CONFIRMATION_REQUIRED"]))
        cases.append(("C13-storage-fixed", service.storage_boundary()["state"] == "project/orchestration" and not (agent / "project/orchestration/graph.json").exists()))
        cases.append(("C13b-unissued-graph-authority-blocked", service.build_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, nodes, authorities_by_task={"task_one": SHA_B}).get("reason_codes") == ["SERVICE_AUTHORITY_REQUIRED"]))
        forged_binding = dict(binding, authority_sha256=SHA_B)
        cases.append(("C13c-forged-lease-authority-blocked", service.lease("issue", [], binding=forged_binding, holder_id="worker-two", issued_at=T0, expires_at="2026-08-23T01:10:00Z").get("reason_codes") == ["SERVICE_AUTHORITY_REQUIRED"]))
        stale_ledger = {**ledger, "tasks": []}
        service._canonical_authority_inputs = lambda: (snapshot, stale_ledger, registry)
        cases.append(("C13d-stale-issued-authority-blocked", service.lease("heartbeat", facade_lease["lease"], generation=1, heartbeat_at=T1).get("reason_codes") == ["SERVICE_AUTHORITY_STALE"]))

    domain = TOOLS / "multi_agent_orchestration"
    back_edges = [path.name for path in domain.glob("*.py") if path.name != "service.py" and not path.name.startswith("test_") and "multi_agent_orchestration.service" in path.read_text(encoding="utf-8")]
    service_source = (domain / "service.py").read_text(encoding="utf-8")
    cases.append(("C14-one-way-service", not back_edges and "agent_os_cli" not in service_source and "agent_os_mcp_server" not in service_source))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
