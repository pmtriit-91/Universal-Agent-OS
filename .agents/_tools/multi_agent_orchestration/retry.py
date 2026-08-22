"""Explicit cancellation and zero-default-retry successor policy."""

from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.contracts import validate_record

SHA = re.compile(r"^[0-9a-f]{64}$")


def _result(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _time(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except (AttributeError, ValueError):
        return None


def cancel_attempt(attempt: Any, cancelled_at: str, reason: str) -> dict[str, Any]:
    if not isinstance(reason, str) or not 1 <= len(reason) <= 1000:
        return _result("CANCELLATION_REASON_REQUIRED")
    return transition_attempt(attempt, "cancelled", cancelled_at, reason=reason)


def retry_policy(attempt: Any) -> dict[str, Any]:
    identifier = attempt.get("attempt_id") if isinstance(attempt, dict) else None
    return {"automatic_retry": False, "requires_explicit_plan": True, "predecessor_attempt_id": identifier}


def plan_retry(predecessor: Any, lease: Any, created_at: str, evidence_tuple_sha256: str, reason: str) -> dict[str, Any]:
    if validate_record("attempt", predecessor):
        return _result("RETRY_PREDECESSOR_INVALID")
    if predecessor["status"] not in {"failed", "cancelled"}:
        return _result("RETRY_PREDECESSOR_INVALID")
    if validate_record("lease", lease) or lease.get("status") != "active":
        return _result("RETRY_LEASE_INVALID")
    if predecessor["project_id"] != lease["project_id"] or predecessor["task_id"] != lease["task_id"]:
        return _result("RETRY_LEASE_MISMATCH")
    if not isinstance(reason, str) or not 1 <= len(reason) <= 1000:
        return _result("RETRY_REASON_REQUIRED")
    if SHA.fullmatch(str(evidence_tuple_sha256)) is None:
        return _result("RETRY_EVIDENCE_TUPLE_INVALID")
    if evidence_tuple_sha256 == predecessor["evidence_tuple_sha256"]:
        return _result("RETRY_EVIDENCE_TUPLE_UNCHANGED")
    created, ended = _time(created_at), _time(predecessor["ended_at"])
    if created is None or ended is None or created <= ended:
        return _result("RETRY_CLOCK_INVALID")
    return create_attempt(
        lease,
        predecessor["budget"],
        created_at,
        evidence_tuple_sha256,
        predecessor_attempt_id=predecessor["attempt_id"],
        retry_reason=reason,
    )
