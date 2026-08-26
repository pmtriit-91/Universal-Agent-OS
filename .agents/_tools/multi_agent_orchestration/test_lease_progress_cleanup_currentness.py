"""T2a lease progress-vs-cleanup currentness matrix."""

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
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-26T03:00:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 26, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    return service, ledger, context


def authority(service: OrchestrationService) -> dict:
    oracle = {"oracle_id": "t2a", "kind": "tests", "reference": "tests/t2a", "sha256": SHA_A}
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def issue(service: OrchestrationService) -> dict:
    return service.lease("issue", [], binding=authority(service), holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")


def stale(ledger: dict, context: dict) -> None:
    ledger["tasks"] = []
    context["task_ids"] = []


def certificates(agent: Path, lease_id: str) -> list[dict]:
    paths = sorted((agent / f"project/orchestration/admissions/lease/{lease_id}").glob("*.json"))
    return [json.loads(path.read_text()) for path in paths]


def main() -> int:
    cases: list[tuple[str, bool]] = []
    progress = (
        ("heartbeat", {"generation": 1, "heartbeat_at": "2026-08-26T03:10:00Z"}),
        ("renew", {"generation": 1, "renewed_at": "2026-08-26T03:10:00Z", "new_expires_at": "2026-08-26T05:00:00Z"}),
    )
    for operation, request in progress:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            lease = issue(service)["lease"]
            stale(ledger, context)
            result = service.lease(operation, lease, **request)
            cases.append((f"T2a-{operation}-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE") and service._transactions.admitted_record("lease", lease).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        expired = service.lease("expire", issue(service)["lease"], observed_at="2026-08-26T04:00:00Z")["lease"]
        stale(ledger, context)
        result = service.lease("reclaim", expired, holder_id="worker-two", issued_at="2026-08-26T04:01:00Z", expires_at="2026-08-26T05:00:00Z")
        cases.append(("T2a-reclaim-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE") and service._transactions.admitted_record("lease", expired).get("ok") is True))

    for operation, request in progress:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _, _ = fixture(agent)
            result = service.lease(operation, issue(service)["lease"], **request)
            cases.append((f"T2a-{operation}-current-admitted", result.get("ok") is True and service._transactions.admitted_record("lease", result["lease"]).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        expired = service.lease("expire", issue(service)["lease"], observed_at="2026-08-26T04:00:00Z")["lease"]
        result = service.lease("reclaim", expired, holder_id="worker-two", issued_at="2026-08-26T04:01:00Z", expires_at="2026-08-26T05:00:00Z")
        cases.append(("T2a-reclaim-current-admitted", result.get("ok") is True and result["lease"]["generation"] == 2))

    cleanup = (
        ("expire", {"observed_at": "2026-08-26T04:00:00Z"}, "expired"),
        ("revoke", {"generation": 1, "revoked_at": "2026-08-26T03:10:00Z"}, "revoked"),
    )
    for operation, request, status in cleanup:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            lease = issue(service)["lease"]
            issued_context = certificates(agent, lease["lease_id"])[0]["context_authority_sha256"]
            stale(ledger, context)
            result = service.lease(operation, lease, **request)
            lineage = certificates(agent, lease["lease_id"])
            cases.append((f"T2a-{operation}-stale-exact-cleanup", result.get("ok") is True and result["lease"]["status"] == status))
            cases.append((f"T2a-{operation}-inherits-admitted-context", len(lineage) == 2 and lineage[-1]["context_authority_sha256"] == issued_context))

    for label, mutate in (
        ("forged", lambda lease: lease.update(lease_id="lease-" + "f" * 24)),
        ("tampered", lambda lease: lease.update(holder_id="intruder")),
        ("cross-project", lambda lease: lease.update(project_id="other-project")),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            lease = dict(issue(service)["lease"])
            mutate(lease)
            stale(ledger, context)
            result = service.lease("expire", lease, observed_at="2026-08-26T04:00:00Z")
            cases.append((f"T2a-{label}-cleanup-rejected", has(result, "LEASE_NOT_ADMITTED") or has(result, "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        lease = issue(service)["lease"]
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
        result = service.lease("heartbeat", lease, generation=1, heartbeat_at="2026-08-26T03:10:00Z")
        cases.append(("T2a-progress-holds-context-through-commit", result.get("ok") is True and observed["busy"]))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
