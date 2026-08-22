"""Pure execution attempt creation, transition and budget enforcement."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import re
from typing import Any

from multi_agent_orchestration.contracts import content_hash, validate_record

SHA = re.compile(r"^[0-9a-f]{64}$")
REF = re.compile(r"^(?!/)(?!.*(?:^|/)\.\.(?:/|$))[A-Za-z0-9._@:+/-]{1,512}$")
BUDGET_FIELDS = {"max_seconds", "max_cases", "max_source_test_lines", "max_paths"}
USAGE_FIELDS = {"seconds", "cases", "source_test_lines", "paths"}
TERMINAL = {"failed", "cancelled", "succeeded"}
TRANSITIONS = {"pending": {"running", "blocked", "cancelled"}, "running": {"blocked", "failed", "cancelled", "succeeded"}, "blocked": {"running", "failed", "cancelled"}}


def _time(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except (AttributeError, ValueError):
        return None


def _result(reasons: list[str], attempt: dict[str, Any] | None = None) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    result: dict[str, Any] = {"ok": not ordered, "reason_codes": ordered or ["ATTEMPT_VALID"]}
    if attempt is not None:
        result["attempt"] = attempt
    return result


def _seal(attempt: dict[str, Any]) -> dict[str, Any]:
    attempt["content_sha256"] = content_hash(attempt)
    return attempt


def _budget_valid(budget: Any) -> bool:
    return isinstance(budget, dict) and set(budget) == BUDGET_FIELDS and all(type(budget[field]) is int for field in BUDGET_FIELDS) and 1 <= budget["max_seconds"] <= 86400 and 0 <= budget["max_cases"] <= 10000 and 0 <= budget["max_source_test_lines"] <= 100000 and 1 <= budget["max_paths"] <= 256


def create_attempt(lease: Any, budget: Any, created_at: str, evidence_tuple_sha256: str, *, predecessor_attempt_id: str | None = None, retry_reason: str | None = None) -> dict[str, Any]:
    if validate_record("lease", lease) or not isinstance(lease, dict) or lease.get("status") != "active":
        return _result(["LEASE_RECORD_INVALID"])
    if not _budget_valid(budget):
        return _result(["ATTEMPT_BUDGET_INVALID"])
    if _time(created_at) is None or SHA.fullmatch(str(evidence_tuple_sha256)) is None:
        return _result(["ATTEMPT_INPUT_INVALID"])
    predecessor_valid = predecessor_attempt_id is None and retry_reason is None or isinstance(predecessor_attempt_id, str) and re.fullmatch(r"attempt-[0-9a-f]{24}", predecessor_attempt_id) and isinstance(retry_reason, str) and 1 <= len(retry_reason) <= 1000
    if not predecessor_valid:
        return _result(["ATTEMPT_RETRY_BINDING_INVALID"])
    seed = {"lease_id": lease["lease_id"], "generation": lease["generation"], "created_at": created_at, "predecessor_attempt_id": predecessor_attempt_id, "evidence_tuple_sha256": evidence_tuple_sha256}
    attempt = {
        "schema_version": 1,
        "project_id": lease["project_id"],
        "attempt_id": f"attempt-{content_hash(seed)[:24]}",
        "task_id": lease["task_id"],
        "lease_id": lease["lease_id"],
        "generation": lease["generation"],
        "predecessor_attempt_id": predecessor_attempt_id,
        "status": "pending",
        "created_at": created_at,
        "started_at": None,
        "ended_at": None,
        "budget": deepcopy(budget),
        "failure_reason": None,
        "cancellation_reason": None,
        "retry_reason": retry_reason,
        "evidence_refs": [],
        "evidence_tuple_sha256": evidence_tuple_sha256,
        "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        "content_sha256": "",
    }
    return _result([], _seal(attempt))


def _evidence_valid(evidence: Any) -> bool:
    return isinstance(evidence, list) and len(evidence) <= 64 and all(isinstance(item, dict) and set(item) == {"reference", "sha256"} and REF.fullmatch(str(item["reference"])) and SHA.fullmatch(str(item["sha256"])) for item in evidence)


def transition_attempt(attempt: Any, target: str, observed_at: str, *, reason: str | None = None, evidence_refs: list[dict[str, str]] | None = None) -> dict[str, Any]:
    if validate_record("attempt", attempt):
        return _result(["ATTEMPT_RECORD_INVALID"])
    if attempt["status"] in TERMINAL:
        return _result(["ATTEMPT_TERMINAL"])
    if target not in TRANSITIONS.get(attempt["status"], set()):
        return _result(["ATTEMPT_TRANSITION_INVALID"])
    at = _time(observed_at)
    lower = _time(attempt["started_at"] or attempt["created_at"])
    if at is None or lower is None or at <= lower:
        return _result(["ATTEMPT_CLOCK_INVALID"])
    additions = evidence_refs or []
    combined = [*attempt["evidence_refs"], *additions]
    if not _evidence_valid(additions) or len(combined) > 64 or len({(item["reference"], item["sha256"]) for item in combined}) != len(combined):
        return _result(["ATTEMPT_EVIDENCE_INVALID"])
    if target in {"failed", "cancelled"} and (not isinstance(reason, str) or not 1 <= len(reason) <= 1000):
        return _result(["ATTEMPT_REASON_REQUIRED"])
    updated = deepcopy(attempt)
    updated.update({"status": target, "evidence_refs": combined})
    if target == "running" and updated["started_at"] is None:
        updated["started_at"] = observed_at
    if target in TERMINAL:
        updated["ended_at"] = observed_at
    if target == "failed":
        updated["failure_reason"] = reason
    if target == "cancelled":
        updated["cancellation_reason"] = reason
    return _result([], _seal(updated))


def evaluate_usage(attempt: Any, usage: Any) -> dict[str, Any]:
    if validate_record("attempt", attempt):
        return _result(["ATTEMPT_RECORD_INVALID"])
    if not isinstance(usage, dict) or set(usage) != USAGE_FIELDS or any(type(usage[field]) is not int or usage[field] < 0 for field in USAGE_FIELDS):
        return _result(["ATTEMPT_USAGE_INVALID"])
    budget = attempt["budget"]
    exceeded = usage["seconds"] > budget["max_seconds"] or usage["cases"] > budget["max_cases"] or usage["source_test_lines"] > budget["max_source_test_lines"] or usage["paths"] > budget["max_paths"]
    return _result(["ATTEMPT_USAGE_EXCEEDED"] if exceeded else [])


def enforce_timeout(attempt: Any, observed_at: str) -> dict[str, Any]:
    if validate_record("attempt", attempt):
        return _result(["ATTEMPT_RECORD_INVALID"])
    if attempt["status"] not in {"running", "blocked"}:
        return _result(["ATTEMPT_NOT_RUNNING"])
    at, start = _time(observed_at), _time(attempt["started_at"] or attempt["created_at"])
    if at is None or start is None or at < start:
        return _result(["ATTEMPT_CLOCK_INVALID"])
    if (at - start).total_seconds() < attempt["budget"]["max_seconds"]:
        return _result(["ATTEMPT_WITHIN_BUDGET"])
    return transition_attempt(attempt, "failed", observed_at, reason="BUDGET_TIMEOUT")
