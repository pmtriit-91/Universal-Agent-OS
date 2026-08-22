#!/usr/bin/env python3
"""Focused deterministic DAG and ready-set checks."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.graph import derive_graph, derive_ready_set

SHA = "a" * 64
COMMIT = "b" * 40
NOW = "2026-08-22T03:00:00Z"


def node(task_id: str, *depends_on: str) -> dict:
    return {"task_id": task_id, "task_sha256": SHA, "scope_sha256": SHA, "depends_on": list(depends_on)}


def build(nodes: list[dict]) -> dict:
    return derive_graph("universal-agent-os", SHA, COMMIT, 1, NOW, nodes)


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    first = build([node("task_b", "task_a"), node("task_a")])
    second = build([node("task_a"), node("task_b", "task_a")])
    cases.append(("C01-deterministic-graph", first.get("ok") and first.get("graph") == second.get("graph")))
    cases.append(("C02-initial-ready-set", first.get("ready") == ["task_a"] and first.get("blocked") == [{"task_id": "task_b", "waiting_on": ["task_a"]}]))
    advanced = derive_ready_set(first["graph"], ["task_a"])
    cases.append(("C03-ready-after-completion", advanced.get("ready") == ["task_b"] and advanced.get("blocked") == []))
    parallel = build([node("task_c", "task_a", "task_b"), node("task_b"), node("task_a")])
    cases.append(("C04-parallel-ready-sorted", parallel.get("ready") == ["task_a", "task_b"]))
    cases.append(("C05-missing-dependency", has(build([node("task_a", "task_x")]), "DEPENDENCY_MISSING")))
    cases.append(("C06-self-dependency", has(build([node("task_a", "task_a")]), "DEPENDENCY_SELF")))
    cases.append(("C07-cycle", has(build([node("task_a", "task_b"), node("task_b", "task_a")]), "DEPENDENCY_CYCLE")))
    cases.append(("C08-duplicate-task", has(build([node("task_a"), node("task_a")]), "TASK_ID_DUPLICATE")))
    bad_hash = node("task_a")
    bad_hash["task_sha256"] = "bad"
    cases.append(("C09-invalid-node", has(build([bad_hash]), "GRAPH_NODE_INVALID")))
    cases.append(("C10-node-bound", has(build([node(f"task_{index:03d}") for index in range(257)]), "GRAPH_SIZE_INVALID")))
    cases.append(("C11-unknown-completion", has(derive_ready_set(first["graph"], ["task_x"]), "COMPLETED_TASK_UNKNOWN")))
    tampered = deepcopy(first["graph"])
    tampered["generation"] = 2
    cases.append(("C12-tampered-graph", has(derive_ready_set(tampered, []), "GRAPH_RECORD_INVALID")))
    cases.append(("C13-invalid-timestamp", has(derive_graph("universal-agent-os", SHA, COMMIT, 1, "today", [node("task_a")]), "GRAPH_HEADER_INVALID")))
    finished = derive_ready_set(first["graph"], ["task_a", "task_b"])
    cases.append(("C14-terminal-ready-empty", finished.get("ok") and finished.get("ready") == [] and finished.get("blocked") == []))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
