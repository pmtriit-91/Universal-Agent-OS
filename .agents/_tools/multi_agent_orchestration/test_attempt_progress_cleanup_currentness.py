"""T2b attempt progress-vs-cleanup currentness matrix."""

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
BUDGET = {"max_seconds": 60, "max_cases": 20, "max_source_test_lines": 500, "max_paths": 4}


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
    oracle = {"oracle_id": "t2b", "kind": "tests", "reference": "tests/t2b", "sha256": SHA_A}
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def lease(service: OrchestrationService) -> dict:
    return service.lease("issue", [], binding=authority(service), holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]


def create(service: OrchestrationService, active_lease: dict) -> dict:
    return service.attempt("create", active_lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]


def transition(service: OrchestrationService, attempt: dict, active_lease: dict, target: str, at: str, reason: str | None = None) -> dict:
    request = {"lease": active_lease, "target": target, "observed_at": at}
    if reason is not None:
        request["reason"] = reason
    return service.attempt("transition", attempt, **request)["attempt"]


def running(service: OrchestrationService, active_lease: dict) -> dict:
    return transition(service, create(service, active_lease), active_lease, "running", "2026-08-26T03:00:02Z")


def stale(ledger: dict, context: dict) -> None:
    ledger["tasks"] = []
    context["task_ids"] = []


def attempt_certificates(agent: Path, attempt_id: str) -> list[dict]:
    paths = sorted((agent / f"project/orchestration/admissions/attempt/{attempt_id}").glob("*.json"))
    return [json.loads(path.read_text()) for path in paths]


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        active_lease = lease(service)
        stale(ledger, context)
        result = service.attempt("create", active_lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)
        cases.append(("T2b-create-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE")))

    for target in ("running", "blocked", "succeeded"):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            active_lease = lease(service)
            attempt = create(service, active_lease) if target == "running" else running(service, active_lease)
            stale(ledger, context)
            result = service.attempt("transition", attempt, lease=active_lease, target=target, observed_at="2026-08-26T03:00:03Z")
            cases.append((f"T2b-{target}-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE") and service._transactions.admitted_record("attempt", attempt).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        active_lease = lease(service)
        failed = transition(service, running(service, active_lease), active_lease, "failed", "2026-08-26T03:00:03Z", "focused failure")
        stale(ledger, context)
        result = service.attempt("retry", failed, lease=active_lease, created_at="2026-08-26T03:00:04Z", evidence_tuple_sha256=SHA_B, reason="new evidence")
        cases.append(("T2b-retry-stale-blocked", has(result, "SERVICE_AUTHORITY_STALE")))

    for label in ("create", "running", "blocked", "succeeded", "retry"):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _, _ = fixture(agent)
            active_lease = lease(service)
            if label == "create":
                result = {"ok": True, "attempt": create(service, active_lease)}
            elif label == "running":
                result = {"ok": True, "attempt": running(service, active_lease)}
            elif label in {"blocked", "succeeded"}:
                result = service.attempt("transition", running(service, active_lease), lease=active_lease, target=label, observed_at="2026-08-26T03:00:03Z")
            else:
                failed = transition(service, running(service, active_lease), active_lease, "failed", "2026-08-26T03:00:03Z", "focused failure")
                result = service.attempt("retry", failed, lease=active_lease, created_at="2026-08-26T03:00:04Z", evidence_tuple_sha256=SHA_B, reason="new evidence")
            cases.append((f"T2b-{label}-current-admitted", result.get("ok") is True and service._transactions.admitted_record("attempt", result["attempt"]).get("ok") is True))

    cleanup = (
        ("transition", {"target": "failed", "observed_at": "2026-08-26T03:02:00Z", "reason": "stale cleanup"}, "failed"),
        ("cancel", {"cancelled_at": "2026-08-26T03:02:00Z", "reason": "stale cleanup"}, "cancelled"),
        ("timeout", {"observed_at": "2026-08-26T03:02:00Z"}, "failed"),
    )
    for operation, request, status in cleanup:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            active_lease = lease(service)
            attempt = running(service, active_lease)
            initial_context = attempt_certificates(agent, attempt["attempt_id"])[-1]["context_authority_sha256"]
            stale(ledger, context)
            result = service.attempt(operation, attempt, lease=active_lease, **request)
            cases.append((f"T2b-{operation}-stale-exact-cleanup", result.get("ok") is True and result["attempt"]["status"] == status))
            if operation == "transition":
                lineage = attempt_certificates(agent, attempt["attempt_id"])
                cases.append(("T2b-cleanup-inherits-admitted-context", lineage[-1]["context_authority_sha256"] == initial_context))

    for label, mutate in (
        ("forged", lambda attempt: attempt.update(attempt_id="attempt-" + "f" * 24)),
        ("tampered", lambda attempt: attempt.update(evidence_tuple_sha256=SHA_B)),
        ("cross-project", lambda attempt: attempt.update(project_id="other-project")),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            active_lease = lease(service)
            attempt = dict(running(service, active_lease))
            mutate(attempt)
            stale(ledger, context)
            result = service.attempt("cancel", attempt, lease=active_lease, cancelled_at="2026-08-26T03:02:00Z", reason="cleanup")
            cases.append((f"T2b-{label}-cleanup-rejected", not result.get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        active_lease = lease(service)
        attempt = create(service, active_lease)
        stale(ledger, context)
        usage = service.attempt("usage", attempt, lease=active_lease, usage={"seconds": 0, "cases": 0, "source_test_lines": 0, "paths": 1})
        policy = service.attempt("retry-policy", attempt, lease=active_lease)
        cases.append(("T2b-read-only-operations-remain-stale-safe", usage.get("ok") is True and policy.get("ok") is True and policy["policy"]["automatic_retry"] is False))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        active_lease = lease(service)
        memory = ContextMemoryService(agent)
        observed = {"busy": False}
        original = service._transactions.mutate_attempt

        def witnessed(*args: object, **kwargs: object) -> dict:
            try:
                reverse = memory.acquire_lock()
            except TransactionLockError:
                observed["busy"] = True
            else:
                memory.release_lock(reverse)
            return original(*args, **kwargs)

        service._transactions.mutate_attempt = witnessed
        result = service.attempt("create", active_lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)
        cases.append(("T2b-progress-holds-context-through-commit", result.get("ok") is True and observed["busy"]))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
