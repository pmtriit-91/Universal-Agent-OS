#!/usr/bin/env python3
"""Focused contracts for bounded AOS-17 orchestration records."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[3]
CONTRACTS = ROOT / ".agents" / "core" / "contracts"
SCHEMA_PATHS = {
    "graph": CONTRACTS / "orchestration-graph.schema.json",
    "lease": CONTRACTS / "orchestration-lease.schema.json",
    "attempt": CONTRACTS / "orchestration-attempt.schema.json",
    "validation": CONTRACTS / "orchestration-validation.schema.json",
}
SHA = "a" * 64
COMMIT = "b" * 40
NOW = "2026-08-22T03:00:00Z"


def load_schemas() -> dict[str, dict]:
    return {name: json.loads(path.read_text(encoding="utf-8")) for name, path in SCHEMA_PATHS.items()}


def samples() -> dict[str, dict]:
    privacy = {
        "contains_raw_conversation": False,
        "contains_private_chain_of_thought": False,
        "contains_credentials": False,
        "contains_unredacted_private_data": False,
    }
    return {
        "graph": {
            "schema_version": 1,
            "project_id": "universal-agent-os",
            "graph_id": "graph-0123456789abcdef01234567",
            "source_ledger_sha256": SHA,
            "source_commit": COMMIT,
            "generation": 1,
            "created_at": NOW,
            "nodes": [
                {
                    "task_id": "task_one",
                    "task_sha256": SHA,
                    "scope_sha256": SHA,
                    "depends_on": [],
                }
            ],
            "privacy": privacy,
            "content_sha256": SHA,
        },
        "lease": {
            "schema_version": 1,
            "project_id": "universal-agent-os",
            "lease_id": "lease-0123456789abcdef01234567",
            "task_id": "task_one",
            "task_sha256": SHA,
            "scope_sha256": SHA,
            "holder_id": "worker-one",
            "generation": 1,
            "issued_at": NOW,
            "expires_at": "2026-08-22T03:05:00Z",
            "heartbeat_at": None,
            "renewal_count": 0,
            "status": "active",
            "authority_sha256": SHA,
            "privacy": privacy,
            "content_sha256": SHA,
        },
        "attempt": {
            "schema_version": 1,
            "project_id": "universal-agent-os",
            "attempt_id": "attempt-0123456789abcdef01234567",
            "task_id": "task_one",
            "lease_id": "lease-0123456789abcdef01234567",
            "generation": 1,
            "predecessor_attempt_id": None,
            "status": "running",
            "created_at": NOW,
            "started_at": NOW,
            "ended_at": None,
            "budget": {
                "max_seconds": 300,
                "max_cases": 20,
                "max_source_test_lines": 360,
                "max_paths": 6,
            },
            "failure_reason": None,
            "cancellation_reason": None,
            "retry_reason": None,
            "evidence_refs": [],
            "evidence_tuple_sha256": SHA,
            "privacy": privacy,
            "content_sha256": SHA,
        },
        "validation": {
            "schema_version": 1,
            "project_id": "universal-agent-os",
            "validation_id": "validation-0123456789abcdef01234567",
            "task_id": "task_one",
            "attempt_id": "attempt-0123456789abcdef01234567",
            "acceptance_oracle": {
                "oracle_id": "oracle-one",
                "kind": "focused-test",
                "reference": ".agents/evals/example.json",
                "sha256": SHA,
            },
            "evidence": [
                {
                    "evidence_id": "evidence-one",
                    "kind": "test-output",
                    "reference": "artifacts/focused.json",
                    "sha256": SHA,
                    "git_commit": COMMIT,
                }
            ],
            "validator_relation": "correlated",
            "correlation_basis": "Same runtime, separate deterministic oracle.",
            "disposition": "pass",
            "reason_codes": [],
            "conflicts": [],
            "privacy": privacy,
            "content_sha256": SHA,
        },
    }


def _types(value, expected) -> bool:
    names = expected if isinstance(expected, list) else [expected]
    checks = {
        "null": value is None,
        "object": isinstance(value, dict),
        "array": isinstance(value, list),
        "string": isinstance(value, str),
        "integer": isinstance(value, int) and not isinstance(value, bool),
        "boolean": isinstance(value, bool),
    }
    return any(checks.get(name, False) for name in names)


def _resolve(root: dict, reference: str) -> dict:
    current = root
    for part in reference.removeprefix("#/").split("/"):
        current = current[part]
    return current


def errors(schema: dict, value, root: dict) -> list[str]:
    if "$ref" in schema:
        return errors(_resolve(root, schema["$ref"]), value, root)
    found: list[str] = []
    for subschema in schema.get("allOf", []):
        found.extend(errors(subschema, value, root))
    condition = schema.get("if")
    if isinstance(condition, dict) and not errors(condition, value, root):
        found.extend(errors(schema.get("then", {}), value, root))
    expected = schema.get("type")
    if expected is not None and not _types(value, expected):
        return ["type"]
    if "const" in schema and value != schema["const"]:
        found.append("const")
    if "enum" in schema and value not in schema["enum"]:
        found.append("enum")
    if isinstance(value, dict):
        properties = schema.get("properties", {})
        found.extend(f"missing:{key}" for key in schema.get("required", []) if key not in value)
        if schema.get("additionalProperties") is False:
            found.extend(f"extra:{key}" for key in value if key not in properties)
        for key, child in properties.items():
            if key in value:
                found.extend(errors(child, value[key], root))
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0) or len(value) > schema.get("maxItems", 2**31):
            found.append("items-bound")
        if schema.get("uniqueItems") and len({json.dumps(item, sort_keys=True) for item in value}) != len(value):
            found.append("items-unique")
        if isinstance(schema.get("items"), dict):
            for item in value:
                found.extend(errors(schema["items"], item, root))
    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0) or len(value) > schema.get("maxLength", 2**31):
            found.append("length")
        if "pattern" in schema and re.fullmatch(schema["pattern"], value) is None:
            found.append("pattern")
        if schema.get("format") == "date-time":
            try:
                datetime.fromisoformat(value.replace("Z", "+00:00"))
            except ValueError:
                found.append("date-time")
    if isinstance(value, int) and not isinstance(value, bool):
        if value < schema.get("minimum", -(2**63)) or value > schema.get("maximum", 2**63):
            found.append("number-bound")
    return found


def valid(validator: dict, value: dict) -> bool:
    return not errors(validator, value, validator)


def mutation(sample: dict, update) -> dict:
    changed = deepcopy(sample)
    update(changed)
    return changed


def evaluate() -> list[tuple[str, bool]]:
    schemas = load_schemas()
    fixtures = samples()
    validators = schemas
    cases: list[tuple[str, bool]] = []

    meta_ok = all(
        schema.get("$schema") == "https://json-schema.org/draft/2020-12/schema"
        and schema.get("type") == "object"
        and schema.get("additionalProperties") is False
        and isinstance(schema.get("$defs"), dict)
        for schema in schemas.values()
    )
    cases.append(("C01-draft-2020-12-closed-contracts", meta_ok))
    cases.append(("C02-valid-samples", all(valid(validators[name], fixtures[name]) for name in schemas)))

    graph = fixtures["graph"]
    cases.append(("C03-graph-missing-field", not valid(validators["graph"], mutation(graph, lambda x: x.pop("source_commit")))))
    cases.append(("C04-graph-extra-field", not valid(validators["graph"], mutation(graph, lambda x: x.update({"extra": True})))))
    cases.append(("C05-graph-cannot-copy-task-truth", not valid(validators["graph"], mutation(graph, lambda x: x["nodes"][0].update({"status": "active", "title": "truth"})))))
    cases.append(("C06-graph-node-bound", not valid(validators["graph"], mutation(graph, lambda x: x.update({"nodes": x["nodes"] * 257})))))

    lease = fixtures["lease"]
    cases.append(("C07-lease-state-enum", not valid(validators["lease"], mutation(lease, lambda x: x.update({"status": "stolen"})))))
    cases.append(("C08-lease-holder-bound", not valid(validators["lease"], mutation(lease, lambda x: x.update({"holder_id": "x" * 129})))))

    attempt = fixtures["attempt"]
    cases.append(("C09-cancel-requires-reason", not valid(validators["attempt"], mutation(attempt, lambda x: x.update({"status": "cancelled"})))))
    cases.append(("C10-failure-requires-reason", not valid(validators["attempt"], mutation(attempt, lambda x: x.update({"status": "failed"})))))
    cases.append(("C11-retry-requires-reason", not valid(validators["attempt"], mutation(attempt, lambda x: x.update({"predecessor_attempt_id": "attempt-fedcba9876543210fedcba98"})))))
    cases.append(("C12-success-requires-end", not valid(validators["attempt"], mutation(attempt, lambda x: x.update({"status": "succeeded"})))))

    validation = fixtures["validation"]
    cases.append(("C13-validator-relation-enum", not valid(validators["validation"], mutation(validation, lambda x: x.update({"validator_relation": "independent-ish"})))))
    cases.append(("C14-correlation-basis-required", not valid(validators["validation"], mutation(validation, lambda x: x.update({"correlation_basis": ""})))))
    conflict = {"conflict_id": "conflict-one", "left_evidence_id": "evidence-one", "right_evidence_id": "evidence-two", "claim": "Outputs differ.", "resolution_plan_id": None}
    cases.append(("C15-pass-rejects-conflict", not valid(validators["validation"], mutation(validation, lambda x: x.update({"conflicts": [conflict]})))))

    privacy_ok = True
    for name in schemas:
        private = mutation(fixtures[name], lambda x: x["privacy"].update({"contains_credentials": True}))
        privacy_ok = privacy_ok and not valid(validators[name], private)
    cases.append(("C16-private-payload-rejected", privacy_ok))
    cases.append(("C17-unsafe-reference-rejected", not valid(validators["validation"], mutation(validation, lambda x: x["evidence"][0].update({"reference": "../secret.txt"})))))
    total_bytes = sum(path.stat().st_size for path in SCHEMA_PATHS.values())
    cases.append(("C18-schema-budget", total_bytes <= 49152 and max(path.stat().st_size for path in SCHEMA_PATHS.values()) < 16384))
    return cases


def main() -> int:
    try:
        cases = evaluate()
    except Exception as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
