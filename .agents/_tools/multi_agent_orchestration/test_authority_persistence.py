"""Focused authority-aware persistence and recovery semantic re-admission checks."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt
from multi_agent_orchestration.contracts import content_hash
from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.validation import build_validation

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-25T01:00:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def configured(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    (agent / "project/orchestration").mkdir(parents=True, exist_ok=True)
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 25, 1, tzinfo=timezone.utc))
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    oracle = {"oracle_id": "b3", "kind": "tests", "reference": "tests/b3", "sha256": SHA_A}
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)
    binding = {**{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
    return service, binding, authority


def interrupt(agent: Path, target: str, before: bytes, txid: str) -> None:
    path = agent / "project/orchestration" / target
    path.parent.mkdir(parents=True, exist_ok=True)
    after = b'{"interrupted":true}\n'
    path.write_bytes(after)
    directory = agent / "_runtime/orchestration/transactions" / txid
    directory.mkdir(parents=True)
    index = {"schema_version": 1, "transaction_id": txid, "plan_id": "d" * 24, "plan_sha256": SHA_A, "target": target, "before_sha256": hashlib.sha256(before).hexdigest(), "after_sha256": hashlib.sha256(after).hexdigest(), "existed": True}
    index["content_sha256"] = content_hash(index)
    (directory / "backup.bin").write_bytes(before)
    (directory / "backup-index.json").write_text(json.dumps(index, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authority = configured(agent)
        nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
        canonical_graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": authority["authority_sha256"]})["graph"]
        synthetic_graph = derive_graph("universal-agent-os", SHA_A, HEAD, 2, T0, nodes)["graph"]
        cases.append(("C01-nonadmitted-graph-persistence-rejected", has(service.plan_state(f"graphs/{synthetic_graph['graph_id']}.json", synthetic_graph, SHA_A), "SERVICE_GRAPH_NOT_ADMITTED")))
        graph_plan = service.plan_state("graph.json", canonical_graph, SHA_A)
        graph_apply = service.apply_state(graph_plan["plan"], True, SHA_A)
        successor, _, _ = configured(agent)
        cases.append(("C02-canonical-graph-persists", graph_apply.get("ok") and json.loads((agent / "project/orchestration/graph.json").read_text()) == canonical_graph and successor.ready_set(canonical_graph, []).get("ready") == ["task_one"]))

        lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-25T02:00:00Z")["lease"]
        fabricated_lease = issue_lease([], binding, "fabricator", T0, "2026-08-25T02:00:00Z")["lease"]
        cases.append(("C03-nonadmitted-lease-persistence-rejected", has(service.plan_state(f"leases/{fabricated_lease['lease_id']}.json", fabricated_lease, SHA_A), "LEASE_NOT_ADMITTED")))
        canonical_lease = service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A)
        cases.append(("C04-canonical-lease-membership-persists", canonical_lease.get("ok") and service.apply_state(canonical_lease["plan"], True, SHA_A).get("ok")))
        fabricated_attempt = create_attempt(lease, {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}, T0, SHA_B)["attempt"]
        cases.append(("C05-nonadmitted-attempt-persistence-rejected", has(service.plan_state(f"attempts/{fabricated_attempt['attempt_id']}.json", fabricated_attempt, SHA_A), "ATTEMPT_NOT_ADMITTED")))
        admitted_attempt = service.attempt("create", lease, budget={"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}, created_at=T0, evidence_tuple_sha256=SHA_A)["attempt"]
        oracle = {"oracle_id": "b3", "kind": "tests", "reference": "tests/b3", "sha256": SHA_A}
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": HEAD}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        fabricated_validation = build_validation(admitted_attempt, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        cases.append(("C06-nonadmitted-validation-persistence-rejected", has(service.plan_state(f"validations/{fabricated_validation['validation_id']}.json", fabricated_validation, SHA_A), "VALIDATION_NOT_ADMITTED")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 25, 1, tzinfo=timezone.utc))
        target = f"leases/{fabricated_lease['lease_id']}.json"
        before = (json.dumps(fabricated_lease, sort_keys=True, indent=2) + "\n").encode()
        interrupt(agent, target, before, "e" * 24)
        recovered = service.apply_recovery(service.plan_recovery("e" * 24)["plan"], True)
        cases.append(("C07-recovered-synthetic-state-not-readmitted", recovered.get("ok") and recovered["receipt"]["semantic_re_admission"] == "rejected" and has(service.plan_state(target, fabricated_lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-25T02:00:00Z")["lease"]
        target = f"leases/{lease['lease_id']}.json"
        before = (agent / "project/orchestration" / target).read_bytes()
        interrupt(agent, target, before, "f" * 24)
        recovered = service.apply_recovery(service.plan_recovery("f" * 24)["plan"], True)
        cases.append(("C08-recovered-canonical-state-readmitted", recovered.get("ok") and recovered["receipt"]["semantic_re_admission"] == "admitted" and service.plan_state(target, lease, SHA_A).get("ok")))
        shutil.rmtree(agent / "_runtime/orchestration")
        runtime_loss_admitted = service.plan_state(target, lease, SHA_A).get("ok")
        certificate = next((agent / f"project/orchestration/admissions/lease/{lease['lease_id']}").glob("*.json"))
        certificate.unlink()
        certificate_loss_rejected = has(service.plan_state(target, lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")
        cases.append(("C09-runtime-loss-preserves-durable-admission", runtime_loss_admitted and certificate_loss_rejected))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
