#!/usr/bin/env python3
"""B3b focused retirement crash-convergence checks."""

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

from multi_agent_orchestration.test_live_inventory import fixture, has, issue, state, terminal
from multi_agent_orchestration.contracts import canonical_bytes, content_hash, document_bytes


def interrupted(agent: Path, stage: str):
    service, binding = fixture(agent)
    closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
    plan = service.plan_retirement("lease", closed["lease_id"])["plan"]
    result = service.apply_retirement(plan, True, test_fail_stage=stage)
    transaction = max((agent / "_runtime/orchestration/transactions").iterdir(), key=lambda path: path.stat().st_mtime_ns)
    return service, closed, result, transaction.name


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, interrupted_result, transaction_id = interrupted(agent, "before-publish")
        live = agent / f"project/orchestration/leases/{closed['lease_id']}.json"
        admissions = agent / f"project/orchestration/admissions/lease/{closed['lease_id']}"
        planned = service.plan_retirement_recovery(transaction_id)
        plan = planned.get("plan", {})
        cases.append(("B3B-01-before-publish-plans-preserve-live", has(interrupted_result, "RETIREMENT_APPLY_INTERRUPTED") and plan.get("input", {}).get("action") == "discard-staging" and live.is_file() and admissions.is_dir()))
        before = state(agent)
        cases.append(("B3B-02-recovery-confirmation-required", has(service.apply_retirement_recovery(plan, False), "WRITE_CONFIRMATION_REQUIRED") and state(agent) == before))
        recovered = service.apply_retirement_recovery(plan, True)
        transaction = agent / f"_runtime/orchestration/transactions/{transaction_id}"
        cases.append(("B3B-03-before-publish-converges", recovered.get("ok") is True and live.is_file() and admissions.is_dir() and not (transaction / "history").exists() and (transaction / "retirement-recovery-receipt.json").is_file()))
        cases.append(("B3B-04-terminal-recovery-not-replayed", has(service.plan_retirement_recovery(transaction_id), "RETIREMENT_RECOVERY_ALREADY_TERMINAL")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-publish")
        live = agent / f"project/orchestration/leases/{closed['lease_id']}.json"
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        admissions = agent / f"project/orchestration/admissions/lease/{closed['lease_id']}"
        plan = service.plan_retirement_recovery(transaction_id)["plan"]
        cases.append(("B3B-05-after-publish-plans-finish-removal", plan["input"]["action"] == "finish-removal" and live.is_file() and history.is_dir()))
        recovered = service.apply_retirement_recovery(plan, True)
        cases.append(("B3B-06-after-publish-converges", recovered.get("ok") is True and history.is_dir() and not live.exists() and not admissions.exists()))
        cases.append(("B3B-07-history-authority-survives-runtime-loss", (history / "retirement.json").is_file()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-live-removal")
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        admissions = agent / f"project/orchestration/admissions/lease/{closed['lease_id']}"
        plan = service.plan_retirement_recovery(transaction_id)["plan"]
        cases.append(("B3B-08-live-absent-plans-admission-removal", plan["input"]["action"] == "finish-removal" and history.is_dir() and admissions.is_dir()))
        cases.append(("B3B-09-live-absent-converges", service.apply_retirement_recovery(plan, True).get("ok") is True and history.is_dir() and not admissions.exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-publish")
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        (history / "retirement.json").write_text("{}\n", encoding="utf-8")
        before = state(agent)
        cases.append(("B3B-10-corrupt-history-fails-locally", has(service.plan_retirement_recovery(transaction_id), "RETIREMENT_HISTORY_INVALID") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-publish")
        transaction = agent / f"_runtime/orchestration/transactions/{transaction_id}"
        (transaction / "retirement-index.json").write_text("{}\n", encoding="utf-8")
        cases.append(("B3B-11-corrupt-index-fails-closed", has(service.plan_retirement_recovery(transaction_id), "RETIREMENT_RECOVERY_INDEX_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-publish")
        plan = service.plan_retirement_recovery(transaction_id)["plan"]
        live = agent / f"project/orchestration/leases/{closed['lease_id']}.json"
        live.write_text("{}\n", encoding="utf-8")
        before = state(agent)
        cases.append(("B3B-12-live-conflict-fails-closed", has(service.apply_retirement_recovery(plan, True), "RETIREMENT_RECOVERY_PLAN_STALE") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, closed, _, transaction_id = interrupted(agent, "after-publish")
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        receipt_path = history / "retirement.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["eligibility"] = "graph-superseded"
        seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
        receipt["retirement_id"] = "retirement-" + hashlib.sha256(canonical_bytes(seed)).hexdigest()[:24]
        receipt["content_sha256"] = content_hash(receipt)
        receipt_path.write_bytes(document_bytes(receipt))
        index_path = agent / f"_runtime/orchestration/transactions/{transaction_id}/retirement-index.json"
        index = json.loads(index_path.read_text(encoding="utf-8"))
        index["retirement_sha256"] = hashlib.sha256(document_bytes(receipt)).hexdigest()
        index["content_sha256"] = content_hash(index)
        index_path.write_bytes(document_bytes(index))
        cases.append(("B3B-13-semantic-receipt-forgery-rejected", has(service.plan_retirement_recovery(transaction_id), "RETIREMENT_HISTORY_INVALID")))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
