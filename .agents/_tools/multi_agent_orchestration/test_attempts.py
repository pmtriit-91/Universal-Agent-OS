#!/usr/bin/env python3
"""Focused execution attempt state and budget checks."""

from __future__ import annotations

import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt, enforce_timeout, evaluate_usage, transition_attempt
from multi_agent_orchestration.leases import issue_lease

SHA = "a" * 64
T0 = "2026-08-22T03:00:00Z"
T1 = "2026-08-22T03:01:00Z"
T2 = "2026-08-22T03:02:00Z"
T6 = "2026-08-22T03:06:00Z"


def lease() -> dict:
    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "authority_sha256": SHA}
    return issue_lease([], binding, "worker-one", T0, "2026-08-22T03:10:00Z")["lease"]


def budget() -> dict:
    return {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 6}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    created = create_attempt(lease(), budget(), T0, SHA)
    attempt = created["attempt"]
    running = transition_attempt(attempt, "running", T1)
    blocked = transition_attempt(running["attempt"], "blocked", T2, reason="dependency unavailable")
    resumed = transition_attempt(blocked["attempt"], "running", "2026-08-22T03:03:00Z")
    evidence = [{"reference": "artifacts/result.json", "sha256": SHA}]
    succeeded = transition_attempt(resumed["attempt"], "succeeded", "2026-08-22T03:04:00Z", evidence_refs=evidence)
    failed = transition_attempt(running["attempt"], "failed", T2, reason="test failed", evidence_refs=evidence)
    cancelled = transition_attempt(running["attempt"], "cancelled", T2, reason="owner cancelled")
    cases = [
        ("C01-create-pending", created.get("ok") and attempt["status"] == "pending"),
        ("C02-start", running.get("ok") and running["attempt"]["started_at"] == T1),
        ("C03-block-and-resume", blocked.get("ok") and resumed.get("ok") and resumed["attempt"]["status"] == "running"),
        ("C04-success", succeeded.get("ok") and succeeded["attempt"]["ended_at"] is not None),
        ("C05-pending-cannot-succeed", has(transition_attempt(attempt, "succeeded", T1), "ATTEMPT_TRANSITION_INVALID")),
        ("C06-terminal-immutable", has(transition_attempt(succeeded["attempt"], "running", T6), "ATTEMPT_TERMINAL")),
        ("C07-failure-retains-evidence", failed.get("ok") and failed["attempt"]["failure_reason"] == "test failed" and failed["attempt"]["evidence_refs"] == evidence),
        ("C08-cancel-reason", cancelled.get("ok") and cancelled["attempt"]["cancellation_reason"] == "owner cancelled"),
        ("C09-invalid-lease", has(create_attempt({"bad": True}, budget(), T0, SHA), "LEASE_RECORD_INVALID")),
        ("C10-invalid-budget", has(create_attempt(lease(), {**budget(), "max_cases": -1}, T0, SHA), "ATTEMPT_BUDGET_INVALID")),
        ("C11-usage-admitted", evaluate_usage(running["attempt"], {"seconds": 60, "cases": 5, "source_test_lines": 100, "paths": 2}).get("ok")),
        ("C12-usage-over-budget", has(evaluate_usage(running["attempt"], {"seconds": 301, "cases": 21, "source_test_lines": 401, "paths": 7}), "ATTEMPT_USAGE_EXCEEDED")),
        ("C13-timeout-not-reached", has(enforce_timeout(running["attempt"], T2), "ATTEMPT_WITHIN_BUDGET")),
        ("C14-timeout-fails", enforce_timeout(running["attempt"], T6).get("attempt", {}).get("failure_reason") == "BUDGET_TIMEOUT"),
        ("C15-corrupt-attempt", has(transition_attempt({"bad": True}, "running", T1), "ATTEMPT_RECORD_INVALID")),
        ("C16-backward-clock", has(transition_attempt(running["attempt"], "blocked", T0, reason="bad clock"), "ATTEMPT_CLOCK_INVALID")),
    ]
    failed_cases = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed_cases, "passed": len(cases) - len(failed_cases), "total": len(cases), "failed": failed_cases}, indent=2))
    return 0 if not failed_cases else 1


if __name__ == "__main__":
    sys.exit(main())
