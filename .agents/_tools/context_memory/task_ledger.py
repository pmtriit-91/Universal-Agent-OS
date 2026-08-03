"""V1 task-ledger validation and mutation boundary.

This module owns task-specific rules while ``agent_os_context_memory`` remains the
stable facade and transaction engine.  It intentionally contains no v2 behavior.
"""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any

from agent_os_paths import portable_relative

SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]{2,95}$")
LEGACY_OPAQUE_TASK_SCOPE_PREFIXES = ("NotebookLM notebook: ",)
ACTIVE_TASK_STATES = {"active", "blocked"}
TASK_STATES = ACTIVE_TASK_STATES | {"handed-off", "complete", "cancelled"}


def _engine() -> Any:
    import agent_os_context_memory as engine

    return engine


def valid_task_scope(value: str, *, allow_legacy: bool = False) -> bool:
    """Validate a canonical repository scope expression without treating it as a file."""
    if allow_legacy and any(
        value.startswith(prefix) and len(value) > len(prefix)
        for prefix in LEGACY_OPAQUE_TASK_SCOPE_PREFIXES
    ):
        return not any(ord(character) < 32 for character in value)
    if not value or "\\" in value or any(ord(character) < 32 for character in value):
        return False
    parts = value.split("/")
    if any(part in {"", ".", ".."} for part in parts):
        return False
    concrete_parts: list[str] = []
    for index, part in enumerate(parts):
        if "*" in part:
            if part == "**" and index == len(parts) - 1:
                concrete_parts.append("scope")
                continue
            if not allow_legacy or "**" in part:
                return False
        if any(character in part for character in "?[]"):
            return False
        concrete_parts.append(part.replace("*", "scope"))
    try:
        portable_relative("/".join(concrete_parts), canonical=True)
    except ValueError:
        return False
    return True


def normalized_scope(value: str) -> str:
    normalized = value.strip().replace("\\", "/")
    if normalized.endswith("/**"):
        normalized = normalized[:-3].rstrip("/")
    return normalized.rstrip("/")


def scopes_overlap(left: list[str], right: list[str]) -> bool:
    for first in left:
        for second in right:
            a = normalized_scope(str(first))
            b = normalized_scope(str(second))
            if not a or not b or a == "." or b == ".":
                return True
            if a == b or a.startswith(b + "/") or b.startswith(a + "/"):
                return True
    return False


