#!/usr/bin/env python3
"""Focused canonical service and storage-boundary checks."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
AGENT_ROOT = TOOLS.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.service import OrchestrationService

HEAD = "a" * 40
STATE = "b" * 64
NOW = datetime(2026, 8, 22, 5, 0, tzinfo=timezone.utc)


def graph(generation: int = 1) -> dict:
    return derive_graph("universal-agent-os", STATE, HEAD, generation, "2026-08-22T05:00:00Z", [{"task_id": "task_one", "task_sha256": STATE, "scope_sha256": STATE, "depends_on": []}])["graph"]


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        storage = agent / "project/orchestration"
        storage.mkdir(parents=True)
        head = [HEAD]
        service = OrchestrationService(agent, lambda: head[0], lambda: NOW)
        boundary = service.storage_boundary()
        cases.append(("C01-application-boundary", boundary == {"state": "project/orchestration", "runtime": "_runtime/orchestration", "state_owner": "application", "runtime_owner": "runtime"}))
        snapshot = sorted(str(path.relative_to(agent)) for path in agent.rglob("*"))
        document = graph()
        rejected = service.plan_state("graph.json", document, STATE)
        cases.append(("C02-plan-read-only", has(rejected, "SERVICE_CONTEXT_NOT_FRESH") and snapshot == sorted(str(path.relative_to(agent)) for path in agent.rglob("*"))))
        planned = service._transactions.plan("graph.json", document, STATE)
        plan = planned["plan"]
        cases.append(("C03-confirm-required", has(service._transactions.apply(plan, False, STATE), "WRITE_CONFIRMATION_REQUIRED") and not (storage / "graph.json").exists()))
        applied = service._transactions.apply(plan, True, STATE)
        cases.append(("C04-service-apply", applied.get("ok") and json.loads((storage / "graph.json").read_text()) == document))
        cases.append(("C05-runtime-receipt", (agent / "_runtime/orchestration/transactions" / applied["receipt"]["transaction_id"] / "receipt.json").is_file()))
        cases.append(("C06-path-confined", has(service.plan_state("../context/hot.json", {}, STATE), "TRANSACTION_PATH_UNSAFE")))
        stale_graph = graph(2)
        stale = service._transactions.plan(f"graphs/{stale_graph['graph_id']}.json", stale_graph, STATE)["plan"]
        head[0] = "c" * 40
        cases.append(("C07-head-parity", has(service._transactions.apply(stale, True, STATE), "STALE_GIT_HEAD")))
        cases.append(("C07b-arbitrary-plan-rejected", has(service.plan_state("graph.json", {"arbitrary": True}, STATE), "ORCHESTRATION_RECORD_INVALID")))
        cases.append(("C07c-unsupported-target-rejected", has(service.plan_state("state.json", graph(), STATE), "ORCHESTRATION_STATE_TARGET_UNSUPPORTED")))
        raw = service._transactions.plan("graph.json", {"arbitrary": True}, STATE)
        cases.append(("C07d-arbitrary-apply-rejected", raw.get("ok") and has(service.apply_state(raw["plan"], True, STATE), "ORCHESTRATION_RECORD_INVALID")))

    manifest = json.loads((AGENT_ROOT / "_manifest/base-release-manifest.json").read_text())
    entries = {entry["path"]: entry for entry in manifest["entries"]}
    topology = json.loads((TOOLS / "multi_agent_orchestration/topology.json").read_text())
    service_entry = next((entry for entry in topology["entries"] if entry["entrypoint"].endswith("/service.py")), {})
    cases.append(("C08-project-state-excluded", not any(path.startswith("project/orchestration") for path in entries)))
    cases.append(("C09-template-seed-owned", entries.get("project-template/orchestration/.gitkeep", {}).get("type") == "file"))
    cases.append(("C10-service-public-facade", topology.get("public_facade") == "_tools/multi_agent_orchestration/service.py"))
    cases.append(("C11-transaction-one-way", "_tools/multi_agent_orchestration/transactions.py" in service_entry.get("depends_on", [])))
    source = (TOOLS / "multi_agent_orchestration/service.py").read_text()
    cases.append(("C12-no-adapter-dependency", "agent_os_cli" not in source and "agent_os_mcp_server" not in source))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
