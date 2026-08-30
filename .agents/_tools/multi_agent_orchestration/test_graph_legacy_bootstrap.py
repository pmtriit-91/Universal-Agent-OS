#!/usr/bin/env python3
"""GL3 bounded canonical bootstrap for supported plural-only graph overgrowth."""

from __future__ import annotations

import hashlib
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT, content_hash
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0, T1 = "2026-08-30T12:00:00Z", "2026-08-30T12:01:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def fixture(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    (agent / "project/orchestration").mkdir(parents=True, exist_ok=True)
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A,
                "genesis_revision": 2, "genesis_source_sha256": SHA_B}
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
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task],
              "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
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
    service = OrchestrationService(
        agent, lambda: HEAD, lambda: datetime(2026, 8, 30, 12, tzinfo=timezone.utc)
    )
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
    authority = service.evaluate_authority(
        {},
        {},
        {},
        task_id="task_one",
        current_commit=HEAD,
        capability_id="standard_feature",
        acceptance_oracle={"oracle_id": "gl3", "kind": "tests", "reference": "tests/gl3", "sha256": SHA_A},
    )
    return service, {"task_one": authority["authority_sha256"]}, authority["bindings"]


def graph(service: OrchestrationService, authorities: dict, binding: dict,
          generation: int, created_at: str) -> dict:
    node = {"task_id": "task_one", "task_sha256": binding["task_sha256"],
            "scope_sha256": binding["scope_sha256"], "depends_on": []}
    return service.build_graph(
        "universal-agent-os",
        SHA_A,
        HEAD,
        generation,
        created_at,
        [node],
        authorities_by_task=authorities,
    )["graph"]


def seed_overflow(service: OrchestrationService, authorities: dict, binding: dict) -> list[dict]:
    service._transactions.live_record_limit = LIVE_RECORD_LIMIT + 1
    records = []
    for offset in range(LIVE_RECORD_LIMIT + 1):
        created_at = f"2026-08-30T12:{offset // 60:02d}:{offset % 60:02d}Z"
        record = graph(service, authorities, binding, offset + 1, created_at)
        applied = service.apply_state(
            service.plan_state(f"graphs/{record['graph_id']}.json", record, SHA_A)["plan"],
            True,
            SHA_A,
        )
        if not applied.get("ok"):
            raise AssertionError(applied)
        records.append(record)
    service._transactions.live_record_limit = LIVE_RECORD_LIMIT
    return records


def file_state(agent: Path) -> dict[str, str]:
    roots = (agent / "project/orchestration", agent / "_runtime/orchestration")
    return {str(path.relative_to(agent)): hashlib.sha256(path.read_bytes()).hexdigest() for root in roots if root.exists() for path in root.rglob("*") if path.is_file() and path.name != "apply.lock"}


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        legacy = seed_overflow(service, authorities, binding)
        candidate = graph(service, authorities, binding, 1, T1)
        before = file_state(agent)
        planned = service.plan_graph_bootstrap(candidate, legacy[0]["graph_id"])
        cases.append(("GL3-01-plan-read-only-and-required",
                      planned.get("ok") is True and file_state(agent) == before))
        denied = service.apply_graph_bootstrap(planned["plan"], False)
        cases.append(("GL3-02-confirmation-required-zero-write",
                      has(denied, "WRITE_CONFIRMATION_REQUIRED") and file_state(agent) == before))
        applied = service.apply_graph_bootstrap(planned["plan"], True)
        canonical = agent / "project/orchestration/graph.json"
        history = agent / f"project/orchestration/history/graph/{legacy[0]['graph_id']}"
        live = list((agent / "project/orchestration/graphs").glob("*.json"))
        cases.append(("GL3-03-explicit-composite-count-neutral",
                      applied.get("ok") is True and len(live) + int(canonical.exists()) == LIVE_RECORD_LIMIT + 1))
        cases.append(("GL3-04-current-authority-published",
                      json.loads(canonical.read_text()) == candidate and service.ready_set(candidate, []).get("ready") == ["task_one"]))
        cases.append(("GL3-05-exact-history-preserved",
                      (history / "record.json").read_bytes() == (json.dumps(legacy[0], sort_keys=True, indent=2) + "\n").encode()
                      and len(list((history / "admissions").glob("*.json"))) == 1))
        cases.append(("GL3-06-no-generation-winner",
                      candidate["generation"] == legacy[0]["generation"] < legacy[-1]["generation"]))
        blocked = service.plan_graph_bootstrap(graph(service, authorities, binding, 2, T1), legacy[1]["graph_id"])
        cases.append(("GL3-07-existing-canonical-disables-bootstrap",
                      has(blocked, "GRAPH_LEGACY_BOOTSTRAP_NOT_REQUIRED")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        legacy = seed_overflow(service, authorities, binding)
        conflict = service.plan_graph_bootstrap(legacy[-1], legacy[0]["graph_id"])
        cases.append(("GL3-08-existing-plural-candidate-conflict",
                      has(conflict, "GRAPH_BOOTSTRAP_CANDIDATE_CONFLICT")))
        target = agent / f"project/orchestration/graphs/{legacy[0]['graph_id']}.json"
        original = target.read_bytes()
        tampered = json.loads(original)
        tampered["generation"] += 1
        target.write_text(json.dumps(tampered, sort_keys=True, indent=2) + "\n")
        before_conflict = file_state(agent)
        candidate = graph(service, authorities, binding, 1, T1)
        cross = {**candidate, "project_id": "other-project"}; cross["content_sha256"] = content_hash(cross)
        cases.append(("GL3-09-cross-project-candidate-zero-write", has(service.plan_graph_bootstrap(cross, legacy[0]["graph_id"]), "SERVICE_GRAPH_PROVENANCE_MISMATCH") and file_state(agent) == before_conflict))
        rejected = service.plan_graph_bootstrap(candidate, legacy[0]["graph_id"])
        cases.append(("GL3-10-tampered-selected-record-fails-closed",
                      not rejected.get("ok") and file_state(agent) == before_conflict))
        target.write_bytes(original)
        orphan = agent / f"project/orchestration/admissions/graph/{candidate['graph_id']}"
        orphan.mkdir(parents=True); (orphan / "bad.json").write_text("{")
        cases.append(("GL3-11-orphan-candidate-admission-conflict", has(service.plan_graph_bootstrap(candidate, legacy[0]["graph_id"]), "GRAPH_BOOTSTRAP_CANDIDATE_CONFLICT")))
        (orphan / "bad.json").unlink(); orphan.rmdir()
        planned = service.plan_graph_bootstrap(candidate, legacy[0]["graph_id"])
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        interrupted = service.apply_graph_bootstrap(planned["plan"], True, test_fail_stage="after-history-publish")
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        fresh, fresh_authorities, fresh_binding = fixture(agent)
        rebuilt = graph(fresh, fresh_authorities, fresh_binding, 1, T1)
        recovered = fresh.apply_graph_bootstrap(planned["plan"], True)
        cases.append(("GL3-12-interruption-resumes-with-fresh-authority",
                      has(interrupted, "GRAPH_BOOTSTRAP_APPLY_INTERRUPTED") and rebuilt == candidate
                      and recovered.get("ok") is True and fresh.ready_set(candidate, []).get("ready") == ["task_one"]))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed),
                      "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
