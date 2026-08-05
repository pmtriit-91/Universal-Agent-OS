#!/usr/bin/env python3
"""Eight focused checks for continuity transaction plan validation extraction."""

from __future__ import annotations

import ast
import hashlib
import importlib
import inspect
import json
import sys
from pathlib import Path
from typing import Any

TOOLS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_ROOT))
facade = importlib.import_module("agent_os_continuity_transactions")
owner = importlib.import_module("continuity_transactions.plan_validation")
METHODS = (
    "valid_time",
    "valid_hash",
    "valid_generation",
    "valid_critical_set",
    "render_exact_diff",
    "validate_plan",
)
METHOD_HASHES = {
    "valid_time": "0649338eede280cc56667fc9e7b6b93027b5fd68e8774c6934a3aae59ee00094",
    "valid_hash": "bdcc29820e5c66fd7c139c75386bb8c57a2cb85acd2861faada43c0e06c94387",
    "valid_generation": "13243fd42c4503deccf713d63d5f5449f6c14a62aac90d48966e380db1ecc6d2",
    "valid_critical_set": "b0c33fd1b286d5e4b520cd2880c600b06516da24a0c4ee287a32a1af2d88920a",
    "render_exact_diff": "a3593e7286af69aba3f82a540187517b6655465a3f425559dc154478d403c37f",
    "validate_plan": "fa8ac18b089fcdf15718c5245addd5ee28d9b2379da0e2e4967fe56c21c3c9cd",
}
SIGNATURES = {
    "valid_time": "(value: 'Any') -> 'bool'",
    "valid_hash": "(value: 'Any', *, nullable: 'bool' = False) -> 'bool'",
    "valid_generation": "(value: 'Any') -> 'bool'",
    "valid_critical_set": "(value: 'Any') -> 'bool'",
    "render_exact_diff": "(changes: 'list[dict[str, Any]]') -> 'str'",
    "validate_plan": "(self, plan: 'Any', plan_id: 'str') -> 'list[str]'",
}
REASON_SEQUENCE = tuple(
    {
        "F": "CONTINUITY_PLAN_FIELDS_INVALID",
        "I": "CONTINUITY_PLAN_INVALID",
        "V": "CONTINUITY_PLAN_INVENTORY_INVALID",
        "C": "CONTINUITY_PLAN_CHANGES_INVALID",
        "M": "CONTINUITY_PLAN_METADATA_INVALID",
    }[code]
    for code in "FIVVCIMMMMMIIVVVCCCVCC"
)


def method_nodes(source: str, class_name: str) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(source)
    class_node = next(
        node
        for node in tree.body
        if isinstance(node, ast.ClassDef) and node.name == class_name
    )
    return {
        node.name: node
        for node in class_node.body
        if isinstance(node, ast.FunctionDef) and node.name in METHODS
    }


def main() -> None:
    cases: list[dict[str, Any]] = []

    def check(identifier: str, passed: bool) -> None:
        cases.append({"id": identifier, "passed": passed})

    topology = json.loads(
        (TOOLS_ROOT / "continuity_transactions/topology.json").read_text()
    )
    entries = {item["entrypoint"]: item for item in topology["entries"]}
    owner_path = "_tools/continuity_transactions/plan_validation.py"
    owner_entry = entries[owner_path]
    check(
        "topology-routes-plan-validation-and-self-dependencies",
        owner_path in entries[topology["public_facade"]]["depends_on"]
        and owner_entry["focused_shard"]
        == "_tools/continuity_transactions/test_plan_validation.py"
        and "self:binding-project_path-target_bytes-critical_set-catalog_source_paths"
        in owner_entry["depends_on"],
    )
    owner_source = (
        TOOLS_ROOT / "continuity_transactions/plan_validation.py"
    ).read_text()
    facade_source = (TOOLS_ROOT / "agent_os_continuity_transactions.py").read_text()
    check(
        "owner-imports-are-one-way",
        "agent_os_continuity_transactions" not in owner_source
        and ast.parse(owner_source).body[-1].bases == [],
    )
    owner_nodes = method_nodes(owner_source, "PlanValidationMixin")
    facade_nodes = method_nodes(facade_source, "ContinuityTransactionService")
    check(
        "six-method-family-has-one-source-owner",
        tuple(owner_nodes) == METHODS and facade_nodes == {},
    )
    service = facade.ContinuityTransactionService
    mixin = owner.PlanValidationMixin
    check(
        "public-identities-and-mro-are-preserved",
        service.__mro__[0] is service
        and mixin in service.__mro__[1:]
        and service.__mro__[-1] is object
        and all(getattr(service, name) is getattr(mixin, name) for name in METHODS),
    )
    check(
        "signatures-and-static-descriptors-are-preserved",
        all(
            str(inspect.signature(getattr(mixin, name))) == SIGNATURES[name]
            for name in METHODS
        )
        and all(isinstance(mixin.__dict__[name], staticmethod) for name in METHODS[:-1])
        and not isinstance(mixin.__dict__["validate_plan"], staticmethod),
    )
    hashes = {
        name: hashlib.sha256(
            ast.dump(node, include_attributes=False).encode()
        ).hexdigest()
        for name, node in owner_nodes.items()
    }
    check("ordered-method-ast-is-preserved", hashes == METHOD_HASHES)
    validate_node = owner_nodes["validate_plan"]
    reasons = tuple(
        node.value.elts[0].value
        for node in ast.walk(validate_node)
        if isinstance(node, ast.Return)
        and isinstance(node.value, ast.List)
        and len(node.value.elts) == 1
        and isinstance(node.value.elts[0], ast.Constant)
    )
    check("reason-code-precedence-is-preserved", reasons == REASON_SEQUENCE)
    calls = {
        node.func.attr
        for node in ast.walk(validate_node)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "self"
    }
    instance = service.__new__(service)
    instance.valid_hash = lambda value, **kwargs: value == "patched"
    check(
        "self-dispatch-and-instance-monkeypatch-remain-open",
        {
            "binding",
            "project_path",
            "target_bytes",
            "critical_set",
            "catalog_source_paths",
            "valid_time",
            "valid_hash",
            "valid_generation",
            "valid_critical_set",
            "render_exact_diff",
        }
        <= calls
        and instance.valid_hash("patched")
        and not instance.valid_hash("other"),
    )
    result = {
        "ok": all(item["passed"] for item in cases),
        "passed": sum(item["passed"] for item in cases),
        "total": len(cases),
        "cases": cases,
    }
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
