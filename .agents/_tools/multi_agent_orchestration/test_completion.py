"""Focused canonical completion eligibility and readiness composition checks."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B, SHA_C, SHA_D, SHA_E = "a" * 64, "b" * 64, "c" * 64, "e" * 64, "f" * 64
COMMIT = "d" * 40
T0, T1, T2 = "2026-08-23T01:00:00Z", "2026-08-23T01:01:00Z", "2026-08-23T01:02:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service = OrchestrationService(agent, lambda: COMMIT, lambda: __import__("datetime").datetime(2026, 8, 23, 1, tzinfo=__import__("datetime").timezone.utc))
        snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
        task = {"id": "task_one", "title": "Bounded task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": COMMIT, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
        task_two = {**task, "id": "task_two", "title": "Dependent task", "owner": "worker-two", "scope": ["src/other.py"]}
        ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task, task_two], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
        registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
        oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
        authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=oracle)
        second_authority = service.evaluate_authority({}, {}, {}, task_id="task_two", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=oracle)
        binding = {**{key: authority["bindings"][key] for key in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
        lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-23T01:10:00Z")["lease"]
        budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}
        initial = service.attempt("create", lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_A)["attempt"]
        evidence_refs = [{"reference": "artifacts/run.json", "sha256": SHA_B}]
        running = service.attempt("transition", initial, lease=lease, target="running", observed_at=T1, evidence_refs=evidence_refs)["attempt"]
        succeeded = service.attempt("transition", running, lease=lease, target="succeeded", observed_at=T2)["attempt"]
        no_evidence = service.attempt("create", lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_C)["attempt"]
        no_evidence_running = service.attempt("transition", no_evidence, lease=lease, target="running", observed_at=T1)["attempt"]
        no_evidence_success = service.attempt("transition", no_evidence_running, lease=lease, target="succeeded", observed_at=T2)["attempt"]
        nonterminal = service.attempt("create", lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_E)["attempt"]
        nonterminal = service.attempt("transition", nonterminal, lease=lease, target="running", observed_at=T1, evidence_refs=evidence_refs)["attempt"]
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": COMMIT}]
        other_evidence = [{**evidence[0], "evidence_id": "run-two", "reference": "artifacts/other.json", "sha256": SHA_C}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        passed = service.validate(succeeded, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        no_evidence_validation = service.validate(no_evidence_success, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        nonterminal_validation = service.validate(nonterminal, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        failed = service.validate(succeeded, oracle, evidence, producer, validator, "independent", "fail")["validation"]
        evidence_mismatch = service.validate(succeeded, oracle, other_evidence, producer, validator, "independent", "pass")["validation"]
        other_oracle = {**oracle, "oracle_id": "other", "sha256": SHA_C}
        oracle_mismatch = service.validate(succeeded, other_oracle, evidence, producer, validator, "independent", "pass")["validation"]
        second_initial = service.attempt("create", lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_D)["attempt"]
        second_running = service.attempt("transition", second_initial, lease=lease, target="running", observed_at=T1, evidence_refs=evidence_refs)["attempt"]
        second_success = service.attempt("transition", second_running, lease=lease, target="succeeded", observed_at=T2)["attempt"]
        second_validation = service.validate(second_success, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        graph_nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}, {"task_id": "task_two", "task_sha256": second_authority["bindings"]["task_sha256"], "scope_sha256": second_authority["bindings"]["scope_sha256"], "depends_on": ["task_one"]}]
        graph = service.build_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, graph_nodes, authorities_by_task={"task_one": authority["authority_sha256"], "task_two": second_authority["authority_sha256"]})["graph"]
        graph_plan = service.plan_state("graph.json", graph, SHA_A)
        graph_admission = service.apply_state(graph_plan["plan"], True, SHA_A)
        proof = {"attempt": succeeded, "validation": passed, "lease": lease}

        cases.append(("C01-raw-completed-ids-rejected", has(service.ready_set(graph, ["task_one"]), "COMPLETION_PROOFS_INVALID")))
        cases.append(("C02-success-without-evidence-rejected", has(service.completion_eligibility(no_evidence_success, no_evidence_validation, lease), "COMPLETION_EVIDENCE_REQUIRED")))
        cases.append(("C03-nonterminal-attempt-rejected", has(service.completion_eligibility(nonterminal, nonterminal_validation, lease), "COMPLETION_ATTEMPT_NOT_SUCCEEDED")))
        cases.append(("C04-failed-validation-rejected", has(service.completion_eligibility(succeeded, failed, lease), "COMPLETION_VALIDATION_NOT_PASS")))
        cases.append(("C05-validation-attempt-binding-required", has(service.completion_eligibility(succeeded, second_validation, lease), "COMPLETION_BINDING_MISMATCH")))
        cases.append(("C06-exact-evidence-binding-required", has(service.completion_eligibility(succeeded, evidence_mismatch, lease), "COMPLETION_EVIDENCE_MISMATCH")))
        cases.append(("C07-authority-oracle-binding-required", has(service.completion_eligibility(succeeded, oracle_mismatch, lease), "COMPLETION_ORACLE_MISMATCH")))
        eligible = service.completion_eligibility(succeeded, passed, lease)
        cases.append(("C08-composed-proof-eligible", eligible.get("ok") and eligible.get("task_id") == "task_one" and eligible.get("validator_relation") == "independent"))
        ready = service.ready_set(graph, [proof])
        cases.append(("C09-admitted-graph-proof-advances-readiness", graph_admission.get("ok") and ready.get("ok") and ready.get("ready") == ["task_two"] and ready.get("completed_task_ids") == ["task_one"]))
        mismatched_graph = derive_graph("universal-agent-os", SHA_A, COMMIT, 1, T0, [{**graph_nodes[0], "task_sha256": SHA_C}, graph_nodes[1]])["graph"]
        cases.append(("C10-graph-authority-binding-required", has(service.ready_set(mismatched_graph, [proof]), "SERVICE_GRAPH_NODE_AUTHORITY_MISMATCH")))
        service._canonical_authority_inputs = lambda: (snapshot, {**ledger, "tasks": []}, registry)
        cases.append(("C11-stale-authority-rejected", has(service.completion_eligibility(succeeded, passed, lease), "SERVICE_AUTHORITY_STALE")))

    failed_cases = [name for name, passed_case in cases if not passed_case]
    print(json.dumps({"ok": not failed_cases, "passed": len(cases) - len(failed_cases), "total": len(cases), "failed": failed_cases}, indent=2))
    return 0 if not failed_cases else 1


if __name__ == "__main__":
    sys.exit(main())
