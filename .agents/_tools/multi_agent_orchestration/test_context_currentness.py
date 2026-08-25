#!/usr/bin/env python3
"""Bounded canonical Context-currentness checks for the public service."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
COMMIT = "c" * 40
T0 = "2026-08-23T01:00:00Z"


def main() -> int:
    snapshot = {
        "available": True,
        "project_id": "universal-agent-os",
        "binding_sha256": SHA_A,
        "genesis_revision": 2,
        "genesis_source_sha256": SHA_B,
    }
    task = {
        "id": "task_one",
        "title": "Bounded task",
        "owner": "worker-one",
        "scope": ["src/example.py"],
        "base_commit": COMMIT,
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
    oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
    context = {"authoritative": True, "freshness_state": "FRESH", "git_head": COMMIT, "task_ids": ["task_one"]}
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service = OrchestrationService(agent, lambda: COMMIT, lambda: __import__("datetime").datetime(2026, 8, 23, 1, tzinfo=__import__("datetime").timezone.utc))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        evaluate = lambda task_id, current_commit, supplied_ledger={}: service.evaluate_authority(
            snapshot,
            supplied_ledger,
            registry,
            task_id=task_id,
            current_commit=current_commit,
            capability_id="standard_feature",
            acceptance_oracle=oracle,
        )
        cases.append(("C01-canonical-current-task-authority", evaluate("task_one", COMMIT).get("ok") is True))
        cases.append(("C02-false-current-commit-rejected", evaluate("task_one", "e" * 40).get("reason_codes") == ["SERVICE_CURRENT_COMMIT_MISMATCH"]))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, {**context, "git_head": "f" * 40})
        cases.append(("C03-valid-claim-checkpoint-currentness", evaluate("task_one", COMMIT).get("ok") is True))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, {**context, "authoritative": False, "freshness_state": "STALE"})
        cases.append(("C04-nonfresh-context-rejected", evaluate("task_one", COMMIT).get("reason_codes") == ["SERVICE_CONTEXT_NOT_FRESH"]))
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
        synthetic = {**ledger, "tasks": [{**task, "id": "task_two"}]}
        cases.append(("C05-caller-synthetic-ledger-cannot-restore-authority", "TASK_NOT_ACTIVE" in evaluate("task_two", COMMIT, synthetic).get("reason_codes", [])))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
