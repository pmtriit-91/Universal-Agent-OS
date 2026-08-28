#!/usr/bin/env python3
"""B5b1 thin-adapter retirement and recovery parity oracle."""

from __future__ import annotations

import json
import os
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import agent_os_cli as cli
import agent_os_mcp_server as mcp
from multi_agent_orchestration import retirement as retirement_module
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.test_live_inventory import has, state

HEAD, SHA_A, SHA_B = "c" * 40, "a" * 64, "b" * 64
NOW = datetime(2026, 8, 28, 7, 0, tzinfo=timezone.utc)
T0 = "2026-08-28T07:00:00Z"
ORACLE = {"oracle_id": "b5b1", "kind": "tests", "reference": "tests/b5b1", "sha256": SHA_A}


class FixedSecrets:
    @staticmethod
    def token_hex(_length: int) -> str:
        return "d" * 24


def canonical_inputs(_service: OrchestrationService) -> tuple[dict, dict, dict, dict]:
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
    return snapshot, ledger, registry, context


def service(agent: Path) -> OrchestrationService:
    return OrchestrationService(agent, lambda: HEAD, lambda: NOW)


def seed_terminal(agent: Path) -> dict:
    agent.joinpath("project/orchestration").mkdir(parents=True)
    direct = service(agent)
    authority = direct.evaluate_authority(
        {},
        {},
        {},
        task_id="task_one",
        current_commit=HEAD,
        capability_id="standard_feature",
        acceptance_oracle=ORACLE,
    )
    binding = {
        **{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")},
        "authority_sha256": authority["authority_sha256"],
    }
    lease = direct.lease(
        "issue",
        [],
        binding=binding,
        holder_id="worker-one",
        issued_at=T0,
        expires_at="2026-08-28T08:00:00Z",
    )["lease"]
    return direct.lease("revoke", lease, generation=1, revoked_at="2026-08-28T07:01:00Z")["lease"]


def call(route: str, action: str, envelope: dict, agent: Path, *, confirm: bool = False) -> dict[str, Any]:
    if route == "cli":
        return cli.orchestration_dispatch(action, envelope, confirm=confirm, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
    if route == "mcp":
        return mcp.orchestration_call(action, envelope, confirm=confirm, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
    direct = service(agent)
    if action == "plan" and envelope["operation"] == "retirement":
        return direct.plan_retirement(envelope["kind"], envelope["record_id"], envelope.get("expiry_seconds", 900), envelope.get("closure_proof"))
    if action == "apply" and envelope["operation"] == "retirement":
        return direct.apply_retirement(envelope["plan"], confirm)
    if action == "plan" and envelope["operation"] == "retirement-recovery":
        return direct.plan_retirement_recovery(envelope["transaction_id"])
    return direct.apply_retirement_recovery(envelope["plan"], confirm)


def interrupted(agent: Path) -> str:
    lease = seed_terminal(agent)
    direct = service(agent)
    plan = direct.plan_retirement("lease", lease["lease_id"])["plan"]
    assert has(direct.apply_retirement(plan, True, test_fail_stage="before-publish"), "RETIREMENT_APPLY_INTERRUPTED")
    return next((agent / "_runtime/orchestration/transactions").iterdir()).name


def main() -> int:
    cases: list[tuple[str, bool]] = []
    original_inputs = OrchestrationService._canonical_authority_inputs
    original_secrets = retirement_module.secrets
    OrchestrationService._canonical_authority_inputs = canonical_inputs
    retirement_module.secrets = FixedSecrets
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    try:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            lease = seed_terminal(agent)
            envelope = {"operation": "retirement", "kind": "lease", "record_id": lease["lease_id"]}
            before = state(agent)
            plans = [call(route, "plan", envelope, agent) for route in ("direct", "cli", "mcp")]
            cases.append(("B5B1-01-retirement-plan-direct-cli-mcp-parity", plans[0] == plans[1] == plans[2] and plans[0].get("ok") is True))
            cases.append(("B5B1-02-retirement-plan-is-read-only", state(agent) == before))
            plan = plans[0]["plan"]
            apply_envelope = {"operation": "retirement", "plan": plan}
            denied = [call(route, "apply", apply_envelope, agent) for route in ("direct", "cli", "mcp")]
            cases.append(("B5B1-03-retirement-confirmation-parity", denied[0] == denied[1] == denied[2] and has(denied[0], "WRITE_CONFIRMATION_REQUIRED") and state(agent) == before))
            invalid = {**envelope, "confirm": True}
            cases.append(("B5B1-04-payload-cannot-smuggle-confirmation", has(call("cli", "plan", invalid, agent), "ORCHESTRATION_ADAPTER_INPUT_INVALID") and has(call("mcp", "plan", invalid, agent), "ORCHESTRATION_ADAPTER_INPUT_INVALID")))

        with TemporaryDirectory() as temporary:
            base = Path(temporary) / "base/.agents"
            lease = seed_terminal(base)
            applied: list[dict] = []
            snapshots: list[dict[str, str]] = []
            for route in ("direct", "cli", "mcp"):
                agent = Path(temporary) / route / ".agents"
                shutil.copytree(base, agent)
                plan = service(agent).plan_retirement("lease", lease["lease_id"])["plan"]
                applied.append(call(route, "apply", {"operation": "retirement", "plan": plan}, agent, confirm=True))
                snapshots.append(state(agent))
            cases.append(("B5B1-05-confirmed-retirement-result-parity", applied[0] == applied[1] == applied[2] and applied[0].get("ok") is True))
            cases.append(("B5B1-06-confirmed-retirement-state-parity", snapshots[0] == snapshots[1] == snapshots[2]))

        with TemporaryDirectory() as temporary:
            base = Path(temporary) / "base/.agents"
            transaction_id = interrupted(base)
            recovery_plans: list[dict] = []
            denied_recovery: list[dict] = []
            recovered: list[dict] = []
            recovery_states: list[dict[str, str]] = []
            for route in ("direct", "cli", "mcp"):
                agent = Path(temporary) / route / ".agents"
                shutil.copytree(base, agent)
                envelope = {"operation": "retirement-recovery", "transaction_id": transaction_id}
                planned = call(route, "plan", envelope, agent)
                recovery_plans.append(planned)
                apply_envelope = {"operation": "retirement-recovery", "plan": planned.get("plan", {})}
                denied_recovery.append(call(route, "apply", apply_envelope, agent))
                recovered.append(call(route, "apply", apply_envelope, agent, confirm=True))
                recovery_states.append(state(agent))
            cases.append(("B5B1-07-retirement-recovery-plan-parity", recovery_plans[0] == recovery_plans[1] == recovery_plans[2] and recovery_plans[0].get("ok") is True))
            cases.append(("B5B1-08-retirement-recovery-confirmation-parity", denied_recovery[0] == denied_recovery[1] == denied_recovery[2] and has(denied_recovery[0], "WRITE_CONFIRMATION_REQUIRED")))
            cases.append(("B5B1-09-confirmed-recovery-result-parity", recovered[0] == recovered[1] == recovered[2] and recovered[0].get("ok") is True))
            cases.append(("B5B1-10-confirmed-recovery-state-parity", recovery_states[0] == recovery_states[1] == recovery_states[2]))
        orphan_envelope = {"operation": "recover-orphans", "leases": [], "attempts": [], "observed_at": T0}
        cases.append(("B5B1-11-recover-orphans-not-invented-as-public-adapter", call("cli", "read", orphan_envelope, Path(".")) == call("mcp", "read", orphan_envelope, Path(".")) and has(call("cli", "read", orphan_envelope, Path(".")), "ORCHESTRATION_ADAPTER_INPUT_INVALID")))
        tools = {entry["name"]: entry for entry in mcp.TOOLS}
        cases.append(("B5B1-12-mcp-plan-apply-describe-retirement", all("retirement" in tools[name]["description"] for name in ("agent_os/orchestration_plan", "agent_os/orchestration_apply"))))
    finally:
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        retirement_module.secrets = original_secrets
        OrchestrationService._canonical_authority_inputs = original_inputs

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
