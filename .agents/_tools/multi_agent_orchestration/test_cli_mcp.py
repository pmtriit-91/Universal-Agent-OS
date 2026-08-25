#!/usr/bin/env python3
"""Focused thin CLI/MCP adapter parity and confirmation checks."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

import agent_os_cli as cli
import agent_os_mcp_server as mcp
from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.service import OrchestrationService

HEAD = "a" * 40
STATE = "b" * 64
NOW = datetime(2026, 8, 23, 2, 0, tzinfo=timezone.utc)
CREATED = "2026-08-23T02:00:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        storage = agent / "project/orchestration"
        storage.mkdir(parents=True)
        service = OrchestrationService(agent, lambda: HEAD, lambda: NOW)
        graph = derive_graph("universal-agent-os", STATE, HEAD, 1, CREATED, [{"task_id": "task_a", "task_sha256": STATE, "scope_sha256": STATE, "depends_on": []}, {"task_id": "task_b", "task_sha256": STATE, "scope_sha256": STATE, "depends_on": ["task_a"]}])["graph"]
        ready = {"operation": "ready-set", "graph": graph, "completion_proofs": []}
        direct_ready = service.ready_set(graph, [])
        cli_ready = cli.orchestration_dispatch("read", ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        mcp_ready = mcp.orchestration_call("read", ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C01-cli-service-read-parity", cli_ready == direct_ready))
        cases.append(("C02-mcp-service-read-parity", mcp_ready == direct_ready))
        simulated = {"operation": "simulate-ready-set", "graph": graph, "completed_task_ids": []}
        direct_simulated = service.simulate_ready_set(graph, [])
        cli_simulated = cli.orchestration_dispatch("read", simulated, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        mcp_simulated = mcp.orchestration_call("read", simulated, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C03-canonical-versus-simulation-read-parity", cli_ready == mcp_ready == direct_ready and has(direct_ready, "SERVICE_CONTEXT_NOT_FRESH") and cli_simulated == mcp_simulated == direct_simulated and cli_simulated.get("ready") == ["task_a"]))
        legacy_ready = {"operation": "ready-set", "graph": graph, "completed_task_ids": []}
        cases.append(("C03b-legacy-completed-ids-rejected", has(cli.orchestration_dispatch("read", legacy_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW), "ORCHESTRATION_ADAPTER_INPUT_INVALID") and has(mcp.orchestration_call("read", legacy_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW), "ORCHESTRATION_ADAPTER_INPUT_INVALID")))
        mixed_ready = {**ready, "completed_task_ids": []}
        cases.append(("C03c-mixed-completion-envelope-rejected", has(cli.orchestration_dispatch("read", mixed_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW), "ORCHESTRATION_ADAPTER_INPUT_INVALID") and has(mcp.orchestration_call("read", mixed_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW), "ORCHESTRATION_ADAPTER_INPUT_INVALID")))
        malformed_ready = {**ready, "completion_proofs": ["task_a"]}
        cases.append(("C03d-malformed-proof-delegates-fail-closed", cli.orchestration_dispatch("read", malformed_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW) == service.ready_set(graph, ["task_a"]) == mcp.orchestration_call("read", malformed_ready, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW) and has(service.ready_set(graph, ["task_a"]), "COMPLETION_PROOFS_INVALID")))

        state_input = {"operation": "state", "target": "graph.json", "document": graph, "state_sha256": STATE}
        cli_plan = cli.orchestration_dispatch("plan", state_input, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        mcp_plan = mcp.orchestration_call("plan", state_input, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C04-plan-service-result-parity", cli_plan == mcp_plan and cli_plan.get("ok") is True))
        cases.append(("C05-plan-read-only", not (storage / "graph.json").exists() and not (agent / "_runtime/orchestration").exists()))
        apply_input = {"operation": "state", "plan": cli_plan["plan"], "state_sha256": STATE}
        denied_cli = cli.orchestration_dispatch("apply", apply_input, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        denied_mcp = mcp.orchestration_call("apply", apply_input, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C06-cli-confirmation-required", has(denied_cli, "WRITE_CONFIRMATION_REQUIRED") and not (storage / "graph.json").exists()))
        cases.append(("C07-mcp-confirmation-required", denied_mcp == denied_cli and not (storage / "graph.json").exists()))
        handler_denied = mcp.tool_orchestration_apply({"payload": apply_input})
        cases.append(("C08-mcp-tool-confirmation-required", handler_denied.get("error", {}).get("code") == "WRITE_CONFIRMATION_REQUIRED"))
        smuggled = dict(apply_input, confirm=True)
        cases.append(("C09-payload-cannot-grant-authority", has(mcp.orchestration_call("apply", smuggled, confirm=True, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW), "ORCHESTRATION_ADAPTER_INPUT_INVALID")))
        applied = mcp.orchestration_call("apply", apply_input, confirm=True, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C10-mcp-confirmed-apply", applied.get("ok") is True and json.loads((storage / "graph.json").read_text()) == graph))

        binding = {"project_id": "universal-agent-os", "task_id": "task_a", "task_sha256": STATE, "scope_sha256": STATE, "authority_sha256": STATE}
        lease = issue_lease([], binding, "worker-one", CREATED, "2026-08-23T02:10:00Z")["lease"]
        second_input = {"operation": "state", "target": "lease.json", "document": lease, "state_sha256": STATE}
        second_plan = cli.orchestration_dispatch("plan", second_input, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)["plan"]
        second_apply = cli.orchestration_dispatch("apply", {"operation": "state", "plan": second_plan, "state_sha256": STATE}, confirm=True, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C11-cli-confirmed-apply", second_apply.get("ok") is True and json.loads((storage / "lease.json").read_text()) == lease))
        recovery = {"operation": "recovery", "transaction_id": "f" * 24}
        cases.append(("C12-recovery-plan-parity", cli.orchestration_dispatch("plan", recovery, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW) == mcp.orchestration_call("plan", recovery, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)))

    tools = {entry["name"]: entry for entry in mcp.TOOLS}
    cases.append(("C13-three-closed-mcp-tools", all(tools[name]["inputSchema"].get("additionalProperties") is False for name in ("agent_os/orchestration_read", "agent_os/orchestration_plan", "agent_os/orchestration_apply"))))
    cases.append(("C14-mcp-apply-schema-confirms", tools["agent_os/orchestration_apply"]["inputSchema"]["properties"]["confirm"] == {"const": True}))
    cli_source = (TOOLS / "agent_os_cli.py").read_text(encoding="utf-8")
    mcp_source = (TOOLS / "agent_os_mcp_server.py").read_text(encoding="utf-8")
    cases.append(("C15-adapters-import-only-service", all("from multi_agent_orchestration.service import OrchestrationService" in source and "from multi_agent_orchestration.authority" not in source and "from multi_agent_orchestration.transactions" not in source for source in (cli_source, mcp_source))))
    invalid_cli = cli.orchestration_dispatch("read", {"operation": "unknown"})
    invalid_mcp = mcp.orchestration_call("read", {"operation": "unknown"})
    cases.append(("C16-invalid-envelope-parity", invalid_cli == invalid_mcp and has(invalid_cli, "ORCHESTRATION_ADAPTER_INPUT_INVALID")))
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        arbitrary = {"operation": "state", "target": "graph.json", "document": {"arbitrary": True}, "state_sha256": STATE}
        cli_rejected = cli.orchestration_dispatch("plan", arbitrary, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        mcp_rejected = mcp.orchestration_call("plan", arbitrary, agent_root=agent, head_reader=lambda: HEAD, now=lambda: NOW)
        cases.append(("C17-adapters-reject-arbitrary-state", cli_rejected == mcp_rejected and has(cli_rejected, "ORCHESTRATION_RECORD_INVALID")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
