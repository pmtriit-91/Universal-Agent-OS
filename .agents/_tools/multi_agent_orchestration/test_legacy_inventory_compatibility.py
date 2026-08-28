#!/usr/bin/env python3
"""B4c-b exact 256/257 compatibility and repair oracle."""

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

from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0 = "2026-08-27T05:00:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict]:
    snapshot = {
        "available": True,
        "project_id": "universal-agent-os",
        "binding_sha256": SHA_A,
        "genesis_revision": 2,
        "genesis_source_sha256": SHA_B,
    }
    task = {
        "id": "task_one",
        "title": "Bounded",
        "owner": "worker-one",
        "scope": ["src/example.py"],
        "base_commit": HEAD,
        "status": "active",
        "claimed_at": T0,
        "updated_at": T0,
        "evidence": [],
    }
    ledger = {
        "schema_version": 2,
        "project_id": "universal-agent-os",
        "tasks": [task],
        "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A},
    }
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    context = {
        "authoritative": True,
        "freshness_state": "FRESH",
        "git_head": HEAD,
        "task_ids": ["task_one"],
        "active_task_ledger_sha256": SHA_A,
        "capability_registry_sha256": SHA_B,
        "context_manifest_sha256": SHA_A,
    }
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 27, 5, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    result = service.evaluate_authority(
        {},
        {},
        {},
        task_id="task_one",
        current_commit=HEAD,
        capability_id="standard_feature",
        acceptance_oracle={"oracle_id": "b4cb", "kind": "tests", "reference": "tests/b4cb", "sha256": SHA_A},
    )
    binding = {
        **{field: result["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")},
        "authority_sha256": result["authority_sha256"],
    }
    return service, binding


def state(agent: Path) -> dict[str, str]:
    roots = (agent / "project/orchestration", agent / "_runtime/orchestration")
    return {
        str(path.relative_to(agent)): hashlib.sha256(path.read_bytes()).hexdigest()
        for root in roots
        if root.exists()
        for path in root.rglob("*")
        if path.is_file() and path.name != "apply.lock"
    }


def issue(service: OrchestrationService, binding: dict, suffix: int) -> dict:
    return service.lease(
        "issue",
        [],
        binding=binding,
        holder_id=f"worker-{suffix}",
        issued_at=T0,
        expires_at="2026-08-27T06:00:00Z",
    )


def revoke(service: OrchestrationService, lease: dict) -> dict:
    return service.lease(
        "revoke",
        lease,
        generation=lease["generation"],
        revoked_at="2026-08-27T05:00:30Z",
    )


def main() -> int:
    cases: list[tuple[str, bool]] = []
    observed: dict[str, object] = {}
    cases.append(("B4CB-01-production-limit-is-exactly-256", LIVE_RECORD_LIMIT == 256))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        terminal: list[dict] = []
        for index in range(LIVE_RECORD_LIMIT - 1):
            created = issue(service, binding, index)
            if not created.get("ok"):
                raise AssertionError(created)
            closed = revoke(service, created["lease"])
            if not closed.get("ok"):
                raise AssertionError(closed)
            terminal.append(closed["lease"])

        active = issue(service, binding, LIVE_RECORD_LIMIT - 1)["lease"]
        before_load = state(agent)
        inventory, error = service._transactions._record_inventory("lease", "lease_id")
        cases.append(("B4CB-02-legacy-256-loads-byte-unchanged", error is None and len(inventory) == 256 and state(agent) == before_load))
        progressed = service.lease(
            "heartbeat",
            active,
            generation=active["generation"],
            heartbeat_at="2026-08-27T05:00:10Z",
        )
        cases.append(("B4CB-03-exact-operation-works-at-256", progressed.get("ok") is True))
        active = revoke(service, progressed["lease"])["lease"]
        before_block = state(agent)
        blocked = issue(service, binding, 256)
        cases.append(
            (
                "B4CB-04-distinct-257-blocked-prewrite-with-action",
                has(blocked, "LIVE_CAPACITY_EXHAUSTED")
                and blocked.get("live_count") == 256
                and blocked.get("live_limit") == 256
                and blocked.get("maintenance_action") == "retire-terminal-history"
                and state(agent) == before_block,
            )
        )

        service._transactions.live_record_limit = LIVE_RECORD_LIMIT + 1
        overflow = issue(service, binding, 257)["lease"]
        service._transactions.live_record_limit = LIVE_RECORD_LIMIT
        progressed = service.lease(
            "heartbeat",
            overflow,
            generation=overflow["generation"],
            heartbeat_at="2026-08-27T05:00:10Z",
        )
        cases.append(("B4CB-05-safe-exact-operation-works-at-legacy-257", progressed.get("ok") is True))
        overflow = revoke(service, progressed["lease"])["lease"]
        before_overflow_block = state(agent)
        blocked = issue(service, binding, 258)
        observed["legacy_257_blocked"] = blocked
        cases.append(
            (
                "B4CB-06-valid-legacy-257-is-recoverable-and-prewrite-blocked",
                blocked.get("reason_codes") == ["LEGACY_OVER_CAPACITY_RECOVERABLE", "LIVE_CAPACITY_EXHAUSTED"]
                and blocked.get("live_count") == 257
                and state(agent) == before_overflow_block,
            )
        )

        retired_id = terminal[0]["lease_id"]
        planned = service.plan_retirement("lease", retired_id)
        retired = service.apply_retirement(planned["plan"], True) if planned.get("ok") else planned
        live_paths = list((agent / "project/orchestration/leases").glob("*.json"))
        history = agent / f"project/orchestration/history/lease/{retired_id}"
        cases.append(
            (
                "B4CB-07-explicit-retirement-repairs-257-to-256-with-history",
                retired.get("ok") is True
                and len(live_paths) == 256
                and history.is_dir()
                and {path.name for path in history.iterdir()} == {"record.json", "admissions", "retirement.json"},
            )
        )

        service._transactions.live_record_limit = LIVE_RECORD_LIMIT + 1
        replacement = revoke(service, issue(service, binding, 259)["lease"])["lease"]
        service._transactions.live_record_limit = LIVE_RECORD_LIMIT
        target = agent / f"project/orchestration/leases/{replacement['lease_id']}.json"
        tampered = json.loads(target.read_text(encoding="utf-8"))
        tampered["holder_id"] = "tampered-holder"
        target.write_text(json.dumps(tampered, sort_keys=True, indent=2) + "\n", encoding="utf-8")
        before_conflict = state(agent)
        conflict = issue(service, binding, 260)
        cases.append(
            (
                "B4CB-08-tampered-legacy-257-fails-closed-with-exact-code",
                conflict.get("reason_codes") == ["LEGACY_INVENTORY_CONFLICT"]
                and state(agent) == before_conflict
                and history.is_dir(),
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed, "observed": observed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
