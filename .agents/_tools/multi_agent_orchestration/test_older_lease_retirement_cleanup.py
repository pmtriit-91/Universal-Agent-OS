#!/usr/bin/env python3
"""L1 older committed lease-retirement cleanup oracle."""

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

from multi_agent_orchestration.contracts import content_hash
from multi_agent_orchestration.test_live_inventory import fixture, has, issue, state, terminal


def locations(agent: Path, lease: dict) -> dict[str, Path]:
    task_id = lease["task_id"]
    retirement = json.loads(
        (agent / f"project/orchestration/history/lease/{lease['lease_id']}/retirement.json").read_text(encoding="utf-8")
    )
    return {
        "live": agent / f"project/orchestration/leases/{lease['lease_id']}.json",
        "admissions": agent / f"project/orchestration/admissions/lease/{lease['lease_id']}",
        "head": agent / f"project/orchestration/history/indexes/lease-generation/{task_id}.json",
        "pending": agent / f"project/orchestration/history/indexes/lease-generation-evidence/{task_id}/pending.json",
        "anchor": agent / f"project/orchestration/history/indexes/lease-generation-evidence/{task_id}/{retirement['retirement_id']}.json",
    }


def chain(agent: Path):
    service, binding = fixture(agent)
    first = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
    interrupted = service.apply_retirement(
        service.plan_retirement("lease", first["lease_id"])["plan"],
        True,
        test_fail_stage="after-generation-head",
    )
    first_paths = locations(agent, first)
    head_one = first_paths["head"].read_bytes()
    shutil.rmtree(agent / "_runtime/orchestration")
    fresh, fresh_binding = fixture(agent)
    second = terminal(fresh, issue(fresh, fresh_binding, 2)["lease"], 3)["lease"]
    retired_second = fresh.apply_retirement(fresh.plan_retirement("lease", second["lease_id"])["plan"], True)
    head_two = first_paths["head"].read_bytes()
    shutil.rmtree(agent / "_runtime/orchestration")
    recovered, recovered_binding = fixture(agent)
    return recovered, recovered_binding, first, second, interrupted, retired_second, first_paths, head_one, head_two


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, first, second, interrupted, retired_second, paths, head_one, head_two = chain(agent)
        cases.append(("L1-01-exact-partial-chain-reached", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and paths["live"].is_file() and paths["admissions"].is_dir() and head_one != head_two and retired_second.get("ok") is True))
        planned = service.plan_durable_retirement_recovery("lease", first["lease_id"])
        applied = service.apply_durable_retirement_recovery(planned.get("plan", {}), True)
        cases.append(("L1-02-older-retirement-finalizes", planned.get("plan", {}).get("input", {}).get("lease_generation", {}).get("phase") == "finish-older-history" and applied.get("reason_codes") == ["DURABLE_LEASE_OLDER_RETIREMENT_FINALIZED"]))
        cases.append(("L1-03-newer-head-byte-identical", paths["head"].read_bytes() == head_two))
        cases.append(("L1-04-only-old-residue-removed", not paths["live"].exists() and not paths["admissions"].exists() and (agent / f"project/orchestration/history/lease/{second['lease_id']}").is_dir()))
        cases.append(("L1-05-next-generation-remains-monotonic", issue(service, binding, 4).get("lease", {}).get("generation") == 3))

    for name, field, value in (
        ("L1-06-tampered-old-anchor-fails-closed", "record_id", "lease-" + "f" * 24),
        ("L1-07-cross-project-old-anchor-fails-closed", "project_id", "copied-project"),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _binding, first, _second, _interrupted, _retired_second, paths, _head_one, _head_two = chain(agent)
            anchor = json.loads(paths["anchor"].read_text(encoding="utf-8"))
            anchor[field] = value
            anchor["content_sha256"] = content_hash(anchor)
            paths["anchor"].write_text(json.dumps(anchor, sort_keys=True, separators=(",", ":")) + "\n", encoding="utf-8")
            before = state(agent)
            result = service.plan_durable_retirement_recovery("lease", first["lease_id"])
            cases.append((name, has(result, "DURABLE_LEASE_GENERATION_CONFLICT") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _binding, first, _second, _interrupted, _retired_second, paths, _head_one, _head_two = chain(agent)
        paths["pending"].write_text("{}\n", encoding="utf-8")
        before = state(agent)
        result = service.plan_durable_retirement_recovery("lease", first["lease_id"])
        cases.append(("L1-08-incompatible-pending-fails-closed", has(result, "DURABLE_LEASE_GENERATION_CONFLICT") and state(agent) == before))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
