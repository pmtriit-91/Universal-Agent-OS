"""Canonical host-neutral boundary for multi-agent orchestration operations."""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_os_context_memory import ContextMemoryService
from agent_os_transaction_lock import TransactionLockError
from multi_agent_orchestration.assignment import recommend_assignment
from multi_agent_orchestration.authority import (
    evaluate_task_authority,
    inspect_project_authority,
)
from multi_agent_orchestration.capacity import admit_capacity
from multi_agent_orchestration.conflicts import (
    detect_conflicts,
    merge_evidence,
    plan_resolution,
)
from multi_agent_orchestration.contracts import (
    canonical_bytes,
    classify_state_mutation_target,
    content_hash,
    state_record_kind,
    validate_record,
    validate_state_document,
)
from multi_agent_orchestration.graph import derive_graph, derive_ready_set
from multi_agent_orchestration.graph_repair import GraphRepairTransactions
from multi_agent_orchestration.graph_supersession import GraphSupersessionTransactions
from multi_agent_orchestration.recovery import (
    apply_recovery,
    plan_recovery,
    recover_orphans,
    recovery_candidate,
)
from multi_agent_orchestration.retirement import RetirementTransactions
from multi_agent_orchestration.transactions import OrchestrationTransactions
from multi_agent_orchestration.validation import assess_relation

CONTEXT_LOCK_ORDER = "context-before-orchestration-v1"


