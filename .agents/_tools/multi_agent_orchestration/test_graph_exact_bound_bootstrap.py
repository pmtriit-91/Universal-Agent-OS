#!/usr/bin/env python3
"""B1 exact 255/256 canonical bootstrap count-neutral trace."""

from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT
from test_graph_legacy_bootstrap import SHA_A, file_state, fixture, graph, has


def timestamp(sequence: int) -> str:
    value = datetime(2026, 8, 30, 12, tzinfo=timezone.utc) + timedelta(seconds=sequence)
    return value.isoformat().replace("+00:00", "Z")


def seed(agent: Path, count: int):
    service, authorities, binding = fixture(agent)
    records = []
    for sequence in range(1, count + 1):
        record = graph(service, authorities, binding, sequence, timestamp(sequence))
        target = f"graphs/{record['graph_id']}.json"
        plan = service.plan_state(target, record, SHA_A)["plan"]
        applied = service.apply_state(plan, True, SHA_A)
        if not applied.get("ok"):
            raise AssertionError((sequence, applied))
        records.append(record)
    return service, authorities, binding, records


def live_count(agent: Path) -> int:
    root = agent / "project/orchestration"
    return int((root / "graph.json").is_file()) + len(list((root / "graphs").glob("*.json")))


def main() -> int:
    cases: list[tuple[str, bool]] = []
    trace_255: list[int] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding, _records = seed(agent, LIVE_RECORD_LIMIT - 1)
        trace_255.append(live_count(agent))
        candidate = graph(service, authorities, binding, LIVE_RECORD_LIMIT, timestamp(LIVE_RECORD_LIMIT))
        plan = service.plan_state("graph.json", candidate, SHA_A)
        applied = service.apply_state(plan["plan"], True, SHA_A) if plan.get("ok") else plan
        trace_255.append(live_count(agent))
        cases.append(
            (
                "B1-01-255-uses-ordinary-canonical-create",
                applied.get("ok") is True
                and trace_255 == [LIVE_RECORD_LIMIT - 1, LIVE_RECORD_LIMIT]
                and not (agent / "project/orchestration/maintenance/graph-bootstrap-precommit").exists(),
            )
        )

    trace_256: list[int] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding, records = seed(agent, LIVE_RECORD_LIMIT)
        candidate = graph(service, authorities, binding, LIVE_RECORD_LIMIT + 1, timestamp(LIVE_RECORD_LIMIT + 1))
        before = file_state(agent)
        planned = service.plan_graph_bootstrap(candidate, records[0]["graph_id"])
        trace_256.append(live_count(agent))
        cases.append(
            (
                "B1-02-256-bootstrap-is-eligible-and-plan-read-only",
                planned.get("ok") is True and file_state(agent) == before,
            )
        )
        if planned.get("ok"):
            os.environ["AGENT_OS_TEST_MODE"] = "1"
            interrupted = service.apply_graph_bootstrap(
                planned["plan"], True, test_fail_stage="after-old-live-removal"
            )
            os.environ.pop("AGENT_OS_TEST_MODE", None)
            trace_256.append(live_count(agent))
            precommit = agent / "project/orchestration/maintenance/graph-bootstrap-precommit"
            cases.append(
                (
                    "B1-03-exact-bound-removal-precedes-canonical",
                    has(interrupted, "GRAPH_BOOTSTRAP_APPLY_INTERRUPTED")
                    and trace_256 == [LIVE_RECORD_LIMIT, LIVE_RECORD_LIMIT - 1]
                    and precommit.is_dir(),
                )
            )
            shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
            fresh, fresh_authorities, fresh_binding = fixture(agent)
            assert graph(fresh, fresh_authorities, fresh_binding, LIVE_RECORD_LIMIT + 1, timestamp(LIVE_RECORD_LIMIT + 1)) == candidate
            recovered = fresh.apply_graph_bootstrap(planned["plan"], True)
            trace_256.append(live_count(agent))
            history = agent / f"project/orchestration/history/graph/{records[0]['graph_id']}"
            cases.append(
                (
                    "B1-04-exact-bound-recovery-finishes-at-256",
                    recovered.get("ok") is True
                    and trace_256[-1] == LIVE_RECORD_LIMIT
                    and history.is_dir()
                    and not precommit.exists(),
                )
            )
        else:
            cases.extend(
                [
                    ("B1-03-exact-bound-removal-precedes-canonical", False),
                    ("B1-04-exact-bound-recovery-finishes-at-256", False),
                ]
            )
        cases.append(
            (
                "B1-05-no-transient-257-in-declared-trace",
                trace_256 == [LIVE_RECORD_LIMIT, LIVE_RECORD_LIMIT - 1, LIVE_RECORD_LIMIT]
                and max(trace_256) == LIVE_RECORD_LIMIT,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed, "trace_255": trace_255, "trace_256": trace_256}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
