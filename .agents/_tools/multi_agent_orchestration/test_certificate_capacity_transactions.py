#!/usr/bin/env python3
"""A2 focused under-lock certificate capacity and guarded no-op checks."""

from __future__ import annotations

import hashlib
import inspect
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration import transactions as transaction_module
from multi_agent_orchestration.contracts import ADMISSION_PHYSICAL_LIMIT, ADMISSION_PROGRESS_LIMIT, document_bytes
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-27T03:00:00Z"
BUDGET = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 500, "max_paths": 4}
ORACLE = {"oracle_id": "a2", "kind": "tests", "reference": "tests/a2", "sha256": SHA_A}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD, "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A, "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 27, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    return service, ledger, context


def authority(service: OrchestrationService) -> dict:
    result = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=ORACLE)
    return {**{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": result["authority_sha256"]}


def issue(service: OrchestrationService) -> dict:
    return service.lease("issue", [], binding=authority(service), holder_id="worker-one", issued_at=T0, expires_at="2026-08-27T04:00:00Z")["lease"]


def set_limits(progress: int, physical: int) -> None:
    transaction_module.ADMISSION_PROGRESS_LIMIT = progress
    transaction_module.ADMISSION_PHYSICAL_LIMIT = physical


def snapshot(agent: Path) -> dict[str, str]:
    roots = (agent / "project/orchestration", agent / "_runtime/orchestration/transactions")
    return {str(path.relative_to(agent)): hashlib.sha256(path.read_bytes()).hexdigest() for root in roots if root.exists() for path in root.rglob("*") if path.is_file()}


def certificates(agent: Path, kind: str, record_id: str) -> list[dict]:
    directory = agent / f"project/orchestration/admissions/{kind}/{record_id}"
    return sorted((json.loads(path.read_text()) for path in directory.glob("*.json")), key=lambda item: item["admission_sequence"])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    cases.append(("A2-01-runtime-contract-parity", transaction_module.ADMISSION_PROGRESS_LIMIT == ADMISSION_PROGRESS_LIMIT and transaction_module.ADMISSION_PHYSICAL_LIMIT == ADMISSION_PHYSICAL_LIMIT))
    cases.append(("A2-02-operation-class-private", "operation_class" not in inspect.signature(transaction_module.OrchestrationTransactions._prepare_certificate).parameters))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        active = service.lease("heartbeat", active, generation=1, heartbeat_at="2026-08-27T03:10:00Z")["lease"]
        before = snapshot(agent)
        blocked = service.lease("renew", active, generation=1, renewed_at="2026-08-27T03:20:00Z", new_expires_at="2026-08-27T05:00:00Z")
        cases.append(("A2-03-progress-blocked-at-limit", has(blocked, "ADMISSION_PROGRESS_CAPACITY_EXHAUSTED")))
        cases.append(("A2-04-progress-reject-zero-write", snapshot(agent) == before and len(certificates(agent, "lease", active["lease_id"])) == 2))
        terminal = service.lease("expire", active, observed_at="2026-08-27T04:00:00Z")
        lineage = certificates(agent, "lease", active["lease_id"])
        cases.append(("A2-05-terminal-uses-reserve", terminal.get("ok") is True and terminal["lease"]["status"] == "expired"))
        cases.append(("A2-06-terminal-is-exact-physical-limit", len(lineage) == 3 and lineage[-1]["admission_sequence"] == 3))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(4, 5)
        service, _, _ = fixture(agent)
        active = issue(service)
        for minute in (10, 20, 30):
            active = service.lease("heartbeat", active, generation=1, heartbeat_at=f"2026-08-27T03:{minute:02d}:00Z")["lease"]
        set_limits(3, 4)
        before = snapshot(agent)
        blocked = service.lease("expire", active, observed_at="2026-08-27T04:00:00Z")
        cases.append(("A2-07-terminal-blocked-at-physical-limit", has(blocked, "ADMISSION_TERMINAL_RESERVE_EXHAUSTED")))
        cases.append(("A2-08-terminal-reject-zero-write", snapshot(agent) == before and len(certificates(agent, "lease", active["lease_id"])) == 4))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        attempt = service.attempt("create", active, budget=BUDGET, created_at="2026-08-27T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        attempt = service.attempt("transition", attempt, lease=active, target="running", observed_at="2026-08-27T03:00:02Z")["attempt"]
        result = service.attempt("transition", attempt, lease=active, target="succeeded", observed_at="2026-08-27T03:00:03Z")
        lineage = certificates(agent, "attempt", attempt["attempt_id"])
        cases.append(("A2-09-succeeded-is-terminal-capacity", result.get("ok") is True and len(lineage) == 3 and lineage[-1]["admission_sequence"] == 3))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, ledger, context = fixture(agent)
        active = issue(service)
        target = f"leases/{active['lease_id']}.json"
        plan = service.plan_state(target, active, SHA_A)["plan"]
        before = snapshot(agent)
        unchanged = service.apply_state(plan, True, SHA_A)
        cases.append(("A2-10-same-byte-deterministic-no-op", unchanged == {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}))
        cases.append(("A2-11-same-byte-zero-membership-write", snapshot(agent) == before))
        plan = service.plan_state(target, active, SHA_A)["plan"]
        ledger["tasks"], context["task_ids"] = [], []
        cases.append(("A2-12-no-op-preserves-context-guard", has(service.apply_state(plan, True, SHA_A), "SERVICE_AUTHORITY_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        target = agent / f"project/orchestration/leases/{active['lease_id']}.json"
        lineage = certificates(agent, "lease", active["lease_id"])
        invalid = service._transactions._prepare_certificate("replace-orchestration-json", "lease", f"leases/{active['lease_id']}.json", active, target.read_bytes(), "1" * 24, "2" * 24, "invalid")
        cases.append(("A2-13-no-op-preserves-admission-input-guard", has(invalid, "ADMISSION_INPUT_INVALID")))
        changed = {**active, "status": "released"}
        changed["content_sha256"] = hashlib.sha256(json.dumps({key: value for key, value in changed.items() if key != "content_sha256"}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        before = snapshot(agent)
        unknown = service._transactions._prepare_certificate("canonical-lease-release", "lease", f"leases/{active['lease_id']}.json", changed, target.read_bytes(), "1" * 24, "2" * 24, lineage[-1]["context_authority_sha256"])
        cases.append(("A2-14-unknown-class-fails-closed", has(unknown, "ADMISSION_OPERATION_CLASS_REQUIRED")))
        cases.append(("A2-15-unknown-class-zero-write", snapshot(agent) == before))

    set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
