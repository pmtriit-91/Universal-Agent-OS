"""Deterministic admission against explicit finite capacity envelopes."""

from __future__ import annotations

import hashlib
from typing import Any

from multi_agent_orchestration.contracts import canonical_bytes

NEED_FIELDS = {"paths", "source_test_lines", "cases", "seconds", "concurrency"}
ENVELOPE_FIELDS = {"max_paths", "max_source_test_lines", "max_cases", "max_seconds", "max_concurrency", "allocated_concurrency"}


def _integers(value: Any, fields: set[str]) -> bool:
    return isinstance(value, dict) and set(value) == fields and all(type(value[field]) is int for field in fields)


def _result(reasons: list[str], need: Any, envelope: Any) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    bindings = {"need": need, "envelope": envelope}
    result: dict[str, Any] = {
        "ok": not ordered,
        "disposition": "admit" if not ordered else "reject",
        "reason_codes": ordered or ["CAPACITY_ADMITTED"],
        "admission_sha256": hashlib.sha256(canonical_bytes(bindings)).hexdigest(),
    }
    if not ordered:
        result["remaining"] = {
            "paths": envelope["max_paths"] - need["paths"],
            "source_test_lines": envelope["max_source_test_lines"] - need["source_test_lines"],
            "cases": envelope["max_cases"] - need["cases"],
            "seconds": envelope["max_seconds"] - need["seconds"],
            "concurrency": envelope["max_concurrency"] - envelope["allocated_concurrency"] - need["concurrency"],
        }
    return result


def admit_capacity(need: Any, envelope: Any) -> dict[str, Any]:
    reasons: list[str] = []
    need_valid = _integers(need, NEED_FIELDS) and need["paths"] >= 1 and need["source_test_lines"] >= 0 and need["cases"] >= 0 and need["seconds"] >= 1 and need["concurrency"] >= 1
    envelope_valid = _integers(envelope, ENVELOPE_FIELDS) and envelope["max_paths"] >= 1 and envelope["max_source_test_lines"] >= 0 and envelope["max_cases"] >= 0 and envelope["max_seconds"] >= 1 and envelope["max_concurrency"] >= 1 and 0 <= envelope["allocated_concurrency"] <= envelope["max_concurrency"]
    if not need_valid:
        reasons.append("CAPACITY_NEED_INVALID")
    if not envelope_valid:
        reasons.append("CAPACITY_ENVELOPE_INVALID")
    if reasons:
        return _result(reasons, need, envelope)
    comparisons = [
        (need["paths"] > envelope["max_paths"], "CAPACITY_PATHS_EXCEEDED"),
        (need["source_test_lines"] > envelope["max_source_test_lines"], "CAPACITY_LINES_EXCEEDED"),
        (need["cases"] > envelope["max_cases"], "CAPACITY_CASES_EXCEEDED"),
        (need["seconds"] > envelope["max_seconds"], "CAPACITY_TIME_EXCEEDED"),
        (envelope["allocated_concurrency"] + need["concurrency"] > envelope["max_concurrency"], "CAPACITY_CONCURRENCY_EXCEEDED"),
    ]
    reasons.extend(code for exceeded, code in comparisons if exceeded)
    return _result(reasons, need, envelope)


def live_record_capacity(
    kind: str, inventory: list[tuple[str, dict[str, Any]]], live_limit: int
) -> dict[str, Any]:
    """Classify one exact validated LIVE inventory before a distinct create."""
    count = len(inventory)
    if count < live_limit:
        return {"ok": True, "reason_codes": ["LIVE_CAPACITY_AVAILABLE"]}
    terminal = {
        "lease": {"expired", "revoked"},
        "attempt": {"failed", "cancelled", "succeeded"},
    }
    candidate_ids = sorted(
        record[f"{kind}_id"]
        for _, record in inventory
        if kind == "validation"
        or kind in terminal
        and record.get("status") in terminal[kind]
    )[:32]
    reasons = ["LIVE_CAPACITY_EXHAUSTED"]
    if count == live_limit + 1:
        reasons.insert(0, "LEGACY_OVER_CAPACITY_RECOVERABLE")
    return {
        "ok": False,
        "reason_codes": reasons,
        "kind": kind,
        "live_count": count,
        "live_limit": live_limit,
        "candidate_ids": candidate_ids,
        "maintenance_action": "retire-terminal-history",
        "next_action": "Close dependent work, then plan an explicit terminal-history retirement.",
    }
