"""Pure capability and availability based assignment recommendations."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from multi_agent_orchestration.contracts import canonical_bytes

NEED_FIELDS = {"required_capabilities", "preferred_capabilities", "minimum_capacity", "maximum_cost_units"}
CANDIDATE_FIELDS = {"candidate_id", "capabilities", "available", "capacity_remaining", "confidence", "cost_units"}
SAFE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
CONFIDENCE = {"high": 0, "medium": 1, "low": 2}


def _ids(value: Any, *, required: bool = False) -> bool:
    return isinstance(value, list) and (not required or bool(value)) and len(value) == len(set(value)) and len(value) <= 32 and all(isinstance(item, str) and SAFE_ID.fullmatch(item) for item in value)


def _result(reasons: list[str], need: Any, candidates: Any, recommendation: dict[str, Any] | None = None) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    bindings = {"need": need, "candidates": candidates}
    result: dict[str, Any] = {"ok": not ordered, "disposition": "recommend" if not ordered else "unsupported", "reason_codes": ordered or ["ASSIGNMENT_RECOMMENDED"], "assignment_sha256": hashlib.sha256(canonical_bytes(bindings)).hexdigest()}
    if recommendation is not None:
        result["recommendation"] = recommendation
    return result


def recommend_assignment(need: Any, candidates: Any) -> dict[str, Any]:
    need_valid = isinstance(need, dict) and set(need) == NEED_FIELDS and _ids(need.get("required_capabilities"), required=True) and _ids(need.get("preferred_capabilities")) and type(need.get("minimum_capacity")) is int and need["minimum_capacity"] >= 1 and type(need.get("maximum_cost_units")) is int and need["maximum_cost_units"] >= 0
    if not need_valid:
        return _result(["ASSIGNMENT_NEED_INVALID"], need, candidates)
    if not isinstance(candidates, list) or len(candidates) > 256:
        return _result(["ASSIGNMENT_CANDIDATE_INVALID"], need, candidates)
    normalized: list[dict[str, Any]] = []
    for item in candidates:
        valid = isinstance(item, dict) and set(item) == CANDIDATE_FIELDS and isinstance(item.get("candidate_id"), str) and SAFE_ID.fullmatch(item["candidate_id"]) and _ids(item.get("capabilities")) and type(item.get("available")) is bool and type(item.get("capacity_remaining")) is int and item["capacity_remaining"] >= 0 and item.get("confidence") in CONFIDENCE and type(item.get("cost_units")) is int and item["cost_units"] >= 0
        if not valid:
            return _result(["ASSIGNMENT_CANDIDATE_INVALID"], need, candidates)
        normalized.append({**item, "capabilities": sorted(item["capabilities"])})
    normalized.sort(key=lambda item: item["candidate_id"])
    identifiers = [item["candidate_id"] for item in normalized]
    if len(identifiers) != len(set(identifiers)):
        return _result(["ASSIGNMENT_CANDIDATE_CONFLICT"], need, normalized)
    required = set(need["required_capabilities"])
    matching = [item for item in normalized if required <= set(item["capabilities"])]
    if not matching:
        return _result(["ASSIGNMENT_UNSUPPORTED"], need, normalized)
    available = [item for item in matching if item["available"]]
    if not available:
        return _result(["ASSIGNMENT_UNAVAILABLE"], need, normalized)
    eligible = [item for item in available if item["capacity_remaining"] >= need["minimum_capacity"] and item["cost_units"] <= need["maximum_cost_units"]]
    if not eligible:
        return _result(["ASSIGNMENT_CAPACITY_OR_COST_UNAVAILABLE"], need, normalized)
    preferred = set(need["preferred_capabilities"])
    eligible.sort(key=lambda item: (-len(preferred & set(item["capabilities"])), CONFIDENCE[item["confidence"]], item["cost_units"], -item["capacity_remaining"], item["candidate_id"]))
    selected = eligible[0]
    recommendation = {"candidate_id": selected["candidate_id"], "matched_required": sorted(required), "matched_preferred": sorted(preferred & set(selected["capabilities"])), "confidence": selected["confidence"], "cost_units": selected["cost_units"], "capacity_remaining": selected["capacity_remaining"]}
    return _result([], need, normalized, recommendation)
