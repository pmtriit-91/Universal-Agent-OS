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
RETIREMENT_FILE = "orchestration-retirement.schema.json"
LEASE_GENERATION_HEAD_FILE = "orchestration-lease-generation-head.schema.json"
IDENTIFIERS = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
MAX_BYTES = 131072
ADMISSION_PROGRESS_LIMIT = 4096
ADMISSION_PHYSICAL_LIMIT = 4097
LIVE_RECORD_LIMIT = 256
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


def _record_schema(kind: str, contract_root: Path) -> dict[str, Any] | None:
    if kind not in FILES:
        return None
    path = contract_root / FILES[kind]
    try:
        if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        schema = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return None
    return schema if isinstance(schema, dict) else None


def validate_record_identifier(
    kind: str,
    record_id: Any,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    """Validate one kind-specific identifier against its canonical record schema."""
    if kind not in IDENTIFIERS:
        return ["ORCHESTRATION_RECORD_IDENTIFIER_INVALID"]
    schema = _record_schema(kind, contract_root)
    if schema is None:
        return ["ORCHESTRATION_CONTRACT_UNAVAILABLE"]
    identifier = IDENTIFIERS[kind]
    node = schema.get("properties", {}).get(identifier)
    if not isinstance(node, dict):
        return ["ORCHESTRATION_CONTRACT_UNAVAILABLE"]
    return (
        []
        if _valid(schema, node, record_id)
        else ["ORCHESTRATION_RECORD_IDENTIFIER_INVALID"]
    )


def validate_record(kind: str, document: Any, contract_root: Path = CONTRACT_ROOT) -> list[str]:
    if kind not in FILES or not isinstance(document, dict):
        return ["ORCHESTRATION_RECORD_INVALID"]
    if len(canonical_bytes(document)) > MAX_BYTES:
        return ["ORCHESTRATION_RECORD_OVERSIZED"]
    schema = _record_schema(kind, contract_root)
    if schema is None:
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


def state_target_identity_error(target: Any, document: Any) -> str | None:
    """Return the stable direct-plural target/document mismatch reason."""
    if not isinstance(target, str) or not isinstance(document, dict):
        return None
    parts = target.split("/")
    if len(parts) != 2 or not parts[1].endswith(".json"):
        return None
    kind = STATE_DIRECTORIES.get(parts[0])
    identifier = IDENTIFIERS.get(str(kind))
    if identifier is None or parts[1][:-5] == document.get(identifier):
        return None
    return "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"


def classify_state_mutation_target(
    target: Any,
    *,
    kind: str | None = None,
    record_id: str | None = None,
    contract_root: Path = CONTRACT_ROOT,
    validate_identifier: bool = True,
) -> dict[str, Any]:
    """Classify one target without tightening tolerant historical interpretation."""
    fallback = {
        "classification": "generic-non-state",
        "kind": None,
        "record_id": None,
    }
    if not isinstance(target, str) or not target or "\\" in target:
        return (
            {
                "classification": "noncanonical-state",
                "kind": kind,
                "record_id": record_id,
            }
            if kind in IDENTIFIERS
            else fallback
        )
    parsed = PurePosixPath(target)
    parts = parsed.parts
    normalized = parsed.as_posix() == target and not any(
        part in {"", ".", ".."} for part in parts
    )
    inferred = state_record_kind(target)
    root_kind = STATE_DIRECTORIES.get(parts[0]) if parts else None
    tail_kind = STATE_TARGETS.get(parts[-1]) if parts else None
    state_shaped = kind in IDENTIFIERS or root_kind is not None or tail_kind is not None
    resolved_kind = kind if kind in IDENTIFIERS else root_kind or tail_kind or inferred
    resolved_id = record_id

    if (
        normalized
        and len(parts) == 1
        and tail_kind is not None
        and (kind is None or kind == tail_kind)
        and (
            resolved_id is None
            or not validate_identifier
            or not validate_record_identifier(tail_kind, resolved_id, contract_root)
        )
    ):
        return {
            "classification": "canonical-singular",
            "kind": tail_kind,
            "record_id": resolved_id,
        }

    direct_plural = (
        normalized
        and len(parts) == 2
        and root_kind is not None
        and parts[1].endswith(".json")
    )
    if direct_plural:
        target_id = parts[1][:-5]
        if record_id is None:
            resolved_id = target_id
        if (
            (kind is None or kind == root_kind)
            and isinstance(resolved_id, str)
            and resolved_id == target_id
            and (
                not validate_identifier
                or not validate_record_identifier(root_kind, resolved_id, contract_root)
            )
        ):
            return {
                "classification": "canonical-direct-plural",
                "kind": root_kind,
                "record_id": resolved_id,
            }

    if state_shaped:
        return {
            "classification": "noncanonical-state",
            "kind": resolved_kind,
            "record_id": resolved_id,
        }
    return fallback


def validate_state_mutation_target(
    target: Any,
    *,
    kind: str,
    record_id: str,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    parsed = classify_state_mutation_target(
        target,
        kind=kind,
        record_id=record_id,
        contract_root=contract_root,
    )
    return (
        []
        if parsed["classification"]
        in {"canonical-singular", "canonical-direct-plural"}
        else ["ORCHESTRATION_STATE_TARGET_NONCANONICAL"]
    )


def validate_state_mutation_preflight(
    target: Any,
    document: Any,
    *,
    kind: str | None = None,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    """Validate state ownership, identity precedence and canonical target binding."""
    identity_error = state_target_identity_error(target, document)
    if identity_error is not None:
        return [identity_error]
    classified = classify_state_mutation_target(
        target,
        kind=kind,
        contract_root=contract_root,
        validate_identifier=False,
    )
    if classified.get("classification") == "generic-non-state" and kind is None:
        return []
    resolved_kind = kind if kind in IDENTIFIERS else classified.get("kind")
    identifier = IDENTIFIERS.get(str(resolved_kind))
    record_id = (
        document.get(identifier)
        if isinstance(document, dict) and identifier is not None
        else None
    )
    if (
        identifier is None
        or classified.get("classification")
        not in {"canonical-singular", "canonical-direct-plural"}
    ):
        return ["ORCHESTRATION_STATE_TARGET_NONCANONICAL"]
    if record_id is None:
        return ["ORCHESTRATION_STATE_TARGET_NONCANONICAL"]
    identifier_reasons = validate_record_identifier(
        str(resolved_kind), record_id, contract_root
    )
    if identifier_reasons == ["ORCHESTRATION_CONTRACT_UNAVAILABLE"]:
        return identifier_reasons
    return [] if not identifier_reasons else ["ORCHESTRATION_STATE_TARGET_NONCANONICAL"]


def validate_state_document(target: Any, document: Any, contract_root: Path = CONTRACT_ROOT) -> list[str]:
    target_reasons = validate_state_mutation_preflight(
        target,
        document,
        contract_root=contract_root,
    )
    if target_reasons:
        return target_reasons
    classified = classify_state_mutation_target(target, contract_root=contract_root)
    kind = classified.get("kind")
    if classified.get("classification") == "generic-non-state" or kind is None:
        return ["ORCHESTRATION_STATE_TARGET_UNSUPPORTED"]
    return validate_record(str(kind), document, contract_root)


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
    if identifier is not None:
        reasons.extend(
            validate_state_mutation_target(
                certificate.get("target"),
                kind=str(kind),
                record_id=certificate.get("record_id"),
                contract_root=contract_root,
            )
        )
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


def _load_contract(filename: str, contract_root: Path) -> dict[str, Any] | None:
    try:
        path = contract_root / filename
        if not path.is_file() or path.is_symlink() or path.stat().st_size > MAX_BYTES:
            raise ValueError
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return None


def _retirement_id(receipt: dict[str, Any]) -> str:
    seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
    return f"retirement-{hashlib.sha256(canonical_bytes(seed)).hexdigest()[:24]}"


def validate_retirement_receipt(
    receipt: Any,
    *,
    record: Any = None,
    certificates: Any = None,
    authority: Any = None,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    if not isinstance(receipt, dict) or len(canonical_bytes(receipt)) > MAX_BYTES:
        return ["RETIREMENT_RECEIPT_INVALID"]
    schema = _load_contract(RETIREMENT_FILE, contract_root)
    if schema is None:
        return ["RETIREMENT_CONTRACT_UNAVAILABLE"]
    reasons: list[str] = []
    if not _valid(schema, schema, receipt):
        reasons.append("RETIREMENT_RECEIPT_INVALID")
    if receipt.get("content_sha256") != content_hash(receipt) or receipt.get("retirement_id") != _retirement_id(receipt):
        reasons.append("RETIREMENT_RECEIPT_INTEGRITY_INVALID")
    if authority is not None:
        fields = ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")
        if not isinstance(authority, dict) or any(receipt.get(field) != authority.get(field) for field in fields):
            reasons.append("RETIREMENT_AUTHORITY_MISMATCH")
    kind = str(receipt.get("record_kind", ""))
    identifier = IDENTIFIERS.get(kind)
    target = receipt.get("original_target")
    if identifier is not None:
        reasons.extend(
            validate_state_mutation_target(
                target, kind=kind, record_id=receipt.get("record_id")
            )
        )
    if record is not None:
        if identifier is None or validate_record(kind, record, contract_root):
            reasons.append("RETIREMENT_RECORD_MISMATCH")
        elif (
            record.get("project_id") != receipt.get("project_id")
            or record.get(identifier) != receipt.get("record_id")
            or state_record_kind(target) != kind
            or record.get("content_sha256") != receipt.get("record_content_sha256")
            or hashlib.sha256(document_bytes(record)).hexdigest() != receipt.get("record_sha256")
        ):
            reasons.append("RETIREMENT_RECORD_MISMATCH")
        eligible = (
            kind == "graph" and receipt.get("eligibility") == "graph-superseded"
            or kind == "lease" and receipt.get("eligibility") == "lease-terminal" and record.get("status") in {"expired", "revoked"}
            or kind == "attempt" and receipt.get("eligibility") == "attempt-closed" and record.get("status") in {"failed", "cancelled", "succeeded"}
            or kind == "validation" and receipt.get("eligibility") == "validation-closed"
        )
        if not eligible:
            reasons.append("RETIREMENT_RECORD_INELIGIBLE")
    if certificates is not None:
        admitted = admitted_certificate(certificates, str(target), record, authority)
        ordered = sorted(certificates, key=lambda item: item.get("admission_sequence", -1) if isinstance(item, dict) else -1) if isinstance(certificates, list) else []
        if not admitted.get("ok") or not ordered:
            reasons.append("RETIREMENT_ADMISSION_INVALID")
        else:
            latest = ordered[-1]
            lineage = hashlib.sha256(canonical_bytes([item.get("content_sha256") for item in ordered])).hexdigest()
            if (
                receipt.get("admission_count") != len(ordered)
                or receipt.get("latest_certificate_id") != latest.get("certificate_id")
                or receipt.get("latest_certificate_path") != admission_certificate_path(latest)
                or receipt.get("latest_certificate_sha256") != hashlib.sha256(document_bytes(latest)).hexdigest()
                or receipt.get("lineage_sha256") != lineage
            ):
                reasons.append("RETIREMENT_ADMISSION_INVALID")
    return list(dict.fromkeys(reasons))


def validate_lease_generation_head(
    head: Any,
    *,
    retirement: Any = None,
    record: Any = None,
    authority: Any = None,
    contract_root: Path = CONTRACT_ROOT,
) -> list[str]:
    if not isinstance(head, dict) or len(canonical_bytes(head)) > MAX_BYTES:
        return ["LEASE_GENERATION_HEAD_INVALID"]
    schema = _load_contract(LEASE_GENERATION_HEAD_FILE, contract_root)
    if schema is None:
        return ["LEASE_GENERATION_HEAD_CONTRACT_UNAVAILABLE"]
    reasons: list[str] = []
    if not _valid(schema, schema, head):
        reasons.append("LEASE_GENERATION_HEAD_INVALID")
    if head.get("content_sha256") != content_hash(head):
        reasons.append("LEASE_GENERATION_HEAD_INTEGRITY_INVALID")
    if authority is not None:
        fields = ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")
        if not isinstance(authority, dict) or any(head.get(field) != authority.get(field) for field in fields):
            reasons.append("LEASE_GENERATION_HEAD_AUTHORITY_MISMATCH")
    if retirement is not None:
        retirement_schema = _load_contract(RETIREMENT_FILE, contract_root)
        valid_retirement = (
            isinstance(retirement, dict)
            and retirement_schema is not None
            and _valid(retirement_schema, retirement_schema, retirement)
            and retirement.get("content_sha256") == content_hash(retirement)
            and retirement.get("retirement_id") == _retirement_id(retirement)
        )
        if not valid_retirement or retirement.get("record_kind") != "lease" or head.get("retirement_id") != retirement.get("retirement_id") or head.get("retirement_sha256") != hashlib.sha256(document_bytes(retirement)).hexdigest():
            reasons.append("LEASE_GENERATION_HEAD_MISMATCH")
    if record is not None:
        if validate_record("lease", record, contract_root) or record.get("status") not in {"expired", "revoked"} or head.get("task_id") != record.get("task_id") or head.get("maximum_generation") != record.get("generation"):
            reasons.append("LEASE_GENERATION_HEAD_MISMATCH")
    return list(dict.fromkeys(reasons))
