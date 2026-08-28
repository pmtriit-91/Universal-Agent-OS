#!/usr/bin/env python3
"""B2 focused exact lookup and distinct-create capacity checks."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration import transactions as transaction_module
from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-27T05:00:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}
ORACLE = {"oracle_id": "b2", "kind": "tests", "reference": "tests/b2", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 27, 5, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=ORACLE)
    binding = {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}
    return service, binding


def state(agent: Path) -> dict[str, str]:
    roots = (agent / "project/orchestration", agent / "_runtime/orchestration")
    return {
        str(path.relative_to(agent)): hashlib.sha256(path.read_bytes()).hexdigest()
        for root in roots if root.exists()
        for path in root.rglob("*")
        if path.is_file() and path.name != "apply.lock"
    }


def issue(service: OrchestrationService, binding: dict, minute: int) -> dict:
    return service.lease("issue", [], binding=binding, holder_id=f"worker-{minute}", issued_at=f"2026-08-27T05:{minute:02d}:00Z", expires_at=f"2026-08-27T06:{minute:02d}:00Z")


def terminal(service: OrchestrationService, lease: dict, minute: int) -> dict:
    return service.lease("revoke", lease, generation=lease["generation"], revoked_at=f"2026-08-27T05:{minute:02d}:30Z")


def main() -> int:
    cases: list[tuple[str, bool]] = []
    cases.append(("B2-01-production-limit-parity", getattr(transaction_module, "LIVE_RECORD_LIMIT", None) == LIVE_RECORD_LIMIT == 256))
    transaction_module.LIVE_RECORD_LIMIT = 2

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        first = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        second = issue(service, binding, 2)["lease"]
        cases.append(("B2-02-two-live-records-admitted", len(list((agent / "project/orchestration/leases").glob("*.json"))) == 2))
        heartbeat = service.lease("heartbeat", second, generation=second["generation"], heartbeat_at="2026-08-27T05:03:00Z")
        cases.append(("B2-06-existing-exact-operation-at-limit", heartbeat.get("ok") is True))

        unrelated = agent / "project/orchestration/leases/lease-ffffffffffffffffffffffff.json"
        unrelated.write_text("{not-json}\n", encoding="utf-8")
        heartbeat = service.lease("heartbeat", heartbeat["lease"], generation=second["generation"], heartbeat_at="2026-08-27T05:04:00Z")
        cases.append(("B2-07-unrelated-corrupt-record-localized", heartbeat.get("ok") is True))
        unrelated.unlink()
        cases.append(("B2-08-missing-exact-record-rejected", has(service.lease("heartbeat", {**first, "lease_id": "lease-" + "e" * 24}, generation=1, heartbeat_at="2026-08-27T05:04:00Z"), "LEASE_NOT_ADMITTED")))

        legacy = agent / "project/orchestration/lease.json"
        plural = agent / f"project/orchestration/leases/{first['lease_id']}.json"
        legacy.write_bytes(plural.read_bytes())
        cases.append(("B2-09-duplicate-target-fails-closed", has(service.lease("revoke", first, generation=1, revoked_at="2026-08-27T05:05:00Z"), "LIVE_INVENTORY_CONFLICT")))
        legacy.unlink()
        second = terminal(service, heartbeat["lease"], 5)["lease"]
        before = state(agent)
        blocked = issue(service, binding, 6)
        cases.append(("B2-03-distinct-third-blocked", has(blocked, "LIVE_CAPACITY_EXHAUSTED")))
        cases.append(("B2-04-capacity-reject-zero-write", state(agent) == before))
        cases.append(("B2-05-capacity-payload-actionable", blocked.get("kind") == "lease" and blocked.get("live_count") == 2 and blocked.get("live_limit") == 2 and blocked.get("maintenance_action") == "retire-terminal-history" and second["status"] == "revoked"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transaction_module.LIVE_RECORD_LIMIT = 3
        service, binding = fixture(agent)
        first = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        second = terminal(service, issue(service, binding, 2)["lease"], 3)["lease"]
        third = issue(service, binding, 4)["lease"]
        service._transactions.live_record_limit = 2
        closed = terminal(service, third, 5)
        cases.append(("B2-10-valid-legacy-overage-exact-terminalizes", closed.get("ok") is True))
        before = state(agent)
        blocked = issue(service, binding, 6)
        cases.append(("B2-11-valid-legacy-overage-classified", has(blocked, "LEGACY_OVER_CAPACITY_RECOVERABLE") and has(blocked, "LIVE_CAPACITY_EXHAUSTED")))
        cases.append(("B2-12-valid-legacy-overage-reject-zero-write", state(agent) == before and all(item["status"] == "revoked" for item in (first, second, closed["lease"]))))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transaction_module.LIVE_RECORD_LIMIT = 2
        service, binding = fixture(agent)
        lease = issue(service, binding, 0)["lease"]
        first = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        first = service.attempt("transition", first, lease=lease, target="running", observed_at="2026-08-27T05:00:02Z")["attempt"]
        first = service.attempt("transition", first, lease=lease, target="failed", observed_at="2026-08-27T05:00:03Z", reason="bounded")["attempt"]
        second = service.attempt("retry", first, lease=lease, created_at="2026-08-27T05:00:04Z", evidence_tuple_sha256=SHA_B, reason="bounded retry")["attempt"]
        second = service.attempt("transition", second, lease=lease, target="running", observed_at="2026-08-27T05:00:05Z")["attempt"]
        second = service.attempt("transition", second, lease=lease, target="failed", observed_at="2026-08-27T05:00:06Z", reason="bounded")["attempt"]
        cases.append(("B2-13-attempt-terminal-operation-at-limit", second["status"] == "failed"))
        before = state(agent)
        blocked = service.attempt("retry", second, lease=lease, created_at="2026-08-27T05:00:07Z", evidence_tuple_sha256="d" * 64, reason="third")
        cases.append(("B2-14-third-attempt-blocked", has(blocked, "LIVE_CAPACITY_EXHAUSTED")))
        cases.append(("B2-15-third-attempt-zero-write", state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transaction_module.LIVE_RECORD_LIMIT = 2
        service, binding = fixture(agent)
        lease = issue(service, binding, 0)["lease"]
        attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        first = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")
        second = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "fail")
        cases.append(("B2-16-two-validations-admitted", first.get("ok") and second.get("ok")))
        duplicate = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")
        cases.append(("B2-17-exact-duplicate-at-limit-noop", duplicate.get("reason_codes") == ["ORCHESTRATION_STATE_UNCHANGED"]))
        before = state(agent)
        blocked = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "escalate")
        cases.append(("B2-18-third-validation-blocked", has(blocked, "LIVE_CAPACITY_EXHAUSTED")))
        cases.append(("B2-19-third-validation-zero-write", state(agent) == before))

        receipt = agent / f"project/orchestration/history/attempt/{attempt['attempt_id']}/retirement.json"
        receipt.parent.mkdir(parents=True)
        receipt.write_text("{}\n", encoding="utf-8")
        cases.append(("B2-20-invalid-exact-history-fails-locally", has(service.attempt("transition", attempt, lease=lease, target="running", observed_at="2026-08-27T05:00:02Z"), "HISTORY_BUNDLE_INVALID")))

    transaction_module.LIVE_RECORD_LIMIT = LIVE_RECORD_LIMIT
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
