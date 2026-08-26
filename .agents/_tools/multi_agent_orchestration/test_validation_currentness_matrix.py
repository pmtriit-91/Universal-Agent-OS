"""T2c canonical validation pass versus stale-safe negative dispositions."""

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

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "e" * 64
HEAD = "c" * 40
T0 = "2026-08-26T03:00:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 16, "max_source_test_lines": 340, "max_paths": 4}
ORACLE = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}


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
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=ORACLE)
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def lineage(service: OrchestrationService) -> tuple[dict, dict]:
    active_lease = service.lease("issue", [], binding=authority(service), holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]
    attempt = service.attempt("create", active_lease, budget=BUDGET, created_at="2026-08-26T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    return active_lease, attempt


def validate(service: OrchestrationService, attempt: dict, disposition: str, evidence: list[dict] | None = None) -> dict:
    return service.validate(attempt, ORACLE, EVIDENCE if evidence is None else evidence, PRODUCER, VALIDATOR, "independent", disposition)


def stale(ledger: dict, context: dict) -> None:
    ledger["tasks"] = []
    context["task_ids"] = []


def certificates(agent: Path, validation_id: str) -> list[dict]:
    paths = sorted((agent / f"project/orchestration/admissions/validation/{validation_id}").glob("*.json"))
    return [json.loads(path.read_text()) for path in paths]


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        _, attempt = lineage(service)
        stale(ledger, context)
        result = validate(service, attempt, "pass")
        cases.append(("T2c-pass-stale-before-lineage-blocked", has(result, "SERVICE_AUTHORITY_STALE") and not list((agent / "project/orchestration/validations").glob("*.json"))))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, ledger, context = fixture(agent)
        _, attempt = lineage(service)
        original = service._transactions.admitted_lease_for_attempt

        def raced(value: object) -> dict:
            result = original(value)
            stale(ledger, context)
            return result

        service._transactions.admitted_lease_for_attempt = raced
        result = validate(service, attempt, "pass")
        cases.append(("T2c-pass-context-change-after-lineage-blocked", has(result, "SERVICE_AUTHORITY_STALE") and not list((agent / "project/orchestration/validations").glob("*.json"))))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        active_lease, attempt = lineage(service)
        result = validate(service, attempt, "pass")
        record = result.get("validation", {})
        certs = certificates(agent, record.get("validation_id", ""))
        cases.append(("T2c-pass-current-admitted", result.get("ok") is True and service._transactions.admitted_record("validation", record).get("ok") is True))
        cases.append(("T2c-pass-certificate-binds-current-snapshot", len(certs) == 1 and certs[0]["context_authority_sha256"] == active_lease["authority_sha256"]))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        _, attempt = lineage(service)
        memory = ContextMemoryService(agent)
        observed = {"busy": False}
        original = service._transactions.construct_validation

        def witnessed(*args: object, **kwargs: object) -> dict:
            try:
                reverse = memory.acquire_lock()
            except TransactionLockError:
                observed["busy"] = True
            else:
                memory.release_lock(reverse)
            return original(*args, **kwargs)

        service._transactions.construct_validation = witnessed
        result = validate(service, attempt, "pass")
        cases.append(("T2c-pass-holds-context-through-commit", result.get("ok") is True and observed["busy"]))

    for disposition in ("fail", "escalate"):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            _, attempt = lineage(service)
            attempt_context = service._transactions.admission_context("attempt", f"attempts/{attempt['attempt_id']}.json", attempt)["context_authority_sha256"]
            stale(ledger, context)
            result = validate(service, attempt, disposition)
            record = result.get("validation", {})
            certs = certificates(agent, record.get("validation_id", ""))
            cases.append((f"T2c-{disposition}-stale-exact-cleanup", result.get("ok") is True and record.get("disposition") == disposition))
            cases.append((f"T2c-{disposition}-inherits-attempt-context", len(certs) == 1 and certs[0]["context_authority_sha256"] == attempt_context))

    for label, mutate in (
        ("forged", lambda attempt: attempt.update(attempt_id="attempt-" + "f" * 24)),
        ("tampered", lambda attempt: attempt.update(evidence_tuple_sha256=SHA_C)),
        ("cross-project", lambda attempt: attempt.update(project_id="other-project")),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, ledger, context = fixture(agent)
            _, attempt = lineage(service)
            attempt = dict(attempt)
            mutate(attempt)
            stale(ledger, context)
            cases.append((f"T2c-{label}-cleanup-rejected", not validate(service, attempt, "fail").get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        _, attempt = lineage(service)
        conflict = {**EVIDENCE[0], "evidence_id": "run-two", "sha256": SHA_C}
        result = validate(service, attempt, "pass", [EVIDENCE[0], conflict])
        cases.append(("T2c-conflicted-pass-never-admitted", has(result, "VALIDATION_CONFLICT_UNRESOLVED") and not list((agent / "project/orchestration/validations").glob("*.json"))))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, _ = fixture(agent)
        active_lease, attempt = lineage(service)
        refs = [{"reference": "artifacts/run.json", "sha256": SHA_B}]
        running = service.attempt("transition", attempt, lease=active_lease, target="running", observed_at="2026-08-26T03:00:02Z", evidence_refs=refs)["attempt"]
        succeeded = service.attempt("transition", running, lease=active_lease, target="succeeded", observed_at="2026-08-26T03:00:03Z")["attempt"]
        negative = [validate(service, succeeded, disposition)["validation"] for disposition in ("fail", "escalate")]
        cases.append(("T2c-negative-dispositions-never-complete", all(has(service.completion_eligibility(succeeded, item, active_lease), "COMPLETION_VALIDATION_NOT_PASS") for item in negative)))

    with TemporaryDirectory() as temporary:
        service, _, _ = fixture(Path(temporary) / ".agents")
        _, attempt = lineage(service)
        cases.append(("T2c-unknown-disposition-fails-closed", has(validate(service, attempt, "unknown"), "VALIDATION_OPERATION_CLASSIFICATION_REQUIRED")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
