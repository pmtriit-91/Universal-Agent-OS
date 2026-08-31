#!/usr/bin/env python3
"""GL5 fresh-service CLI/MCP parity for bounded legacy graph repair."""

from __future__ import annotations

import json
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
from multi_agent_orchestration.contracts import (
    LIVE_RECORD_LIMIT,
    admission_certificate_path,
    build_admission_certificate,
    document_bytes,
)
from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.test_graph_legacy_bootstrap import (
    HEAD,
    SHA_A,
    T1,
    file_state,
    fixture,
    graph,
    has,
)

NOW = datetime(2026, 8, 30, 12, tzinfo=timezone.utc)


def legacy_graph(binding: dict[str, Any], sequence: int) -> dict[str, Any]:
    node = {
        "task_id": "task_one",
        "task_sha256": binding["task_sha256"],
        "scope_sha256": binding["scope_sha256"],
        "depends_on": [],
    }
    created_at = f"2026-08-30T12:{sequence // 60:02d}:{sequence % 60:02d}Z"
    return derive_graph(
        "universal-agent-os", SHA_A, HEAD, sequence + 1, created_at, [node]
    )["graph"]


def fast_overflow(service: OrchestrationService, binding: dict[str, Any]) -> list[dict[str, Any]]:
    storage = service._transactions.storage
    authority = service._canonical_authority_inputs()[0]
    records: list[dict[str, Any]] = []
    for sequence in range(LIVE_RECORD_LIMIT + 1):
        record = legacy_graph(binding, sequence)
        relative = f"graphs/{record['graph_id']}.json"
        built = build_admission_certificate(
            "graph",
            relative,
            record,
            authority,
            operation="canonical-graph-admit",
            transaction_id=f"{sequence + 1:024x}",
            plan_id=f"{sequence + LIVE_RECORD_LIMIT + 2:024x}",
            context_authority_sha256=SHA_A,
            admission_sequence=1,
            previous_certificate_sha256=None,
            admitted_at="2026-08-30T12:00:00Z",
        )
        if not built.get("ok"):
            raise AssertionError(built)
        certificate = built["certificate"]
        target = storage / relative
        certificate_path = storage / admission_certificate_path(certificate)
        target.parent.mkdir(parents=True, exist_ok=True)
        certificate_path.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(document_bytes(record))
        certificate_path.write_bytes(document_bytes(certificate))
        records.append(record)
    return records


def fresh(agent: Path) -> OrchestrationService:
    return OrchestrationService(agent, lambda: HEAD, lambda: NOW)


def call(
    route: str,
    action: str,
    envelope: dict[str, Any],
    agent: Path,
    *,
    confirm: bool = False,
) -> dict[str, Any]:
    if route == "cli":
        return cli.orchestration_dispatch(
            action,
            envelope,
            confirm=confirm,
            agent_root=agent,
            head_reader=lambda: HEAD,
            now=lambda: NOW,
        )
    if route == "mcp":
        return mcp.orchestration_call(
            action,
            envelope,
            confirm=confirm,
            agent_root=agent,
            head_reader=lambda: HEAD,
            now=lambda: NOW,
        )
    service = fresh(agent)
    if action == "plan":
        return service.plan_graph_repair(envelope["record_id"])
    return service.apply_graph_repair(envelope["plan"], confirm)


