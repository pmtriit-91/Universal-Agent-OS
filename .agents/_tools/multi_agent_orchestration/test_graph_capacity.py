#!/usr/bin/env python3
"""GL2A public graph distinct-create capacity boundary."""

from __future__ import annotations

import hashlib
import json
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
from test_graph_supersession_transaction import SHA_A, fixture, graph, has


def state(agent: Path) -> dict[str, str]:
    return {
        str(path.relative_to(agent)): hashlib.sha256(path.read_bytes()).hexdigest()
        for root in (
            agent / "project/orchestration",
            agent / "_runtime/orchestration",
        )
        if root.exists()
        for path in root.rglob("*")
        if path.is_file() and path.name != "apply.lock"
    }


def transaction_dirs(agent: Path) -> set[str]:
    root = agent / "_runtime/orchestration/transactions"
    return {path.name for path in root.iterdir() if path.is_dir()} if root.is_dir() else set()


def timestamp(sequence: int) -> str:
    value = datetime(2026, 8, 27, 5, tzinfo=timezone.utc) + timedelta(seconds=sequence)
    return value.isoformat().replace("+00:00", "Z")


def persist(service, target: str, document: dict) -> dict:
    planned = service.plan_state(target, document, SHA_A)
    assert planned.get("ok") is True, planned
    return service.apply_state(planned["plan"], True, SHA_A)


def main() -> int:
    cases: list[tuple[str, bool]] = []
    cases.append(("GL2A-01-production-limit-256", LIVE_RECORD_LIMIT == 256))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, authorities = fixture(agent)
        canonical = graph(service, binding, authorities, 1, timestamp(1))
        first = persist(service, "graph.json", canonical)
        cases.append(("GL2A-02-public-canonical-admitted", first.get("ok") is True))

        last_plural = None
        for sequence in range(2, LIVE_RECORD_LIMIT + 1):
            candidate = graph(service, binding, authorities, sequence, timestamp(sequence))
            admitted = persist(service, f"graphs/{candidate['graph_id']}.json", candidate)
            assert admitted.get("ok") is True, (sequence, admitted)
            last_plural = candidate
        inventory, inventory_error = service._transactions._record_inventory("graph", "graph_id")
        cases.append(("GL2A-03-public-255-to-256-succeeds", inventory_error is None and len(inventory) == LIVE_RECORD_LIMIT))

        overflow = graph(service, binding, authorities, LIVE_RECORD_LIMIT + 1, timestamp(LIVE_RECORD_LIMIT + 1))
        overflow_target = agent / f"project/orchestration/graphs/{overflow['graph_id']}.json"
        overflow_admission = agent / f"project/orchestration/admissions/graph/{overflow['graph_id']}"
        before, transaction_dirs_before = state(agent), transaction_dirs(agent)
        rejected = persist(service, f"graphs/{overflow['graph_id']}.json", overflow)
        after, transaction_dirs_after = state(agent), transaction_dirs(agent)
        cases.append(("GL2A-04-public-257-rejects-capacity", has(rejected, "LIVE_CAPACITY_EXHAUSTED") and rejected.get("kind") == "graph" and rejected.get("live_count") == LIVE_RECORD_LIMIT and rejected.get("live_limit") == LIVE_RECORD_LIMIT))
        cases.append(("GL2A-05-capacity-reject-zero-write", before == after and transaction_dirs_before == transaction_dirs_after and not overflow_target.exists() and not overflow_admission.exists()))

        assert last_plural is not None
        noop_before = state(agent)
        noop = persist(service, f"graphs/{last_plural['graph_id']}.json", last_plural)
        cases.append(("GL2A-06-existing-target-noop-at-limit", noop.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"] and state(agent) == noop_before))

        replaced = persist(service, "graph.json", overflow)
        prior_history = agent / f"project/orchestration/history/graph/{canonical['graph_id']}"
        inventory, inventory_error = service._transactions._record_inventory("graph", "graph_id")
        cases.append(("GL2A-07-canonical-replacement-count-neutral", replaced.get("ok") is True and inventory_error is None and len(inventory) == LIVE_RECORD_LIMIT))
        cases.append(("GL2A-08-canonical-replacement-preserves-supersession", prior_history.is_dir() and service._transactions.admitted_record("graph", overflow).get("ok") is True))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