class OrchestrationService:
    """Confine application state and runtime journals to their declared roots."""

    def __init__(self, agent_root: Path, head_reader: Callable[[], str | None], now: Callable[[], datetime]) -> None:
        self._agent_root = Path(agent_root)
        self._transactions = OrchestrationTransactions(self._agent_root / "project/orchestration", self._agent_root / "_runtime/orchestration", head_reader, now, self._project_authority_snapshot)
        self._retirement = RetirementTransactions(self._transactions)
        self._graph_supersession = GraphSupersessionTransactions(self._transactions, self._retirement)
        self._graph_repair = GraphRepairTransactions(self._transactions)
        self._issued_authorities: dict[str, dict[str, Any]] = {}
        self._issued_context_snapshots: dict[str, dict[str, Any]] = {}
        self._issued_graphs: dict[str, dict[str, str]] = {}

    def storage_boundary(self) -> dict[str, str]:
        return {"state": "project/orchestration", "runtime": "_runtime/orchestration", "state_owner": "application", "runtime_owner": "runtime"}

    def inspect_authority(self) -> dict[str, Any]:
        return inspect_project_authority(self._agent_root)

    def _project_authority_snapshot(self) -> dict[str, Any]:
        inputs = self._canonical_authority_inputs()
        return inputs[0] if inputs and isinstance(inputs[0], dict) else {}

    def _canonical_authority_inputs(self) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
        documents: list[dict[str, Any]] = []
        document_hashes: list[str | None] = []
        for relative in ("project/context/active-tasks.json", "routing/capability-registry.json", "project/context/context-manifest.json"):
            path = self._agent_root / relative
            try:
                if not path.is_file() or path.is_symlink():
                    raise ValueError
                content = path.read_bytes()
                value = json.loads(content.decode("utf-8"))
                if not isinstance(value, dict):
                    raise TypeError
                documents.append(value)
                document_hashes.append(hashlib.sha256(content).hexdigest())
            except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
                documents.append({})
                document_hashes.append(None)
        memory = ContextMemoryService(self._agent_root)
        loaded = memory.load("hot")
        health = loaded.get("health", {}) if isinstance(loaded, dict) else {}
        tasks = loaded.get("tasks", []) if isinstance(loaded, dict) else []
        context = {
            "authoritative": loaded.get("authoritative") is True,
            "freshness_state": loaded.get("freshness_state", health.get("state")),
            "git_head": memory.head(),
            "task_ids": sorted(item.get("id") for item in tasks if isinstance(item, dict) and isinstance(item.get("id"), str)),
            "active_task_ledger_sha256": document_hashes[0],
            "capability_registry_sha256": document_hashes[1],
            "context_manifest_sha256": document_hashes[2],
            "reason_codes": loaded.get("reason_codes", health.get("reason_codes", [])),
        }
        return self.inspect_authority(), documents[0], documents[1], context

    @staticmethod
    def _normalized_authority_inputs(inputs: tuple[Any, ...], request: dict[str, Any]) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], dict[str, Any]]:
        if len(inputs) == 3:  # Private focused-test compatibility seam.
            snapshot, ledger, registry = inputs
            index = ledger.get("index", {}) if isinstance(ledger, dict) else {}
            context = {
                "authoritative": True,
                "freshness_state": "FRESH",
                "git_head": request.get("current_commit"),
                "task_ids": [item.get("id") for item in ledger.get("tasks", []) if isinstance(item, dict)],
                "active_task_ledger_sha256": content_hash(ledger),
                "capability_registry_sha256": content_hash(registry),
                "context_manifest_sha256": index.get("sha256"),
            }
        else:
            snapshot, ledger, registry, context = inputs
        return snapshot, ledger, registry, context

    def _evaluate_canonical_authority(self, request: dict[str, Any], inputs: tuple[Any, ...] | None = None) -> tuple[dict[str, Any], dict[str, Any] | None]:
        normalized = self._normalized_authority_inputs(inputs or self._canonical_authority_inputs(), request)
        snapshot, ledger, registry, context = normalized
        if context.get("authoritative") is not True or context.get("freshness_state") != "FRESH":
            return self._service_failure("SERVICE_CONTEXT_NOT_FRESH"), None
        task_id = request.get("task_id")
        task = next((item for item in ledger.get("tasks", []) if isinstance(item, dict) and item.get("id") == task_id and item.get("status") == "active"), None) if isinstance(ledger, dict) else None
        canonical_head = context.get("git_head")
        allowed_claims = {value for value in (canonical_head, task.get("base_commit") if isinstance(task, dict) else None) if isinstance(value, str)}
        if request.get("current_commit") not in allowed_claims:
            return self._service_failure("SERVICE_CURRENT_COMMIT_MISMATCH"), None
        canonical_request = {**request, "current_commit": task.get("base_commit") if isinstance(task, dict) else canonical_head}
        result = evaluate_task_authority(snapshot, ledger, registry, **canonical_request)
        if not result.get("ok"):
            return result, None
        bindings = result["bindings"]
        token = {
            "schema_version": 1,
            "lock_order": CONTEXT_LOCK_ORDER,
            "project_id": bindings.get("project_id"),
            "binding_sha256": bindings.get("binding_sha256"),
            "genesis_revision": bindings.get("genesis_revision"),
            "genesis_source_sha256": bindings.get("genesis_source_sha256"),
            "freshness_state": context.get("freshness_state"),
            "context_git_head": canonical_head,
            "active_task_ledger_sha256": context.get("active_task_ledger_sha256") or content_hash(ledger),
            "task_ledger_index_sha256": ledger.get("index", {}).get("sha256") if isinstance(ledger, dict) else None,
            "context_manifest_sha256": context.get("context_manifest_sha256"),
            "capability_registry_sha256": context.get("capability_registry_sha256") or content_hash(registry),
            "task_id": bindings.get("task_id"),
            "task_sha256": bindings.get("task_sha256"),
            "scope_sha256": bindings.get("scope_sha256"),
            "capability_sha256": bindings.get("capability_sha256"),
            "acceptance_oracle_sha256": bindings.get("acceptance_oracle_sha256"),
            "task_authority_sha256": result.get("authority_sha256"),
        }
        token["content_sha256"] = content_hash(token)
        return {**result, "authority_sha256": token["content_sha256"], "context_snapshot_sha256": token["content_sha256"], "lock_order": CONTEXT_LOCK_ORDER}, token

    def evaluate_authority(self, snapshot: Any, ledger: Any, registry: Any, **request: Any) -> dict[str, Any]:
        del snapshot, ledger, registry
        memory = ContextMemoryService(self._agent_root)
        try:
            lock = memory.acquire_lock()
        except TransactionLockError as error:
            return self._context_lock_failure(error)
        try:
            result, token = self._evaluate_canonical_authority(request)
            if result.get("ok") is True and token is not None:
                authority_sha256 = result["authority_sha256"]
                self._issued_authorities[authority_sha256] = dict(request)
                self._issued_context_snapshots[authority_sha256] = token
            return result
        finally:
            memory.release_lock(lock)

    @staticmethod
    def _service_failure(code: str) -> dict[str, Any]:
        return {"ok": False, "reason_codes": [code]}

    @classmethod
    def _context_lock_failure(cls, error: TransactionLockError) -> dict[str, Any]:
        code = "SERVICE_CONTEXT_LOCK_BUSY" if error.reason_code == "TRANSACTION_LOCK_BUSY" else "SERVICE_CONTEXT_LOCK_UNAVAILABLE"
        return cls._service_failure(code)

    def _revalidate_authority(self, authority_sha256: Any, expected: dict[str, Any]) -> dict[str, Any]:
        request = self._issued_authorities.get(str(authority_sha256))
        if request is None:
            return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
        result, token = self._evaluate_canonical_authority(request)
        if not result.get("ok") or result.get("authority_sha256") != authority_sha256:
            return self._service_failure("SERVICE_AUTHORITY_STALE")
        if token != self._issued_context_snapshots.get(str(authority_sha256)):
            return self._service_failure("SERVICE_AUTHORITY_STALE")
        bindings = result.get("bindings", {})
        if any(bindings.get(field) != value for field, value in expected.items()):
            return self._service_failure("SERVICE_AUTHORITY_MISMATCH")
        return result

    def _commit_with_current_context(self, authority_sha256: Any, expected: dict[str, Any], commit: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
        memory = ContextMemoryService(self._agent_root)
        try:
            lock = memory.acquire_lock()
        except TransactionLockError as error:
            return self._context_lock_failure(error)
        try:
            authority = self._revalidate_authority(authority_sha256, expected)
            if not authority.get("ok"):
                return authority
            token = self._issued_context_snapshots[str(authority_sha256)]
            if self._transactions.head_reader() != token.get("context_git_head"):
                return self._service_failure("SERVICE_AUTHORITY_STALE")
            return commit(str(authority["context_snapshot_sha256"]))
        finally:
            memory.release_lock(lock)

    def _commit_with_current_authorities(self, authorities: list[tuple[str | None, dict[str, Any]]], commit: Callable[[str], dict[str, Any]]) -> dict[str, Any]:
        memory = ContextMemoryService(self._agent_root)
        try:
            lock = memory.acquire_lock()
        except TransactionLockError as error:
            return self._context_lock_failure(error)
        try:
            snapshots: list[str] = []
            for supplied, expected in authorities:
                candidates = [str(supplied)] if supplied is not None else [sha for sha, token in self._issued_context_snapshots.items() if all(token.get(field) == value for field, value in expected.items())]
                candidates = list(dict.fromkeys(candidates))
                if len(candidates) != 1:
                    return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
                current = self._revalidate_authority(candidates[0], expected)
                if not current.get("ok"):
                    return current
                token = self._issued_context_snapshots[candidates[0]]
                if self._transactions.head_reader() != token.get("context_git_head"):
                    return self._service_failure("SERVICE_AUTHORITY_STALE")
                snapshots.append(str(current["context_snapshot_sha256"]))
            if not snapshots:
                return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
            authority_sha256 = snapshots[0] if len(snapshots) == 1 else content_hash({"schema_version": 1, "lock_order": CONTEXT_LOCK_ORDER, "context_snapshots": sorted(snapshots)})
            return commit(authority_sha256)
        finally:
            memory.release_lock(lock)

    def _commit_with_current_graph(self, graph: Any, commit: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        memory = ContextMemoryService(self._agent_root)
        try:
            lock = memory.acquire_lock()
        except TransactionLockError as error:
            return self._context_lock_failure(error)
        try:
            current = self._authorize_graph(graph, require_current=True)
            if not current.get("ok"):
                return current
            if self._transactions.head_reader() != graph.get("source_commit"):
                return self._service_failure("SERVICE_AUTHORITY_STALE")
            return commit()
        finally:
            memory.release_lock(lock)

    def _validate_lease_authority(self, lease_or_binding: Any) -> dict[str, Any]:
        if not isinstance(lease_or_binding, dict):
            return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
        fields = ("project_id", "task_id", "task_sha256", "scope_sha256")
        if any(field not in lease_or_binding for field in (*fields, "authority_sha256")):
            return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
        return self._revalidate_authority(lease_or_binding["authority_sha256"], {field: lease_or_binding[field] for field in fields})

    def _canonical_graph_provenance(self) -> dict[str, Any]:
        inputs = self._canonical_authority_inputs()
        if len(inputs) == 3:  # Private focused-test compatibility seam.
            snapshot, ledger, _registry = inputs
            issued = next(iter(self._issued_authorities.values()), {})
            index = ledger.get("index", {}) if isinstance(ledger, dict) else {}
            context = {"authoritative": True, "freshness_state": "FRESH", "git_head": issued.get("current_commit"), "active_task_ledger_sha256": index.get("sha256")}
        else:
            snapshot, ledger, _registry, context = inputs
        if context.get("authoritative") is not True or context.get("freshness_state") != "FRESH":
            return self._service_failure("SERVICE_CONTEXT_NOT_FRESH")
        if not isinstance(snapshot, dict) or snapshot.get("available") is not True:
            return self._service_failure("SERVICE_PROJECT_AUTHORITY_UNAVAILABLE")
        index = ledger.get("index") if isinstance(ledger, dict) else None
        if not isinstance(index, dict) or set(index) != {"schema_version", "path", "sha256"} or index.get("schema_version") != 2 or index.get("path") != "task-ledger/index.json" or not isinstance(index.get("sha256"), str):
            return self._service_failure("SERVICE_GRAPH_LEDGER_INVALID")
        active = [item for item in ledger.get("tasks", []) if isinstance(item, dict) and item.get("status") == "active"]
        if ledger.get("project_id") != snapshot.get("project_id") or context.get("task_ids") not in (None, sorted(item.get("id") for item in active)):
            return self._service_failure("SERVICE_GRAPH_CONTEXT_MISMATCH")
        return {
            "ok": True,
            "project_id": snapshot.get("project_id"),
            "source_commit": context.get("git_head"),
            "source_ledger_sha256": context.get("active_task_ledger_sha256") or hashlib.sha256(canonical_bytes(ledger)).hexdigest(),
            "tasks": {item.get("id"): item for item in active},
        }

    def _authorize_graph(self, graph: Any, *, require_current: bool = False) -> dict[str, Any]:
        if validate_record("graph", graph):
            return self._service_failure("GRAPH_RECORD_INVALID")
        provenance = self._canonical_graph_provenance()
        if not provenance.get("ok"):
            return provenance
        if graph.get("project_id") != provenance["project_id"]:
            return self._service_failure("SERVICE_GRAPH_PROJECT_MISMATCH")
        if graph.get("source_commit") != provenance["source_commit"]:
            return self._service_failure("SERVICE_GRAPH_SOURCE_COMMIT_MISMATCH")
        if graph.get("source_ledger_sha256") != provenance["source_ledger_sha256"]:
            return self._service_failure("SERVICE_GRAPH_LEDGER_MISMATCH")
        for node in graph["nodes"]:
            task = provenance["tasks"].get(node["task_id"])
            scope_sha256 = hashlib.sha256(canonical_bytes(task.get("scope"))).hexdigest() if task is not None else None
            if task is None or node["task_sha256"] != content_hash(task) or node["scope_sha256"] != scope_sha256:
                return self._service_failure("SERVICE_GRAPH_NODE_AUTHORITY_MISMATCH")
        persisted = self._transactions.admitted_record("graph", graph)
        if persisted.get("ok"):
            return {"ok": True, "reason_codes": ["SERVICE_GRAPH_AUTHORIZED"]}
        persisted_reasons = persisted.get("reason_codes", [])
        if "ORCHESTRATION_RECORD_RETIRED" in persisted_reasons:
            return self._service_failure("GRAPH_RECORD_RETIRED")
        if persisted_reasons != ["GRAPH_NOT_ADMITTED"]:
            return persisted
        if require_current:
            return self._service_failure("GRAPH_CURRENT_MEMBERSHIP_REQUIRED")
        issued = self._issued_graphs.get(graph["content_sha256"])
        if issued is not None:
            for node in graph["nodes"]:
                authority = self._revalidate_authority(issued.get(node["task_id"]), {"project_id": graph["project_id"], "task_id": node["task_id"], "task_sha256": node["task_sha256"], "scope_sha256": node["scope_sha256"]})
                if not authority.get("ok"):
                    return authority
            return {"ok": True, "reason_codes": ["SERVICE_GRAPH_CANDIDATE_AUTHORIZED"]}
        return self._service_failure("SERVICE_GRAPH_NOT_ADMITTED")

    def build_graph(self, project_id: str, ledger_sha256: str, source_commit: str, generation: int, created_at: str, nodes: Any, *, authorities_by_task: Any = None) -> dict[str, Any]:
        if not isinstance(nodes, list) or not isinstance(authorities_by_task, dict):
            return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
        provenance = self._canonical_graph_provenance()
        if not provenance.get("ok"):
            return provenance
        if project_id != provenance["project_id"]:
            return self._service_failure("SERVICE_GRAPH_PROJECT_MISMATCH")
        if source_commit != provenance["source_commit"]:
            return self._service_failure("SERVICE_GRAPH_SOURCE_COMMIT_MISMATCH")
        if ledger_sha256 != provenance["source_ledger_sha256"]:
            return self._service_failure("SERVICE_GRAPH_LEDGER_MISMATCH")
        for node in nodes:
            if not isinstance(node, dict):
                return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
            task_id = node.get("task_id")
            authority = self._revalidate_authority(authorities_by_task.get(task_id), {"project_id": project_id, "task_id": task_id, "task_sha256": node.get("task_sha256"), "scope_sha256": node.get("scope_sha256")})
            if not authority.get("ok"):
                return authority
        result = derive_graph(project_id, ledger_sha256, source_commit, generation, created_at, nodes)
        if result.get("ok"):
            self._issued_graphs[result["graph"]["content_sha256"]] = dict(authorities_by_task)
        return result

    def _authorize_graph_candidate(self, graph: Any) -> dict[str, Any]:
        if validate_record("graph", graph):
            return self._service_failure("GRAPH_RECORD_INVALID")
        provenance = self._canonical_graph_provenance()
        if not provenance.get("ok") or graph.get("project_id") != provenance.get("project_id") or graph.get("source_commit") != provenance.get("source_commit") or graph.get("source_ledger_sha256") != provenance.get("source_ledger_sha256"):
            return self._service_failure("SERVICE_GRAPH_PROVENANCE_MISMATCH")
        issued = self._issued_graphs.get(graph["content_sha256"])
        if issued is None:
            return self._service_failure("SERVICE_GRAPH_CANDIDATE_AUTHORITY_REQUIRED")
        for node in graph["nodes"]:
            task = provenance["tasks"].get(node["task_id"])
            expected = {"project_id": graph["project_id"], "task_id": node["task_id"], "task_sha256": node["task_sha256"], "scope_sha256": node["scope_sha256"]}
            if task is None or not self._revalidate_authority(issued.get(node["task_id"]), expected).get("ok"):
                return self._service_failure("SERVICE_GRAPH_CANDIDATE_AUTHORITY_REQUIRED")
        return {"ok": True, "reason_codes": ["SERVICE_GRAPH_CANDIDATE_AUTHORIZED"]}

    def plan_graph_bootstrap(self, candidate: Any, retired_graph_id: Any) -> dict[str, Any]:
        authorized = self._authorize_graph_candidate(candidate)
        return self._graph_repair.plan(candidate, retired_graph_id) if authorized.get("ok") else authorized

    def apply_graph_bootstrap(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return self._graph_repair.apply(plan, False, None)
        recovery = self._graph_repair.recovery_state(plan)
        if not recovery.get("ok"):
            return recovery
        if recovery.get("pending"):
            plan = recovery["plan"]
        candidate = self._graph_repair.candidate(plan)
        authorized = self._authorize_graph_candidate(candidate)
        if not authorized.get("ok"):
            return self._graph_repair.apply(plan, True, None, test_fail_stage=test_fail_stage) if recovery.get("pending") else authorized
        issued = self._issued_graphs[candidate["content_sha256"]]
        authorities = [(issued.get(node["task_id"]), {"project_id": candidate["project_id"], "task_id": node["task_id"], "task_sha256": node["task_sha256"], "scope_sha256": node["scope_sha256"]}) for node in candidate["nodes"]]
        return self._commit_with_current_authorities(authorities, lambda authority: self._graph_repair.apply(plan, True, authority, test_fail_stage=test_fail_stage))

    def plan_graph_repair(self, record_id: Any) -> dict[str, Any]:
        guard = self._graph_repair.mutation_guard()
        return self._graph_repair.plan_repair(record_id) if guard.get("ok") else guard

    def apply_graph_repair(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return self._graph_repair.apply_repair(plan, False)
        guard = self._graph_repair.mutation_guard()
        if not guard.get("ok"):
            return guard
        terminal = self._graph_repair.repair_terminal_state(plan)
        if not terminal.get("ok"):
            return terminal
        if terminal.get("committed"):
            return self._graph_repair.apply_repair(plan, True, test_fail_stage=test_fail_stage)
        if not self._graph_repair.valid_repair_plan(plan):
            return self._graph_repair.apply_repair(plan, True)
        canonical = self._graph_repair._canonical()
        authorized = self._authorize_graph(canonical.get("record"), require_current=True)
        if not authorized.get("ok"):
            return authorized
        return self._commit_with_current_graph(
            canonical["record"],
            lambda: self._graph_repair.apply_repair(
                plan, True, test_fail_stage=test_fail_stage
            ),
        )

    def completion_eligibility(self, attempt: Any, validation: Any, lease: Any) -> dict[str, Any]:
        authority = self._validate_lease_authority(lease)
        if not authority.get("ok"):
            return authority
        if validate_record("attempt", attempt):
            return self._service_failure("COMPLETION_ATTEMPT_INVALID")
        if validate_record("validation", validation):
            return self._service_failure("COMPLETION_VALIDATION_INVALID")
        admitted = self._transactions.admitted_lineage(lease, attempt, validation)
        if not admitted.get("ok"):
            return admitted
        if any(attempt.get(field) != lease.get(field) for field in ("project_id", "task_id", "lease_id", "generation")) or any(validation.get(field) != attempt.get(field) for field in ("project_id", "task_id", "attempt_id")):
            return self._service_failure("COMPLETION_BINDING_MISMATCH")
        if attempt["status"] != "succeeded":
            return self._service_failure("COMPLETION_ATTEMPT_NOT_SUCCEEDED")
        if not attempt["evidence_refs"]:
            return self._service_failure("COMPLETION_EVIDENCE_REQUIRED")
        if validation["disposition"] != "pass" or validation["conflicts"]:
            return self._service_failure("COMPLETION_VALIDATION_NOT_PASS")
        request = self._issued_authorities[str(lease["authority_sha256"])]
        if validation["acceptance_oracle"] != request.get("acceptance_oracle"):
            return self._service_failure("COMPLETION_ORACLE_MISMATCH")
        attempt_evidence = {(item["reference"], item["sha256"]) for item in attempt["evidence_refs"]}
        validation_evidence = {(item["reference"], item["sha256"]) for item in validation["evidence"]}
        if attempt_evidence != validation_evidence:
            return self._service_failure("COMPLETION_EVIDENCE_MISMATCH")
        return {"ok": True, "reason_codes": ["COMPLETION_ELIGIBLE"], "task_id": attempt["task_id"], "attempt_id": attempt["attempt_id"], "validation_id": validation["validation_id"], "validator_relation": validation["validator_relation"]}

    def ready_set(self, graph: Any, completion_proofs: Any) -> dict[str, Any]:
        initial = derive_ready_set(graph, [])
        if not initial.get("ok"):
            return initial
        fields = {"attempt", "validation", "lease"}
        if not isinstance(completion_proofs, list) or len(completion_proofs) > 256 or any(not isinstance(proof, dict) or set(proof) != fields for proof in completion_proofs):
            return self._service_failure("COMPLETION_PROOFS_INVALID")
        authorized = self._authorize_graph(graph, require_current=True)
        if not authorized.get("ok"):
            return authorized
        completions: list[dict[str, Any]] = []
        nodes_by_task = {node["task_id"]: node for node in graph["nodes"]}
        for proof in completion_proofs:
            completion = self.completion_eligibility(proof["attempt"], proof["validation"], proof["lease"])
            if not completion.get("ok"):
                return completion
            node = nodes_by_task.get(completion["task_id"])
            if node is None or any(node.get(field) != proof["lease"].get(field) for field in ("task_id", "task_sha256", "scope_sha256")):
                return self._service_failure("COMPLETION_GRAPH_BINDING_MISMATCH")
            completions.append(completion)
        completed_task_ids = [item["task_id"] for item in completions]
        if len(completed_task_ids) != len(set(completed_task_ids)):
            return self._service_failure("COMPLETION_PROOFS_DUPLICATE")
        ready = derive_ready_set(graph, completed_task_ids)
        if ready.get("ok") and completions:
            ready.update({"completed_task_ids": sorted(completed_task_ids), "completions": completions})
        return ready

    def simulate_ready_set(self, graph: Any, completed_task_ids: Any) -> dict[str, Any]:
        """Return a non-authoritative hypothetical projection for a supplied DAG."""
        return derive_ready_set(graph, completed_task_ids)

    def admit(self, need: Any, envelope: Any) -> dict[str, Any]:
        return admit_capacity(need, envelope)

    def assign(self, need: Any, candidates: Any) -> dict[str, Any]:
        return recommend_assignment(need, candidates)

    def lease(self, operation: str, lease_or_existing: Any, **request: Any) -> dict[str, Any]:
        if operation not in {"issue", "heartbeat", "renew", "expire", "revoke", "reclaim"}:
            return {"ok": False, "reason_codes": ["LEASE_OPERATION_UNSUPPORTED"]}
        lease_or_binding = request.get("binding") if operation == "issue" else lease_or_existing
        if operation in {"issue", "heartbeat", "renew", "reclaim"} and isinstance(lease_or_binding, dict):
            fields = ("project_id", "task_id", "task_sha256", "scope_sha256")
            if any(field not in lease_or_binding for field in (*fields, "authority_sha256")):
                return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
            expected = {field: lease_or_binding[field] for field in fields}
            return self._commit_with_current_context(lease_or_binding["authority_sha256"], expected, lambda snapshot_sha256: self._transactions.mutate_lease(operation, lease_or_existing, request, snapshot_sha256))
        if operation in {"expire", "revoke"}:
            return self._transactions.mutate_lease(operation, lease_or_existing, request, None)
        return self._service_failure("SERVICE_AUTHORITY_REQUIRED")

    def attempt(self, operation: str, attempt_or_lease: Any, **request: Any) -> dict[str, Any]:
        if operation not in {"create", "transition", "usage", "timeout", "cancel", "retry-policy", "retry"}:
            return {"ok": False, "reason_codes": ["ATTEMPT_OPERATION_UNSUPPORTED"]}
        lease = attempt_or_lease if operation == "create" else request.get("lease")
        if operation == "create" and any(request.get(field) is not None for field in ("predecessor_attempt_id", "retry_reason")):
            return self._service_failure("ATTEMPT_INITIAL_CREATE_ONLY")
        lineage_fields = ("project_id", "task_id") if operation == "retry" else ("project_id", "task_id", "lease_id", "generation")
        if operation != "create" and (not isinstance(attempt_or_lease, dict) or not isinstance(lease, dict) or any(attempt_or_lease.get(field) != lease.get(field) for field in lineage_fields)):
            return self._service_failure("ATTEMPT_LEASE_AUTHORITY_MISMATCH")
        target = request.get("target") if operation == "transition" else None
        progress = operation in {"create", "retry"} or operation == "transition" and target in {"running", "blocked", "succeeded"}
        cleanup = operation in {"timeout", "cancel"} or operation == "transition" and target in {"failed", "cancelled"}
        if progress:
            fields = ("project_id", "task_id", "task_sha256", "scope_sha256")
            if not isinstance(lease, dict) or any(field not in lease for field in (*fields, "authority_sha256")):
                return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
            expected = {field: lease[field] for field in fields}
            return self._commit_with_current_context(lease["authority_sha256"], expected, lambda snapshot_sha256: self._transactions.mutate_attempt(operation, attempt_or_lease, request, snapshot_sha256))
        if cleanup or operation in {"usage", "retry-policy"}:
            return self._transactions.mutate_attempt(operation, attempt_or_lease, request, None)
        return self._service_failure("ATTEMPT_OPERATION_CLASSIFICATION_REQUIRED")

    def relation(self, producer_profile: Any, validator_profile: Any) -> dict[str, Any]:
        return assess_relation(producer_profile, validator_profile)

    def validate(self, attempt: Any, oracle: Any, evidence: Any, producer_profile: Any, validator_profile: Any, claimed_relation: str, disposition: str, **request: Any) -> dict[str, Any]:
        validation_request = {"oracle": oracle, "evidence": evidence, "producer_profile": producer_profile, "validator_profile": validator_profile, "claimed_relation": claimed_relation, "disposition": disposition, "reason_codes": request.get("reason_codes"), "conflicts": request.get("conflicts")}
        if disposition == "pass":
            lineage = self._transactions.admitted_lease_for_attempt(attempt)
            if not lineage.get("ok"):
                return lineage
            lease = lineage["lease"]
            fields = ("project_id", "task_id", "task_sha256", "scope_sha256")
            if any(field not in lease for field in (*fields, "authority_sha256")):
                return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
            expected = {field: lease[field] for field in fields}
            return self._commit_with_current_context(lease["authority_sha256"], expected, lambda snapshot_sha256: self._transactions.construct_validation(attempt, validation_request, snapshot_sha256))
        if disposition in {"fail", "escalate"}:
            return self._transactions.construct_validation(attempt, validation_request)
        return self._service_failure("VALIDATION_OPERATION_CLASSIFICATION_REQUIRED")

    def evidence(self, operation: str, value: Any, oracle: Any = None) -> dict[str, Any]:
        operations = {"merge": lambda: merge_evidence(value), "detect-conflicts": lambda: detect_conflicts(value), "plan-resolution": lambda: plan_resolution(value, oracle)}
        return operations[operation]() if operation in operations else {"ok": False, "reason_codes": ["EVIDENCE_OPERATION_UNSUPPORTED"]}

    def _validate_state_authority(self, target: Any, document: Any) -> dict[str, Any]:
        reasons = validate_state_document(target, document)
        if reasons:
            return self._service_failure(reasons[0])
        kind = state_record_kind(target)
        if kind == "graph":
            return self._authorize_graph(document)
        return self._transactions.admitted_state(str(kind), str(target), document)

    @staticmethod
    def _state_currentness(kind: Any, document: Any) -> str:
        if not isinstance(document, dict):
            return "unknown"
        if kind == "graph":
            return "progress"
        value = document.get("status") if kind in {"lease", "attempt"} else document.get("disposition") if kind == "validation" else None
        progress = {"lease": {"active"}, "attempt": {"pending", "running", "blocked", "succeeded"}, "validation": {"pass"}}
        cleanup = {"lease": {"expired", "revoked"}, "attempt": {"failed", "cancelled"}, "validation": {"fail", "escalate"}}
        return "progress" if value in progress.get(str(kind), set()) else "cleanup" if value in cleanup.get(str(kind), set()) else "unknown"

    def _state_authorities(self, kind: str, document: dict[str, Any], *, recovery: bool = False) -> dict[str, Any]:
        fields = ("project_id", "task_id", "task_sha256", "scope_sha256")
        if kind == "graph":
            issued = self._issued_graphs.get(document.get("content_sha256"), {})
            pairs = [(issued.get(node["task_id"]), {"project_id": document["project_id"], "task_id": node["task_id"], "task_sha256": node["task_sha256"], "scope_sha256": node["scope_sha256"]}) for node in document.get("nodes", [])]
            return {"ok": bool(pairs), "authorities": pairs}
        if kind == "lease":
            lease = document
        else:
            lineage = self._transactions.admitted_lease_for_record(kind, document, require_record=not recovery)
            if not lineage.get("ok"):
                return lineage
            lease = lineage["lease"]
        if any(field not in lease for field in (*fields, "authority_sha256")):
            return self._service_failure("SERVICE_AUTHORITY_REQUIRED")
        return {"ok": True, "authorities": [(lease["authority_sha256"], {field: lease[field] for field in fields})]}

    def _apply_state_transaction(self, plan: Any, state_sha256: str, test_fail_stage: str | None, context_authority_sha256: str | None) -> dict[str, Any]:
        document = plan["input"]["document"]
        target = plan["input"]["target"]
        kind = state_record_kind(target)
        identifier = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}.get(str(kind))
        if not isinstance(document, dict) or identifier is None or not isinstance(document.get(identifier), str):
            return self._service_failure("ORCHESTRATION_RECORD_INVALID")
        if context_authority_sha256 is None:
            context = self._transactions.admission_context(str(kind), str(target), document)
            if not context.get("ok"):
                return context
            context_authority_sha256 = context["context_authority_sha256"]
        admission = {"kind": str(kind), "record_id": document[identifier], "context_authority_sha256": context_authority_sha256}
        if kind == "graph" and self._graph_supersession.required(plan):
            return self._graph_supersession.apply(plan, state_sha256, context_authority_sha256, test_fail_stage=test_fail_stage)
        return self._transactions.apply(plan, True, state_sha256, test_fail_stage=test_fail_stage, admission=admission)

    def plan_state(self, target: str, document: dict[str, Any], state_sha256: str, expiry_seconds: int = 900) -> dict[str, Any]:
        if classify_state_mutation_target(target).get("classification") == "noncanonical-state":
            return self._service_failure("ORCHESTRATION_STATE_TARGET_NONCANONICAL")
        if state_record_kind(target) == "graph":
            guard = self._graph_repair.mutation_guard()
            if not guard.get("ok"):
                return guard
        planned = self._transactions.plan(target, document, state_sha256, expiry_seconds)
        if not planned.get("ok"):
            return planned
        admitted = self._validate_state_authority(target, document)
        return planned if admitted.get("ok") else admitted

    def apply_state(self, plan: Any, confirm: bool, state_sha256: str, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm or not isinstance(plan, dict) or not isinstance(plan.get("input"), dict):
            return self._transactions.apply(plan, confirm, state_sha256, test_fail_stage=test_fail_stage)
        document, target = plan["input"].get("document"), plan["input"].get("target")
        if classify_state_mutation_target(target).get("classification") == "noncanonical-state":
            return self._service_failure("ORCHESTRATION_STATE_TARGET_NONCANONICAL")
        if state_record_kind(target) == "graph":
            guard = self._graph_repair.mutation_guard()
            if not guard.get("ok"):
                return guard
        admitted = self._validate_state_authority(target, document)
        if not admitted.get("ok"):
            return admitted
        kind = str(state_record_kind(target))
        currentness = self._state_currentness(kind, document)
        if currentness == "progress":
            resolved = self._state_authorities(kind, document)
            if not resolved.get("ok"):
                return resolved
            return self._commit_with_current_authorities(resolved["authorities"], lambda snapshot_sha256: self._apply_state_transaction(plan, state_sha256, test_fail_stage, document.get("source_ledger_sha256") if kind == "graph" else snapshot_sha256))
        if currentness == "cleanup":
            return self._apply_state_transaction(plan, state_sha256, test_fail_stage, None)
        return self._service_failure("STATE_OPERATION_CLASSIFICATION_REQUIRED")

    def plan_recovery(self, transaction_id: str) -> dict[str, Any]:
        graph = self._graph_supersession.plan_recovery(transaction_id)
        if "GRAPH_SUPERSESSION_RECOVERY_NOT_FOUND" not in graph.get("reason_codes", []):
            return graph
        return plan_recovery(self._agent_root / "project/orchestration", self._agent_root / "_runtime/orchestration", transaction_id, admission_validator=self._recovery_admission)

    def plan_retirement(self, kind: str, record_id: str, expiry_seconds: int = 900, closure_proof: Any = None) -> dict[str, Any]:
        return self._retirement.plan(kind, record_id, expiry_seconds, closure_proof)

    def apply_retirement(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        return self._retirement.apply(plan, confirm, test_fail_stage=test_fail_stage)

    def plan_retirement_recovery(self, transaction_id: str) -> dict[str, Any]:
        return self._retirement.plan_recovery(transaction_id)

    def apply_retirement_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        return self._retirement.apply_recovery(plan, confirm)

    def plan_durable_retirement_recovery(self, kind: str, record_id: str) -> dict[str, Any]:
        return self._retirement.plan_durable_recovery(kind, record_id)

    def apply_durable_retirement_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        return self._retirement.apply_durable_recovery(plan, confirm)

    def plan_durable_graph_supersession_recovery(self, graph_id: str) -> dict[str, Any]:
        return self._graph_supersession.plan_durable_recovery(graph_id)

    def apply_durable_graph_supersession_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        return self._graph_supersession.apply_durable_recovery(plan, confirm)

    def _recovery_admission(self, target: str, record: bytes) -> dict[str, Any]:
        kind = state_record_kind(target)
        try:
            document = json.loads(record.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return self._service_failure("RECOVERY_ADMISSION_DOCUMENT_INVALID")
        if kind is None or not isinstance(document, dict):
            return self._service_failure("RECOVERY_ADMISSION_DOCUMENT_INVALID")
        identifier = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}[str(kind)]
        record_id = document.get(identifier)
        result = self._transactions.admission_context(str(kind), target, document)
        safe_id = isinstance(record_id, str) and record_id.startswith(f"{kind}-") and "/" not in record_id and "\\" not in record_id
        directory = self._agent_root / "project/orchestration/admissions" / str(kind) / str(record_id) if safe_id else None
        return {**result, "certificate_state_present": directory is not None and (directory.exists() or directory.is_symlink())}

    def apply_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        if isinstance(plan, dict) and plan.get("input", {}).get("operation") == "recover-graph-supersession":
            return self._graph_supersession.apply_recovery(plan, confirm)
        def semantic(target: str, restored: bytes | None) -> dict[str, Any]:
            kind = state_record_kind(target)
            if restored is None or kind is None:
                return {"ok": True, "state": "not-applicable", "reason_codes": ["RECOVERY_SEMANTIC_STATE_ABSENT_OR_UNSUPPORTED"]}
            try:
                document = json.loads(restored.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return self._service_failure("RECOVERY_SEMANTIC_DOCUMENT_INVALID")
            return self._validate_state_authority(target, document)

        storage = self._agent_root / "project/orchestration"
        runtime = self._agent_root / "_runtime/orchestration"
        if not confirm:
            return apply_recovery(storage, runtime, plan, confirm, semantic_validator=semantic, admission_validator=self._recovery_admission)
        candidate = recovery_candidate(storage, runtime, plan, admission_validator=self._recovery_admission)
        if not candidate.get("ok"):
            return candidate
        document = candidate.get("document")
        kind = str(state_record_kind(candidate.get("target")))
        currentness = self._state_currentness(kind, document) if document is not None and candidate.get("document_admitted") is True else "cleanup"
        if currentness == "progress":
            resolved = self._state_authorities(kind, document, recovery=True)
            if not resolved.get("ok"):
                return resolved
            return self._commit_with_current_authorities(resolved["authorities"], lambda _snapshot_sha256: apply_recovery(storage, runtime, plan, True, semantic_validator=semantic, admission_validator=self._recovery_admission))
        if currentness == "cleanup":
            return apply_recovery(storage, runtime, plan, True, semantic_validator=semantic, admission_validator=self._recovery_admission)
        return self._service_failure("RECOVERY_OPERATION_CLASSIFICATION_REQUIRED")

    def recover_orphans(self, leases: Any, attempts: Any, observed_at: str) -> dict[str, Any]:
        return recover_orphans(leases, attempts, observed_at)
