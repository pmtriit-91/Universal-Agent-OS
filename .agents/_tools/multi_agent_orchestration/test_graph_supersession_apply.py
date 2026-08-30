#!/usr/bin/env python3
"""B4c-a2a independent composite graph apply review."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from test_graph_supersession_transaction import (
    SHA_A,
    T0,
    T1,
    fixture,
    graph,
    has,
    prepared,
)


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, second = prepared(agent)
        plan = service.plan_state("graph.json", second, SHA_A)["plan"]
        cases.append(
            (
                "B4CA2A-01-plan-read-only",
                not (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).exists(),
            )
        )
        applied = service.apply_state(plan, True, SHA_A)
        history = agent / f"project/orchestration/history/graph/{first['graph_id']}"
        retirement = json.loads((history / "retirement.json").read_text())
        cases.append(
            (
                "B4CA2A-02-history-before-successor-complete",
                applied.get("ok") is True
                and retirement["record_id"] == first["graph_id"]
                and retirement["closure_proof"]["kind"] == "admitted-successor",
            )
        )
        cases.append(
            (
                "B4CA2A-03-successor-admitted-prior-membership-removed",
                service._transactions.admitted_record("graph", second).get("ok") is True
                and not (
                    agent
                    / f"project/orchestration/admissions/graph/{first['graph_id']}"
                ).exists(),
            )
        )
        cases.append(
            (
                "B4CA2A-04-same-byte-noop",
                service.apply_state(
                    service.plan_state("graph.json", second, SHA_A)["plan"], True, SHA_A
                ).get("reason_codes")
                == ["ORCHESTRATION_STATE_UNCHANGED"],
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
                "B4CA2A-05-equal-generation-explicit-supersession",
                applied.get("ok") is True
                and service._transactions.admitted_record("graph", equal).get("ok")
                is True
                and (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).is_dir(),
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authorities = fixture(agent)
        first, replacement = (
            graph(service, binding, authorities, 2147483647, T0),
            graph(service, binding, authorities, 2147483647, T1),
        )
        service.apply_state(
            service.plan_state("graph.json", first, SHA_A)["plan"], True, SHA_A
        )
        applied = service.apply_state(
            service.plan_state("graph.json", replacement, SHA_A)["plan"], True, SHA_A
        )
        cases.append(
            (
                "B4CA2A-06-generation-max-has-no-dead-end",
                applied.get("ok") is True
                and service._transactions.admitted_record("graph", replacement).get("ok")
                is True,
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authorities = fixture(agent)
        first, replacement = (
            graph(service, binding, authorities, 2, T0),
            graph(service, binding, authorities, 1, T1),
        )
        service.apply_state(
            service.plan_state("graph.json", first, SHA_A)["plan"], True, SHA_A
        )
        applied = service.apply_state(
            service.plan_state("graph.json", replacement, SHA_A)["plan"], True, SHA_A
        )
        cases.append(
            (
                "B4CA2A-07-lower-generation-explicit-supersession",
                applied.get("ok") is True
                and service._transactions.admitted_record("graph", replacement).get("ok")
                is True,
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, first, second = prepared(agent)
        old_bytes = (agent / "project/orchestration/graph.json").read_bytes()
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        interrupted = service.apply_state(
            service.plan_state("graph.json", second, SHA_A)["plan"],
            True,
            SHA_A,
            test_fail_stage="after-history",
        )
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        cases.append(
            (
                "B4CA2A-08-interruption-never-overwrites-history",
                has(interrupted, "GRAPH_SUPERSESSION_APPLY_INTERRUPTED")
                and (
                    agent / f"project/orchestration/history/graph/{first['graph_id']}"
                ).is_dir()
                and (agent / "project/orchestration/graph.json").read_bytes()
                == old_bytes,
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
