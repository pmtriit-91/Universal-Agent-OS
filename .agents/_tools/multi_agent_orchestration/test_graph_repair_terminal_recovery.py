#!/usr/bin/env python3
"""G1B committed graph repair cleanup across canonical/provenance drift."""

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

from multi_agent_orchestration.contracts import content_hash, document_bytes
from test_graph_legacy_bootstrap import SHA_A, T0, T1, file_state, fixture, graph, has


def persist(service, target: str, record: dict) -> dict:
    plan = service.plan_state(target, record, SHA_A)["plan"]
    return service.apply_state(plan, True, SHA_A)


def interrupted_repair(agent: Path):
    service, authorities, binding = fixture(agent)
    canonical = graph(service, authorities, binding, 1, T0)
    old = graph(service, authorities, binding, 2, "2026-08-30T12:00:01Z")
    assert persist(service, "graph.json", canonical).get("ok")
    assert persist(service, f"graphs/{old['graph_id']}.json", old).get("ok")
    required = service._graph_repair._canonical()
    service._graph_repair._repair_required = lambda: {**required, "plural_count_floor": 256}
    plan = service.plan_graph_repair(old["graph_id"])["plan"]
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    interrupted = service.apply_graph_repair(plan, True, test_fail_stage="after-history-publish")
    os.environ.pop("AGENT_OS_TEST_MODE", None)
    return service, authorities, binding, canonical, old, plan, interrupted


def changed_fresh(agent: Path):
    service, _authorities, _binding = fixture(agent)
    snapshot, ledger, registry, context = service._canonical_authority_inputs()
    changed = {**context, "git_head": "d" * 40}
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, changed)
    service._transactions.head_reader = lambda: "d" * 40
    return service


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding, _canonical, old, plan, interrupted = interrupted_repair(agent)
        history = agent / f"project/orchestration/history/graph/{old['graph_id']}"
        old_live = agent / f"project/orchestration/graphs/{old['graph_id']}.json"
        old_admissions = agent / f"project/orchestration/admissions/graph/{old['graph_id']}"
        cases.append(
            (
                "G1B-01-terminal-history-committed-before-cleanup",
                has(interrupted, "GRAPH_REPAIR_APPLY_INTERRUPTED")
                and history.is_dir()
                and old_live.is_file()
                and old_admissions.is_dir(),
            )
        )
        history_before = file_state(agent)
        successor = graph(service, authorities, binding, 3, T1)
        assert persist(service, "graph.json", successor).get("ok")
        canonical_path = agent / "project/orchestration/graph.json"
        successor_raw = canonical_path.read_bytes()
        terminal_bytes = {
            str(path.relative_to(history)): path.read_bytes()
            for path in history.rglob("*")
            if path.is_file()
        }
        shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
        recovered = changed_fresh(agent).apply_graph_repair(plan, True)
        cases.append(
            (
                "G1B-02-terminal-cleanup-survives-canonical-and-context-drift",
                recovered.get("ok") is True
                and not old_live.exists()
                and not old_admissions.exists(),
            )
        )
        cases.append(
            (
                "G1B-03-recovery-never-rewrites-new-canonical",
                canonical_path.read_bytes() == successor_raw
                and json.loads(successor_raw) == successor,
            )
        )
        cases.append(
            (
                "G1B-04-terminal-history-remains-byte-identical",
                terminal_bytes
                == {
                    str(path.relative_to(history)): path.read_bytes()
                    for path in history.rglob("*")
                    if path.is_file()
                }
                and bool(history_before),
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        _service, _authorities, _binding, _canonical, old, plan, _interrupted = interrupted_repair(agent)
        old_live = agent / f"project/orchestration/graphs/{old['graph_id']}.json"
        cross_project = {**old, "project_id": "other-project"}
        cross_project["content_sha256"] = content_hash(cross_project)
        old_live.write_bytes(document_bytes(cross_project))
        before = file_state(agent)
        rejected = changed_fresh(agent).apply_graph_repair(plan, True)
        cases.append(
            (
                "G1B-05-cross-project-old-residue-fails-closed",
                has(rejected, "GRAPH_REPAIR_STATE_CONFLICT")
                and file_state(agent) == before,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
