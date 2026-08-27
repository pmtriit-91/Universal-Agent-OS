"""I1a application-only preservation of durable orchestration membership."""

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

from multi_agent_orchestration.contracts import ADMISSION_PHYSICAL_LIMIT, ADMISSION_PROGRESS_LIMIT, document_bytes
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.test_certificate_capacity_compatibility import append_legacy

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-26T03:00:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 10, "max_source_test_lines": 260, "max_paths": 3}
ORACLE = {"oracle_id": "i1a", "kind": "tests", "reference": "tests/i1a", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "i1a-run", "kind": "test", "reference": "artifacts/i1a.json", "sha256": SHA_B, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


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


def tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if path.is_file():
            digest.update(path.relative_to(root).as_posix().encode())
            digest.update(path.read_bytes())
    return digest.hexdigest()


def canonical_chain(service: OrchestrationService, binding: dict, authority: dict) -> tuple[dict, dict, dict, dict]:
    nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
    graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": authority["authority_sha256"]})["graph"]
    graph_plan = service.plan_state(f"graphs/{graph['graph_id']}.json", graph, SHA_A)["plan"]
    if not service.apply_state(graph_plan, True, SHA_A).get("ok"):
        raise AssertionError("canonical graph apply failed")
    lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]
    attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    validation = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")["validation"]
    return graph, lease, attempt, validation


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory(prefix="aos17-i1a-") as temporary:
        base = Path(temporary)
        source, destination = base / "source/.agents", base / "destination/.agents"
        service, binding, authority = configured(source)
        graph, lease, attempt, validation = canonical_chain(service, binding, authority)
        lease_target = f"leases/{lease['lease_id']}.json"
        append_legacy(source, "lease", lease, lease_target, ADMISSION_PROGRESS_LIMIT)
        lease = service.lease("expire", lease, observed_at="2026-08-26T04:00:00Z")["lease"]
        lease_certificates = list((source / f"project/orchestration/admissions/lease/{lease['lease_id']}").glob("*.json"))
        source_state = source / "project/orchestration"
        cases.append(("I1a-source-terminal-reserve-4097", len(lease_certificates) == ADMISSION_PHYSICAL_LIMIT and lease["status"] == "expired"))
        cases.append(("I1a-source-chain-canonical", service._transactions.admitted_lineage(lease, attempt, validation).get("ok") is True))
        before = tree_digest(source_state)
        shutil.copytree(source_state, destination / "project/orchestration")
        copied = tree_digest(destination / "project/orchestration")
        cases.append(("I1a-application-state-byte-exact", before == copied))
        cases.append(("I1a-old-runtime-intentionally-omitted", not (destination / "_runtime/orchestration").exists()))

        fresh, fresh_binding, fresh_authority = configured(destination)
        cases.append(("I1a-current-task-authority-re-evaluated", fresh_authority.get("ok") is True and fresh_binding == binding))
        records = (("graph", graph), ("lease", lease), ("attempt", attempt), ("validation", validation))
        cases.append(("I1a-all-record-memberships-recognized", all(fresh._transactions.admitted_record(kind, record).get("ok") is True for kind, record in records)))
        copied_certificates = list((destination / f"project/orchestration/admissions/lease/{lease['lease_id']}").glob("*.json"))
        cases.append(("I1a-terminal-reserve-4097-byte-preserved", len(copied_certificates) == ADMISSION_PHYSICAL_LIMIT))
        cases.append(("I1a-admitted-lineage-recognized", fresh._transactions.admitted_lineage(lease, attempt, validation).get("ok") is True))
        cases.append(("I1a-runtime-recreation-does-not-change-application", tree_digest(destination / "project/orchestration") == copied))

        forged = issue_lease([], fresh_binding, "forger", T0, "2026-08-26T04:00:00Z")["lease"]
        forged_path = destination / f"project/orchestration/leases/{forged['lease_id']}.json"
        forged_path.write_bytes(document_bytes(forged))
        rejected = fresh._transactions.admitted_record("lease", forged)
        cases.append(("I1a-forged-nonadmitted-state-rejected", has(rejected, "LEASE_ADMISSION_STATE_INVALID") or has(rejected, "LEASE_NOT_ADMITTED")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
