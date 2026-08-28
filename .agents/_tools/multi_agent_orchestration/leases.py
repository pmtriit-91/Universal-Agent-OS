"""Pure lease generation and clock-guarded lifecycle transitions."""

from __future__ import annotations

import re
from copy import deepcopy
from datetime import datetime
from typing import Any

from multi_agent_orchestration.contracts import content_hash, validate_record

SHA = re.compile(r"^[0-9a-f]{64}$")
PROJECT = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
TASK = re.compile(r"^[a-z0-9][a-z0-9_-]{2,95}$")
HOLDER = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
BINDING_FIELDS = {"project_id", "task_id", "task_sha256", "scope_sha256", "authority_sha256"}


def _time(value: Any) -> datetime | None:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return parsed if parsed.tzinfo is not None else None
    except (AttributeError, ValueError):
        return None


def _result(reasons: list[str], lease: dict[str, Any] | None = None) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    result: dict[str, Any] = {"ok": not ordered, "reason_codes": ordered or ["LEASE_VALID"]}
    if lease is not None:
        result["lease"] = lease
    return result


def _seal(lease: dict[str, Any]) -> dict[str, Any]:
    lease["content_sha256"] = content_hash(lease)
    return lease


def _binding_valid(binding: Any) -> bool:
    return isinstance(binding, dict) and set(binding) == BINDING_FIELDS and PROJECT.fullmatch(str(binding["project_id"])) and TASK.fullmatch(str(binding["task_id"])) and all(SHA.fullmatch(str(binding[field])) for field in ("task_sha256", "scope_sha256", "authority_sha256"))


def issue_lease(existing: Any, binding: Any, holder_id: str, issued_at: str, expires_at: str, generation_floor: int = 0) -> dict[str, Any]:
    start, end = _time(issued_at), _time(expires_at)
    if not isinstance(existing, list) or len(existing) > 256 or type(generation_floor) is not int or not 0 <= generation_floor < 2147483647 or not _binding_valid(binding) or HOLDER.fullmatch(str(holder_id)) is None or start is None or end is None or start >= end:
        return _result(["LEASE_INPUT_INVALID"])
    if any(validate_record("lease", item) for item in existing):
        return _result(["LEASE_RECORD_INVALID"])
    matching = [item for item in existing if item["project_id"] == binding["project_id"] and item["task_id"] == binding["task_id"]]
    if any(item["status"] == "active" for item in matching):
        return _result(["LEASE_ACTIVE_OVERLAP"])
    generation = max([generation_floor, *(item["generation"] for item in matching)]) + 1
    seed = {**binding, "holder_id": holder_id, "generation": generation, "issued_at": issued_at, "expires_at": expires_at}
    lease = {
        "schema_version": 1,
        "project_id": binding["project_id"],
        "lease_id": f"lease-{content_hash(seed)[:24]}",
        "task_id": binding["task_id"],
        "task_sha256": binding["task_sha256"],
        "scope_sha256": binding["scope_sha256"],
        "holder_id": holder_id,
        "generation": generation,
        "issued_at": issued_at,
        "expires_at": expires_at,
        "heartbeat_at": None,
        "renewal_count": 0,
        "status": "active",
        "authority_sha256": binding["authority_sha256"],
        "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        "content_sha256": "",
    }
    return _result([], _seal(lease))


def _active(lease: Any, generation: int) -> tuple[dict[str, Any] | None, list[str]]:
    if validate_record("lease", lease):
        return None, ["LEASE_RECORD_INVALID"]
    if lease["generation"] != generation:
        return None, ["LEASE_GENERATION_STALE"]
    if lease["status"] != "active":
        return None, ["LEASE_NOT_ACTIVE"]
    return deepcopy(lease), []


def heartbeat_lease(lease: Any, generation: int, heartbeat_at: str) -> dict[str, Any]:
    updated, reasons = _active(lease, generation)
    if reasons:
        return _result(reasons)
    at = _time(heartbeat_at)
    lower = _time(updated["heartbeat_at"] or updated["issued_at"])
    if at is None or lower is None or at <= lower or at >= _time(updated["expires_at"]):
        return _result(["LEASE_CLOCK_INVALID"])
    updated["heartbeat_at"] = heartbeat_at
    return _result([], _seal(updated))


def renew_lease(lease: Any, generation: int, renewed_at: str, new_expires_at: str) -> dict[str, Any]:
    updated, reasons = _active(lease, generation)
    if reasons:
        return _result(reasons)
    at, old_end, new_end = _time(renewed_at), _time(updated["expires_at"]), _time(new_expires_at)
    lower = _time(updated["heartbeat_at"] or updated["issued_at"])
    if at is None or old_end is None or new_end is None or lower is None or not lower < at < old_end or new_end <= old_end or updated["renewal_count"] >= 64:
        return _result(["LEASE_RENEWAL_INVALID"])
    updated.update({"heartbeat_at": renewed_at, "expires_at": new_expires_at, "renewal_count": updated["renewal_count"] + 1})
    return _result([], _seal(updated))


def expire_lease(lease: Any, observed_at: str) -> dict[str, Any]:
    updated, reasons = _active(lease, lease.get("generation") if isinstance(lease, dict) else -1)
    if reasons:
        return _result(reasons)
    at = _time(observed_at)
    if at is None or at < _time(updated["expires_at"]):
        return _result(["LEASE_NOT_EXPIRED"])
    updated["status"] = "expired"
    return _result([], _seal(updated))


def revoke_lease(lease: Any, generation: int, revoked_at: str) -> dict[str, Any]:
    updated, reasons = _active(lease, generation)
    if reasons:
        return _result(reasons)
    at = _time(revoked_at)
    lower = _time(updated["heartbeat_at"] or updated["issued_at"])
    if at is None or lower is None or at < lower or at > _time(updated["expires_at"]):
        return _result(["LEASE_CLOCK_INVALID"])
    updated["status"] = "revoked"
    return _result([], _seal(updated))


def reclaim_lease(lease: Any, holder_id: str, issued_at: str, expires_at: str) -> dict[str, Any]:
    if validate_record("lease", lease):
        return _result(["LEASE_RECORD_INVALID"])
    if lease["status"] != "expired":
        return _result(["LEASE_NOT_EXPIRED_STATE"])
    start, end, old_end = _time(issued_at), _time(expires_at), _time(lease["expires_at"])
    if HOLDER.fullmatch(str(holder_id)) is None or start is None or end is None or old_end is None or start <= old_end or end <= start:
        return _result(["LEASE_CLOCK_INVALID"])
    binding = {"project_id": lease["project_id"], "task_id": lease["task_id"], "task_sha256": lease["task_sha256"], "scope_sha256": lease["scope_sha256"], "authority_sha256": lease["authority_sha256"]}
    result = issue_lease([lease], binding, holder_id, issued_at, expires_at)
    return result
