#!/usr/bin/env python3
"""DR3 focused lease pending, anchor and generation-head convergence."""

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

from multi_agent_orchestration.contracts import content_hash, document_bytes
from multi_agent_orchestration.test_live_inventory import fixture, has, issue, state, terminal


def paths(agent: Path, lease: dict) -> dict[str, Path]:
    task_id = lease["task_id"]
    return {
        "live": agent / f"project/orchestration/leases/{lease['lease_id']}.json",
        "admissions": agent / f"project/orchestration/admissions/lease/{lease['lease_id']}",
        "history": agent / f"project/orchestration/history/lease/{lease['lease_id']}",
        "pending": agent / f"project/orchestration/history/indexes/lease-generation-evidence/{task_id}/pending.json",
        "head": agent / f"project/orchestration/history/indexes/lease-generation/{task_id}.json",
    }


def interrupted(agent: Path, stage: str, *, second_generation: bool = False):
    service, binding = fixture(agent)
    if second_generation:
        first = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        service.apply_retirement(service.plan_retirement("lease", first["lease_id"])["plan"], True)
        lease = terminal(service, issue(service, binding, 2)["lease"], 3)["lease"]
    else:
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
    plan = service.plan_retirement("lease", lease["lease_id"])["plan"]
    injected_stage = "before-publish" if stage == "before-publish-hard-loss" else stage
    result = service.apply_retirement(plan, True, test_fail_stage=injected_stage)
    indexes = list((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json"))
    index_path = max(indexes, key=lambda path: path.stat().st_mtime_ns)
    index = json.loads(index_path.read_text(encoding="utf-8"))
    if stage == "before-publish-hard-loss":
        generation = index["lease_generation"]
        pending = {
            "schema_version": 1,
            "transaction_id": index["transaction_id"],
            "plan_id": index["plan_id"],
            "record_id": lease["lease_id"],
            "head_after_sha256": generation["head_after_sha256"],
        }
        pending["content_sha256"] = content_hash(pending)
        target = agent / generation["pending_target"].replace("history/", "project/orchestration/history/", 1)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(document_bytes(pending))
    shutil.rmtree(agent / "_runtime/orchestration")
    fresh, fresh_binding = fixture(agent)
    return fresh, fresh_binding, lease, result, index


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, lease, interrupted_result, _index = interrupted(agent, "after-publish")
        current = paths(agent, lease)
        planned = service.plan_durable_retirement_recovery("lease", lease["lease_id"])
        plan = planned.get("plan", {})
        cases.append(("DR3-01-published-history-plans-convergence", has(interrupted_result, "RETIREMENT_APPLY_INTERRUPTED") and plan.get("input", {}).get("action") == "finish-lease-retirement" and current["pending"].is_file() and not current["head"].exists()))
        recovered = service.apply_durable_retirement_recovery(plan, True)
        next_lease = issue(service, binding, 2)
        cases.append(("DR3-02-publish-window-converges-monotonic", recovered.get("ok") is True and not current["live"].exists() and not current["admissions"].exists() and not current["pending"].exists() and next_lease.get("lease", {}).get("generation") == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, lease, _result, _index = interrupted(agent, "after-head-anchor")
        planned = service.plan_durable_retirement_recovery("lease", lease["lease_id"])
        recovered = service.apply_durable_retirement_recovery(planned["plan"], True)
        cases.append(("DR3-03-anchor-written-head-old-converges", recovered.get("ok") is True and issue(service, binding, 2).get("lease", {}).get("generation") == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        plan = service.plan_retirement("lease", lease["lease_id"])["plan"]
        service.apply_retirement(plan, True, test_fail_stage="after-head-anchor")
        index_path = next((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json"))
        generation = json.loads(index_path.read_text(encoding="utf-8"))["lease_generation"]
        target = agent / generation["head_target"].replace("history/", "project/orchestration/history/", 1)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(document_bytes(generation["head"]))
        shutil.rmtree(agent / "_runtime/orchestration")
        fresh, fresh_binding = fixture(agent)
        planned = fresh.plan_durable_retirement_recovery("lease", lease["lease_id"])
        recovered = fresh.apply_durable_retirement_recovery(planned["plan"], True)
        cases.append(("DR3-04-head-written-pending-remains-converges", recovered.get("ok") is True and not paths(agent, lease)["pending"].exists() and issue(fresh, fresh_binding, 2).get("lease", {}).get("generation") == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, lease, _result, _index = interrupted(agent, "after-live-removal")
        current = paths(agent, lease)
        planned = service.plan_durable_retirement_recovery("lease", lease["lease_id"])
        cases.append(("DR3-05-head-complete-residual-admissions-converge", not current["live"].exists() and current["admissions"].is_dir() and service.apply_durable_retirement_recovery(planned["plan"], True).get("ok") is True and not current["admissions"].exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True)
        shutil.rmtree(agent / "_runtime/orchestration")
        fresh, _ = fixture(agent)
        before = state(agent)
        terminal_state = fresh.plan_durable_retirement_recovery("lease", lease["lease_id"])
        cases.append(("DR3-06-finalized-lease-history-terminal", terminal_state.get("terminal", {}).get("status") == "finalized" and state(agent) == before))

    for name, target_key in (("DR3-07-corrupt-head-conflicts", "head"), ("DR3-08-corrupt-anchor-conflicts", "anchor"), ("DR3-09-corrupt-pending-conflicts", "pending")):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            stage = "after-live-removal" if target_key == "head" else "after-head-anchor"
            service, _binding, lease, _result, index = interrupted(agent, stage)
            current = paths(agent, lease)
            target = current[target_key] if target_key != "anchor" else agent / index["lease_generation"]["anchor_target"].replace("history/", "project/orchestration/history/", 1)
            target.write_text("{}\n", encoding="utf-8")
            before = state(agent)
            cases.append((name, has(service.plan_durable_retirement_recovery("lease", lease["lease_id"]), "DURABLE_LEASE_GENERATION_CONFLICT") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, lease, _result, _index = interrupted(agent, "after-publish")
        paths(agent, lease)["pending"].unlink()
        cases.append(("DR3-10-history-head-old-without-pending-conflicts", has(service.plan_durable_retirement_recovery("lease", lease["lease_id"]), "DURABLE_LEASE_GENERATION_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, lease, result, _index = interrupted(agent, "before-publish-hard-loss")
        current = paths(agent, lease)
        planned = service.plan_durable_retirement_recovery("lease", lease["lease_id"])
        recovered = service.apply_durable_retirement_recovery(planned["plan"], True)
        retry = service.apply_retirement(service.plan_retirement("lease", lease["lease_id"])["plan"], True)
        next_lease = issue(service, binding, 2)
        cases.append(("DR3-11-prepublish-pending-safe-rollback", has(result, "RETIREMENT_APPLY_INTERRUPTED") and planned.get("plan", {}).get("input", {}).get("action") == "discard-lease-pending" and recovered.get("ok") is True and retry.get("ok") is True and not current["pending"].exists() and next_lease.get("lease", {}).get("generation") == 2))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, lease, _result, _index = interrupted(agent, "before-publish-hard-loss")
        paths(agent, lease)["live"].write_text("{}\n", encoding="utf-8")
        cases.append(("DR3-12-prepublish-changed-live-conflicts", has(service.plan_durable_retirement_recovery("lease", lease["lease_id"]), "DURABLE_LEASE_GENERATION_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, lease, _result, _index = interrupted(agent, "before-publish-hard-loss")
        (paths(agent, lease)["pending"].parent / "unrecognized.json").write_text("{}\n", encoding="utf-8")
        cases.append(("DR3-13-prepublish-unrecognized-evidence-conflicts", has(service.plan_durable_retirement_recovery("lease", lease["lease_id"]), "DURABLE_LEASE_GENERATION_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, lease, _result, _index = interrupted(agent, "after-publish")
        plan = service.plan_durable_retirement_recovery("lease", lease["lease_id"])["plan"]
        paths(agent, lease)["pending"].write_text("{}\n", encoding="utf-8")
        cases.append(("DR3-14-stale-generation-plan-blocked", has(service.apply_durable_retirement_recovery(plan, True), "DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, lease, _result, _index = interrupted(agent, "after-publish", second_generation=True)
        recovered = service.apply_durable_retirement_recovery(service.plan_durable_retirement_recovery("lease", lease["lease_id"])["plan"], True)
        next_lease = issue(service, binding, 4)
        head = json.loads(paths(agent, lease)["head"].read_text(encoding="utf-8"))
        cases.append(("DR3-15-existing-head-chain-advances-once", recovered.get("ok") is True and head.get("maximum_generation") == 2 and next_lease.get("lease", {}).get("generation") == 3))
        cases.append(("DR3-16-terminal-replay-no-double-advance", service.plan_durable_retirement_recovery("lease", lease["lease_id"]).get("terminal", {}).get("status") == "finalized" and head == json.loads(paths(agent, lease)["head"].read_text(encoding="utf-8"))))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
