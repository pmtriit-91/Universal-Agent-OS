#!/usr/bin/env python3
"""B4b-a focused terminal attempt retirement and archived retry checks."""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.test_live_inventory import (
    BUDGET,
    EVIDENCE,
    ORACLE,
    PRODUCER,
    SHA_A,
    SHA_B,
    VALIDATOR,
    fixture,
    has,
    issue,
    state,
)


def failed_attempt(service, binding, minute: int = 0):
    lease = issue(service, binding, minute)["lease"]
    attempt = service.attempt("create", lease, budget=BUDGET, created_at=f"2026-08-27T05:{minute:02d}:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    attempt = service.attempt("transition", attempt, lease=lease, target="running", observed_at=f"2026-08-27T05:{minute:02d}:02Z")["attempt"]
    attempt = service.attempt("transition", attempt, lease=lease, target="failed", observed_at=f"2026-08-27T05:{minute:02d}:03Z", reason="bounded")["attempt"]
    return lease, attempt


def retry(service, predecessor, lease, second: int = 4, evidence: str = SHA_B):
    return service.attempt("retry", predecessor, lease=lease, created_at=f"2026-08-27T05:00:{second:02d}Z", evidence_tuple_sha256=evidence, reason="explicit retry")


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = issue(service, binding, 0)["lease"]
        pending = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        cases.append(("B4BA-01-nonterminal-attempt-ineligible", has(service.plan_retirement("attempt", pending["attempt_id"]), "RETIREMENT_RECORD_INELIGIBLE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        before = state(agent)
        cases.append(("B4BA-02-failed-without-proof-blocked", has(service.plan_retirement("attempt", predecessor["attempt_id"]), "RETIREMENT_PROOF_REQUIRED") and state(agent) == before))
        successor = retry(service, predecessor, lease)["attempt"]
        plan = service.plan_retirement("attempt", predecessor["attempt_id"])["plan"]
        closure = plan["input"]["closure_proof"]
        cases.append(("B4BA-03-admitted-successor-proof-bound", closure["kind"] == "admitted-successor" and closure["reference"].endswith(f"/{successor['attempt_id']}.json")))
        retired = service.apply_retirement(plan, True)
        history = agent / f"project/orchestration/history/attempt/{predecessor['attempt_id']}"
        cases.append(("B4BA-04-terminal-attempt-retired-to-history", retired.get("ok") is True and history.is_dir() and not (agent / f"project/orchestration/attempts/{predecessor['attempt_id']}.json").exists()))
        cases.append(("B4BA-05-archive-does-not-authorize-transition", has(service.attempt("transition", predecessor, lease=lease, target="running", observed_at="2026-08-27T05:00:05Z"), "ORCHESTRATION_RECORD_RETIRED")))
        archived_retry = retry(service, predecessor, lease, 6, "d" * 64)
        cases.append(("B4BA-06-exact-archived-predecessor-retry", archived_retry.get("ok") is True and archived_retry["attempt"]["predecessor_attempt_id"] == predecessor["attempt_id"]))
        tampered = {**predecessor, "retry_reason": "fabricated"}
        cases.append(("B4BA-07-tampered-archived-predecessor-rejected", has(retry(service, tampered, lease, 7, "e" * 64), "RETRY_PREDECESSOR_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = issue(service, binding, 0)["lease"]
        attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        attempt = service.attempt("transition", attempt, lease=lease, target="running", observed_at="2026-08-27T05:00:02Z")["attempt"]
        attempt = service.attempt("transition", attempt, lease=lease, target="succeeded", observed_at="2026-08-27T05:00:03Z", evidence_refs=[{"reference": "tests/b4ba", "sha256": SHA_A}])["attempt"]
        cases.append(("B4BA-08-succeeded-requires-B4bb-proof", has(service.plan_retirement("attempt", attempt["attempt_id"]), "RETIREMENT_PROOF_REQUIRED")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        successor = retry(service, predecessor, lease)["attempt"]
        validation = service.validate(predecessor, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "fail")
        cases.append(("B4BA-09-live-validation-blocks-attempt-retirement", validation.get("ok") is True and successor.get("predecessor_attempt_id") == predecessor["attempt_id"] and has(service.plan_retirement("attempt", predecessor["attempt_id"]), "RETIREMENT_DEPENDENCY_LIVE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        retry(service, predecessor, lease)
        service.apply_retirement(service.plan_retirement("attempt", predecessor["attempt_id"])["plan"], True)
        revoked = service.lease("revoke", lease, generation=lease["generation"], revoked_at="2026-08-27T05:00:05Z")["lease"]
        next_lease = issue(service, binding, 1)["lease"]
        continued = service.attempt("retry", predecessor, lease=next_lease, created_at="2026-08-27T05:01:01Z", evidence_tuple_sha256="d" * 64, reason="new lease authority")
        cases.append(("B4BA-10-current-new-lease-authorizes-archived-retry", revoked["status"] == "revoked" and next_lease["generation"] == 2 and continued.get("ok") is True and continued["attempt"]["lease_id"] == next_lease["lease_id"]))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        retry(service, predecessor, lease)
        plan = service.plan_retirement("attempt", predecessor["attempt_id"])["plan"]
        interrupted = service.apply_retirement(plan, True, test_fail_stage="after-publish")
        transaction_id = next((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json")).parent.name
        recovery = service.plan_retirement_recovery(transaction_id)
        recovered = service.apply_retirement_recovery(recovery["plan"], True)
        cases.append(("B4BA-11-published-attempt-recovery-finishes-removal", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and recovery["plan"]["input"]["action"] == "finish-removal" and recovered.get("ok") is True))
        cases.append(("B4BA-12-recovered-history-supports-exact-retry", retry(service, predecessor, lease, 6, "d" * 64).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        successor = retry(service, predecessor, lease)["attempt"]
        plan = service.plan_retirement("attempt", predecessor["attempt_id"])["plan"]
        successor = service.attempt("transition", successor, lease=lease, target="running", observed_at="2026-08-27T05:00:05Z")["attempt"]
        cases.append(("B4BA-13-successor-proof-change-stales-plan", successor["status"] == "running" and has(service.apply_retirement(plan, True), "RETIREMENT_PLAN_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        retry(service, predecessor, lease)
        plan = service.plan_retirement("attempt", predecessor["attempt_id"])["plan"]
        interrupted = service.apply_retirement(plan, True, test_fail_stage="before-publish")
        transaction_id = next((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json")).parent.name
        recovery = service.plan_retirement_recovery(transaction_id)
        recovered = service.apply_retirement_recovery(recovery["plan"], True)
        live = agent / f"project/orchestration/attempts/{predecessor['attempt_id']}.json"
        cases.append(("B4BA-14-prepublish-recovery-restores-live", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and recovery["plan"]["input"]["action"] == "discard-staging" and recovered.get("ok") is True and live.is_file()))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
