"""Fail-closed project, task, capability and oracle authority binding."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_genesis import doctor as genesis_doctor
from agent_os_genesis_transactions import GenesisService
from context_memory.task_ledger import scopes_overlap
from lifecycle.binding_validation import validate_binding
from multi_agent_orchestration.contracts import canonical_bytes

SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
REFERENCE = re.compile(r"^(?!/)(?!.*(?:^|/)\.\.(?:/|$))[A-Za-z0-9._@:+/-]{1,512}$")


def _hash(value: Any) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def inspect_project_authority(agent_root: Path) -> dict[str, Any]:
    binding_path = agent_root / "project/project-binding.json"
    try:
        if not binding_path.is_file() or binding_path.is_symlink():
            raise ValueError
        binding = json.loads(binding_path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
        return {"available": False, "reason_codes": ["BINDING_UNAVAILABLE"]}
    if not isinstance(binding, dict) or validate_binding(binding)[0]:
        return {"available": False, "reason_codes": ["BINDING_INVALID"]}
    genesis = genesis_doctor(agent_root)
    projection = GenesisService(agent_root).projection_status()
    available = bool(genesis.get("ok") and genesis.get("state") == "confirmed" and projection.get("ok") is True and projection.get("state") == "confirmed")
    reasons = list(dict.fromkeys([*genesis.get("reason_codes", []), *projection.get("reason_codes", [])]))
    return {"available": available, "project_id": binding.get("project_id"), "binding_sha256": hashlib.sha256(binding_path.read_bytes()).hexdigest(), "genesis_revision": genesis.get("revision"), "genesis_source_sha256": genesis.get("source_sha256"), "reason_codes": [] if available else reasons or ["GENESIS_UNAVAILABLE"]}


def _result(reasons: list[str], bindings: dict[str, Any]) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    return {"ok": not ordered, "disposition": "proceed" if not ordered else "block", "reason_codes": ordered or ["AUTHORITY_VALID"], "bindings": bindings, "authority_sha256": _hash(bindings)}


def evaluate_task_authority(snapshot: Any, ledger: Any, registry: Any, *, task_id: str, current_commit: str, capability_id: str, acceptance_oracle: Any) -> dict[str, Any]:
    reasons: list[str] = []
    snapshot = snapshot if isinstance(snapshot, dict) else {}
    if not snapshot.get("available"):
        reasons.extend(snapshot.get("reason_codes", ["PROJECT_AUTHORITY_UNAVAILABLE"]))
    for field in ("binding_sha256", "genesis_source_sha256"):
        if SHA.fullmatch(str(snapshot.get(field, ""))) is None:
            reasons.append("AUTHORITY_SNAPSHOT_INVALID")
    project_id = snapshot.get("project_id")
    if not isinstance(ledger, dict) or ledger.get("schema_version") != 2 or not isinstance(ledger.get("tasks"), list):
        return _result([*reasons, "TASK_LEDGER_INVALID"], {"project_id": project_id})
    if ledger.get("project_id") != project_id:
        reasons.append("TASK_PROJECT_MISMATCH")
    tasks = [item for item in ledger["tasks"] if isinstance(item, dict)]
    ids = [item.get("id") for item in tasks]
    if len(ids) != len(set(ids)):
        reasons.append("TASK_ID_CONFLICT")
    active = [item for item in tasks if item.get("status") == "active"]
    if any(scopes_overlap(left.get("scope", []), right.get("scope", [])) for position, left in enumerate(active) for right in active[position + 1 :]):
        reasons.append("TASK_SCOPE_CONFLICT")
    task = next((item for item in tasks if item.get("id") == task_id and item.get("status") == "active"), None)
    if task is None:
        reasons.append("TASK_NOT_ACTIVE")
        task = {}
    if COMMIT.fullmatch(current_commit) is None or task.get("base_commit") != current_commit:
        reasons.append("TASK_BASE_STALE")
    scope = task.get("scope")
    if not isinstance(scope, list) or not scope or len(scope) != len(set(scope)) or any(not isinstance(item, str) or REFERENCE.fullmatch(item) is None for item in scope):
        reasons.append("TASK_SCOPE_INVALID")
        scope = []
    capabilities = registry.get("capabilities", {}) if isinstance(registry, dict) else {}
    vendor = registry.get("vendor_skills", {}) if isinstance(registry, dict) else {}
    if capability_id not in capabilities and capability_id not in vendor:
        reasons.append("CAPABILITY_NOT_REGISTERED")
    oracle_fields = {"oracle_id", "kind", "reference", "sha256"}
    if not isinstance(acceptance_oracle, dict) or set(acceptance_oracle) != oracle_fields or any(not isinstance(acceptance_oracle.get(key), str) or not acceptance_oracle[key] for key in ("oracle_id", "kind")) or REFERENCE.fullmatch(str(acceptance_oracle.get("reference", ""))) is None or SHA.fullmatch(str(acceptance_oracle.get("sha256", ""))) is None:
        reasons.append("ACCEPTANCE_ORACLE_INVALID")
        acceptance_oracle = {}
    bindings = {"project_id": project_id, "binding_sha256": snapshot.get("binding_sha256"), "genesis_revision": snapshot.get("genesis_revision"), "genesis_source_sha256": snapshot.get("genesis_source_sha256"), "task_id": task_id, "task_sha256": _hash(task), "scope_sha256": _hash(scope), "current_commit": current_commit, "capability_id": capability_id, "capability_sha256": _hash(capabilities.get(capability_id, vendor.get(capability_id))), "acceptance_oracle_sha256": _hash(acceptance_oracle)}
    return _result(reasons, bindings)
