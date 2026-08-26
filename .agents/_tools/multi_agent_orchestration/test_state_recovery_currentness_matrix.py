"""T2d confirmed state apply and recovery currentness matrix."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_context_memory import ContextMemoryService
from agent_os_transaction_lock import TransactionLockError
from multi_agent_orchestration import service as service_module
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "e" * 64
HEAD = "c" * 40
T0, T1 = "2026-08-26T03:00:00Z", "2026-08-26T03:01:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 480, "max_paths": 5}
ORACLE = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 26, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    return service, ledger, registry, context


def authority(service: OrchestrationService) -> dict:
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=ORACLE)
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def lease(service: OrchestrationService) -> dict:
    return service.lease("issue", [], binding=authority(service), holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]


def attempt(service: OrchestrationService, active_lease: dict) -> dict:
    return service.attempt("create", active_lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]


def validation(service: OrchestrationService, item: dict, disposition: str) -> dict:
    return service.validate(item, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", disposition)["validation"]


def graph(service: OrchestrationService, binding: dict) -> dict:
    nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
    return service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": binding["authority_sha256"]})["graph"]


def stale(ledger: dict, context: dict) -> None:
    ledger["tasks"] = []
    context["task_ids"] = []


def apply_same(service: OrchestrationService, target: str, document: dict) -> dict:
    plan = service.plan_state(target, document, SHA_A)["plan"]
    return service.apply_state(plan, True, SHA_A)


def transaction_for(agent: Path, record_id: str) -> tuple[Path, dict]:
    matches: list[tuple[Path, dict, int]] = []
    for receipt_path in (agent / "_runtime/orchestration/transactions").glob("*/receipt.json"):
        receipt = json.loads(receipt_path.read_text())
        if receipt.get("admission", {}).get("record_id") != record_id:
            continue
        certificate = json.loads((agent / "project/orchestration" / receipt["admission"]["certificate_path"]).read_text())
        matches.append((receipt_path.parent, receipt, certificate["admission_sequence"]))
    directory, receipt, _ = max(matches, key=lambda item: item[2])
    return directory, receipt


def interrupt_latest(agent: Path, record_id: str, *, remove_certificate: bool) -> Path:
    directory, receipt = transaction_for(agent, record_id)
    (directory / "receipt.json").unlink()
    if remove_certificate:
        (agent / "project/orchestration" / receipt["admission"]["certificate_path"]).unlink()
    return directory


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, _, context = fixture(agent)
        active = lease(service)
        plan = service.plan_state(f"leases/{active['lease_id']}.json", active, SHA_A)["plan"]
        stale(ledger, context)
        result = service.apply_state(plan, True, SHA_A)
        cases.append(("T2d-active-lease-apply-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _ = fixture(agent)
        active = lease(service)
        cases.append(("T2d-active-lease-apply-current", apply_same(service, f"leases/{active['lease_id']}.json", active).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, _, context = fixture(agent)
        expired = service.lease("expire", lease(service), observed_at="2026-08-26T04:00:00Z")["lease"]
        plan = service.plan_state(f"leases/{expired['lease_id']}.json", expired, SHA_A)["plan"]
        stale(ledger, context)
        cases.append(("T2d-expired-lease-apply-stale-cleanup", service.apply_state(plan, True, SHA_A).get("ok") is True))

    for terminal in (False, True):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, _, context = fixture(agent)
            active = lease(service)
            item = attempt(service, active)
            if terminal:
                running = service.attempt("transition", item, lease=active, target="running", observed_at="2026-08-26T03:00:02Z")["attempt"]
                item = service.attempt("transition", running, lease=active, target="failed", observed_at="2026-08-26T03:00:03Z", reason="cleanup")["attempt"]
            plan = service.plan_state(f"attempts/{item['attempt_id']}.json", item, SHA_A)["plan"]
            stale(ledger, context)
            result = service.apply_state(plan, True, SHA_A)
            cases.append(("T2d-attempt-cleanup-stale-allowed" if terminal else "T2d-attempt-progress-stale-blocked", result.get("ok") is terminal and (terminal or has(result, "SERVICE_AUTHORITY_STALE"))))

    for disposition in ("pass", "fail"):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, _, context = fixture(agent)
            active = lease(service)
            record = validation(service, attempt(service, active), disposition)
            plan = service.plan_state(f"validations/{record['validation_id']}.json", record, SHA_A)["plan"]
            stale(ledger, context)
            result = service.apply_state(plan, True, SHA_A)
            cases.append((f"T2d-validation-{disposition}-state-classified", has(result, "SERVICE_AUTHORITY_STALE") if disposition == "pass" else result.get("ok") is True))

    for is_stale in (True, False):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, registry, context = fixture(agent)
            binding = authority(service)
            item = graph(service, binding)
            (agent / "project/orchestration").mkdir(parents=True, exist_ok=True)
            plan = service.plan_state("graph.json", item, SHA_A)["plan"]
            if is_stale:
                registry["capabilities"]["standard_feature"]["mode"] = "CHANGED"
            result = service.apply_state(plan, True, SHA_A)
            cases.append(("T2d-graph-apply-stale-blocked" if is_stale else "T2d-graph-apply-current", has(result, "SERVICE_AUTHORITY_STALE") if is_stale else result.get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _ = fixture(agent)
        active = lease(service)
        memory = ContextMemoryService(agent)
        observed = {"progress_busy": False}
        original = service._transactions.apply

        def witnessed(*args: object, **kwargs: object) -> dict:
            try:
                reverse = memory.acquire_lock()
            except TransactionLockError:
                observed["progress_busy"] = True
            else:
                memory.release_lock(reverse)
            return original(*args, **kwargs)

        service._transactions.apply = witnessed
        result = apply_same(service, f"leases/{active['lease_id']}.json", active)
        cases.append(("T2d-progress-state-holds-context-through-commit", result.get("ok") is True and observed["progress_busy"]))

    for is_stale in (True, False):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, _, context = fixture(agent)
            before = lease(service)
            service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
            directory = interrupt_latest(agent, before["lease_id"], remove_certificate=True)
            planned = service.plan_recovery(directory.name)["plan"]
            if is_stale:
                stale(ledger, context)
            result = service.apply_recovery(planned, True)
            cases.append(("T2d-progress-restore-stale-blocked" if is_stale else "T2d-progress-restore-current", has(result, "SERVICE_AUTHORITY_STALE") if is_stale else result.get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, _, context = fixture(agent)
        expired = service.lease("expire", lease(service), observed_at="2026-08-26T04:00:00Z")["lease"]
        apply_same(service, f"leases/{expired['lease_id']}.json", expired)
        directory = interrupt_latest(agent, expired["lease_id"], remove_certificate=True)
        planned = service.plan_recovery(directory.name)["plan"]
        stale(ledger, context)
        cases.append(("T2d-cleanup-restore-stale-allowed", service.apply_recovery(planned, True).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, _, context = fixture(agent)
        active = lease(service)
        directory = interrupt_latest(agent, active["lease_id"], remove_certificate=True)
        planned = service.plan_recovery(directory.name)["plan"]
        stale(ledger, context)
        result = service.apply_recovery(planned, True)
        cases.append(("T2d-create-window-delete-stale-allowed", result.get("ok") is True and not (agent / f"project/orchestration/leases/{active['lease_id']}.json").exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, _, context = fixture(agent)
        active = lease(service)
        directory = interrupt_latest(agent, active["lease_id"], remove_certificate=False)
        planned = service.plan_recovery(directory.name)["plan"]
        stale(ledger, context)
        cases.append(("T2d-finalize-stale-allowed", service.apply_recovery(planned, True).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _ = fixture(agent)
        before = lease(service)
        service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
        directory = interrupt_latest(agent, before["lease_id"], remove_certificate=True)
        planned = service.plan_recovery(directory.name)["plan"]
        memory = ContextMemoryService(agent)
        observed = {"busy": False}
        original = service_module.apply_recovery

        def witnessed(*args: object, **kwargs: object) -> dict:
            try:
                reverse = memory.acquire_lock()
            except TransactionLockError:
                observed["busy"] = True
            else:
                memory.release_lock(reverse)
            return original(*args, **kwargs)

        service_module.apply_recovery = witnessed
        try:
            result = service.apply_recovery(planned, True)
        finally:
            service_module.apply_recovery = original
        cases.append(("T2d-progress-recovery-holds-context-through-write", result.get("ok") is True and observed["busy"]))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
