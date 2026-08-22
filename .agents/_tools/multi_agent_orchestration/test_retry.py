#!/usr/bin/env python3
"""Focused explicit cancellation and successor retry checks."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.contracts import content_hash
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.retry import cancel_attempt, plan_retry, retry_policy

SHA_A = "a" * 64
SHA_B = "b" * 64
T0 = "2026-08-22T03:00:00Z"
T1 = "2026-08-22T03:01:00Z"
T2 = "2026-08-22T03:02:00Z"
T3 = "2026-08-22T03:03:00Z"


def fixtures() -> tuple[dict, dict, dict]:
    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_A, "authority_sha256": SHA_A}
    lease = issue_lease([], binding, "worker-one", T0, "2026-08-22T03:10:00Z")["lease"]
    budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 6}
    pending = create_attempt(lease, budget, T0, SHA_A)["attempt"]
    running = transition_attempt(pending, "running", T1)["attempt"]
    failed = transition_attempt(running, "failed", T2, reason="test failed")["attempt"]
    return lease, running, failed


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    lease, running, failed = fixtures()
    cancelled = cancel_attempt(running, T2, "owner cancelled")
    retried = plan_retry(failed, lease, T3, SHA_B, "fix verified")
    repeated = plan_retry(deepcopy(failed), deepcopy(lease), T3, SHA_B, "fix verified")
    succeeded = transition_attempt(running, "succeeded", T2)["attempt"]
    wrong_lease = deepcopy(lease)
    wrong_lease["task_id"] = "task_two"
    wrong_lease["content_sha256"] = content_hash(wrong_lease)
    cases = [
        ("C01-cancel-explicit", cancelled.get("ok") and cancelled["attempt"]["status"] == "cancelled"),
        ("C02-cancel-reason-required", has(cancel_attempt(running, T2, ""), "CANCELLATION_REASON_REQUIRED")),
        ("C03-cancel-not-success", cancelled["attempt"]["status"] != "succeeded"),
        ("C04-retry-successor", retried.get("ok") and retried["attempt"]["status"] == "pending"),
        ("C05-predecessor-chain", retried["attempt"]["predecessor_attempt_id"] == failed["attempt_id"] and retried["attempt"]["retry_reason"] == "fix verified"),
        ("C06-deterministic", retried == repeated),
        ("C07-blind-replay-rejected", has(plan_retry(failed, lease, T3, SHA_A, "same tuple"), "RETRY_EVIDENCE_TUPLE_UNCHANGED")),
        ("C08-retry-reason-required", has(plan_retry(failed, lease, T3, SHA_B, ""), "RETRY_REASON_REQUIRED")),
        ("C09-running-not-retryable", has(plan_retry(running, lease, T3, SHA_B, "too early"), "RETRY_PREDECESSOR_INVALID")),
        ("C10-success-not-retryable", has(plan_retry(succeeded, lease, T3, SHA_B, "unneeded"), "RETRY_PREDECESSOR_INVALID")),
        ("C11-task-mismatch", has(plan_retry(failed, wrong_lease, T3, SHA_B, "wrong"), "RETRY_LEASE_MISMATCH")),
        ("C12-invalid-tuple", has(plan_retry(failed, lease, T3, "bad", "fix"), "RETRY_EVIDENCE_TUPLE_INVALID")),
        ("C13-zero-default", retry_policy(failed) == {"automatic_retry": False, "requires_explicit_plan": True, "predecessor_attempt_id": failed["attempt_id"]}),
        ("C14-terminal-cancel-blocked", has(cancel_attempt(failed, T3, "late"), "ATTEMPT_TERMINAL")),
    ]
    failed_cases = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed_cases, "passed": len(cases) - len(failed_cases), "total": len(cases), "failed": failed_cases}, indent=2))
    return 0 if not failed_cases else 1


if __name__ == "__main__":
    sys.exit(main())
