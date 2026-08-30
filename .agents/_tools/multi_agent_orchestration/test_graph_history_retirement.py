#!/usr/bin/env python3
"""B4c-a1 focused stale graph retirement policy."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-27T05:00:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    (agent / "project/orchestration").mkdir(parents=True)
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 27, 5, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle={"oracle_id": "b4ca1", "kind": "tests", "reference": "tests/b4ca1", "sha256": SHA_A})
    return service, {"task_one": authority["authority_sha256"]}, authority["bindings"]


def graph(service: OrchestrationService, authorities: dict, binding: dict, generation: int) -> dict:
    nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
    return service.build_graph("universal-agent-os", SHA_A, HEAD, generation, T0, nodes, authorities_by_task=authorities)["graph"]


def admit(service: OrchestrationService, target: str, document: dict) -> dict:
    return service.apply_state(service.plan_state(target, document, SHA_A)["plan"], True, SHA_A)


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        first, second = graph(service, authorities, binding, 1), graph(service, authorities, binding, 2)
        admit(service, f"graphs/{first['graph_id']}.json", first)
        only = service.plan_retirement("graph", first["graph_id"])
        cases.append(("B4CA1-01-only-current-plural-rejects", has(only, "RETIREMENT_RECORD_INELIGIBLE")))
        admit(service, "graph.json", second)
        planned = service.plan_retirement("graph", first["graph_id"])
        proof = planned.get("plan", {}).get("input", {}).get("closure_proof", {})
        canonical_sha256 = hashlib.sha256((agent / "project/orchestration/graph.json").read_bytes()).hexdigest()
        cases.append(("B4CA1-02-newer-canonical-authorizes-plan", planned.get("ok") is True and proof == {"kind": "admitted-successor", "reference": "graph.json", "sha256": canonical_sha256}))
        applied = service.apply_retirement(planned["plan"], True)
        history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
        cases.append(("B4CA1-03-stale-plural-retires", applied.get("ok") is True and history.is_dir() and not (agent / f"project/orchestration/graphs/{first['graph_id']}.json").exists()))
        cases.append(("B4CA1-04-history-cannot-reauthorize", has(service._transactions.admitted_record("graph", first), "ORCHESTRATION_RECORD_RETIRED")))
        cases.append(("B4CA1-05-current-canonical-cannot-retire", has(service.plan_retirement("graph", second["graph_id"]), "RETIREMENT_RECORD_INELIGIBLE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        first, second = graph(service, authorities, binding, 1), graph(service, authorities, binding, 2)
        admit(service, f"graphs/{first['graph_id']}.json", first)
        admit(service, f"graphs/{second['graph_id']}.json", second)
        cases.append(("B4CA1-06-plural-label-cannot-select-successor", has(service.plan_retirement("graph", first["graph_id"]), "RETIREMENT_RECORD_INELIGIBLE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        first, left, right = graph(service, authorities, binding, 1), graph(service, authorities, binding, 2), graph(service, authorities, binding, 3)
        right = {**right, "created_at": "2026-08-27T05:00:01Z", "generation": 2}
        from multi_agent_orchestration.contracts import content_hash
        right["content_sha256"] = content_hash(right)
        right["graph_id"] = "graph-" + right["content_sha256"][:24]
        right["content_sha256"] = content_hash(right)
        admit(service, f"graphs/{first['graph_id']}.json", first)
        admit(service, f"graphs/{left['graph_id']}.json", left)
        service._issued_graphs[right["content_sha256"]] = service._issued_graphs[left["content_sha256"]]
        admit(service, "graph.json", right)
        planned = service.plan_retirement("graph", first["graph_id"])
        proof = planned.get("plan", {}).get("input", {}).get("closure_proof", {})
        cases.append(("B4CA1-07-equal-generation-canonical-proof-authorizes", planned.get("ok") is True and proof.get("reference") == "graph.json"))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
