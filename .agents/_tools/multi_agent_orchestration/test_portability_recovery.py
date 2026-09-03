#!/usr/bin/env python3
"""Bounded orchestration portability and declared critical recovery set."""

from __future__ import annotations

import json
import os
import sys
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
AGENT_ROOT = TOOLS.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.graph import derive_graph
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.recovery import recover_orphans
from multi_agent_orchestration.service import OrchestrationService

SHA = "a" * 64
HEAD = "b" * 40
T0, T1, T2, T3 = "2026-08-23T11:00:00Z", "2026-08-23T11:01:00Z", "2026-08-23T11:02:00Z", "2026-08-23T11:03:00Z"


def graph(generation: int) -> dict:
    return derive_graph("universal-agent-os", SHA, HEAD, generation, T0, [{"task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "depends_on": []}])["graph"]


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    cases: list[tuple[str, bool]] = []
    critical: list[tuple[str, bool]] = []
    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "authority_sha256": SHA}
    lease = issue_lease([], binding, "worker-one", T0, T2)["lease"]
    budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 420, "max_paths": 3}
    evidence = [{"reference": "artifacts/partial.json", "sha256": SHA}]
    pending = create_attempt(lease, budget, T0, SHA)["attempt"]
    running = transition_attempt(pending, "running", T1, evidence_refs=evidence)["attempt"]
    recovered = recover_orphans([lease], [running], T3)
    critical.append(("R01-agent-loss-expires-lease", recovered.get("ok") and recovered["leases"][0]["status"] == "expired"))
    critical.append(("R02-running-orphan-fails-with-evidence", recovered["attempts"][0]["status"] == "failed" and recovered["attempts"][0]["failure_reason"] == "ORPHANED_LEASE" and recovered["attempts"][0]["evidence_refs"] == evidence))
    recovered_pending = recover_orphans([lease], [pending], T3)
    critical.append(("R03-pending-orphan-cancels", recovered_pending.get("ok") and recovered_pending["attempts"][0]["status"] == "cancelled" and recovered_pending["attempts"][0]["cancellation_reason"] == "ORPHANED_LEASE"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        storage = agent / "project/orchestration"
        storage.mkdir(parents=True)
        service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 23, 11, tzinfo=timezone.utc))
        target = storage / "graph.json"
        original = b'{\r\n  "generation": 0\r\n}\r\n'
        target.write_bytes(original)
        replace = service._transactions.plan("graph.json", graph(1), SHA)["plan"]
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        failed_replace = service._transactions.apply(replace, True, SHA, test_fail_stage="after-replace")
        critical.append(("R04-interrupted-replace-restores-exact-bytes", has(failed_replace, "APPLY_FAILED_ROLLED_BACK") and target.read_bytes() == original))
        create = service._transactions.plan("new/payload.json", graph(2), SHA)["plan"]
        failed_create = service._transactions.apply(create, True, SHA, test_fail_stage="after-replace")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        critical.append(("R05-interrupted-create-removes-partial-target", has(failed_create, "APPLY_FAILED_ROLLED_BACK") and not (storage / "new/payload.json").exists()))

        cases.append(("C01-plan-is-read-only", service._transactions.plan("nested/payload.json", graph(3), SHA).get("ok") and not (storage / "nested").exists()))
        cases.append(("C02-confirmation-required", has(service._transactions.apply(service._transactions.plan("confirm/payload.json", graph(4), SHA)["plan"], False, SHA), "WRITE_CONFIRMATION_REQUIRED")))
        cases.append(("C03-parent-traversal-rejected", has(service._transactions.plan("../context/hot.json", {}, SHA), "TRANSACTION_PATH_UNSAFE")))
        cases.append(("C04-backslash-path-rejected", has(service._transactions.plan("nested\\payload.json", graph(5), SHA), "TRANSACTION_PATH_UNSAFE")))
        outside = Path(temporary) / "outside"
        outside.mkdir()
        (storage / "linked").symlink_to(outside, target_is_directory=True)
        cases.append(("C05-symlink-path-rejected", has(service._transactions.plan("linked/payload.json", graph(6), SHA), "TRANSACTION_PATH_UNSAFE")))
        portable_document = graph(7)
        portable = service._transactions.plan("nested/payload.json", portable_document, SHA)["plan"]
        applied = service._transactions.apply(portable, True, SHA)
        cases.append(("C06-nested-portable-path", applied.get("ok") and json.loads((storage / "nested/payload.json").read_text()) == portable_document))
        tampered = deepcopy(service._transactions.plan("tampered/payload.json", graph(8), SHA)["plan"])
        tampered["input"]["target"] = "other/payload.json"
        cases.append(("C07-tampered-plan-rejected", has(service._transactions.apply(tampered, True, SHA), "PLAN_INTEGRITY_FAILED")))

    active = recover_orphans([lease], [running], T1)
    cases.append(("C08-active-state-unchanged", active.get("ok") and active["leases"][0] == lease and active["attempts"][0] == running))
    invalid = deepcopy(lease)
    invalid["content_sha256"] = "0" * 64
    cases.append(("C09-invalid-record-rejected", has(recover_orphans([invalid], [running], T3), "RECOVERY_RECORD_INVALID")))
    cases.append(("C10-terminal-evidence-retained", recovered["attempts"][0]["evidence_refs"] == evidence))
    manifest = json.loads((AGENT_ROOT / "_manifest/base-release-manifest.json").read_text())
    paths = {entry["path"] for entry in manifest["entries"]}
    cases.append(("C11-application-state-excluded-from-release", not any(path.startswith("project/orchestration") for path in paths)))
    cases.append(("C12-template-seed-release-owned", "project-template/orchestration/.gitkeep" in paths))
    cases.append(("C13-runtime-journal-excluded", not any(path.startswith("_runtime/orchestration") for path in paths)))
    cases.append(("C14-certificate-capacity-proof-release-owned", "_tools/multi_agent_orchestration/test_certificate_capacity_compatibility.py" in paths))

    cases = [*critical, *cases]
    failed = [name for name, passed in cases if not passed]
    critical_failed = [name for name, passed in critical if not passed]
    print(json.dumps({
        "ok": not failed,
        "passed": len(cases) - len(failed),
        "total": len(cases),
        "failed": failed,
        "critical_recovery_passed": len(critical) - len(critical_failed),
        "critical_recovery_total": len(critical),
        "critical_recovery_failed": critical_failed,
    }, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
