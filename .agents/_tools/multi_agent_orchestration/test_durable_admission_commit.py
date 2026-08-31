"""Focused durable admission commit and runtime-loss checks."""

from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    content_hash,
    validate_admission_certificate,
)
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0, T1 = "2026-08-26T02:00:00Z", "2026-08-26T02:01:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def configured(agent: Path) -> tuple[OrchestrationService, dict, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    oracle = {"oracle_id": "d2a", "kind": "tests", "reference": "tests/d2a", "sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 26, 2, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)
    binding = {**{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
    return service, binding, authority, snapshot


def certificates(agent: Path, kind: str, record_id: str) -> list[Path]:
    return sorted((agent / f"project/orchestration/admissions/{kind}/{record_id}").glob("*.json"))


def issue(service: OrchestrationService, binding: dict) -> dict:
    return service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T03:00:00Z")["lease"]


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authority, _ = configured(agent)
        lease = issue(service, binding)
        lease_target = f"leases/{lease['lease_id']}.json"
        paths = certificates(agent, "lease", lease["lease_id"])
        first = json.loads(paths[0].read_text())
        cases.append(("D2A-01-create-pair", len(paths) == 1 and not validate_admission_certificate(first, target=lease_target, record=lease, authority={"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B})))

        updated = service.lease("heartbeat", lease, generation=1, heartbeat_at=T1)["lease"]
        paths = certificates(agent, "lease", lease["lease_id"])
        lineage = [json.loads(path.read_text()) for path in paths]
        lineage.sort(key=lambda item: item["admission_sequence"])
        cases.append(("D2A-02-update-lineage", len(lineage) == 2 and lineage[1]["previous_certificate_sha256"] == lineage[0]["content_sha256"] and lineage[1]["context_authority_sha256"] == authority["authority_sha256"]))

        transactions = agent / "_runtime/orchestration/transactions"
        receipt = next(json.loads(path.read_text()) for path in transactions.glob("*/receipt.json") if json.loads(path.read_text()).get("admission", {}).get("certificate_id") == lineage[1]["certificate_id"])
        journal = json.loads((transactions / receipt["transaction_id"] / "admission-index.json").read_text())
        cases.append(("D2A-03-journal-binds-pair", journal["target"] == lease_target and journal["record_sha256"] == receipt["after_sha256"] and journal["certificate_sha256"] == receipt["admission"]["certificate_sha256"]))

        shutil.rmtree(agent / "_runtime/orchestration")
        cases.append(("D2A-04-runtime-loss-preserves-membership", service.plan_state(lease_target, updated, SHA_A).get("ok") and (agent / "_runtime/orchestration").is_dir()))

        attempt = service.attempt("create", updated, budget={"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}, created_at=T0, evidence_tuple_sha256=SHA_A)["attempt"]
        attempt_certificate = json.loads(certificates(agent, "attempt", attempt["attempt_id"])[0].read_text())
        cases.append(("D2A-05-attempt-inherits-revalidated-context", attempt_certificate["context_authority_sha256"] == authority["authority_sha256"]))

        oracle = {"oracle_id": "d2a", "kind": "tests", "reference": "tests/d2a", "sha256": SHA_A}
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": HEAD}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        validation = service.validate(attempt, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        validation_certificate = json.loads(certificates(agent, "validation", validation["validation_id"])[0].read_text())
        cases.append(("D2A-06-validation-inherits-attempt-context", validation_certificate["context_authority_sha256"] == attempt_certificate["context_authority_sha256"]))

        nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
        graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": authority["authority_sha256"]})["graph"]
        graph_plan = service.plan_state("graph.json", graph, SHA_A)
        graph_apply = service.apply_state(graph_plan["plan"], True, SHA_A)
        graph_certificate = json.loads(certificates(agent, "graph", graph["graph_id"])[0].read_text())
        cases.append(("D2A-07-generic-apply-admits-graph", graph_apply.get("ok") and graph_certificate["context_authority_sha256"] == graph["source_ledger_sha256"]))

        before = (agent / "project/orchestration" / lease_target).read_bytes()
        before_count = len(certificates(agent, "lease", lease["lease_id"]))
        transaction_count = len(list(transactions.glob("*/receipt.json")))
        update_plan = service.plan_state(lease_target, updated, SHA_A)["plan"]
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        failed_record = service.apply_state(update_plan, True, SHA_A, test_fail_stage="after-replace")
        failed_certificate = service.apply_state(update_plan, True, SHA_A, test_fail_stage="after-certificate")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        exact_noop = {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}
        no_membership_write = (agent / "project/orchestration" / lease_target).read_bytes() == before and len(certificates(agent, "lease", lease["lease_id"])) == before_count and len(list(transactions.glob("*/receipt.json"))) == transaction_count
        cases.append(("D2A-08-same-byte-skips-record-failure-window", failed_record == exact_noop and no_membership_write))
        cases.append(("D2A-09-same-byte-skips-certificate-failure-window", failed_certificate == exact_noop and no_membership_write))

        create_graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 2, T1, nodes, authorities_by_task={"task_one": authority["authority_sha256"]})["graph"]
        create_plan = service.plan_state(f"graphs/{create_graph['graph_id']}.json", create_graph, SHA_A)["plan"]
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        failed_create = service.apply_state(create_plan, True, SHA_A, test_fail_stage="after-replace")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        cases.append(("D2A-10-create-window-deletes-record", has(failed_create, "APPLY_FAILED_ROLLED_BACK") and not (agent / "project/orchestration/graphs/failure.json").exists() and not certificates(agent, "graph", create_graph["graph_id"])))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _, _ = configured(agent)
        lease = issue(service, binding)
        target = f"leases/{lease['lease_id']}.json"
        certificate_path = certificates(agent, "lease", lease["lease_id"])[0]
        certificate = json.loads(certificate_path.read_text())
        certificate["record_sha256"] = SHA_A
        certificate_path.write_text(json.dumps(certificate, sort_keys=True, indent=2) + "\n")
        cases.append(("D2A-11-tampered-certificate-fails-closed", has(service.plan_state(target, lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _, snapshot = configured(agent)
        lease = issue(service, binding)
        snapshot["project_id"] = "copied-project"
        cases.append(("D2A-12-wrong-project-fails-closed", has(service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _, _ = configured(agent)
        lease = issue(service, binding)
        target = agent / f"project/orchestration/leases/{lease['lease_id']}.json"
        changed = dict(lease, holder_id="other-worker")
        changed["content_sha256"] = content_hash(changed)
        target.write_text(json.dumps(changed, sort_keys=True, indent=2) + "\n")
        cases.append(("D2A-13-wrong-record-fails-closed", has(service.plan_state(f"leases/{lease['lease_id']}.json", changed, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _, _ = configured(agent)
        lease = issue(service, binding)
        for path in certificates(agent, "lease", lease["lease_id"]):
            path.unlink()
        cases.append(("D2A-14-record-without-certificate-fails-closed", has(service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
