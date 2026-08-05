#!/usr/bin/env python3
"""Eight focused checks for continuity transition planning extraction."""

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
owner = importlib.import_module("continuity_transactions.transition_planning")
METHODS = (
    "refresh_catalog",
    "migrate_catalog",
    "change_set",
    "create_plan",
    "plan_initialize",
    "plan_refresh",
    "plan_migrate",
)
METHOD_HASHES = {
    "refresh_catalog": "42bf0666f904380d474a91831234757f8f924f89be6bc361be01c61e48836fad",
    "migrate_catalog": "487027069092f56aff26613ffd7812d5abacec7cc4d021304f663d10c5bfd0ed",
    "change_set": "a8baa3331f166d6d947aa7edc022e24a76725c4e40964580e64266122e3baeee",
    "create_plan": "cd273cd703942ffbec7ddee8226d6d1e20746dd83d452b37d96ea72038f166e6",
    "plan_initialize": "7d5f66973f648935867506012a4c9db439b4e2dbf6a8b97db9cc502909a4ce90",
    "plan_refresh": "947628a00b91ab9e162e5413eef42bebc74d2ce6ddb21b0f30d7e6428aa8a292",
    "plan_migrate": "8daf6f981a4a51231ad68a0cd879077700630b205ad03a683252e1264d09144d",
}
SIGNATURES = {
    "refresh_catalog": "(self, catalog: 'dict[str, Any]') -> 'tuple[dict[str, Any] | None, list[str]]'",
    "migrate_catalog": "(self, source: 'dict[str, Any]') -> 'tuple[dict[str, Any] | None, list[str]]'",
    "change_set": "(self, desired: 'dict[str, bytes | None]') -> 'tuple[list[dict[str, Any]], str]'",
    "create_plan": "(self, operation: 'str', desired: 'dict[str, bytes | None]', *, before_catalog: 'Any', after_catalog: 'Any', source_paths: 'set[str]', metadata: 'dict[str, Any] | None' = None, expiry_seconds: 'int' = 900) -> 'dict[str, Any]'",
    "plan_initialize": "(self) -> 'dict[str, Any]'",
    "plan_refresh": "(self, operation: 'str' = 'refresh') -> 'dict[str, Any]'",
    "plan_migrate": "(self) -> 'dict[str, Any]'",
}


# fmt: off
def method_nodes(source: str, class_name: str) -> dict[str, ast.FunctionDef]:
    tree = ast.parse(source)
    cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == class_name)
    return {node.name: node for node in cls.body if isinstance(node, ast.FunctionDef) and node.name in METHODS}

def main() -> None:
    cases: list[dict[str, Any]] = []
    def check(identifier: str, passed: bool) -> None:
        cases.append({"id": identifier, "passed": passed})

    topology = json.loads((TOOLS_ROOT / "continuity_transactions/topology.json").read_text())
    entries = {item["entrypoint"]: item for item in topology["entries"]}
    owner_path = "_tools/continuity_transactions/transition_planning.py"
    required = {"_tools/continuity_transactions/contracts.py", "_tools/agent_os_continuity.py",
                "_tools/agent_os_context_memory.py", "self:catalog-inventory-initialization-validation-contracts"}
    check("topology-routes-transition-planning-and-self-dependencies",
          owner_path in entries[topology["public_facade"]]["depends_on"]
          and entries[owner_path]["focused_shard"] == "_tools/continuity_transactions/test_transition_planning.py"
          and required <= set(entries[owner_path]["depends_on"]))
    owner_source = (TOOLS_ROOT / "continuity_transactions/transition_planning.py").read_text()
    facade_source = (TOOLS_ROOT / "agent_os_continuity_transactions.py").read_text()
    nodes = method_nodes(owner_source, "TransitionPlanningMixin")
    check("seven-method-family-has-one-one-way-source-owner",
          "agent_os_continuity_transactions" not in owner_source and tuple(nodes) == METHODS
          and method_nodes(facade_source, "ContinuityTransactionService") == {})
    service, mixin = facade.ContinuityTransactionService, owner.TransitionPlanningMixin
    check("public-identities-and-mro-are-preserved",
          service.__mro__[0] is service and mixin in service.__mro__[1:] and service.__mro__[-1] is object
          and all(getattr(service, name) is getattr(mixin, name) for name in METHODS))
    hashes = {name: hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()
              for name, node in nodes.items()}
    check("method-ast-and-signatures-are-preserved", hashes == METHOD_HASHES
          and all(str(inspect.signature(getattr(mixin, name))) == SIGNATURES[name] for name in METHODS))
    calls = {item.func.attr for node in nodes.values() for item in ast.walk(node)
             if isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute)
             and isinstance(item.func.value, ast.Name) and item.func.value.id == "self"}
    required_calls = {"source_descriptor", "migration_registry", "critical_set", "render_exact_diff",
                      "source_inventory", "initial_catalog", "projection_for", "create_plan"}
    instance = service.__new__(service)
    instance.target_bytes = lambda relative: b"before"
    instance.render_exact_diff = lambda changes: "patched"
    check("self-dispatch-and-instance-monkeypatch-remain-open", required_calls <= calls
          and instance.change_set({"x": b"after"})[1] == "patched")
    check("refresh-rejects-unsupported-generation",
          instance.refresh_catalog({"schema_version": 2}) == (None, ["CONTINUITY_GENERATION_UNSUPPORTED"]))
    instance.migration_registry = lambda: ({}, [])
    check("migration-rejects-unregistered-generation",
          instance.migrate_catalog({"schema_version": 0}) == (None, ["CONTINUITY_MIGRATION_NOT_REGISTERED"]))
    instance.target_bytes = lambda relative: None
    check("plan-entrypoints-preserve-missing-catalog-precedence",
          instance.plan_refresh() == {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_MISSING"]}
          and instance.plan_migrate() == {"ok": False, "reason_codes": ["CONTINUITY_CATALOG_MISSING"]})
    result = {"ok": all(item["passed"] for item in cases),
              "passed": sum(item["passed"] for item in cases), "total": len(cases), "cases": cases}
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
