"""Bounded record validation shared inside the orchestration domain."""

from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any

AGENT_ROOT = Path(__file__).resolve().parents[2]
CONTRACT_ROOT = AGENT_ROOT / "core/contracts"
FILES = {name: f"orchestration-{name}.schema.json" for name in ("graph", "lease", "attempt", "validation")}
ADMISSION_FILE = "orchestration-admission.schema.json"
IDENTIFIERS = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
MAX_BYTES = 131072
ADMISSION_PROGRESS_LIMIT = 4096
ADMISSION_PHYSICAL_LIMIT = 4097
STATE_TARGETS = {f"{kind}.json": kind for kind in FILES}
STATE_DIRECTORIES = {f"{kind}s": kind for kind in FILES}


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def document_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def content_hash(value: dict[str, Any]) -> str:
    return hashlib.sha256(canonical_bytes({key: item for key, item in value.items() if key != "content_sha256"})).hexdigest()


def _resolve(root: dict[str, Any], node: dict[str, Any]) -> dict[str, Any]:
    while "$ref" in node:
        target: Any = root
        for part in node["$ref"].removeprefix("#/").split("/"):
            target = target[part]
        node = target
    return node


def _valid(root: dict[str, Any], node: dict[str, Any], value: Any) -> bool:
    node = _resolve(root, node)
    if "const" in node and value != node["const"] or "enum" in node and value not in node["enum"]:
        return False
    expected = node.get("type")
    names = expected if isinstance(expected, list) else [expected] if expected else []
    checks = {"null": value is None, "object": isinstance(value, dict), "array": isinstance(value, list), "string": isinstance(value, str), "integer": type(value) is int, "boolean": type(value) is bool}
    if names and not any(checks.get(name, False) for name in names):
        return False
    if isinstance(value, str):
        if not node.get("minLength", 0) <= len(value) <= node.get("maxLength", 10**9):
            return False
        if "pattern" in node and re.fullmatch(node["pattern"], value) is None:
            return False
        if node.get("format") == "date-time":
            try:
                if datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is None:
                    return False
            except ValueError:
                return False
    if type(value) is int and not node.get("minimum", value) <= value <= node.get("maximum", value):
        return False
    if isinstance(value, list):
        if not node.get("minItems", 0) <= len(value) <= node.get("maxItems", 10**9):
            return False
        if node.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            return False
        if "items" in node and not all(_valid(root, node["items"], item) for item in value):
            return False
    if isinstance(value, dict):
        required, properties = set(node.get("required", [])), node.get("properties", {})
        if not required <= set(value) or node.get("additionalProperties") is False and not set(value) <= set(properties):
            return False
        if any(key in properties and not _valid(root, properties[key], item) for key, item in value.items()):
            return False
    for rule in node.get("allOf", []):
        condition = rule.get("if")
        branch = rule.get("then") if condition and _valid(root, condition, value) else rule.get("else")
        if branch is not None and not _valid(root, branch, value):
            return False
    return True


def validate_record(kind: str, document: Any, contract_root: Path = CONTRACT_ROOT) -> list[str]:
    if kind not in FILES or not isinstance(document, dict):
        return ["ORCHESTRATION_RECORD_INVALID"]
    if len(canonical_bytes(document)) > MAX_BYTES:
        return ["ORCHESTRATION_RECORD_OVERSIZED"]
    path = contract_root / FILES[kind]
    try:
        if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        schema = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return ["ORCHESTRATION_CONTRACT_UNAVAILABLE"]
    reasons = [] if _valid(schema, schema, document) else ["ORCHESTRATION_RECORD_INVALID"]
    if document.get("content_sha256") != content_hash(document):
        reasons.append("ORCHESTRATION_CONTENT_HASH_INVALID")
    return reasons


def state_record_kind(target: Any) -> str | None:
    if not isinstance(target, str) or not target or "\\" in target:
        return None
    parts = PurePosixPath(target).parts
    if not parts:
        return None
    direct = STATE_TARGETS.get(parts[-1])
    if direct is not None:
        return direct
    if len(parts) >= 2 and parts[0] in STATE_DIRECTORIES and parts[-1].endswith(".json"):
        return STATE_DIRECTORIES[parts[0]]
    return None


def validate_state_document(target: Any, document: Any, contract_root: Path = CONTRACT_ROOT) -> list[str]:
    kind = state_record_kind(target)
    return ["ORCHESTRATION_STATE_TARGET_UNSUPPORTED"] if kind is None else validate_record(kind, document, contract_root)


def admission_certificate_path(certificate: Any) -> str | None:
    if not isinstance(certificate, dict):
        return None
    kind, record_id, certificate_id = (certificate.get(key) for key in ("record_kind", "record_id", "certificate_id"))
    if kind not in IDENTIFIERS or not all(isinstance(value, str) and value for value in (record_id, certificate_id)):
        return None
    return f"admissions/{kind}/{record_id}/{certificate_id}.json"


def _certificate_id(certificate: dict[str, Any]) -> str:
    seed = {key: value for key, value in certificate.items() if key not in {"certificate_id", "content_sha256"}}
    return f"admission-{hashlib.sha256(canonical_bytes(seed)).hexdigest()[:24]}"


