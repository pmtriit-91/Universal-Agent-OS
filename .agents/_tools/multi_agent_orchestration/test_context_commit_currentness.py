"""T1 fixed-order Context snapshot and canonical-visibility checks."""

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
from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.service import CONTEXT_LOCK_ORDER, OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD, OTHER_HEAD = "c" * 40, "d" * 40
T0 = "2026-08-26T03:00:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict, dict, dict, list[str]]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    head = [HEAD]
    service = OrchestrationService(agent, lambda: head[0], lambda: datetime(2026, 8, 26, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    return service, snapshot, ledger, registry, context, head


def authority(service: OrchestrationService) -> dict:
    oracle = {"oracle_id": "t1", "kind": "tests", "reference": "tests/t1", "sha256": SHA_A}
    return service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)


def binding(result: dict) -> dict:
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def issue(service: OrchestrationService, task_binding: dict) -> dict:
    return service.lease("issue", [], binding=task_binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _, _, _ = fixture(agent)
        issued = authority(service)
        token = service._issued_context_snapshots[issued["authority_sha256"]]
        required = {"context_git_head", "active_task_ledger_sha256", "task_ledger_index_sha256", "task_sha256", "scope_sha256", "binding_sha256", "genesis_source_sha256", "task_authority_sha256"}
        cases.append(("T1-01-snapshot-binds-current-authority", issued.get("context_snapshot_sha256") == issued.get("authority_sha256") == token.get("content_sha256") and required <= set(token)))
        cases.append(("T1-02-lock-order-versioned", issued.get("lock_order") == token.get("lock_order") == CONTEXT_LOCK_ORDER == "context-before-orchestration-v1"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _, _, _ = fixture(agent)
        memory = ContextMemoryService(agent)
        lock = memory.acquire_lock()
        try:
            blocked = authority(service)
        finally:
            memory.release_lock(lock)
        cases.append(("T1-03-issuance-context-busy", has(blocked, "SERVICE_CONTEXT_LOCK_BUSY")))

    mutations = (
        ("T1-04-handoff-before-commit", lambda ledger, registry, context, head: (ledger.update(tasks=[]), context.update(task_ids=[]))),
        ("T1-05-index-drift-before-commit", lambda ledger, registry, context, head: ledger["index"].update(sha256=SHA_B)),
        ("T1-06-scope-drift-before-commit", lambda ledger, registry, context, head: ledger["tasks"][0].update(scope=["src/other.py"])),
        ("T1-07-registry-drift-before-commit", lambda ledger, registry, context, head: registry["capabilities"]["standard_feature"].update(mode="CHANGED")),
        ("T1-08-context-head-drift-before-commit", lambda ledger, registry, context, head: context.update(git_head=OTHER_HEAD)),
        ("T1-09-linearization-head-recheck", lambda ledger, registry, context, head: head.__setitem__(0, OTHER_HEAD)),
    )
    for name, mutate in mutations:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _, ledger, registry, context, head = fixture(agent)
            task_binding = binding(authority(service))
            mutate(ledger, registry, context, head)
            blocked = issue(service, task_binding)
            visible = any((agent / "project/orchestration/leases").glob("*.json"))
            cases.append((name, has(blocked, "SERVICE_AUTHORITY_STALE") and not visible))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _, _, _ = fixture(agent)
        task_binding = binding(authority(service))
        memory = ContextMemoryService(agent)
        observed = {"busy": False}
        original = service._transactions.mutate_lease

        def witnessed(*args: object, **kwargs: object) -> dict:
            try:
                reverse = memory.acquire_lock()
            except TransactionLockError:
                observed["busy"] = True
            else:
                memory.release_lock(reverse)
            return original(*args, **kwargs)

        service._transactions.mutate_lease = witnessed
        admitted = issue(service, task_binding)
        lease = admitted.get("lease", {})
        certificate_paths = list((agent / f"project/orchestration/admissions/lease/{lease.get('lease_id')}").glob("*.json"))
        certificate = json.loads(certificate_paths[0].read_text()) if len(certificate_paths) == 1 else {}
        cases.append(("T1-10-context-held-through-admission", admitted.get("ok") is True and observed["busy"]))
        cases.append(("T1-11-certificate-carries-snapshot", certificate.get("context_authority_sha256") == task_binding["authority_sha256"]))
        after = memory.acquire_lock()
        memory.release_lock(after)
        cases.append(("T1-12-context-released-after-admission", after.released is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _, _, _ = fixture(agent)
        task_binding = binding(authority(service))
        runtime = agent / "_runtime/orchestration"
        runtime.mkdir(parents=True)
        orchestration_lock = acquire_transaction_lock(runtime / "apply.lock", "t1-busy-witness")
        try:
            blocked = issue(service, task_binding)
        finally:
            release_transaction_lock(orchestration_lock)
        memory = ContextMemoryService(agent)
        released = memory.acquire_lock()
        memory.release_lock(released)
        cases.append(("T1-13-orchestration-busy-is-bounded", has(blocked, "TRANSACTION_LOCK_BUSY") and released.released))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _, _, context, _ = fixture(agent)
        context.update(authoritative=False, freshness_state="STALE")
        cases.append(("T1-14-nonfresh-issuance-blocked", has(authority(service), "SERVICE_CONTEXT_NOT_FRESH")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
