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
MAX_BYTES = 131072
STATE_TARGETS = {f"{kind}.json": kind for kind in FILES}
STATE_DIRECTORIES = {f"{kind}s": kind for kind in FILES}


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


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
