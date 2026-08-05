#!/usr/bin/env python3
"""Eight focused checks for continuity apply-engine extraction."""

from __future__ import annotations

import ast
import hashlib
import importlib
import inspect
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

TOOLS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_ROOT))
from agent_os_context_memory import encoded, sha256_bytes

facade = importlib.import_module("agent_os_continuity_transactions")
owner = importlib.import_module("continuity_transactions.apply_engine")
METHODS = (
    "acquire_lock",
    "release_lock",
    "verify_change_hashes",
    "restore_changes",
    "apply",
    "list_transactions",
)
METHOD_HASHES = {
    "acquire_lock": "63b954da762f53c7be089be9d89c60aff8a0e6d5932d24c2baa8c0b911485c71",
    "release_lock": "03fc17aa164b368df49eaa4f9e5c23dab81df04cfb8c8e872bfccc905a89f130",
    "verify_change_hashes": "d0f6372fbaded282e7a14bdfaeed84a34ab0d21ede4879e34bba4ff7937b6ab4",
    "restore_changes": "aa1210c71b87d8d388d248bda0af1db05db48202a2ffdf3f021bda72288babdd",
    "apply": "8734f945fc0c289ae98bd0715fdbc4a3f14573c106be1b0fac8a2ae1d9b3325d",
    "list_transactions": "033daeef4395463bcb1934e5afddad10a33f940b42b4389c1f31108c6a6f244d",
}
SIGNATURES = {
    "acquire_lock": "(self) -> 'TransactionLockHandle'",
    "release_lock": "(self, handle: 'TransactionLockHandle') -> 'None'",
    "verify_change_hashes": "(self, changes: 'list[dict[str, Any]]', *, after: 'bool') -> 'bool'",
    "restore_changes": "(self, changes: 'list[dict[str, Any]]') -> 'bool'",
    "apply": "(self, plan_id: 'str', confirm: 'bool', *, test_fail_after: 'int' = 0) -> 'dict[str, Any]'",
    "list_transactions": "(self) -> 'dict[str, Any]'",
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
    owner_path = "_tools/continuity_transactions/apply_engine.py"
    required = {"_tools/continuity_transactions/contracts.py", "_tools/agent_os_continuity.py",
                "_tools/agent_os_context_memory.py", "_tools/agent_os_transaction_lock.py",
                "self:validation-inventory-recovery-receipt-and-facade-paths"}
    check("topology-routes-apply-engine-and-self-dependencies",
          owner_path in entries[topology["public_facade"]]["depends_on"]
          and entries[owner_path]["focused_shard"] == "_tools/continuity_transactions/test_apply_engine.py"
          and required <= set(entries[owner_path]["depends_on"]))

    owner_source = (TOOLS_ROOT / "continuity_transactions/apply_engine.py").read_text()
    facade_source = (TOOLS_ROOT / "agent_os_continuity_transactions.py").read_text()
    nodes = method_nodes(owner_source, "ApplyEngineMixin")
    check("six-method-family-has-one-one-way-source-owner",
          "agent_os_continuity_transactions" not in owner_source and tuple(nodes) == METHODS
          and method_nodes(facade_source, "ContinuityTransactionService") == {})

    service, mixin = facade.ContinuityTransactionService, owner.ApplyEngineMixin
    check("public-identities-and-mro-are-preserved",
          service.__mro__[0] is service and service.__mro__[1] is mixin and service.__mro__[-1] is object
          and all(getattr(service, name) is getattr(mixin, name) for name in METHODS))

    hashes = {name: hashlib.sha256(ast.dump(node, include_attributes=False).encode()).hexdigest()
              for name, node in nodes.items()}
    check("method-ast-and-signatures-are-preserved", hashes == METHOD_HASHES
          and all(str(inspect.signature(getattr(mixin, name))) == SIGNATURES[name] for name in METHODS))

    calls = {item.func.attr for node in nodes.values() for item in ast.walk(node)
             if isinstance(item, ast.Call) and isinstance(item.func, ast.Attribute)
             and isinstance(item.func.value, ast.Name) and item.func.value.id == "self"}
    instance = service.__new__(service)
    instance.verify_change_hashes = lambda changes, *, after: after is False
    check("self-dispatch-and-instance-monkeypatch-remain-open",
          {"acquire_lock", "release_lock", "validate_plan", "source_inventory", "create_backup",
           "backup_contents", "transaction_receipt", "restore_changes", "verify_change_hashes"} <= calls
          and mixin.restore_changes(instance, []))

    check("confirmation-and-invalid-plan-precedence-remain-stable",
          mixin.apply(instance, "invalid", False) == {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
          and mixin.apply(instance, "invalid", True) == {"ok": False, "reason_codes": ["CONTINUITY_PLAN_ID_INVALID"]})

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory) / ".agents"
        root.mkdir()
        instance = service(root)
        old, new, created = b"old-bytes", b"new-bytes", b"created-bytes"
        existing, added = root / "project/existing.bin", root / "project/added.bin"
        existing.parent.mkdir(parents=True)
        existing.write_bytes(new)
        added.write_bytes(created)
        changes = [
            {"path": "project/existing.bin", "before_base64": encoded(old),
             "before_sha256": sha256_bytes(old), "after_sha256": sha256_bytes(new)},
            {"path": "project/added.bin", "before_base64": None,
             "before_sha256": None, "after_sha256": sha256_bytes(created)},
        ]
        after_ok = instance.verify_change_hashes(changes, after=True)
        restored = instance.restore_changes(changes)
        restore_ok = existing.read_bytes() == old and not added.exists()
    check("hash-verification-and-byte-exact-restore-remain-stable", after_ok and restored and restore_ok)

    with tempfile.TemporaryDirectory() as directory:
        root = Path(directory) / ".agents"
        root.mkdir()
        instance = service(root)
        released: list[object] = []
        token = object()
        instance.acquire_lock = lambda: token
        instance.release_lock = lambda handle: released.append(handle)
        instance.validate_plan = lambda plan, plan_id: ["SENTINEL_INVALID_PLAN"]
        early = instance.apply("a" * 24, True)
        transaction_dir = root / facade.TRANSACTION_DIR_REL
        transaction_dir.mkdir(parents=True)
        good = "continuity-tx-" + "a" * 24
        bad = "continuity-tx-" + "b" * 24
        (transaction_dir / f"{good}.json").touch()
        (transaction_dir / f"{bad}.json").touch()
        instance.transaction_receipt = lambda tx: ({"transaction_id": tx}, []) if tx == good else (None, ["BROKEN"])
        listed = instance.list_transactions()
    check("apply-releases-lock-and-listing-dispatches-through-receipt-owner",
          early == {"ok": False, "reason_codes": ["SENTINEL_INVALID_PLAN"]} and released == [token]
          and listed["transactions"] == [{"transaction_id": good}]
          and listed["errors"] == [{"transaction_id": bad, "code": "BROKEN"}])

    result = {"ok": all(item["passed"] for item in cases),
              "passed": sum(item["passed"] for item in cases), "total": len(cases), "cases": cases}
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result["ok"] else 1)


if __name__ == "__main__":
    main()