def validate_tasks(service: Any, ledger: Any, project_id: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    engine = _engine()
    errors: list[dict[str, Any]] = []
    stale: list[dict[str, Any]] = []
    conflicts: list[dict[str, Any]] = []
    if not isinstance(ledger, dict) or set(ledger) != {"schema_version", "project_id", "tasks"}:
        return [{"code": "TASK_LEDGER_FIELDS_INVALID"}], stale, conflicts
    ledger_project_id = ledger.get("project_id")
    raw_tasks = ledger.get("tasks")
    if (
        type(ledger.get("schema_version")) is not int
        or ledger.get("schema_version") != 1
        or not isinstance(ledger_project_id, str)
        or not 1 <= len(ledger_project_id) <= 128
        or not isinstance(raw_tasks, list)
    ):
        errors.append({"code": "TASK_LEDGER_FIELDS_INVALID"})
    if engine.has_forbidden_payload(ledger):
        errors.append({"code": "TASK_LEDGER_FORBIDDEN_PAYLOAD"})
    if isinstance(ledger_project_id, str) and ledger_project_id != project_id:
        errors.append({"code": "TASK_LEDGER_PROJECT_CONTAMINATION"})
    if not isinstance(raw_tasks, list):
        return errors, stale, conflicts
    identifiers: set[str] = set()
    head = service.head()
    active: list[dict[str, Any]] = []
    required = {"id", "title", "owner", "scope", "base_commit", "status", "claimed_at", "updated_at", "evidence"}
    for task in raw_tasks:
        if not isinstance(task, dict) or set(task) != required:
            errors.append({"code": "TASK_FIELDS_INVALID"})
            continue
        identifier_value = task.get("id")
        identifier = identifier_value if isinstance(identifier_value, str) else ""
        if not SAFE_ID.fullmatch(identifier) or identifier in identifiers:
            errors.append({"code": "TASK_ID_INVALID_OR_DUPLICATED", "id": identifier})
        identifiers.add(identifier)
        if engine.has_forbidden_payload(task):
            errors.append({"code": "TASK_FORBIDDEN_PAYLOAD", "id": identifier})
        if not isinstance(task.get("title"), str) or not 3 <= len(task["title"]) <= 240:
            errors.append({"code": "TASK_TITLE_INVALID", "id": identifier})
        if not isinstance(task.get("owner"), str) or not 1 <= len(task["owner"]) <= 128:
            errors.append({"code": "TASK_OWNER_INVALID", "id": identifier})
        scope = task.get("scope")
        scope_valid = engine.valid_string_list(scope, 1, 64)
        if not scope_valid:
            errors.append({"code": "TASK_SCOPE_INVALID", "id": identifier})
        else:
            for item in scope:
                if not valid_task_scope(item, allow_legacy=task.get("status") not in ACTIVE_TASK_STATES):
                    errors.append({"code": "TASK_SCOPE_UNSAFE", "id": identifier, "scope": item})
        base_commit = task.get("base_commit")
        if not isinstance(base_commit, str) or engine.FULL_COMMIT.fullmatch(base_commit) is None:
            errors.append({"code": "TASK_BASE_COMMIT_INVALID", "id": identifier})
        elif task.get("status") in ACTIVE_TASK_STATES and head and task.get("base_commit") != head:
            stale.append({"code": "TASK_BASE_COMMIT_STALE", "id": identifier, "base_commit": task.get("base_commit"), "current_head": head})
        if task.get("status") not in TASK_STATES:
            errors.append({"code": "TASK_STATUS_INVALID", "id": identifier})
        for field in ("claimed_at", "updated_at"):
            if not engine.valid_date_time(task.get(field)):
                errors.append({"code": "TASK_TIMESTAMP_INVALID", "id": identifier, "field": field})
        if not engine.valid_string_list(task.get("evidence"), 0, 64):
            errors.append({"code": "TASK_EVIDENCE_INVALID", "id": identifier})
        if task.get("status") in ACTIVE_TASK_STATES and scope_valid:
            active.append(task)
    for index, first in enumerate(active):
        for second in active[index + 1 :]:
            if scopes_overlap(first.get("scope", []), second.get("scope", [])):
                conflicts.append({"code": "TASK_SCOPE_CONFLICT", "tasks": [first.get("id"), second.get("id")]})
    return errors, stale, conflicts


def plan_claim_task(service: Any, proposal: Any) -> dict[str, Any]:
    engine = _engine()
    health = service.doctor()
    if health.get("state") in {"UNCONFIGURED", "DEGRADED"}:
        return {"ok": False, "reason_codes": ["CONTEXT_NOT_MUTABLE"], "health": health}
    allowed = {"id", "title", "owner", "scope", "evidence"}
    if not isinstance(proposal, dict) or set(proposal) != allowed or engine.has_forbidden_payload(proposal):
        return {"ok": False, "reason_codes": ["TASK_PROPOSAL_INVALID"]}
    identifier, title, owner = proposal.get("id"), proposal.get("title"), proposal.get("owner")
    scope, evidence = proposal.get("scope"), proposal.get("evidence")
    if (
        not isinstance(identifier, str) or SAFE_ID.fullmatch(identifier) is None
        or not isinstance(title, str) or not 3 <= len(title) <= 240
        or not isinstance(owner, str) or not 1 <= len(owner) <= 128
        or not engine.valid_string_list(scope, 1, 64) or not engine.valid_string_list(evidence, 0, 64)
    ):
        return {"ok": False, "reason_codes": ["TASK_PROPOSAL_INVALID"]}
    for item in scope:
        if not valid_task_scope(item):
            return {"ok": False, "reason_codes": ["TASK_SCOPE_UNSAFE"], "scope": item}
    ledger = deepcopy(service.document(engine.TASKS_REL, {}))
    tasks = ledger.get("tasks") if isinstance(ledger.get("tasks"), list) else []
    if any(item.get("id") == identifier for item in tasks if isinstance(item, dict)):
        return {"ok": False, "reason_codes": ["TASK_ALREADY_EXISTS"]}
    for task in tasks:
        if task.get("status") in ACTIVE_TASK_STATES and scopes_overlap(scope, task.get("scope", [])):
            return {"ok": False, "reason_codes": ["TASK_SCOPE_CONFLICT"], "conflicting_task": task.get("id")}
    timestamp = engine.iso_time(service.now())
    task = {"id": identifier, "title": title, "owner": owner, "scope": scope, "base_commit": service.head(), "status": "active", "claimed_at": timestamp, "updated_at": timestamp, "evidence": evidence}
    ledger["tasks"] = [*tasks, task]
    desired = service.desired_with_manifest(service.current_stores(), ledger, service.document(engine.MANIFEST_REL, {}))
    return service.create_plan("claim-task", desired, {"task_id": identifier, "owner": task["owner"]})


def plan_continue_task(service: Any, proposal: Any) -> dict[str, Any]:
    engine = _engine()
    allowed = {"task_id", "owner", "evidence"}
    if not isinstance(proposal, dict) or set(proposal) != allowed or engine.has_forbidden_payload(proposal):
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_PROPOSAL_INVALID"]}
    task_id, owner, evidence = proposal.get("task_id"), proposal.get("owner"), proposal.get("evidence")
    if (
        not isinstance(task_id, str) or SAFE_ID.fullmatch(task_id) is None
        or not isinstance(owner, str) or not 1 <= len(owner) <= 128
        or not engine.valid_string_list(evidence, 0, 64)
    ):
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_PROPOSAL_INVALID"]}
    ledger = deepcopy(service.document(engine.TASKS_REL, {}))
    project_id = str(service.binding().get("project_id", ""))
    task_errors, task_stale, task_conflicts = validate_tasks(service, ledger, project_id)
    non_base_errors = [item for item in task_errors if item.get("code") != "TASK_BASE_COMMIT_STALE"]
    unrelated_stale = [item for item in task_stale if item.get("id") != task_id or item.get("code") != "TASK_BASE_COMMIT_STALE"]
    if non_base_errors or unrelated_stale or task_conflicts:
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_LEDGER_INVALID"], "errors": [*non_base_errors, *unrelated_stale], "conflicts": task_conflicts}
    task = next((item for item in ledger.get("tasks", []) if isinstance(item, dict) and item.get("id") == task_id), None)
    if not isinstance(task, dict) or task.get("status") not in ACTIVE_TASK_STATES:
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_NOT_ACTIVE"]}
    if task.get("owner") != owner:
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_OWNER_MISMATCH"]}
    head, base = service.head(), task.get("base_commit")
    if not head:
        return {"ok": False, "reason_codes": ["GIT_HEAD_UNAVAILABLE"]}
    if not isinstance(base, str) or not service.commit_exists(base) or not service.commit_is_ancestor(base):
        return {"ok": False, "reason_codes": ["TASK_CONTINUATION_BASE_DIVERGED"], "base_commit": base, "current_head": head}
    for relative in evidence:
        _ref, errors = service.committed_evidence_ref(relative)
        if errors:
            return {"ok": False, "reason_codes": ["TASK_CONTINUATION_EVIDENCE_INVALID"], "errors": errors}
    task["base_commit"] = head
    task["updated_at"] = engine.iso_time(service.now())
    task["evidence"] = list(dict.fromkeys([*task.get("evidence", []), *evidence]))
    desired = service.desired_with_manifest(service.current_stores(), ledger, service.document(engine.MANIFEST_REL, {}))
    return service.create_plan("continue-task", desired, {"task_id": task_id, "owner": owner, "previous_base_commit": base, "continued_base_commit": head})


def plan_handoff(service: Any, proposal: Any) -> dict[str, Any]:
    engine = _engine()
    allowed = {"task_id", "from_owner", "to_owner", "verified_outcomes", "unresolved_risks", "next_action", "evidence"}
    if not isinstance(proposal, dict) or set(proposal) != allowed or engine.has_forbidden_payload(proposal):
        return {"ok": False, "reason_codes": ["HANDOFF_PROPOSAL_INVALID"]}
    ledger = deepcopy(service.document(engine.TASKS_REL, {}))
    task = next((item for item in ledger.get("tasks", []) if item.get("id") == proposal.get("task_id")), None)
    if not isinstance(task, dict) or task.get("status") not in ACTIVE_TASK_STATES:
        return {"ok": False, "reason_codes": ["HANDOFF_TASK_NOT_ACTIVE"]}
    if task.get("owner") != proposal.get("from_owner"):
        return {"ok": False, "reason_codes": ["HANDOFF_OWNER_MISMATCH"]}
    if proposal.get("to_owner") == task.get("owner"):
        return {"ok": False, "reason_codes": ["HANDOFF_OWNER_UNCHANGED"]}
    if task.get("base_commit") != service.head():
        return {"ok": False, "reason_codes": ["TASK_BASE_COMMIT_STALE"], "base_commit": task.get("base_commit"), "current_head": service.head()}
    outcomes = proposal.get("verified_outcomes") if isinstance(proposal.get("verified_outcomes"), list) else []
    risks = proposal.get("unresolved_risks") if isinstance(proposal.get("unresolved_risks"), list) else []
    if not outcomes or not isinstance(proposal.get("next_action"), str) or len(proposal["next_action"]) < 3:
        return {"ok": False, "reason_codes": ["HANDOFF_EVIDENCE_OR_NEXT_ACTION_REQUIRED"]}
    refs, errors = service.evidence_refs(proposal.get("evidence"))
    if errors:
        return {"ok": False, "reason_codes": ["HANDOFF_EVIDENCE_INVALID"], "errors": errors}
    created = engine.iso_time(service.now())
    seed = {"task": task["id"], "from": task["owner"], "to": proposal.get("to_owner"), "at": created, "head": service.head()}
    receipt = {"schema_version": 2, "id": f"handoff-{engine.canonical_hash(seed)[:24]}", "project_id": service.binding().get("project_id"), "task_id": task["id"], "from_owner": task["owner"], "to_owner": proposal.get("to_owner"), "base_commit": service.head(), "created_at": created, "verified_outcomes": [str(item) for item in outcomes], "unresolved_risks": [str(item) for item in risks], "next_action": proposal["next_action"], "evidence": [{"path": item["path"], "sha256": item["sha256"], "git_commit": item["git_commit"]} for item in refs]}
    receipt["content_sha256"] = engine.receipt_hash(receipt)
    to_owner = proposal.get("to_owner")
    if isinstance(to_owner, str) and to_owner:
        task["owner"], task["base_commit"], task["status"] = to_owner, service.head(), "active"
    else:
        task["status"] = "handed-off"
    task["updated_at"] = created
    handoff_relative = f"{engine.HANDOFF_DIR_REL}/{receipt['id']}.json"
    desired = service.desired_with_manifest(service.current_stores(), ledger, service.document(engine.MANIFEST_REL, {}), {handoff_relative: engine.json_bytes(receipt)})
    return service.create_plan("handoff", desired, {"task_id": task["id"], "handoff_id": receipt["id"]})


def list_tasks(service: Any) -> dict[str, Any]:
    engine = _engine()
    health = service.doctor()
    ledger = service.document(engine.TASKS_REL, {"tasks": []})
    return {"ok": health.get("state") not in {"UNCONFIGURED", "DEGRADED"}, "health": health, "tasks": ledger.get("tasks", [])}
