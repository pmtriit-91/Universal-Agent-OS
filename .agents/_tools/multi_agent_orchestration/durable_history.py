"""Exact, bounded and read-only discovery of durable orchestration HISTORY."""

from __future__ import annotations

import hashlib
import json
import re
from itertools import islice
from pathlib import Path
from typing import Any

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    MAX_BYTES,
    admission_certificate_path,
    canonical_bytes,
    document_bytes,
    validate_record,
    validate_retirement_receipt,
)

IDENTIFIERS = {
    "graph": "graph_id",
    "lease": "lease_id",
    "attempt": "attempt_id",
    "validation": "validation_id",
}
AUTHORITY_FIELDS = (
    "project_id",
    "binding_sha256",
    "genesis_revision",
    "genesis_source_sha256",
)
SAFE_ID = re.compile(r"^(graph|lease|attempt|validation)-[0-9a-f]{24}$")


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _unsafe_chain(storage: Path, target: Path) -> bool:
    current = storage
    if current.is_symlink() or not current.is_dir():
        return True
    try:
        parts = target.relative_to(storage).parts
    except ValueError:
        return True
    for index, part in enumerate(parts):
        current = current / part
        if current.is_symlink() or index < len(parts) - 1 and current.exists() and not current.is_dir():
            return True
    return False


def _document(path: Path) -> tuple[dict[str, Any] | None, bytes | None]:
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
            return None, None
        raw = path.read_bytes()
        value = json.loads(raw.decode("utf-8"))
        if not isinstance(value, dict) or raw != document_bytes(value):
            return None, None
        return value, raw
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
        return None, None


def discover_durable_history(
    storage: Path,
    record_kind: Any,
    record_id: Any,
    authority: Any,
) -> dict[str, Any]:
    """Validate one exact HISTORY bundle without scanning other record IDs."""
    identifier = IDENTIFIERS.get(record_kind)
    if (
        identifier is None
        or not isinstance(record_id, str)
        or SAFE_ID.fullmatch(record_id) is None
        or not record_id.startswith(f"{record_kind}-")
    ):
        return _failure("DURABLE_HISTORY_TARGET_INVALID")
    if not isinstance(authority, dict) or any(authority.get(field) is None for field in AUTHORITY_FIELDS):
        return _failure("DURABLE_HISTORY_AUTHORITY_MISMATCH")
    exact_authority = {field: authority[field] for field in AUTHORITY_FIELDS}
    directory = storage / "history" / record_kind / record_id
    if _unsafe_chain(storage, directory):
        return _failure("DURABLE_HISTORY_PATH_UNSAFE")
    if not directory.exists():
        return _failure("DURABLE_HISTORY_NOT_FOUND")
    if not directory.is_dir():
        return _failure("DURABLE_HISTORY_PATH_UNSAFE")
    try:
        bounded_members = list(islice(directory.iterdir(), 4))
    except OSError:
        return _failure("DURABLE_HISTORY_PATH_UNSAFE")
    if len(bounded_members) != 3:
        return _failure("DURABLE_HISTORY_BUNDLE_INVALID")
    members = {path.name: path for path in bounded_members}
    if set(members) != {"record.json", "admissions", "retirement.json"}:
        return _failure("DURABLE_HISTORY_BUNDLE_INVALID")

    record, record_raw = _document(members["record.json"])
    if record is None or record_raw is None or validate_record(record_kind, record) or record.get(identifier) != record_id:
        return _failure("DURABLE_HISTORY_RECORD_INVALID")
    retirement, retirement_raw = _document(members["retirement.json"])
    if retirement is None or retirement_raw is None:
        return _failure("DURABLE_HISTORY_RECEIPT_INVALID")

    original_target = retirement.get("original_target")
    allowed_targets = {f"{record_kind}.json", f"{record_kind}s/{record_id}.json"}
    if original_target not in allowed_targets:
        return _failure("DURABLE_HISTORY_TARGET_MISMATCH")
    if retirement.get("record_kind") != record_kind or retirement.get("record_id") != record_id:
        return _failure("DURABLE_HISTORY_RECEIPT_INVALID")
    if any(retirement.get(field) != exact_authority[field] for field in AUTHORITY_FIELDS):
        return _failure("DURABLE_HISTORY_AUTHORITY_MISMATCH")

    archive = members["admissions"]
    if _unsafe_chain(storage, archive) or not archive.is_dir():
        return _failure("DURABLE_HISTORY_PATH_UNSAFE")
    try:
        paths = list(islice(archive.iterdir(), ADMISSION_PHYSICAL_LIMIT + 1))
    except OSError:
        return _failure("DURABLE_HISTORY_PATH_UNSAFE")
    if not 1 <= len(paths) <= ADMISSION_PHYSICAL_LIMIT:
        return _failure("DURABLE_HISTORY_ADMISSION_INVALID")
    paths.sort()
    archived: list[tuple[dict[str, Any], bytes]] = []
    for path in paths:
        certificate, raw = _document(path)
        relative = admission_certificate_path(certificate)
        if (
            certificate is None
            or raw is None
            or relative is None
            or path.name != Path(relative).name
            or certificate.get("record_kind") != record_kind
            or certificate.get("record_id") != record_id
            or certificate.get("target") != original_target
        ):
            return _failure("DURABLE_HISTORY_ADMISSION_INVALID")
        archived.append((certificate, raw))
    archived.sort(key=lambda item: item[0].get("admission_sequence", -1))
    certificates = [item[0] for item in archived]
    admission_files = [
        {
            "path": str(admission_certificate_path(certificate)),
            "sha256": hashlib.sha256(raw).hexdigest(),
        }
        for certificate, raw in archived
    ]

    receipt_errors = validate_retirement_receipt(
        retirement,
        record=record,
        certificates=certificates,
        authority=exact_authority,
    )
    if receipt_errors:
        if "RETIREMENT_AUTHORITY_MISMATCH" in receipt_errors:
            return _failure("DURABLE_HISTORY_AUTHORITY_MISMATCH")
        if "RETIREMENT_ADMISSION_INVALID" in receipt_errors:
            return _failure("DURABLE_HISTORY_ADMISSION_INVALID")
        if "RETIREMENT_RECORD_MISMATCH" in receipt_errors:
            return _failure("DURABLE_HISTORY_RECORD_INVALID")
        return _failure("DURABLE_HISTORY_RECEIPT_INVALID")

    history_target = f"history/{record_kind}/{record_id}"
    bundle_guard = {
        "history_target": history_target,
        "record_sha256": hashlib.sha256(record_raw).hexdigest(),
        "retirement_sha256": hashlib.sha256(retirement_raw).hexdigest(),
        "admission_files": admission_files,
    }
    return {
        "ok": True,
        "reason_codes": ["DURABLE_HISTORY_DISCOVERED"],
        "record_kind": record_kind,
        "record_id": record_id,
        "history_target": history_target,
        "original_target": original_target,
        "record": record,
        "record_sha256": bundle_guard["record_sha256"],
        "certificates": certificates,
        "admission_files": admission_files,
        "retirement": retirement,
        "retirement_sha256": bundle_guard["retirement_sha256"],
        "authority": exact_authority,
        "bundle_guard_sha256": hashlib.sha256(canonical_bytes(bundle_guard)).hexdigest(),
    }
