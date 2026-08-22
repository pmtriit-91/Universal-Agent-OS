"""Pure finite DAG normalization and deterministic ready-set derivation."""

from __future__ import annotations

from datetime import datetime
import re
from typing import Any

from multi_agent_orchestration.contracts import content_hash, validate_record

PROJECT = re.compile(r"^[a-z0-9][a-z0-9._-]{0,127}$")
TASK = re.compile(r"^[a-z0-9][a-z0-9_-]{2,95}$")
SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
NODE_FIELDS = {"task_id", "task_sha256", "scope_sha256", "depends_on"}


def _result(reasons: list[str], *, graph: dict[str, Any] | None = None, ready: list[str] | None = None, blocked: list[dict[str, Any]] | None = None) -> dict[str, Any]:
    ordered = list(dict.fromkeys(reasons))
    result: dict[str, Any] = {"ok": not ordered, "reason_codes": ordered or ["GRAPH_VALID"]}
    if graph is not None:
        result.update({"graph": graph, "ready": ready or [], "blocked": blocked or []})
    return result


def _timestamp(value: str) -> bool:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).tzinfo is not None
    except (AttributeError, ValueError):
        return False


def _normalize(nodes: Any) -> tuple[list[dict[str, Any]], list[str]]:
    if not isinstance(nodes, list) or not 1 <= len(nodes) <= 256:
        return [], ["GRAPH_SIZE_INVALID"]
    normalized: list[dict[str, Any]] = []
    reasons: list[str] = []
    for item in nodes:
        if not isinstance(item, dict) or set(item) != NODE_FIELDS:
            reasons.append("GRAPH_NODE_INVALID")
            continue
        task_id, dependencies = item.get("task_id"), item.get("depends_on")
        if TASK.fullmatch(str(task_id)) is None or SHA.fullmatch(str(item.get("task_sha256"))) is None or SHA.fullmatch(str(item.get("scope_sha256"))) is None or not isinstance(dependencies, list) or len(dependencies) > 32 or len(dependencies) != len(set(dependencies)) or any(TASK.fullmatch(str(dep)) is None for dep in dependencies):
            reasons.append("GRAPH_NODE_INVALID")
            continue
        normalized.append({**item, "depends_on": sorted(dependencies)})
    normalized.sort(key=lambda item: item["task_id"])
    ids = [item["task_id"] for item in normalized]
    if len(ids) != len(set(ids)):
        reasons.append("TASK_ID_DUPLICATE")
    available = set(ids)
    if any(item["task_id"] in item["depends_on"] for item in normalized):
        reasons.append("DEPENDENCY_SELF")
    if any(dependency not in available for item in normalized for dependency in item["depends_on"]):
        reasons.append("DEPENDENCY_MISSING")
    if not reasons:
        remaining = {item["task_id"]: set(item["depends_on"]) for item in normalized}
        while remaining:
            ready = sorted(task_id for task_id, dependencies in remaining.items() if not dependencies)
            if not ready:
                reasons.append("DEPENDENCY_CYCLE")
                break
            for task_id in ready:
                remaining.pop(task_id)
            for dependencies in remaining.values():
                dependencies.difference_update(ready)
    return normalized, reasons


def derive_graph(project_id: str, source_ledger_sha256: str, source_commit: str, generation: int, created_at: str, nodes: Any) -> dict[str, Any]:
    header_ok = PROJECT.fullmatch(str(project_id)) is not None and SHA.fullmatch(str(source_ledger_sha256)) is not None and COMMIT.fullmatch(str(source_commit)) is not None and type(generation) is int and 1 <= generation <= 2147483647 and _timestamp(created_at)
    normalized, reasons = _normalize(nodes)
    if not header_ok:
        reasons.insert(0, "GRAPH_HEADER_INVALID")
    if reasons:
        return _result(reasons)
    seed = {"project_id": project_id, "source_ledger_sha256": source_ledger_sha256, "source_commit": source_commit, "generation": generation, "created_at": created_at, "nodes": normalized}
    identifier = content_hash(seed)[:24]
    graph = {
        "schema_version": 1,
        "project_id": project_id,
        "graph_id": f"graph-{identifier}",
        "source_ledger_sha256": source_ledger_sha256,
        "source_commit": source_commit,
        "generation": generation,
        "created_at": created_at,
        "nodes": normalized,
        "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        "content_sha256": "",
    }
    graph["content_sha256"] = content_hash(graph)
    ready = derive_ready_set(graph, [])
    return _result([], graph=graph, ready=ready["ready"], blocked=ready["blocked"])


def derive_ready_set(graph: Any, completed_task_ids: Any) -> dict[str, Any]:
    if validate_record("graph", graph):
        return _result(["GRAPH_RECORD_INVALID"])
    ids = {item["task_id"] for item in graph["nodes"]}
    if not isinstance(completed_task_ids, list) or len(completed_task_ids) != len(set(completed_task_ids)):
        return _result(["COMPLETED_TASKS_INVALID"])
    completed = set(completed_task_ids)
    if not completed <= ids:
        return _result(["COMPLETED_TASK_UNKNOWN"])
    ready: list[str] = []
    blocked: list[dict[str, Any]] = []
    for item in graph["nodes"]:
        if item["task_id"] in completed:
            continue
        waiting = sorted(set(item["depends_on"]) - completed)
        (blocked if waiting else ready).append({"task_id": item["task_id"], "waiting_on": waiting} if waiting else item["task_id"])
    return _result([], graph=graph, ready=ready, blocked=blocked)