def validate_admission_certificate(
    certificate: Any,
    *,
    target: str | None = None,
    record: Any = None,
    authority: Any = None,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    if not isinstance(certificate, dict) or len(canonical_bytes(certificate)) > MAX_BYTES:
        return ["ADMISSION_CERTIFICATE_INVALID"]
    try:
        path = contract_root / ADMISSION_FILE
        if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        schema = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return ["ADMISSION_CONTRACT_UNAVAILABLE"]
    reasons: list[str] = []
    if not _valid(schema, schema, certificate):
        reasons.append("ADMISSION_CERTIFICATE_INVALID")
    if certificate.get("content_sha256") != content_hash(certificate) or certificate.get("certificate_id") != _certificate_id(certificate):
        reasons.append("ADMISSION_CERTIFICATE_INTEGRITY_INVALID")
    kind = certificate.get("record_kind")
    identifier = IDENTIFIERS.get(str(kind))
    if identifier is not None and not str(certificate.get("record_id", "")).startswith(f"{kind}-"):
        reasons.append("ADMISSION_RECORD_ID_MISMATCH")
    if target is not None and (certificate.get("target") != target or state_record_kind(target) != kind):
        reasons.append("ADMISSION_TARGET_MISMATCH")
    if record is not None:
        if identifier is None or validate_record(str(kind), record, contract_root):
            reasons.append("ADMISSION_RECORD_INVALID")
        elif (
            record.get("project_id") != certificate.get("project_id")
            or record.get(identifier) != certificate.get("record_id")
            or record.get("content_sha256") != certificate.get("record_content_sha256")
            or hashlib.sha256(document_bytes(record)).hexdigest() != certificate.get("record_sha256")
            or record.get("generation") != certificate.get("record_generation")
        ):
            reasons.append("ADMISSION_RECORD_MISMATCH")
    if authority is not None:
        fields = ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")
        if not isinstance(authority, dict) or any(certificate.get(field) != authority.get(field) for field in fields):
            reasons.append("ADMISSION_AUTHORITY_MISMATCH")
    return list(dict.fromkeys(reasons))


def build_admission_certificate(
    kind: str,
    target: str,
    record: Any,
    authority: Any,
    *,
    operation: str,
    transaction_id: str,
    plan_id: str,
    context_authority_sha256: str,
    admission_sequence: int,
    previous_certificate_sha256: str | None,
    admitted_at: str,
) -> dict[str, Any]:
    identifier = IDENTIFIERS.get(kind)
    if identifier is None or not isinstance(record, dict) or not isinstance(authority, dict):
        return {"ok": False, "reason_codes": ["ADMISSION_INPUT_INVALID"]}
    certificate = {
        "schema_version": 1,
        "project_id": authority.get("project_id"),
        "binding_sha256": authority.get("binding_sha256"),
        "genesis_revision": authority.get("genesis_revision"),
        "genesis_source_sha256": authority.get("genesis_source_sha256"),
        "record_kind": kind,
        "record_id": record.get(identifier),
        "target": target,
        "record_sha256": hashlib.sha256(document_bytes(record)).hexdigest(),
        "record_content_sha256": record.get("content_sha256"),
        "operation": operation,
        "transaction_id": transaction_id,
        "plan_id": plan_id,
        "context_authority_sha256": context_authority_sha256,
        "admission_sequence": admission_sequence,
        "previous_certificate_sha256": previous_certificate_sha256,
        "record_generation": record.get("generation"),
        "admitted_at": admitted_at,
        "privacy": {
            "contains_raw_conversation": False,
            "contains_private_chain_of_thought": False,
            "contains_credentials": False,
            "contains_unredacted_private_data": False,
        },
    }
    certificate["certificate_id"] = _certificate_id(certificate)
    certificate["content_sha256"] = content_hash(certificate)
    reasons = validate_admission_certificate(certificate, target=target, record=record, authority=authority)
    if reasons:
        return {"ok": False, "reason_codes": reasons}
    return {"ok": True, "certificate": certificate, "path": admission_certificate_path(certificate)}


def admitted_certificate(certificates: Any, target: str, record: Any, authority: Any) -> dict[str, Any]:
    if not isinstance(certificates, list) or not 1 <= len(certificates) <= ADMISSION_PHYSICAL_LIMIT:
        return {"ok": False, "reason_codes": ["ADMISSION_CERTIFICATE_SET_INVALID"]}
    ordered = sorted(certificates, key=lambda item: item.get("admission_sequence", -1) if isinstance(item, dict) else -1)
    lineage_fields = ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256", "record_kind", "record_id", "target")
    lineage = {field: ordered[0].get(field) for field in lineage_fields} if isinstance(ordered[0], dict) else {}
    for index, certificate in enumerate(ordered):
        reasons = validate_admission_certificate(certificate, authority=authority)
        expected_sequence = index + 1
        expected_previous = None if index == 0 else ordered[index - 1].get("content_sha256")
        same_lineage = isinstance(certificate, dict) and all(certificate.get(field) == lineage.get(field) for field in lineage_fields)
        if reasons or not same_lineage or certificate.get("admission_sequence") != expected_sequence or certificate.get("previous_certificate_sha256") != expected_previous:
            return {"ok": False, "reason_codes": ["ADMISSION_CERTIFICATE_CHAIN_INVALID"]}
    latest = ordered[-1]
    reasons = validate_admission_certificate(latest, target=target, record=record, authority=authority)
    if reasons:
        return {"ok": False, "reason_codes": reasons}
    return {"ok": True, "reason_codes": ["DURABLE_ADMISSION_VALID"], "certificate": latest}
