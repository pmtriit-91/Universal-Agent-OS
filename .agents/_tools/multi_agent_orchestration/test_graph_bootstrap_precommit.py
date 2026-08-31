#!/usr/bin/env python3
"""G1A2 bootstrap durable-precommit crash, recovery and ambiguity oracle."""

from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import admission_certificate_path, document_bytes
from test_graph_legacy_bootstrap import SHA_A, T0, T1, file_state, fixture, graph, has

STAGES = (
    "after-precommit",
    "after-old-live-removal",
    "after-candidate-write",
    "after-candidate-admission",
    "after-terminal-history",
)


def seed(agent: Path):
    service, authorities, binding = fixture(agent)
    service._transactions.live_record_limit = 2
    records = []
    for generation, created_at in ((1, T0), (2, "2026-08-30T12:00:01Z")):
        record = graph(service, authorities, binding, generation, created_at)
        planned = service.plan_state(f"graphs/{record['graph_id']}.json", record, SHA_A)
        assert service.apply_state(planned["plan"], True, SHA_A).get("ok")
        records.append(record)
    service._transactions.live_record_limit = 1
    service._graph_repair._over_capacity_without_canonical = lambda: True
    candidate = graph(service, authorities, binding, 3, T1)
    plan = service.plan_graph_bootstrap(candidate, records[0]["graph_id"])["plan"]
    return service, authorities, binding, records, candidate, plan


def fresh(agent: Path, candidate: dict, *, changed: bool):
    service, authorities, binding = fixture(agent)
    if changed:
        original = service._canonical_authority_inputs
        snapshot, ledger, registry, context = original()
        changed_context = {**context, "git_head": "d" * 40}
        service._canonical_authority_inputs = lambda: (
            snapshot,
            ledger,
            registry,
            changed_context,
        )
        service._transactions.head_reader = lambda: "d" * 40
    else:
        assert graph(service, authorities, binding, 3, T1) == candidate
    service._graph_repair._over_capacity_without_canonical = lambda: True
    service._transactions.now = lambda: datetime(2026, 8, 30, 14, tzinfo=timezone.utc)
    return service


def live_count(agent: Path) -> int:
    root = agent / "project/orchestration"
    return int((root / "graph.json").is_file()) + len(list((root / "graphs").glob("*.json")))


def crash_matrix(changed: bool) -> bool:
    for stage in STAGES:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _authorities, _binding, records, candidate, plan = seed(agent)
            os.environ["AGENT_OS_TEST_MODE"] = "1"
            interrupted = service.apply_graph_bootstrap(plan, True, test_fail_stage=stage)
            os.environ.pop("AGENT_OS_TEST_MODE", None)
            if not has(interrupted, "GRAPH_BOOTSTRAP_APPLY_INTERRUPTED"):
                return False
            preterminal = stage in {"after-precommit", "after-old-live-removal", "after-candidate-write"}
            initial_history = agent / f"project/orchestration/history/graph/{records[0]['graph_id']}"
            if preterminal and initial_history.exists():
                return False
            shutil.rmtree(agent / "_runtime/orchestration", ignore_errors=True)
            recovered = fresh(agent, candidate, changed=changed).apply_graph_bootstrap(plan, True)
            precommit = agent / "project/orchestration/maintenance/graph-bootstrap-precommit"
            canonical = agent / "project/orchestration/graph.json"
            history = agent / f"project/orchestration/history/graph/{records[0]['graph_id']}"
            closure_durable = stage in {"after-candidate-admission", "after-terminal-history"}
            if changed and not closure_durable:
                old = agent / f"project/orchestration/graphs/{records[0]['graph_id']}.json"
                if not (
                    has(recovered, "GRAPH_BOOTSTRAP_PRECOMMIT_ABORTED")
                    and old.read_bytes() == document_bytes(records[0])
                    and not canonical.exists()
                    and not history.exists()
                    and live_count(agent) == 2
                    and not precommit.exists()
                ):
                    return False
            elif not (
                recovered.get("ok") is True
                and canonical.read_bytes() == document_bytes(candidate)
                and history.is_dir()
                and live_count(agent) == 2
                and not precommit.exists()
            ):
                return False
    return True


def main() -> int:
    cases: list[tuple[str, bool]] = []
    cases.append(("G1A2-01-same-authority-crash-matrix", crash_matrix(False)))
    cases.append(("G1A2-02-changed-authority-abort-or-finish-matrix", crash_matrix(True)))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding, _records, _candidate, plan = seed(agent)
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        interrupted = service.apply_graph_bootstrap(plan, True, test_fail_stage="after-precommit")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        before = file_state(agent)
        competing = graph(service, authorities, binding, 4, "2026-08-30T12:02:00Z")
        blocked = service.plan_state(f"graphs/{competing['graph_id']}.json", competing, SHA_A)
        repair_blocked = service.apply_graph_repair({}, True)
        cases.append(
            (
                "G1A2-03-unresolved-precommit-blocks-competing-graph-mutation",
                has(interrupted, "GRAPH_BOOTSTRAP_APPLY_INTERRUPTED")
                and has(blocked, "GRAPH_MAINTENANCE_RECOVERY_REQUIRED")
                and has(repair_blocked, "GRAPH_MAINTENANCE_RECOVERY_REQUIRED")
                and file_state(agent) == before,
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _authorities, _binding, records, _candidate, plan = seed(agent)
        snapshot = service._graph_repair._snapshot(plan["input"]["candidate"], records[0]["graph_id"])
        receipt = service._graph_repair._receipt(plan, snapshot["record"], snapshot["certificates"])
        history = agent / f"project/orchestration/history/graph/{records[0]['graph_id']}"
        (history / "admissions").mkdir(parents=True)
        (history / "record.json").write_bytes(snapshot["record_bytes"])
        for certificate in snapshot["certificates"]:
            name = Path(admission_certificate_path(certificate)).name
            (history / "admissions" / name).write_bytes(document_bytes(certificate))
        (history / "retirement.json").write_bytes(document_bytes(receipt))
        before = file_state(agent)
        ambiguous = service.apply_graph_bootstrap(plan, True)
        cases.append(
            (
                "G1A2-04-legacy-terminal-history-ambiguous-zero-write",
                has(ambiguous, "GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS")
                and file_state(agent) == before,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
