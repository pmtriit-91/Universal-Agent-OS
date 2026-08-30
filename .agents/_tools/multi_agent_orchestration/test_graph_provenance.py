#!/usr/bin/env python3
"""Canonical graph provenance and authoritative-readiness regressions."""

from __future__ import annotations

import json
import hashlib
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.contracts import canonical_bytes

LEDGER, OTHER = "a" * 64, "b" * 64
TASK_COMMIT, HEAD, WRONG = "c" * 40, "d" * 40, "e" * 40
CREATED = "2026-08-25T03:40:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def main() -> int:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": OTHER, "genesis_revision": 2, "genesis_source_sha256": LEDGER}
    task = {"id": "task_one", "title": "Bounded graph task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": TASK_COMMIT, "status": "active", "claimed_at": CREATED, "updated_at": CREATED, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": LEDGER}}
    ledger_sha256 = hashlib.sha256(canonical_bytes(ledger)).hexdigest()
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"]}
    oracle = {"oracle_id": "a2", "kind": "tests", "reference": "tests/a2", "sha256": LEDGER}
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 25, 3, 40, tzinfo=timezone.utc))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=TASK_COMMIT, capability_id="standard_feature", acceptance_oracle=oracle)
        binding = authority["bindings"]
        nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
        authorities = {"task_one": authority["authority_sha256"]}

        cases.append(("C01-wrong-source-commit-rejected", has(service.build_graph("universal-agent-os", ledger_sha256, WRONG, 1, CREATED, nodes, authorities_by_task=authorities), "SERVICE_GRAPH_SOURCE_COMMIT_MISMATCH")))
        cases.append(("C02-wrong-ledger-digest-rejected", has(service.build_graph("universal-agent-os", OTHER, HEAD, 1, CREATED, nodes, authorities_by_task=authorities), "SERVICE_GRAPH_LEDGER_MISMATCH")))
        graph = service.build_graph("universal-agent-os", ledger_sha256, HEAD, 1, CREATED, nodes, authorities_by_task=authorities)["graph"]
        planned = service.plan_state(f"graphs/{graph['graph_id']}.json", graph, LEDGER)
        cases.append(("C03-unpersisted-candidate-can-plan", planned.get("ok") is True))
        cases.append(("C04-unpersisted-candidate-is-not-current", has(service.ready_set(graph, []), "GRAPH_CURRENT_MEMBERSHIP_REQUIRED")))
        persisted = service.apply_state(planned["plan"], True, LEDGER)
        cases.append(("C05-durable-live-admission-authorizes-current", persisted.get("ok") is True and service.ready_set(graph, []).get("ready") == ["task_one"]))

        restarted = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 25, 3, 40, tzinfo=timezone.utc))
        restarted._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        cases.append(("C06-fresh-service-authorizes-durable-current", restarted.ready_set(graph, []).get("ready") == ["task_one"]))

        successor = service.build_graph("universal-agent-os", ledger_sha256, HEAD, 2, "2026-08-25T03:40:01Z", nodes, authorities_by_task=authorities)["graph"]
        successor_plan = service.plan_state("graph.json", successor, LEDGER)
        successor_applied = service.apply_state(successor_plan["plan"], True, LEDGER)
        retired = service.apply_retirement(service.plan_retirement("graph", graph["graph_id"])["plan"], True)
        cases.append(("C07-retirement-publishes-history", successor_applied.get("ok") is True and retired.get("ok") is True))
        cases.append(("C08-stale-issued-cache-cannot-reauthorize-retired", has(service.ready_set(graph, []), "GRAPH_RECORD_RETIRED")))
        cases.append(("C09-fresh-service-current-successor-authorizes", restarted.ready_set(successor, []).get("ready") == ["task_one"]))

        synthetic = derive_graph("universal-agent-os", ledger_sha256, HEAD, 2, CREATED, nodes)["graph"]
        cases.append(("C10-synthetic-current-readiness-rejected", has(service.ready_set(synthetic, []), "GRAPH_CURRENT_MEMBERSHIP_REQUIRED")))
        cases.append(("C11-explicit-simulation-remains-pure", service.simulate_ready_set(synthetic, []).get("ready") == ["task_one"]))
        restarted._canonical_authority_inputs = lambda: (snapshot, ledger, registry, {**context, "git_head": WRONG})
        cases.append(("C12-stale-persisted-graph-provenance-rejected", has(restarted.ready_set(successor, []), "SERVICE_GRAPH_SOURCE_COMMIT_MISMATCH")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
