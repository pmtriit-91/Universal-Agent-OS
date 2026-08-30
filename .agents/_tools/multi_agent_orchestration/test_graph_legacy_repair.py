#!/usr/bin/env python3
"""GL4 exact bounded repair for arbitrary finite graph overgrowth."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT, content_hash
from multi_agent_orchestration.test_graph_legacy_bootstrap import (
    SHA_A,
    T1,
    file_state,
    fixture,
    graph,
    has,
    seed_overflow,
)


def live_count(agent: Path) -> int:
    canonical = agent / "project/orchestration/graph.json"
    return int(canonical.is_file()) + len(list((agent / "project/orchestration/graphs").glob("*.json")))


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        legacy = seed_overflow(service, authorities, binding)
        service._transactions.live_record_limit = LIVE_RECORD_LIMIT + 2
        extra = graph(service, authorities, binding, LIVE_RECORD_LIMIT + 2, "2026-08-30T12:05:00Z")
        added = service.apply_state(service.plan_state(f"graphs/{extra['graph_id']}.json", extra, SHA_A)["plan"], True, SHA_A)
        service._transactions.live_record_limit = LIVE_RECORD_LIMIT
        legacy.append(extra)
        before = file_state(agent)
        missing = service.plan_graph_repair(legacy[0]["graph_id"])
        cases.append(("GL4-01-canonical-bootstrap-required-zero-write", has(missing, "GRAPH_REPAIR_BOOTSTRAP_REQUIRED") and file_state(agent) == before))
        cases.append(("GL4-02-invalid-plan-reason-stable", has(service.apply_graph_repair({}, True), "GRAPH_REPAIR_PLAN_INVALID") and file_state(agent) == before))
        candidate = graph(service, authorities, binding, 1, T1)
        boot = service.apply_graph_bootstrap(service.plan_graph_bootstrap(candidate, legacy[0]["graph_id"])["plan"], True)
        cases.append(("GL4-03-bootstrap-preserves-arbitrary-finite-count", added.get("ok") is True and boot.get("ok") is True and live_count(agent) == LIVE_RECORD_LIMIT + 2))
        canonical = agent / "project/orchestration/graph.json"
        canonical_raw = canonical.read_bytes(); canonical_document = json.loads(canonical_raw)
        canonical_document["generation"] += 1
        canonical.write_text(json.dumps(canonical_document, sort_keys=True, indent=2) + "\n")
        canonical_state = file_state(agent)
        canonical_rejected = service.plan_graph_repair(legacy[1]["graph_id"])
        cases.append(("GL4-03B-tampered-canonical-never-claims-complete", not canonical_rejected.get("ok") and not has(canonical_rejected, "GRAPH_LEGACY_REPAIR_COMPLETE") and file_state(agent) == canonical_state))
        canonical.write_bytes(canonical_raw)

        target = agent / f"project/orchestration/graphs/{legacy[1]['graph_id']}.json"
        original = target.read_bytes()
        original_certificate = next((agent / f"project/orchestration/admissions/graph/{legacy[1]['graph_id']}").glob("*.json")).read_bytes()
        tampered = json.loads(original)
        tampered["project_id"] = "other-project"; tampered["content_sha256"] = content_hash(tampered)
        target.write_text(json.dumps(tampered, sort_keys=True, indent=2) + "\n")
        conflict_state = file_state(agent)
        rejected = service.plan_graph_repair(legacy[1]["graph_id"])
        cases.append(("GL4-04-cross-project-or-tampered-zero-write", not rejected.get("ok") and file_state(agent) == conflict_state))
        target.write_bytes(original)
        history = agent / f"project/orchestration/history/graph/{legacy[1]['graph_id']}"
        history.mkdir(parents=True)
        history_state = file_state(agent)
        rejected = service.plan_graph_repair(legacy[1]["graph_id"])
        cases.append(("GL4-05-history-conflict-zero-write", not rejected.get("ok") and file_state(agent) == history_state))
        history.rmdir()

        before_plan = file_state(agent)
        planned = service.plan_graph_repair(legacy[1]["graph_id"])
        cases.append(("GL4-06-plan-read-only", planned.get("ok") is True and file_state(agent) == before_plan))
        denied = service.apply_graph_repair(planned["plan"], False)
        cases.append(("GL4-07-confirmation-required-zero-write", has(denied, "WRITE_CONFIRMATION_REQUIRED") and file_state(agent) == before_plan))
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        interrupted = service.apply_graph_repair(planned["plan"], True, test_fail_stage="after-history-publish")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        cases.append(("GL4-08-interruption-is-count-non-increasing", has(interrupted, "GRAPH_REPAIR_APPLY_INTERRUPTED") and live_count(agent) == LIVE_RECORD_LIMIT + 2))
        fresh, _, _ = fixture(agent)
        resumed = fresh.apply_graph_repair(planned["plan"], True)
        cases.append(("GL4-09-first-success-strictly-decreases", resumed.get("ok") is True and live_count(agent) == LIVE_RECORD_LIMIT + 1))

        second = fresh.plan_graph_repair(legacy[2]["graph_id"])
        applied = fresh.apply_graph_repair(second["plan"], True)
        cases.append(("GL4-10-second-success-reaches-limit", applied.get("ok") is True and live_count(agent) == LIVE_RECORD_LIMIT))
        records, inventory_error = fresh._transactions._record_inventory("graph", "graph_id")
        cases.append(("GL4-11-normal-inventory-restored", inventory_error is None and len(records) == LIVE_RECORD_LIMIT))
        completion_state = file_state(agent)
        complete = fresh.plan_graph_repair(legacy[3]["graph_id"])
        cases.append(("GL4-12-repair-exits-at-limit-zero-write", has(complete, "GRAPH_LEGACY_REPAIR_COMPLETE") and file_state(agent) == completion_state))
        archived = agent / f"project/orchestration/history/graph/{legacy[1]['graph_id']}"
        archived_certificates = list((archived / "admissions").glob("*.json"))
        cases.append(("GL4-13-exact-record-and-admission-history", (archived / "record.json").read_bytes() == original and len(archived_certificates) == 1 and archived_certificates[0].read_bytes() == original_certificate))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
