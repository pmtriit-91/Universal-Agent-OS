"""Bounded, fail-closed contract for cached deep-doctor verdicts."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
from typing import Any

FIELDS = {
    "schema_version", "project_id", "head", "handoff_tree_sha256",
    "task_ledger_tree_sha256", "created_at", "expires_at", "verdict", "content_sha256",
}
SUMMARY_FIELDS = {
    "receipts", "legacy_receipts", "git_durable_receipts", "evidence_references",
    "recoverable_references", "legacy_recoverable_references", "unrecoverable_references",
}
MAX_TTL_SECONDS = 300
MAX_RECEIPT_BYTES = 1_048_576


def _engine() -> Any:
    import agent_os_context_memory as engine

    return engine


def _time(value: Any) -> datetime | None:
    engine = _engine()
    if not engine.valid_date_time(value):
        return None
    try:
        return engine.parse_time(str(value).replace("z", "Z"))
    except ValueError:
        return None


def _valid_verdict(value: Any) -> bool:
    engine = _engine()
    if not isinstance(value, dict) or set(value) != {"errors", "warnings", "summary"}:
        return False
    errors, warnings, summary = value["errors"], value["warnings"], value["summary"]
    return (
        isinstance(errors, list) and len(errors) <= 4096
        and isinstance(warnings, list) and len(warnings) <= 4096
        and all(isinstance(item, dict) for item in [*errors, *warnings])
        and isinstance(summary, dict) and set(summary) == SUMMARY_FIELDS
        and all(type(summary[field]) is int and summary[field] >= 0 for field in SUMMARY_FIELDS)
        and not engine.has_forbidden_payload(value)
    )


def build_receipt(
    *, project_id: str, head: str, handoff_tree_sha256: str,
    task_ledger_tree_sha256: str, created_at: str, expires_at: str,
    verdict: dict[str, Any],
) -> dict[str, Any]:
    """Build an immutable receipt; runtime persistence belongs to BR3d1."""
    engine = _engine()
    created, expires = _time(created_at), _time(expires_at)
    if (
        not 1 <= len(project_id) <= 128 or any(ord(char) < 32 for char in project_id)
        or engine.FULL_COMMIT.fullmatch(head) is None
        or engine.SHA256.fullmatch(handoff_tree_sha256) is None
        or engine.SHA256.fullmatch(task_ledger_tree_sha256) is None
        or created is None or expires is None
        or not 0 < (expires - created).total_seconds() <= MAX_TTL_SECONDS
        or not _valid_verdict(verdict)
    ):
        raise ValueError("invalid deep receipt input")
    receipt = {
        "schema_version": 1, "project_id": project_id, "head": head,
        "handoff_tree_sha256": handoff_tree_sha256,
        "task_ledger_tree_sha256": task_ledger_tree_sha256,
        "created_at": created_at, "expires_at": expires_at, "verdict": deepcopy(verdict),
    }
    receipt["content_sha256"] = engine.receipt_hash(receipt)
    if len(engine.json_bytes(receipt)) > MAX_RECEIPT_BYTES:
        raise ValueError("deep receipt exceeds byte budget")
    return receipt


def validate_receipt(
    value: Any, *, project_id: str, head: str, handoff_tree_sha256: str,
    task_ledger_tree_sha256: str, now: datetime,
) -> dict[str, Any] | None:
    """Return a detached verdict only when every binding remains current."""
    engine = _engine()
    if not isinstance(value, dict) or set(value) != FIELDS or value.get("schema_version") != 1:
        return None
    created, expires = _time(value.get("created_at")), _time(value.get("expires_at"))
    if (
        not isinstance(project_id, str) or not 1 <= len(project_id) <= 128
        or any(ord(char) < 32 for char in project_id)
        or engine.FULL_COMMIT.fullmatch(head) is None
        or engine.SHA256.fullmatch(handoff_tree_sha256) is None
        or engine.SHA256.fullmatch(task_ledger_tree_sha256) is None
        or value.get("project_id") != project_id or value.get("head") != head
        or value.get("handoff_tree_sha256") != handoff_tree_sha256
        or value.get("task_ledger_tree_sha256") != task_ledger_tree_sha256
        or created is None or expires is None or now.tzinfo is None
        or not created <= now < expires
        or not 0 < (expires - created).total_seconds() <= MAX_TTL_SECONDS
        or not _valid_verdict(value.get("verdict"))
        or value.get("content_sha256") != engine.receipt_hash(value)
        or len(engine.json_bytes(value)) > MAX_RECEIPT_BYTES
    ):
        return None
    return deepcopy(value["verdict"])
