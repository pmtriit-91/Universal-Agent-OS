#!/usr/bin/env python3
"""DR4 focused graph supersession convergence after complete runtime loss."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.service import OrchestrationService
from test_graph_supersession_transaction import has, interrupted


def fresh(agent: Path, prior: OrchestrationService) -> OrchestrationService:
    service = OrchestrationService(agent, prior._transactions.head_reader, prior._transactions.now)
    service._canonical_authority_inputs = prior._canonical_authority_inputs
    return service


def runtime_loss(agent: Path, service: OrchestrationService) -> OrchestrationService:
    shutil.rmtree(agent / "_runtime/orchestration")
    return fresh(agent, service)


def state(agent: Path) -> list[tuple[str, str]]:
    return sorted(
        (str(path.relative_to(agent)), path.read_bytes().hex())
        for path in agent.rglob("*")
        if path.is_file() and "_runtime" not in path.parts
    )


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, old, _new, interrupted_state = interrupted(agent, "after-history")
        service = runtime_loss(agent, service)
        planned = service._graph_supersession.plan_durable_recovery(old["graph_id"])
        denied = service._graph_supersession.apply_durable_recovery(planned["plan"], False)
        applied = service._graph_supersession.apply_durable_recovery(planned["plan"], True)
        cases.append(("DR4-01-history-old-live-plans-rollback", planned["plan"]["input"]["action"] == "discard-history" and has(denied, "WRITE_CONFIRMATION_REQUIRED")))
        cases.append(("DR4-02-history-old-live-rolls-back", applied.get("ok") is True and not (agent / f"project/orchestration/history/graph/{old['graph_id']}").exists() and service._transactions.admitted_record("graph", old).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, old, _new, _ = interrupted(agent, "after-replace")
        service = runtime_loss(agent, service)
        before = state(agent)
        rejected = service._graph_supersession.plan_durable_recovery(old["graph_id"])
        cases.append(("DR4-03-unbound-new-live-conflicts", has(rejected, "GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, old, new, _ = interrupted(agent, "after-certificate")
        service = runtime_loss(agent, service)
        planned = service._graph_supersession.plan_durable_recovery(old["graph_id"])
        stale_plan = json.loads(json.dumps(planned["plan"]))
        old_admissions = agent / f"project/orchestration/admissions/graph/{old['graph_id']}"
        applied = service._graph_supersession.apply_durable_recovery(planned["plan"], True)
        cases.append(("DR4-04-admitted-successor-finishes-removal", planned["plan"]["input"]["action"] == "finish-removal" and applied.get("ok") is True and not old_admissions.exists() and service._transactions.admitted_record("graph", new).get("ok") is True))
        cases.append(("DR4-05-archived-old-never-current", service._transactions.admitted_record("graph", old).get("ok") is not True))
        cases.append(("DR4-06-finalized-history-terminal", service._graph_supersession.plan_durable_recovery(old["graph_id"]).get("terminal", {}).get("status") == "finalized"))
        cases.append(("DR4-07-replay-plan-cannot-double-remove", has(service._graph_supersession.apply_durable_recovery(stale_plan, True), "GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")))

    for name, mutation in (
        ("DR4-08-changed-old-live-conflicts", "live"),
        ("DR4-09-tampered-old-admission-conflicts", "admission"),
        ("DR4-10-unknown-old-admission-conflicts", "unknown"),
        ("DR4-11-corrupt-history-conflicts", "history"),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, old, _new, _ = interrupted(agent, "after-history")
            service = runtime_loss(agent, service)
            if mutation == "live":
                (agent / "project/orchestration/graph.json").write_text("{}\n", encoding="utf-8")
            elif mutation == "admission":
                next((agent / f"project/orchestration/admissions/graph/{old['graph_id']}").iterdir()).write_text("{}\n", encoding="utf-8")
            elif mutation == "unknown":
                (agent / f"project/orchestration/admissions/graph/{old['graph_id']}/unknown.json").write_text("{}\n", encoding="utf-8")
            else:
                (agent / f"project/orchestration/history/graph/{old['graph_id']}/retirement.json").write_text("{}\n", encoding="utf-8")
            before = state(agent)
            result = service._graph_supersession.plan_durable_recovery(old["graph_id"])
            cases.append((name, result.get("ok") is not True and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, old, _new, _ = interrupted(agent, "after-stage")
        service = runtime_loss(agent, service)
        cases.append(("DR4-12-prepublish-runtime-loss-is-local", has(service._graph_supersession.plan_durable_recovery(old["graph_id"]), "DURABLE_HISTORY_NOT_FOUND")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, old, _new, _ = interrupted(agent, "after-certificate")
        old_admissions = agent / f"project/orchestration/admissions/graph/{old['graph_id']}"
        for path in old_admissions.iterdir():
            path.unlink()
        service = runtime_loss(agent, service)
        planned = service._graph_supersession.plan_durable_recovery(old["graph_id"])
        applied = service._graph_supersession.apply_durable_recovery(planned["plan"], True)
        cases.append(("DR4-13-empty-residual-directory-is-removed", planned["plan"]["input"]["action"] == "finish-removal" and applied.get("ok") is True and not old_admissions.exists()))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