def main() -> int:
    cases: list[tuple[str, bool]] = []
    original_inputs = OrchestrationService._canonical_authority_inputs
    with TemporaryDirectory() as temporary:
        base = Path(temporary) / "base/.agents"
        seeded, authorities, binding = fixture(base)
        legacy = fast_overflow(seeded, binding)
        candidate = graph(seeded, authorities, binding, 1, T1)
        bootstrap = seeded.plan_graph_bootstrap(candidate, legacy[0]["graph_id"])
        bootstrapped = seeded.apply_graph_bootstrap(bootstrap["plan"], True)
        canonical_inputs = seeded._canonical_authority_inputs()
        OrchestrationService._canonical_authority_inputs = lambda _service: canonical_inputs
        try:
            cases.append(("GL5-01-current-r2-2-overgrowth-bootstrap", bootstrapped.get("ok") is True))
            envelope = {"operation": "graph-repair", "record_id": legacy[1]["graph_id"]}
            before = file_state(base)
            plans = [call(route, "plan", envelope, base) for route in ("direct", "cli", "mcp")]
            cases.append(("GL5-02-plan-direct-cli-mcp-parity", plans[0] == plans[1] == plans[2] and plans[0].get("ok") is True))
            cases.append(("GL5-03-plan-read-only", file_state(base) == before))
            apply_envelope = {"operation": "graph-repair", "plan": plans[0].get("plan", {})}
            denied = [call(route, "apply", apply_envelope, base) for route in ("direct", "cli", "mcp")]
            cases.append(("GL5-04-confirmation-parity-zero-write", denied[0] == denied[1] == denied[2] and has(denied[0], "WRITE_CONFIRMATION_REQUIRED") and file_state(base) == before))
            smuggled = {**envelope, "confirm": True}
            cases.append(("GL5-05-payload-cannot-smuggle-confirmation", all(has(call(route, "plan", smuggled, base), "ORCHESTRATION_ADAPTER_INPUT_INVALID") for route in ("cli", "mcp"))))
            invalid = {"operation": "graph-repair", "record_id": legacy[1]["graph_id"], "extra": True}
            cases.append(("GL5-06-closed-envelope-reason-parity", all(has(call(route, "plan", invalid, base), "ORCHESTRATION_ADAPTER_INPUT_INVALID") for route in ("cli", "mcp"))))
            bootstrap_public = {"operation": "graph-bootstrap", "candidate": candidate, "retired_graph_id": legacy[1]["graph_id"]}
            cases.append(("GL5-07-bootstrap-public-surface-not-invented", all(has(call(route, "plan", bootstrap_public, base), "ORCHESTRATION_ADAPTER_INPUT_INVALID") for route in ("cli", "mcp"))))

            results, states, complete = [], [], []
            for route in ("direct", "cli", "mcp"):
                agent = Path(temporary) / route / ".agents"
                shutil.copytree(base, agent)
                planned = call(route, "plan", envelope, agent)
                results.append(call(route, "apply", {"operation": "graph-repair", "plan": planned.get("plan", {})}, agent, confirm=True))
                states.append(file_state(agent))
                complete.append(call(route, "plan", {"operation": "graph-repair", "record_id": legacy[2]["graph_id"]}, agent))
            cases.append(("GL5-08-fresh-confirmed-result-parity", results[0] == results[1] == results[2] and results[0].get("ok") is True))
            cases.append(("GL5-09-fresh-confirmed-state-parity", states[0] == states[1] == states[2]))
            cases.append(("GL5-10-completion-reason-parity", complete[0] == complete[1] == complete[2] and has(complete[0], "GRAPH_LEGACY_REPAIR_COMPLETE")))
            canonical = json.loads((Path(temporary) / "mcp/.agents/project/orchestration/graph.json").read_text(encoding="utf-8"))
            cases.append(("GL5-11-restart-current-canonical-authorized", fresh(Path(temporary) / "mcp/.agents").ready_set(canonical, []).get("ready") == ["task_one"]))
            tool_denied = mcp.tool_orchestration_apply({"payload": apply_envelope})
            cases.append(("GL5-12-mcp-tool-confirmation-required", tool_denied.get("error", {}).get("code") == "WRITE_CONFIRMATION_REQUIRED"))
            tools = {entry["name"]: entry for entry in mcp.TOOLS}
            cases.append(("GL5-13-mcp-describes-graph-repair", all("graph repair" in tools[name]["description"] for name in ("agent_os/orchestration_plan", "agent_os/orchestration_apply"))))
        finally:
            OrchestrationService._canonical_authority_inputs = original_inputs

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
