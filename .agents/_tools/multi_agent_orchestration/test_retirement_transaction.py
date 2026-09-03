#!/usr/bin/env python3
"""B3a focused retirement plan and history-first apply checks."""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration import retirement as retirement_module
from multi_agent_orchestration import transactions as transaction_module
from multi_agent_orchestration.contracts import (
    LIVE_RECORD_LIMIT,
    canonical_bytes,
    content_hash,
    validate_retirement_receipt,
)
from multi_agent_orchestration.test_live_inventory import (
    fixture,
    has,
    issue,
    state,
    terminal,
)


def admissions(agent: Path, lease_id: str) -> list[dict]:
    return [json.loads(path.read_text(encoding="utf-8")) for path in sorted((agent / f"project/orchestration/admissions/lease/{lease_id}").glob("*.json"))]


def main() -> int:
    cases: list[tuple[str, bool]] = []
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    transaction_module.LIVE_RECORD_LIMIT = 2

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        active = issue(service, binding, 0)["lease"]
        before = state(agent)
        rejected = service.plan_retirement("lease", active["lease_id"])
        cases.append(("B3A-01-active-lease-rejected", has(rejected, "RETIREMENT_RECORD_INELIGIBLE")))
        cases.append(("B3A-02-rejected-plan-zero-write", state(agent) == before))

        closed = terminal(service, active, 1)["lease"]
        before = state(agent)
        planned = service.plan_retirement("lease", closed["lease_id"])
        plan = planned.get("plan", {})
        cases.append(("B3A-03-terminal-plan-read-only", planned.get("ok") is True and plan.get("status") == "pending-approval" and state(agent) == before))
        cases.append(("B3A-04-write-confirmation-required", has(service.apply_retirement(plan, False), "WRITE_CONFIRMATION_REQUIRED") and state(agent) == before))

        tampered = json.loads(json.dumps(plan))
        tampered["input"]["record_sha256"] = "f" * 64
        cases.append(("B3A-05-plan-integrity-fails-closed", has(service.apply_retirement(tampered, True), "RETIREMENT_PLAN_INVALID") and state(agent) == before))

        prior_record = dict(closed)
        prior_admissions = admissions(agent, closed["lease_id"])
        admission_count = len(prior_admissions)
        applied = service.apply_retirement(plan, True)
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        receipt = json.loads((history / "retirement.json").read_text(encoding="utf-8"))
        archived_record = json.loads((history / "record.json").read_text(encoding="utf-8"))
        archived_admissions = [json.loads(path.read_text(encoding="utf-8")) for path in sorted((history / "admissions").glob("*.json"))]
        cases.append(("B3A-06-history-published-before-live-removal", applied.get("ok") is True and not (agent / f"project/orchestration/leases/{closed['lease_id']}.json").exists() and history.is_dir()))
        cases.append(("B3A-07-receipt-binds-record-and-lineage", not validate_retirement_receipt(receipt, record=archived_record, certificates=archived_admissions, authority=service._project_authority_snapshot())))
        cases.append(("B3A-08-no-new-admission-certificate", len(archived_admissions) == admission_count and not (agent / f"project/orchestration/admissions/lease/{closed['lease_id']}").exists()))
        cases.append(("B3A-09-original-bytes-preserved", archived_record == prior_record and archived_admissions == prior_admissions))

        second = terminal(service, issue(service, binding, 2)["lease"], 3)["lease"]
        terminal(service, issue(service, binding, 4)["lease"], 5)
        blocked = issue(service, binding, 6)
        freed = service.plan_retirement("lease", second["lease_id"])
        service.apply_retirement(freed["plan"], True)
        replacement = issue(service, binding, 7)
        cases.append(("B3A-10-retirement-frees-capacity", has(blocked, "LIVE_CAPACITY_EXHAUSTED") and replacement.get("ok") is True))

        shutil.rmtree(agent / "_runtime/orchestration")
        cases.append(("B3A-11-runtime-loss-preserves-history", history.is_dir() and not validate_retirement_receipt(receipt, record=archived_record, certificates=archived_admissions, authority=service._project_authority_snapshot())))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        plan = service.plan_retirement("lease", closed["lease_id"])["plan"]
        admission_path = next((agent / f"project/orchestration/admissions/lease/{closed['lease_id']}").glob("*.json"))
        admission_path.write_text("{}\n", encoding="utf-8")
        before = state(agent)
        stale = service.apply_retirement(plan, True)
        cases.append(("B3A-12-stale-lineage-blocks-before-write", has(stale, "RETIREMENT_PLAN_STALE") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        plan = service.plan_retirement("lease", closed["lease_id"])["plan"]
        forged = json.loads(json.dumps(plan))
        forged["input"]["operation"] = "fabricate-retirement"
        forged["plan_id"] = hashlib.sha256(canonical_bytes(forged["input"])).hexdigest()[:24]
        forged["content_sha256"] = content_hash(forged)
        before = state(agent)
        cases.append(("B3A-16-only-canonical-operation-admitted", has(service.apply_retirement(forged, True), "RETIREMENT_PLAN_INVALID") and state(agent) == before))
        cases.append(("B3A-17-missing-exact-attempt-fails-closed", has(service.plan_retirement("attempt", "attempt-" + "f" * 24), "ATTEMPT_NOT_ADMITTED") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        unrelated = agent / "project/orchestration/history/lease/lease-ffffffffffffffffffffffff"
        unrelated.mkdir(parents=True)
        (unrelated / "retirement.json").write_text("{}\n", encoding="utf-8")
        plan = service.plan_retirement("lease", closed["lease_id"])
        cases.append(("B3A-13-unrelated-corrupt-history-localized", plan.get("ok") is True))

        before_publish = service.apply_retirement(plan["plan"], True, test_fail_stage="before-publish")
        live = agent / f"project/orchestration/leases/{closed['lease_id']}.json"
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        cases.append(("B3A-14-failure-before-publish-keeps-live", has(before_publish, "RETIREMENT_APPLY_INTERRUPTED") and live.is_file() and not history.exists()))

        plan = service.plan_retirement("lease", closed["lease_id"])
        after_publish = service.apply_retirement(plan["plan"], True, test_fail_stage="after-publish")
        cases.append(("B3A-15-failure-after-publish-is-convergeable", has(after_publish, "RETIREMENT_APPLY_INTERRUPTED") and live.is_file() and history.is_dir()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding = fixture(agent)
        validator = getattr(retirement_module, "validate_record_identifier", None)
        if validator is not None:
            retirement_module.validate_record_identifier = lambda _kind, _record_id: [
                "ORCHESTRATION_RECORD_IDENTIFIER_INVALID"
            ]
        try:
            shared_authority_results = [
                has(
                    service._retirement._snapshot(
                        kind, f"{kind}-" + "a" * 24
                    ),
                    "RETIREMENT_TARGET_INVALID",
                )
                for kind in ("graph", "lease", "attempt", "validation")
            ]
            cases.append(
                (
                    "B3A-18-shared-identifier-authority-controls-four-kinds",
                    validator is not None and all(shared_authority_results),
                )
            )
        finally:
            if validator is not None:
                retirement_module.validate_record_identifier = validator

    transaction_module.LIVE_RECORD_LIMIT = LIVE_RECORD_LIMIT
    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
