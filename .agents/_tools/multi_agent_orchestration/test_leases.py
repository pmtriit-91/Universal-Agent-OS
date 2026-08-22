#!/usr/bin/env python3
"""Focused lease lifecycle checks."""

from __future__ import annotations

import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.leases import expire_lease, heartbeat_lease, issue_lease, reclaim_lease, renew_lease, revoke_lease

SHA = "a" * 64
T0 = "2026-08-22T03:00:00Z"
T1 = "2026-08-22T03:01:00Z"
T2 = "2026-08-22T03:02:00Z"
T5 = "2026-08-22T03:05:00Z"
T6 = "2026-08-22T03:06:00Z"


def binding() -> dict:
    return {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "authority_sha256": SHA}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    issued = issue_lease([], binding(), "worker-one", T0, T5)
    lease = issued["lease"]
    beat = heartbeat_lease(lease, 1, T1)
    renewed = renew_lease(beat["lease"], 1, T2, T6)
    expired = expire_lease(lease, T5)
    revoked = revoke_lease(lease, 1, T1)
    reclaimed = reclaim_lease(expired["lease"], "worker-two", T6, "2026-08-22T03:10:00Z")
    cases = [
        ("C01-issue", issued.get("ok") and lease["generation"] == 1 and lease["status"] == "active"),
        ("C02-overlap-blocked", has(issue_lease([lease], binding(), "worker-two", T1, T6), "LEASE_ACTIVE_OVERLAP")),
        ("C03-heartbeat", beat.get("ok") and beat["lease"]["heartbeat_at"] == T1),
        ("C04-duplicate-heartbeat", has(heartbeat_lease(beat["lease"], 1, T1), "LEASE_CLOCK_INVALID")),
        ("C05-stale-generation", has(heartbeat_lease(lease, 2, T1), "LEASE_GENERATION_STALE")),
        ("C06-heartbeat-after-expiry", has(heartbeat_lease(lease, 1, T6), "LEASE_CLOCK_INVALID")),
        ("C07-renew", renewed.get("ok") and renewed["lease"]["expires_at"] == T6 and renewed["lease"]["renewal_count"] == 1),
        ("C08-renew-must-extend", has(renew_lease(lease, 1, T1, T5), "LEASE_RENEWAL_INVALID")),
        ("C09-early-expiry-blocked", has(expire_lease(lease, T1), "LEASE_NOT_EXPIRED")),
        ("C10-expire", expired.get("ok") and expired["lease"]["status"] == "expired"),
        ("C11-revoke", revoked.get("ok") and revoked["lease"]["status"] == "revoked"),
        ("C12-terminal-heartbeat", has(heartbeat_lease(revoked["lease"], 1, T2), "LEASE_NOT_ACTIVE")),
        ("C13-reclaim-active-blocked", has(reclaim_lease(lease, "worker-two", T6, "2026-08-22T03:10:00Z"), "LEASE_NOT_EXPIRED_STATE")),
        ("C14-reclaim", reclaimed.get("ok") and reclaimed["lease"]["generation"] == 2 and reclaimed["lease"]["holder_id"] == "worker-two"),
        ("C15-reclaim-clock", has(reclaim_lease(expired["lease"], "worker-two", T5, T6), "LEASE_CLOCK_INVALID")),
        ("C16-corrupt-lease", has(heartbeat_lease({"bad": True}, 1, T1), "LEASE_RECORD_INVALID")),
    ]
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
