#!/usr/bin/env python3
"""DR2 focused ordinary retirement recovery from durable HISTORY."""

from __future__ import annotations

import json
import os
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.test_attempt_history_retry import failed_attempt, retry
from multi_agent_orchestration.test_live_inventory import fixture, has, state
from multi_agent_orchestration.test_validation_completion_history import handoff_proof, succeeded


def interrupted_attempt(agent: Path):
    service, binding = fixture(agent)
    lease, predecessor = failed_attempt(service, binding)
    retry(service, predecessor, lease)
    plan = service.plan_retirement("attempt", predecessor["attempt_id"])["plan"]
    interrupted = service.apply_retirement(plan, True, test_fail_stage="after-publish")
    shutil.rmtree(agent / "_runtime/orchestration")
    fresh, _ = fixture(agent)
    return fresh, predecessor, interrupted


def admissions(agent: Path, kind: str, record_id: str) -> Path:
    return agent / f"project/orchestration/admissions/{kind}/{record_id}"


def live(agent: Path, kind: str, record_id: str) -> Path:
    return agent / f"project/orchestration/{kind}s/{record_id}.json"


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, interrupted = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        planned = service._retirement.plan_durable_recovery("attempt", record_id)
        plan = planned.get("plan", {})
        cases.append(("DR2-01-runtime-loss-plans-exact-removal", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and plan.get("input", {}).get("action") == "finish-removal"))
        before = state(agent)
        cases.append(("DR2-02-confirmation-required", has(service._retirement.apply_durable_recovery(plan, False), "WRITE_CONFIRMATION_REQUIRED") and state(agent) == before))
        applied = service._retirement.apply_durable_recovery(plan, True)
        history = agent / f"project/orchestration/history/attempt/{record_id}"
        cases.append(("DR2-03-exact-state-converges", applied.get("ok") is True and history.is_dir() and not live(agent, "attempt", record_id).exists() and not admissions(agent, "attempt", record_id).exists()))
        terminal_before = state(agent)
        terminal = service._retirement.plan_durable_recovery("attempt", record_id)
        cases.append(("DR2-04-finalized-history-is-terminal", terminal.get("terminal", {}).get("status") == "finalized" and state(agent) == terminal_before))
        cases.append(("DR2-05-archive-never-restored-current", not live(agent, "attempt", record_id).exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        live(agent, "attempt", record_id).unlink()
        planned = service._retirement.plan_durable_recovery("attempt", record_id)
        applied = service._retirement.apply_durable_recovery(planned["plan"], True)
        cases.append(("DR2-06-live-absent-residual-admissions-converge", applied.get("ok") is True and not admissions(agent, "attempt", record_id).exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        remaining = sorted(admissions(agent, "attempt", record_id).iterdir())
        for path in remaining[1:]:
            path.unlink()
        planned = service._retirement.plan_durable_recovery("attempt", record_id)
        residual = planned.get("plan", {}).get("input", {}).get("remaining_admissions", [])
        portable = len(residual) == 1 and "\\" not in residual[0].get("path", "") and residual[0].get("path", "").startswith("admissions/attempt/")
        cases.append(("DR2-07-exact-subset-admissions-supported", portable and service._retirement.apply_durable_recovery(planned["plan"], True).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        live(agent, "attempt", record_id).write_text("{}\n", encoding="utf-8")
        before = state(agent)
        cases.append(("DR2-08-changed-live-conflicts-zero-write", has(service._retirement.plan_durable_recovery("attempt", record_id), "DURABLE_RETIREMENT_STATE_CONFLICT") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        next(admissions(agent, "attempt", record_id).iterdir()).write_text("{}\n", encoding="utf-8")
        before = state(agent)
        cases.append(("DR2-09-tampered-admission-conflicts", has(service._retirement.plan_durable_recovery("attempt", record_id), "DURABLE_RETIREMENT_STATE_CONFLICT") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        (admissions(agent, "attempt", record_id) / "unknown.json").write_text("{}\n", encoding="utf-8")
        cases.append(("DR2-10-unknown-admission-conflicts", has(service._retirement.plan_durable_recovery("attempt", record_id), "DURABLE_RETIREMENT_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        plan = service._retirement.plan_durable_recovery("attempt", record_id)["plan"]
        live(agent, "attempt", record_id).write_text("{}\n", encoding="utf-8")
        cases.append(("DR2-11-stale-plan-blocked", has(service._retirement.apply_durable_recovery(plan, True), "DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        record_id = record["attempt_id"]
        directory = admissions(agent, "attempt", record_id)
        shadow = directory.parent / "shadow"
        directory.rename(shadow)
        directory.symlink_to(shadow, target_is_directory=True)
        cases.append(("DR2-12-symlink-admissions-conflict", has(service._retirement.plan_durable_recovery("attempt", record_id), "DURABLE_RETIREMENT_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        _lease, _attempt, validation = succeeded(service, binding)
        plan = service.plan_retirement("validation", validation["validation_id"], closure_proof=proof)["plan"]
        interrupted = service.apply_retirement(plan, True, test_fail_stage="after-publish")
        shutil.rmtree(agent / "_runtime/orchestration")
        fresh, _ = fixture(agent)
        planned = fresh._retirement.plan_durable_recovery("validation", validation["validation_id"])
        cases.append(("DR2-13-validation-runtime-loss-converges", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and fresh._retirement.apply_durable_recovery(planned["plan"], True).get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, record, _ = interrupted_attempt(agent)
        shutil.rmtree(agent / f"project/orchestration/history/attempt/{record['attempt_id']}")
        cases.append(("DR2-14-missing-history-remains-local", has(service._retirement.plan_durable_recovery("attempt", record["attempt_id"]), "DURABLE_HISTORY_NOT_FOUND")))
        cases.append(("DR2-15-lease-deferred-to-DR3", has(service._retirement.plan_durable_recovery("lease", "lease-" + "f" * 24), "DURABLE_RETIREMENT_KIND_DEFERRED")))
        cases.append(("DR2-16-graph-deferred-to-DR4", has(service._retirement.plan_durable_recovery("graph", "graph-" + "f" * 24), "DURABLE_RETIREMENT_KIND_DEFERRED")))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
