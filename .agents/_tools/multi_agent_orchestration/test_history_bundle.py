#!/usr/bin/env python3
"""B3c focused exact immutable history-bundle verification."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import document_bytes
from multi_agent_orchestration.test_live_inventory import fixture, has, issue, terminal


def retired_fixture(agent: Path):
    service, binding = fixture(agent)
    closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
    plan = service.plan_retirement("lease", closed["lease_id"])["plan"]
    result = service.apply_retirement(plan, True)
    return service, binding, closed, result


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        closed = terminal(service, issue(service, binding, 0)["lease"], 1)["lease"]
        plan = service.plan_retirement("lease", closed["lease_id"])["plan"]
        snapshot = service._retirement._snapshot("lease", closed["lease_id"])
        receipt = service._retirement._receipt(plan, snapshot, "f" * 24)
        path = agent / f"project/orchestration/history/lease/{closed['lease_id']}/retirement.json"
        path.parent.mkdir(parents=True)
        path.write_bytes(document_bytes(receipt))
        result = service.lease("revoke", closed, generation=closed["generation"], revoked_at="2026-08-27T05:02:00Z")
        cases.append(("B3C-01-shell-only-tombstone-not-authority", has(result, "HISTORY_BUNDLE_INVALID") and (agent / f"project/orchestration/leases/{closed['lease_id']}.json").is_file()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        result = service.lease("revoke", closed, generation=closed["generation"], revoked_at="2026-08-27T05:02:00Z")
        cases.append(("B3C-02-complete-bundle-is-retirement-authority", has(result, "ORCHESTRATION_RECORD_RETIRED")))

        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        (history / "record.json").write_text("{}\n", encoding="utf-8")
        cases.append(("B3C-03-corrupt-archived-record-rejected", has(service.lease("revoke", closed, generation=1, revoked_at="2026-08-27T05:03:00Z"), "HISTORY_BUNDLE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        next((history / "admissions").glob("*.json")).unlink()
        cases.append(("B3C-04-missing-lineage-certificate-rejected", has(service.lease("revoke", closed, generation=1, revoked_at="2026-08-27T05:03:00Z"), "HISTORY_BUNDLE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        (history / "extra.json").write_text("{}\n", encoding="utf-8")
        cases.append(("B3C-05-extra-bundle-member-rejected", has(service.lease("revoke", closed, generation=1, revoked_at="2026-08-27T05:03:00Z"), "HISTORY_BUNDLE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        live = issue(service, binding, 0)["lease"]
        unrelated = agent / "project/orchestration/history/lease/lease-ffffffffffffffffffffffff"
        unrelated.mkdir(parents=True)
        (unrelated / "retirement.json").write_text("{}\n", encoding="utf-8")
        heartbeat = service.lease("heartbeat", live, generation=1, heartbeat_at="2026-08-27T05:01:00Z")
        cases.append(("B3C-06-unrelated-corruption-remains-local", heartbeat.get("ok") is True))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        history = agent / f"project/orchestration/history/lease/{closed['lease_id']}"
        shadow = history.parent / "shadow"
        shutil.copytree(history, shadow)
        shutil.rmtree(history)
        history.symlink_to(shadow, target_is_directory=True)
        rejected = service.lease("revoke", closed, generation=1, revoked_at="2026-08-27T05:03:00Z")
        cases.append(("B3C-07-symlinked-bundle-rejected", has(rejected, "HISTORY_BUNDLE_INVALID") or has(rejected, "TRANSACTION_PATH_UNSAFE")))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
