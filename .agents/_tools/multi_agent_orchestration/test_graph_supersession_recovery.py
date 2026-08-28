#!/usr/bin/env python3
"""B4c-a2b independent composite graph recovery review."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import content_hash, document_bytes
from multi_agent_orchestration.transactions import _json_bytes
from test_graph_supersession_transaction import has, interrupted


def index_path(agent: Path, transaction_id: str) -> Path:
    return (
        agent
        / "_runtime/orchestration/transactions"
        / transaction_id
        / "graph-supersession-index.json"
    )


def main() -> int:
    cases: list[tuple[str, bool]] = []
    stages = (
        ("after-stage", "discard-staging", "old"),
        ("after-history", "discard-history", "old"),
        ("after-replace", "restore-old", "old"),
        ("after-certificate", "finish-removal", "new"),
    )
    for stage, action, expected_state in stages:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, first, second, state = interrupted(agent, stage)
            recovery = service.plan_recovery(state["transaction_id"])
            plan = recovery.get("plan", {})
            history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
            old_admissions = (
                agent / f"project/orchestration/admissions/graph/{first['graph_id']}"
            )
            denied = service.apply_recovery(plan, False)
            applied = service.apply_recovery(plan, True)
            expected = first if expected_state == "old" else second
            terminal = service.plan_recovery(state["transaction_id"])
            cleanup_ok = (
                history.is_dir() and not old_admissions.exists()
                if action == "finish-removal"
                else not history.exists() and old_admissions.is_dir()
            )
            cases.append(
                (
                    f"B4CA2B-{len(cases) + 1:02d}-{stage}",
                    has(state["result"], "GRAPH_SUPERSESSION_APPLY_INTERRUPTED")
                    and plan.get("input", {}).get("action") == action
                    and has(denied, "WRITE_CONFIRMATION_REQUIRED")
                    and applied.get("ok") is True
                    and cleanup_ok
                    and service._transactions.admitted_record("graph", expected).get(
                        "ok"
                    )
                    is True
                    and has(
                        terminal,
                        "GRAPH_SUPERSESSION_RECOVERY_ALREADY_TERMINAL",
                    ),
                )
            )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, _, state = interrupted(agent, "after-history")
        path = index_path(agent, state["transaction_id"])
        index = json.loads(path.read_text())
        index["plan_id"] = "0" * 24
        index["plan_sha256"] = "0" * 64
        index["content_sha256"] = content_hash(index)
        path.write_bytes(_json_bytes(index))
        rejected = service.plan_recovery(state["transaction_id"])
        history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
        cases.append(
            (
                "B4CA2B-05-rehashed-index-cannot-rebind-history",
                has(rejected, "GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
                and history.is_dir(),
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, _, state = interrupted(agent, "after-history")
        recovery = service.plan_recovery(state["transaction_id"])
        path = index_path(agent, state["transaction_id"])
        index = json.loads(path.read_text())
        index["plan_sha256"] = "0" * 64
        index["content_sha256"] = content_hash(index)
        path.write_bytes(_json_bytes(index))
        stale = service.apply_recovery(recovery["plan"], True)
        history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
        cases.append(
            (
                "B4CA2B-06-stale-plan-is-non-mutating",
                has(stale, "GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
                and history.is_dir()
                and (agent / "project/orchestration/graph.json").read_bytes()
                == document_bytes(first),
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, _, state = interrupted(agent, "after-history")
        extra = (
            agent
            / f"project/orchestration/admissions/graph/{first['graph_id']}/unexpected"
        )
        extra.mkdir()
        rejected = service.plan_recovery(state["transaction_id"])
        cases.append(
            (
                "B4CA2B-07-extra-admission-entry-fails-closed",
                has(rejected, "GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
                and extra.is_dir(),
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
