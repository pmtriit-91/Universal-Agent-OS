#!/usr/bin/env python3
"""Focused authority binding checks for the AOS-17 orchestration domain."""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOLS = ROOT / ".agents" / "_tools"
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.authority import (
    evaluate_task_authority,
    inspect_project_authority,
)
from multi_agent_orchestration.contracts import content_hash, validate_record

SHA = "a" * 64
COMMIT = "b" * 40


def graph() -> dict:
    value = {"schema_version": 1, "project_id": "universal-agent-os", "graph_id": "graph-0123456789abcdef01234567", "source_ledger_sha256": SHA, "source_commit": COMMIT, "generation": 1, "created_at": "2026-08-22T03:00:00Z", "nodes": [{"task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "depends_on": []}], "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False}, "content_sha256": ""}
    value["content_sha256"] = content_hash(value)
    return value


def inputs() -> tuple[dict, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": "c" * 64, "genesis_revision": 2, "genesis_source_sha256": "d" * 64}
    task = {"id": "task_one", "title": "Bounded task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": COMMIT, "status": "active", "claimed_at": "2026-08-22T03:00:00Z", "updated_at": "2026-08-22T03:00:00Z", "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    return snapshot, ledger, registry


def oracle() -> dict:
    return {"oracle_id": "oracle-one", "kind": "focused-test", "reference": ".agents/evals/example.json", "sha256": SHA}


def allowed(snapshot: dict, ledger: dict, registry: dict, **changes) -> dict:
    args = {"task_id": "task_one", "current_commit": COMMIT, "capability_id": "standard_feature", "acceptance_oracle": oracle()}
    args.update(changes)
    return evaluate_task_authority(snapshot, ledger, registry, **args)


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    snapshot, ledger, registry = inputs()
    cases: list[tuple[str, bool]] = []
    record = graph()
    cases.append(("C01-contract-valid", validate_record("graph", record) == []))
    cases.append(("C02-current-project-authority", inspect_project_authority(ROOT / ".agents").get("available") is True))
    result = allowed(snapshot, ledger, registry)
    cases.append(("C03-authority-valid", result.get("ok") is True and len(result.get("authority_sha256", "")) == 64))

    unavailable = deepcopy(snapshot)
    unavailable.update({"available": False, "reason_codes": ["GENESIS_UNAVAILABLE"]})
    cases.append(("C04-genesis-fails-closed", has(allowed(unavailable, ledger, registry), "GENESIS_UNAVAILABLE")))
    wrong = deepcopy(snapshot)
    wrong["project_id"] = "wrong-project"
    cases.append(("C05-project-mismatch", has(allowed(wrong, ledger, registry), "TASK_PROJECT_MISMATCH")))
    duplicate = deepcopy(ledger)
    duplicate["tasks"].append(deepcopy(duplicate["tasks"][0]))
    cases.append(("C06-duplicate-task-conflict", has(allowed(snapshot, duplicate, registry), "TASK_ID_CONFLICT")))
    overlap = deepcopy(ledger)
    overlap["tasks"][0]["scope"] = ["src"]
    child = deepcopy(overlap["tasks"][0])
    child.update({"id": "task_two", "scope": ["src/child.py"]})
    overlap["tasks"].append(child)
    cases.append(("C06b-cross-task-scope-conflict", has(allowed(snapshot, overlap, registry), "TASK_SCOPE_CONFLICT")))
    missing = deepcopy(ledger)
    missing["tasks"] = []
    cases.append(("C07-task-missing", has(allowed(snapshot, missing, registry), "TASK_NOT_ACTIVE")))
    terminal = deepcopy(ledger)
    terminal["tasks"][0]["status"] = "handed-off"
    cases.append(("C08-terminal-task-blocked", has(allowed(snapshot, terminal, registry), "TASK_NOT_ACTIVE")))
    cases.append(("C09-stale-task-base", has(allowed(snapshot, ledger, registry, current_commit="e" * 40), "TASK_BASE_STALE")))
    unsafe = deepcopy(ledger)
    unsafe["tasks"][0]["scope"] = ["../secret"]
    cases.append(("C10-unsafe-scope", has(allowed(snapshot, unsafe, registry), "TASK_SCOPE_INVALID")))
    cases.append(("C11-capability-missing", has(allowed(snapshot, ledger, registry, capability_id="unknown"), "CAPABILITY_NOT_REGISTERED")))
    bad_oracle = oracle()
    bad_oracle["reference"] = "../secret"
    cases.append(("C12-oracle-invalid", has(allowed(snapshot, ledger, registry, acceptance_oracle=bad_oracle), "ACCEPTANCE_ORACLE_INVALID")))
    tampered = deepcopy(record)
    tampered["generation"] = 2
    cases.append(("C13-content-hash-tamper", "ORCHESTRATION_CONTENT_HASH_INVALID" in validate_record("graph", tampered)))

    topology = json.loads((TOOLS / "multi_agent_orchestration/topology.json").read_text(encoding="utf-8"))
    index = json.loads((TOOLS / "module-topology-index.json").read_text(encoding="utf-8"))
    registered = any(item.get("domain") == "multi-agent-orchestration" and item.get("topology") == "_tools/multi_agent_orchestration/topology.json" and item.get("public_facade") == "_tools/multi_agent_orchestration/service.py" for item in index["domains"])
    entrypoints = [item.get("entrypoint") for item in topology.get("entries", [])]
    required = {f"_tools/multi_agent_orchestration/{name}.py" for name in ("contracts", "authority", "transactions", "service")}
    service_entry = next((item for item in topology.get("entries", []) if item.get("entrypoint") == "_tools/multi_agent_orchestration/service.py"), {})
    service_dependencies = {f"_tools/multi_agent_orchestration/{name}.py" for name in ("authority", "graph", "capacity", "assignment", "leases", "attempts", "retry", "validation", "conflicts", "transactions", "recovery")}
    cases.append(("C14-one-way-topology-registered", topology.get("domain") == "multi-agent-orchestration" and required <= set(entrypoints) and service_dependencies <= set(service_entry.get("depends_on", [])) and len(entrypoints) == len(set(entrypoints)) and topology.get("public_facade") == "_tools/multi_agent_orchestration/service.py" and registered))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
