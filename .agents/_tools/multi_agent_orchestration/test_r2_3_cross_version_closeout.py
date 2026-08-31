#!/usr/bin/env python3
"""V1X direct historical graph and certificate-reserve integration witnesses."""

from __future__ import annotations

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    ADMISSION_PROGRESS_LIMIT,
    LIVE_RECORD_LIMIT,
)
from multi_agent_orchestration.test_certificate_capacity_compatibility import (
    append_legacy,
)
from multi_agent_orchestration.test_certificate_capacity_transactions import (
    authority as certificate_authority,
)
from multi_agent_orchestration.test_certificate_capacity_transactions import (
    certificates,
    set_limits,
)
from multi_agent_orchestration.test_certificate_capacity_transactions import (
    fixture as certificate_fixture,
)
from multi_agent_orchestration.test_certificate_capacity_transactions import (
    issue as issue_certificate_lease,
)
from multi_agent_orchestration.test_graph_legacy_bootstrap import (
    T1,
    graph,
)
from multi_agent_orchestration.test_graph_legacy_bootstrap import (
    fixture as graph_fixture,
)
from multi_agent_orchestration.test_live_inventory import has

HISTORICAL_HEAD = "681ceb53b43a3247c324ae3ea786d1c3194b0c90"
HISTORICAL_SCHEMA_SHA256 = "26699b97006cb82121625bc0f8b5004afa1100ce87127df5ba980c10650231b1"

HISTORICAL_PRODUCER = r"""
import json, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

tools, agent, result = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
sys.path.insert(0, str(tools))
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B, HEAD = "a" * 64, "b" * 64, "c" * 40
T0 = "2026-08-30T12:00:00Z"
snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A,
            "genesis_revision": 2, "genesis_source_sha256": SHA_B}
task = {"id": "task_one", "title": "Bounded", "owner": "worker-one",
        "scope": ["src/example.py"], "base_commit": HEAD, "status": "active",
        "claimed_at": T0, "updated_at": T0, "evidence": []}
ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task],
          "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
context = {"authoritative": True, "freshness_state": "FRESH", "git_head": HEAD,
           "task_ids": ["task_one"], "active_task_ledger_sha256": SHA_A,
           "capability_registry_sha256": SHA_B, "context_manifest_sha256": SHA_A}
agent.joinpath("project/orchestration").mkdir(parents=True)
service = OrchestrationService(agent, lambda: HEAD,
                               lambda: datetime(2026, 8, 30, 12, tzinfo=timezone.utc))
service._canonical_authority_inputs = lambda: (snapshot, ledger, registry, context)
authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD,
                                       capability_id="standard_feature",
                                       acceptance_oracle={"oracle_id": "historical-r2-1", "kind": "tests",
                                                          "reference": "tests/r2-1", "sha256": SHA_A})
binding = authority["bindings"]
node = {"task_id": "task_one", "task_sha256": binding["task_sha256"],
        "scope_sha256": binding["scope_sha256"], "depends_on": []}
authorities = {"task_one": authority["authority_sha256"]}
ids = []
for offset in range(258):
    created = (datetime(2026, 8, 30, 12, tzinfo=timezone.utc)
               + timedelta(seconds=offset)).isoformat().replace("+00:00", "Z")
    built = service.build_graph("universal-agent-os", SHA_A, HEAD, offset + 1, created,
                                [node], authorities_by_task=authorities)
    graph = built.get("graph", {})
    planned = service.plan_state(f"graphs/{graph.get('graph_id')}.json", graph, SHA_A)
    applied = service.apply_state(planned.get("plan", {}), True, SHA_A)
    if not applied.get("ok"):
        raise SystemExit(json.dumps({"ok": False, "offset": offset, "result": applied}))
    ids.append(graph["graph_id"])
result.write_text(json.dumps({"ok": True, "count": len(ids), "ids": ids}) + "\n")
"""


def live_graph_count(agent: Path) -> int:
    canonical = agent / "project/orchestration/graph.json"
    return int(canonical.is_file()) + len(
        list((agent / "project/orchestration/graphs").glob("*.json"))
    )


