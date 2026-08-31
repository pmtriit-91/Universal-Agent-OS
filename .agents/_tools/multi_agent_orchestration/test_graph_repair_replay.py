#!/usr/bin/env python3
"""R1 durable graph-repair replay truth oracle."""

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

from test_graph_legacy_bootstrap import file_state, fixture, has
from test_graph_repair_terminal_recovery import interrupted_repair


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        _service, _authorities, _binding, _canonical, old, plan, interrupted = interrupted_repair(agent)
        shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
        fresh, _, _ = fixture(agent)
        first = fresh.apply_graph_repair(plan, True)
        cases.append(("R1-01-first-live-removal-reports-minus-one", has(interrupted, "GRAPH_REPAIR_APPLY_INTERRUPTED") and first.get("receipt", {}).get("live_count_delta") == -1))
        terminal_state = file_state(agent)
        replay = fresh.apply_graph_repair(plan, True)
        cases.append(("R1-02-terminal-replay-is-unchanged", replay.get("reason_codes") == ["GRAPH_REPAIR_ALREADY_APPLIED"] and replay.get("disposition") == "unchanged" and replay.get("live_count_delta") == 0))
        cases.append(("R1-03-terminal-replay-zero-durable-write", file_state(agent) == terminal_state))

        shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
        runtime_loss, _, _ = fixture(agent)
        before_runtime_loss_replay = file_state(agent)
        replay_after_loss = runtime_loss.apply_graph_repair(plan, True)
        cases.append(("R1-04-runtime-loss-replay-uses-durable-state", replay_after_loss.get("reason_codes") == ["GRAPH_REPAIR_ALREADY_APPLIED"] and replay_after_loss.get("live_count_delta") == 0 and file_state(agent) == before_runtime_loss_replay))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        _service, _authorities, _binding, _canonical, old, plan, _interrupted = interrupted_repair(agent)
        shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
        fresh, _, _ = fixture(agent)
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        crashed = fresh.apply_graph_repair(plan, True, test_fail_stage="after-live-removal")
        live = agent / f"project/orchestration/graphs/{old['graph_id']}.json"
        admissions = agent / f"project/orchestration/admissions/graph/{old['graph_id']}"
        cases.append(("R1-05-live-removal-crash-reached", has(crashed, "GRAPH_REPAIR_APPLY_INTERRUPTED") and not live.exists() and admissions.is_dir()))
        shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
        recovered, _, _ = fixture(agent)
        retried = recovered.apply_graph_repair(plan, True)
        cases.append(("R1-06-post-live-crash-finishes-with-zero-delta", retried.get("ok") is True and retried.get("receipt", {}).get("live_count_delta") == 0 and not admissions.exists()))
        completed = file_state(agent)
        last = recovered.apply_graph_repair(plan, True)
        cases.append(("R1-07-repeated-plan-remains-no-op", last.get("reason_codes") == ["GRAPH_REPAIR_ALREADY_APPLIED"] and last.get("disposition") == "unchanged" and file_state(agent) == completed))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
