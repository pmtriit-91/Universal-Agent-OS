#!/usr/bin/env python3
"""B4a focused lease retirement, dependency and generation-head checks."""

from __future__ import annotations

import json
import hashlib
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import document_bytes, validate_lease_generation_head
from multi_agent_orchestration.test_live_inventory import BUDGET, SHA_A, fixture, has, issue, terminal


def head(agent: Path) -> dict:
    return json.loads((agent / "project/orchestration/history/indexes/lease-generation/task_one.json").read_text(encoding="utf-8"))


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        active = issue(service, binding, 0)["lease"]
        attempt = service.attempt("create", active, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        lease = terminal(service, active, 1)["lease"]
        blocked = service.plan_retirement("lease", lease["lease_id"])
        cases.append(("B4A-01-live-dependent-attempt-blocks-retirement", has(blocked, "RETIREMENT_DEPENDENCY_LIVE")))

        attempt = service.attempt("cancel", attempt, lease=lease, cancelled_at="2026-08-27T05:03:00Z", reason="bounded")
        cases.append(("B4A-02-terminal-dependent-still-live-blocks", has(service.plan_retirement("lease", lease["lease_id"]), "RETIREMENT_DEPENDENCY_LIVE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        plan = service.plan_retirement("lease", lease["lease_id"])["plan"]
        retired = service.apply_retirement(plan, True)
        current_head = head(agent)
        receipt = retired["retirement"]
        cases.append(("B4A-03-retirement-publishes-valid-head", retired.get("ok") is True and not validate_lease_generation_head(current_head, retirement=receipt, record=lease, authority=service._project_authority_snapshot())))
        anchor = agent / f"project/orchestration/history/indexes/lease-generation-evidence/task_one/{receipt['retirement_id']}.json"
        cases.append(("B4A-04-immutable-head-anchor-published", anchor.is_file()))

        second = issue(service, binding, 2)
        cases.append(("B4A-05-new-issue-continues-generation", second.get("ok") is True and second["lease"]["generation"] == 2))
        overlap = issue(service, binding, 3)
        cases.append(("B4A-06-active-overlap-still-blocked", has(overlap, "LEASE_ACTIVE_OVERLAP")))

        second_lease = terminal(service, second["lease"], 3)["lease"]
        prior_head_hash = hashlib.sha256(document_bytes(current_head)).hexdigest()
        second_retired = service.apply_retirement(service.plan_retirement("lease", second_lease["lease_id"])["plan"], True)
        next_head = head(agent)
        cases.append(("B4A-07-head-chain-monotonic", second_retired.get("ok") is True and next_head["maximum_generation"] == 2 and next_head["previous_head_sha256"] == prior_head_hash))
        third = issue(service, binding, 4)
        cases.append(("B4A-08-repeated-retirement-continues-generation", third.get("ok") is True and third["lease"]["generation"] == 3))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True)
        head_path = agent / "project/orchestration/history/indexes/lease-generation/task_one.json"
        head_path.unlink()
        cases.append(("B4A-09-missing-head-with-anchor-fails-closed", has(issue(service, binding, 2), "LEASE_GENERATION_HEAD_MISSING")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True)
        head_path = agent / "project/orchestration/history/indexes/lease-generation/task_one.json"
        head_path.write_text("{}\n", encoding="utf-8")
        cases.append(("B4A-10-corrupt-head-fails-closed", has(issue(service, binding, 2), "LEASE_GENERATION_HEAD_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        retired = service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True)
        anchor = agent / f"project/orchestration/history/indexes/lease-generation-evidence/task_one/{retired['retirement']['retirement_id']}.json"
        anchor.write_text("{}\n", encoding="utf-8")
        cases.append(("B4A-11-corrupt-anchor-fails-closed", has(issue(service, binding, 2), "LEASE_GENERATION_HEAD_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = service.lease("issue", [], binding=binding, holder_id="worker-a", issued_at="2026-08-27T05:00:00Z", expires_at="2026-08-27T05:01:00Z")["lease"]
        expired = service.lease("expire", lease, observed_at="2026-08-27T05:02:00Z")["lease"]
        service.apply_retirement(service.plan_retirement("lease", expired["lease_id"])["plan"], True)
        reclaimed = service.lease("reclaim", expired, holder_id="worker-b", issued_at="2026-08-27T05:03:00Z", expires_at="2026-08-27T06:00:00Z")
        cases.append(("B4A-12-archived-expired-reclaim-continues-generation", reclaimed.get("ok") is True and reclaimed["lease"]["generation"] == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True, test_fail_stage="after-head-anchor")
        cases.append(("B4A-13-pending-head-prefix-blocks-issue", has(issue(service, binding, 2), "LEASE_GENERATION_UPDATE_PENDING")))
        transaction_id = next((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json")).parent.name
        recovery = service.plan_retirement_recovery(transaction_id)
        recovered = service.apply_retirement_recovery(recovery["plan"], True)
        next_lease = issue(service, binding, 3)
        cases.append(("B4A-14-anchor-prefix-recovery-publishes-head", recovered.get("ok") is True and next_lease.get("ok") is True and next_lease["lease"]["generation"] == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        first = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        second = terminal(service, issue(service, binding, 2)["lease"], 3)["lease"]
        retired_second = service.apply_retirement(service.plan_retirement("lease", second["lease_id"])["plan"], True)
        retired_first = service.apply_retirement(service.plan_retirement("lease", first["lease_id"])["plan"], True)
        third = issue(service, binding, 4)
        cases.append(("B4A-15-out-of-order-retirement-preserves-maximum", retired_second.get("ok") is True and retired_first.get("ok") is True and head(agent)["maximum_generation"] == 2 and third.get("ok") is True and third["lease"]["generation"] == 3))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
