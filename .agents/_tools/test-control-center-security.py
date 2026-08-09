#!/usr/bin/env python3
"""Localhost, token, origin, CSP, and API parity tests for Control Center."""

from __future__ import annotations

import json
import subprocess
import tempfile
import threading
import time
from pathlib import Path

from agent_os_context_memory import ContextMemoryService
from agent_os_control_center import ControlCenterServer
from agent_os_transactions import TransactionService
from control_center.test_security_contracts import (
    repository,
    request,
    run_security_contracts,
)


def main() -> None:
    results: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="agent-os-control-security-") as temporary:
        _, agent_root = repository(Path(temporary), "server")
        memory_service = ContextMemoryService(agent_root)
        initialized = memory_service.plan_initialize()
        if not initialized.get("ok") or not memory_service.apply(initialized["plan"]["plan_id"], True).get("ok"):
            raise RuntimeError("memory fixture initialization failed")
        for command in (["git", "add", ".agents/project/context", ".agents/skills/project-memory/SKILL.md"], ["git", "commit", "-qm", "fixture memory"]):
            result = subprocess.run(command, cwd=agent_root.parent, capture_output=True, text=True, timeout=10, check=False)
            if result.returncode != 0:
                raise RuntimeError(result.stderr)
        token = "test-token-with-sufficient-entropy-for-fixture"
        server = ControlCenterServer(("127.0.0.1", 0), token, 300, TransactionService(agent_root), None, memory_service)
        port = server.server_address[1]
        origin = server.origin
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True)
        thread.start()
        try:
            focused_results, body = run_security_contracts(port, token, origin, memory_service)
            results.extend(focused_results)

            status, _, payload = request(port, "POST", "/api/settings/plan", token=token, origin=origin, body=body)
            planned = json.loads(payload)
            plan_id = planned.get("plan", {}).get("plan_id", "")
            apply_status, _, apply_payload = request(port, "POST", f"/api/transactions/{plan_id}/apply", token=token, origin=origin, body=json.dumps({"confirm": True}))
            results.append({"id": "two-phase-api-apply", "passed": status == 201 and apply_status == 200 and json.loads(apply_payload).get("ok") is True})

            memory_status, _, memory_payload = request(port, "POST", "/api/memory/refresh/plan", token=token, origin=origin, body="{}")
            memory_plan = json.loads(memory_payload)
            results.append({"id": "memory-mutation-is-plan-only", "passed": memory_status == 201 and memory_plan.get("plan", {}).get("status") == "pending-approval"})

            server.session_deadline = time.monotonic() - 1
            status, _, _ = request(port, "GET", "/api/transactions", token=token)
            results.append({"id": "session-expiry-enforced", "passed": status == 403})
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()

        unsafe_bind_rejected = False
        try:
            ControlCenterServer(("0.0.0.0", 0), token, 300, TransactionService(agent_root))
        except ValueError:
            unsafe_bind_rejected = True
        results.append({"id": "non-localhost-bind-rejected", "passed": unsafe_bind_rejected})

    passed = sum(1 for item in results if item.get("passed"))
    output = {"ok": passed == len(results), "passed": passed, "total": len(results), "results": results}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