def historical_graph_repair() -> list[tuple[str, bool]]:
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        archived = subprocess.run(
            ["git", "archive", "--format=tar", HISTORICAL_HEAD, ".agents"],
            cwd=ROOT,
            check=True,
            stdout=subprocess.PIPE,
        ).stdout
        historical = root / "historical"
        historical.mkdir()
        with tarfile.open(fileobj=io.BytesIO(archived), mode="r:") as bundle:
            bundle.extractall(historical)
        agent = root / "state/.agents"
        producer_result = root / "historical-result.json"
        subprocess.run(
            [
                sys.executable,
                "-c",
                HISTORICAL_PRODUCER,
                str(historical / ".agents/_tools"),
                str(agent),
                str(producer_result),
            ],
            cwd=historical,
            check=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            timeout=120,
        )
        produced = json.loads(producer_result.read_text(encoding="utf-8"))
        historical_schema = subprocess.run(
            ["git", "show", f"{HISTORICAL_HEAD}:.agents/core/contracts/orchestration-graph.schema.json"],
            cwd=ROOT,
            check=True,
            stdout=subprocess.PIPE,
        ).stdout
        import hashlib

        schema_matches = hashlib.sha256(historical_schema).hexdigest() == HISTORICAL_SCHEMA_SHA256
        service, authorities, binding = graph_fixture(agent)
        candidate = graph(service, authorities, binding, 1, T1)
        selected = produced["ids"][:3]
        boot = service.apply_graph_bootstrap(
            service.plan_graph_bootstrap(candidate, selected[0])["plan"], True
        )
        before_first = live_graph_count(agent)
        first = service.apply_graph_repair(service.plan_graph_repair(selected[1])["plan"], True)
        after_first = live_graph_count(agent)
        second = service.apply_graph_repair(service.plan_graph_repair(selected[2])["plan"], True)
        after_second = live_graph_count(agent)
        return [
            (
                "V1X-H01-exact-r2-1-public-state-recognized",
                produced.get("ok") is True
                and produced.get("count") == LIVE_RECORD_LIMIT + 2
                and schema_matches
                and boot.get("ok") is True,
            ),
            (
                "V1X-H02-current-repair-strictly-converges-r2-1-state",
                first.get("ok") is True
                and second.get("ok") is True
                and before_first == LIVE_RECORD_LIMIT + 2
                and after_first == LIVE_RECORD_LIMIT + 1
                and after_second == LIVE_RECORD_LIMIT,
            ),
        ]


def certificate_cross_root() -> list[tuple[str, bool]]:
    set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)
    try:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _, _ = certificate_fixture(agent)
            lease = issue_certificate_lease(service)
            target = f"leases/{lease['lease_id']}.json"
            append_legacy(agent, "lease", lease, target, ADMISSION_PROGRESS_LIMIT)
            terminal = service.lease(
                "expire", lease, observed_at="2026-08-27T04:00:00Z"
            )["lease"]
            lineage = certificates(agent, "lease", lease["lease_id"])
            os.environ["AGENT_OS_TEST_MODE"] = "1"
            interrupted = service.apply_retirement(
                service.plan_retirement("lease", lease["lease_id"])["plan"],
                True,
                test_fail_stage="after-publish",
            )
            os.environ.pop("AGENT_OS_TEST_MODE", None)
            shutil.rmtree(agent / "_runtime/orchestration")
            fresh, _, _ = certificate_fixture(agent)
            binding = certificate_authority(fresh)
            planned = fresh.plan_durable_retirement_recovery("lease", lease["lease_id"])
            recovered = fresh.apply_durable_retirement_recovery(planned.get("plan", {}), True)
            history = agent / f"project/orchestration/history/lease/{lease['lease_id']}"
            archived = list((history / "admissions").glob("*.json"))
            next_lease = fresh.lease(
                "issue",
                [],
                binding=binding,
                holder_id="worker-next",
                issued_at="2026-08-27T04:00:01Z",
                expires_at="2026-08-27T05:00:01Z",
            )
            return [
                (
                    "V1X-J01-certificate-4097-durable-retirement-recovery",
                    len(lineage) == ADMISSION_PHYSICAL_LIMIT
                    and terminal["status"] == "expired"
                    and has(interrupted, "RETIREMENT_APPLY_INTERRUPTED")
                    and recovered.get("ok") is True
                    and len(archived) == ADMISSION_PHYSICAL_LIMIT
                    and not (agent / target.replace("leases/", "project/orchestration/leases/", 1)).exists(),
                ),
                (
                    "V1X-J02-no-4098-and-next-lifecycle-operation-works",
                    len(archived) == ADMISSION_PHYSICAL_LIMIT
                    and next_lease.get("ok") is True
                    and next_lease.get("lease", {}).get("generation") == 2,
                ),
            ]
    finally:
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)


def main() -> int:
    cases = [*historical_graph_repair(), *certificate_cross_root()]
    failed = [name for name, passed in cases if not passed]
    print(
        json.dumps(
            {"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed},
            indent=2,
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
