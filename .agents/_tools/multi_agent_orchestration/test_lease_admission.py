#!/usr/bin/env python3
"""Canonical state-owned and race-safe lease admission checks."""

from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.service import OrchestrationService

SHA = "a" * 64
COMMIT = "b" * 40
T0, T1, T2, T3, T4 = "2026-08-25T04:00:00Z", "2026-08-25T04:01:00Z", "2026-08-25T04:02:00Z", "2026-08-25T04:03:00Z", "2026-08-25T04:04:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def configured(agent: Path) -> tuple[OrchestrationService, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA, "genesis_revision": 2, "genesis_source_sha256": SHA}
    task = {"id": "task_one", "title": "Bounded lease task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": COMMIT, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    oracle = {"oracle_id": "b1", "kind": "tests", "reference": "tests/b1", "sha256": SHA}
    service = OrchestrationService(agent, lambda: COMMIT, lambda: datetime(2026, 8, 25, 4, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=oracle)
    binding = {**{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
    return service, binding


def issue(service: OrchestrationService, binding: dict, holder: str = "worker-one", start: str = T0, end: str = T2, existing=None) -> dict:
    return service.lease("issue", [] if existing is None else existing, binding=binding, holder_id=holder, issued_at=start, expires_at=end)


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = configured(agent)
        first = issue(service, binding, existing=[{"caller": "cannot nominate canonical state"}])
        lease_path = agent / f"project/orchestration/leases/{first['lease']['lease_id']}.json"
        cases.append(("C01-caller-existing-ignored-and-admission-persisted", first.get("ok") and lease_path.is_file() and json.loads(lease_path.read_text()) == first["lease"]))
        cases.append(("C02-duplicate-active-lease-rejected", has(issue(service, binding, holder="worker-two"), "LEASE_ACTIVE_OVERLAP")))
        expired = service.lease("expire", first["lease"], observed_at=T2)
        second = issue(service, binding, holder="worker-two", start=T3, end=T4)
        cases.append(("C03-expired-generation-advances", expired.get("lease", {}).get("status") == "expired" and second.get("lease", {}).get("generation") == 2))
        receipts = list((agent / "_runtime/orchestration/transactions").glob("*/receipt.json"))
        cases.append(("C04-admission-and-transition-journaled", len(receipts) == 3 and all(json.loads(path.read_text()).get("status") == "applied" for path in receipts)))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = configured(agent)
        first = issue(service, binding)
        revoked = service.lease("revoke", first["lease"], generation=1, revoked_at=T1)
        second = issue(service, binding, holder="worker-two", start=T2, end=T4)
        cases.append(("C05-revoked-generation-advances", revoked.get("lease", {}).get("status") == "revoked" and second.get("lease", {}).get("generation") == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = configured(agent)
        first = issue(service, binding, end=T1)
        expired = service.lease("expire", first["lease"], observed_at=T1)["lease"]
        reclaimed = service.lease("reclaim", expired, holder_id="worker-two", issued_at=T2, expires_at=T4)
        cases.append(("C06-canonical-reclaim-generation-advances", reclaimed.get("ok") and reclaimed["lease"]["generation"] == 2 and reclaimed["lease"]["holder_id"] == "worker-two"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        pairs = [configured(agent), configured(agent)]
        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(lambda pair: issue(pair[0], pair[1]), pairs))
        accepted = [result for result in results if result.get("ok")]
        blocked = [result for result in results if any(has(result, code) for code in ("LEASE_ACTIVE_OVERLAP", "SERVICE_CONTEXT_LOCK_BUSY", "TRANSACTION_LOCK_BUSY"))]
        persisted = list((agent / "project/orchestration/leases").glob("*.json"))
        cases.append(("C07-concurrent-same-task-has-single-winner", len(accepted) == 1 and len(blocked) == 1 and len(persisted) == 1))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = configured(agent)
        leases = agent / "project/orchestration/leases"
        leases.mkdir(parents=True)
        corrupt_lease_id = "lease-" + "f" * 24
        (leases / f"{corrupt_lease_id}.json").write_text(json.dumps({"lease_id": corrupt_lease_id}) + "\n", encoding="utf-8")
        result = issue(service, binding)
        cases.append(("C08-corrupt-canonical-state-fails-closed", has(result, "LEASE_ADMISSION_STATE_INVALID") and len(list(leases.glob("*.json"))) == 1))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
