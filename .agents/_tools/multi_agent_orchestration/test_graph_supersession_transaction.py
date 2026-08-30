#!/usr/bin/env python3
"""B4c-a2 focused canonical graph supersession and recovery."""

from __future__ import annotations

import json
import os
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
T0, T1 = "2026-08-27T05:00:00Z", "2026-08-27T05:00:01Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    (agent / "project/orchestration").mkdir(parents=True)
    snapshot = {
        "available": True,
        "project_id": "universal-agent-os",
        "binding_sha256": SHA_A,
        "genesis_revision": 2,
        "genesis_source_sha256": SHA_B,
    }
    task = {
        "id": "task_one",
        "title": "Bounded",
        "owner": "worker-one",
        "scope": ["src/example.py"],
        "base_commit": HEAD,
        "status": "active",
        "claimed_at": T0,
        "updated_at": T0,
        "evidence": [],
    }
    ledger = {
        "schema_version": 2,
        "project_id": "universal-agent-os",
        "tasks": [task],
        "index": {
            "schema_version": 2,
            "path": "task-ledger/index.json",
            "sha256": SHA_A,
        },
    }
    registry = {
        "capabilities": {"standard_feature": {"mode": "STANDARD"}},
        "vendor_skills": {},
    }
    context = {
        "authoritative": True,
        "freshness_state": "FRESH",
        "git_head": HEAD,
        "task_ids": ["task_one"],
        "active_task_ledger_sha256": SHA_A,
        "capability_registry_sha256": SHA_B,
        "context_manifest_sha256": SHA_A,
    }
    service = OrchestrationService(
        agent, lambda: HEAD, lambda: datetime(2026, 8, 27, 5, tzinfo=timezone.utc)
    )
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    authority = service.evaluate_authority(
        {},
        {},
        {},
        task_id="task_one",
        current_commit=HEAD,
        capability_id="standard_feature",
        acceptance_oracle={
            "oracle_id": "b4ca2",
            "kind": "tests",
            "reference": "tests/b4ca2",
            "sha256": SHA_A,
        },
    )
    return service, authority["bindings"], {"task_one": authority["authority_sha256"]}


def graph(
    service: OrchestrationService,
    binding: dict,
    authorities: dict,
    generation: int,
    created_at: str,
) -> dict:
    nodes = [
        {
            "task_id": "task_one",
            "task_sha256": binding["task_sha256"],
            "scope_sha256": binding["scope_sha256"],
            "depends_on": [],
        }
    ]
    return service.build_graph(
        "universal-agent-os",
        SHA_A,
        HEAD,
        generation,
        created_at,
        nodes,
        authorities_by_task=authorities,
    )["graph"]


def prepared(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    service, binding, authorities = fixture(agent)
    first, second = (
        graph(service, binding, authorities, 1, T0),
        graph(service, binding, authorities, 2, T1),
    )
    first_plan = service.plan_state("graph.json", first, SHA_A)["plan"]
    assert service.apply_state(first_plan, True, SHA_A).get("ok")
    return service, first, second


def interrupted(
    agent: Path, stage: str
) -> tuple[OrchestrationService, dict, dict, dict]:
    service, first, second = prepared(agent)
    plan = service.plan_state("graph.json", second, SHA_A)["plan"]
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    result = service.apply_state(plan, True, SHA_A, test_fail_stage=stage)
    os.environ.pop("AGENT_OS_TEST_MODE", None)
    directory = next(
        path
        for path in (agent / "_runtime/orchestration/transactions").iterdir()
        if (path / "graph-supersession-index.json").exists()
    )
    return service, first, second, {"result": result, "transaction_id": directory.name}


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, second = prepared(agent)
        plan = service.plan_state("graph.json", second, SHA_A)["plan"]
        cases.append(
            (
                "B4CA2-01-plan-read-only",
                not (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).exists(),
            )
        )
        applied = service.apply_state(plan, True, SHA_A)
        history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
        receipt = json.loads((history / "retirement.json").read_text())
        cases.append(
            (
                "B4CA2-02-composite-preserves-prior",
                applied.get("ok") is True
                and history.is_dir()
                and receipt["closure_proof"]["kind"] == "admitted-successor",
            )
        )
        cases.append(
            (
                "B4CA2-03-successor-current-prior-not-live",
                service._transactions.admitted_record("graph", second).get("ok") is True
                and not (
                    agent
                    / f"project/orchestration/admissions/graph/{first['graph_id']}"
                ).exists(),
            )
        )
        before = sorted(
            str(path.relative_to(agent)) for path in agent.rglob("*") if path.is_file()
        )
        noop = service.apply_state(
            service.plan_state("graph.json", second, SHA_A)["plan"], True, SHA_A
        )
        after = sorted(
            str(path.relative_to(agent)) for path in agent.rglob("*") if path.is_file()
        )
        cases.append(
            (
                "B4CA2-04-same-byte-noop",
                noop.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"]
                and before == after,
            )
        )

    for stage, action in (
        ("after-history", "discard-history"),
        ("after-replace", "restore-old"),
        ("after-certificate", "finish-removal"),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, first, second, state = interrupted(agent, stage)
            recovery = service.plan_recovery(state["transaction_id"])
            planned_action = recovery.get("plan", {}).get("input", {}).get("action")
            recovered = (
                service.apply_recovery(recovery["plan"], True)
                if recovery.get("ok")
                else {}
            )
            expected = first if action != "finish-removal" else second
            cleanup_ok = (
                not (
                    agent
                    / f"project/orchestration/admissions/graph/{first['graph_id']}"
                ).exists()
                if action == "finish-removal"
                else not (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).exists()
            )
            cases.append(
                (
                    f"B4CA2-{len(cases) + 1:02d}-{stage}-recovers",
                    has(state["result"], "GRAPH_SUPERSESSION_APPLY_INTERRUPTED")
                    and planned_action == action
                    and recovered.get("ok") is True
                    and cleanup_ok
                    and service._transactions.admitted_record("graph", expected).get(
                        "ok"
                    )
                    is True,
                )
            )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authorities = fixture(agent)
        first, equal = (
            graph(service, binding, authorities, 1, T0),
            graph(service, binding, authorities, 1, T1),
        )
        service.apply_state(
            service.plan_state("graph.json", first, SHA_A)["plan"], True, SHA_A
        )
        applied = service.apply_state(
            service.plan_state("graph.json", equal, SHA_A)["plan"], True, SHA_A
        )
        cases.append(
            (
                "B4CA2-08-equal-label-explicit-transaction-succeeds",
                applied.get("ok") is True
                and service._transactions.admitted_record("graph", equal).get("ok")
                is True
                and (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).is_dir(),
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(
        json.dumps(
            {
                "ok": not failed,
                "passed": len(cases) - len(failed),
                "total": len(cases),
                "failed": failed,
            },
            indent=2,
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
