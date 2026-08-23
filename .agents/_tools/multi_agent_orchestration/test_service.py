#!/usr/bin/env python3
"""Focused parity and one-way-boundary checks for the canonical service."""

from __future__ import annotations

import json
from pathlib import Path
import sys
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
T0, T1, T2 = "2026-08-23T01:00:00Z", "2026-08-23T01:01:00Z", "2026-08-23T01:02:00Z"


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service = OrchestrationService(agent, lambda: COMMIT, lambda: __import__("datetime").datetime(2026, 8, 23, 1, tzinfo=__import__("datetime").timezone.utc))
        nodes = [
            {"task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_A, "depends_on": []},
            {"task_id": "task_two", "task_sha256": SHA_B, "scope_sha256": SHA_B, "depends_on": ["task_one"]},
        ]
        direct_graph = derive_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, nodes)
        facade_graph = service.build_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, nodes)
        cases.append(("C01-graph-parity", facade_graph == direct_graph))
        cases.append(("C02-ready-parity", service.ready_set(facade_graph["graph"], ["task_one"]) == derive_ready_set(direct_graph["graph"], ["task_one"])))
        need = {"paths": 2, "source_test_lines": 200, "cases": 12, "seconds": 60, "concurrency": 1}
        envelope = {"max_paths": 5, "max_source_test_lines": 420, "max_cases": 18, "max_seconds": 300, "max_concurrency": 2, "allocated_concurrency": 0}
        cases.append(("C03-capacity-parity", service.admit(need, envelope) == admit_capacity(need, envelope)))
        assignment_need = {"required_capabilities": ["python"], "preferred_capabilities": ["tests"], "minimum_capacity": 1, "maximum_cost_units": 2}
        candidates = [{"candidate_id": "worker-one", "capabilities": ["python", "tests"], "available": True, "capacity_remaining": 2, "confidence": "high", "cost_units": 1}]
        cases.append(("C04-assignment-parity", service.assign(assignment_need, candidates) == recommend_assignment(assignment_need, candidates)))
        binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_A, "authority_sha256": SHA_A}
        direct_lease = issue_lease([], binding, "worker-one", T0, "2026-08-23T01:10:00Z")
        facade_lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-23T01:10:00Z")
        cases.append(("C05-lease-issue-parity", facade_lease == direct_lease))
        cases.append(("C06-lease-transition-parity", service.lease("heartbeat", facade_lease["lease"], generation=1, heartbeat_at=T1) == heartbeat_lease(direct_lease["lease"], 1, T1)))
        budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}
        direct_attempt = create_attempt(direct_lease["lease"], budget, T0, SHA_A)
        facade_attempt = service.attempt("create", facade_lease["lease"], budget=budget, created_at=T0, evidence_tuple_sha256=SHA_A)
        cases.append(("C07-attempt-create-parity", facade_attempt == direct_attempt))
        cases.append(("C08-attempt-transition-parity", service.attempt("transition", facade_attempt["attempt"], target="running", observed_at=T1) == transition_attempt(direct_attempt["attempt"], "running", T1)))
        cases.append(("C09-unsupported-fails-closed", service.lease("unknown", {})["reason_codes"] == ["LEASE_OPERATION_UNSUPPORTED"] and service.attempt("unknown", {})["reason_codes"] == ["ATTEMPT_OPERATION_UNSUPPORTED"]))
        oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": COMMIT}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        cases.append(("C10-validation-parity", service.validate(direct_attempt["attempt"], oracle, evidence, producer, validator, "independent", "pass") == build_validation(direct_attempt["attempt"], oracle, evidence, producer, validator, "independent", "pass")))
        merged = service.evidence("merge", [evidence])
        detected = service.evidence("detect-conflicts", evidence)
        cases.append(("C11-evidence-surface", merged.get("ok") and detected.get("ok") and service.evidence("unknown", {})["reason_codes"] == ["EVIDENCE_OPERATION_UNSUPPORTED"]))
        state_plan = service.plan_state("graph.json", facade_graph["graph"], SHA_A)
        cases.append(("C12-transaction-surface", state_plan.get("ok") and service.apply_state(state_plan["plan"], False, SHA_A)["reason_codes"] == ["WRITE_CONFIRMATION_REQUIRED"]))
        cases.append(("C13-storage-fixed", service.storage_boundary()["state"] == "project/orchestration" and not (agent / "project/orchestration/graph.json").exists()))

    domain = TOOLS / "multi_agent_orchestration"
    back_edges = [path.name for path in domain.glob("*.py") if path.name != "service.py" and not path.name.startswith("test_") and "multi_agent_orchestration.service" in path.read_text(encoding="utf-8")]
    service_source = (domain / "service.py").read_text(encoding="utf-8")
    cases.append(("C14-one-way-service", not back_edges and "agent_os_cli" not in service_source and "agent_os_mcp_server" not in service_source))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
