#!/usr/bin/env python3
"""B5a orphan-recovery and lease-schema boundary oracle."""

from __future__ import annotations

import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.contracts import (
    LIVE_RECORD_LIMIT,
    content_hash,
    validate_record,
)
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.recovery import recover_orphans

SHA = "a" * 64
T0, T1, T2 = "2026-08-28T05:00:00Z", "2026-08-28T05:01:00Z", "2026-08-28T05:02:00Z"
BUDGET = {"max_seconds": 60, "max_cases": 1, "max_source_test_lines": 50, "max_paths": 1}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def live_pair(index: int) -> tuple[dict, dict]:
    binding = {
        "project_id": "universal-agent-os",
        "task_id": f"task_{index:03d}",
        "task_sha256": SHA,
        "scope_sha256": SHA,
        "authority_sha256": SHA,
    }
    lease = issue_lease([], binding, f"worker-{index}", T0, T1)["lease"]
    attempt = create_attempt(lease, BUDGET, T0, f"{index:064x}")["attempt"]
    return lease, transition_attempt(attempt, "running", T1)["attempt"]


def main() -> int:
    cases: list[tuple[str, bool]] = []
    pairs = [live_pair(index) for index in range(LIVE_RECORD_LIMIT + 2)]
    leases = [pair[0] for pair in pairs]
    attempts = [pair[1] for pair in pairs]

    recovered = recover_orphans(leases[: LIVE_RECORD_LIMIT + 1], attempts[: LIVE_RECORD_LIMIT + 1], T2)
    cases.append(
        (
            "B5A-01-valid-legacy-257-orphans-recover",
            recovered.get("ok") is True
            and len(recovered.get("leases", [])) == LIVE_RECORD_LIMIT + 1
            and len(recovered.get("attempts", [])) == LIVE_RECORD_LIMIT + 1
            and all(item["status"] == "expired" for item in recovered["leases"])
            and all(item["status"] == "failed" and item["failure_reason"] == "ORPHANED_LEASE" for item in recovered["attempts"]),
        )
    )
    cases.append(
        (
            "B5A-02-distinct-258-recovery-input-fails-closed",
            has(recover_orphans(leases, attempts, T2), "RECOVERY_RECORD_INVALID"),
        )
    )

    released = dict(leases[0], status="released", content_sha256="")
    released["content_sha256"] = content_hash(released)
    cases.append(
        (
            "B5A-03-released-is-not-a-supported-lease-state",
            bool(validate_record("lease", released)),
        )
    )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
