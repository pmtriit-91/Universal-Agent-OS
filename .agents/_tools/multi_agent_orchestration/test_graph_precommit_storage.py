#!/usr/bin/env python3
"""G1A1 focused durable graph bootstrap precommit storage contract."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import (
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
)
from multi_agent_orchestration.graph_precommit import GraphBootstrapPrecommit
from multi_agent_orchestration.transactions import _hash
from test_graph_legacy_bootstrap import SHA_A, T0, T1, fixture, graph


def persist(service, record: dict) -> None:
    target = f"graphs/{record['graph_id']}.json"
    plan = service.plan_state(target, record, SHA_A)["plan"]
    applied = service.apply_state(plan, True, SHA_A)
    assert applied.get("ok") is True, applied


def prepared(agent: Path):
    service, authorities, binding = fixture(agent)
    old = graph(service, authorities, binding, 1, T0)
    candidate = graph(service, authorities, binding, 2, T1)
    persist(service, old)
    record_path = agent / f"project/orchestration/graphs/{old['graph_id']}.json"
    certificate_path = next(
        (agent / f"project/orchestration/admissions/graph/{old['graph_id']}").glob("*.json")
    )
    record_raw, certificate_raw = record_path.read_bytes(), certificate_path.read_bytes()
    certificate = json.loads(certificate_raw)
    authority = service._transactions._authority()
    inputs = {
        "operation": "bootstrap-canonical-graph",
        "candidate": candidate,
        "candidate_sha256": _hash(document_bytes(candidate)),
        "retired_graph_id": old["graph_id"],
        "original_target": f"graphs/{old['graph_id']}.json",
        "record_sha256": _hash(record_raw),
        "record_content_sha256": old["content_sha256"],
        "admission_files": [
            {
                "path": admission_certificate_path(certificate),
                "sha256": _hash(certificate_raw),
            }
        ],
        "authority": {
            field: authority[field]
            for field in (
                "project_id",
                "binding_sha256",
                "genesis_revision",
                "genesis_source_sha256",
            )
        },
        "retired_at": T1,
        "expires_at": "2026-08-30T13:01:00Z",
    }
    plan_id = _hash(canonical_bytes(inputs))[:24]
    plan = {
        "schema_version": 1,
        "plan_id": plan_id,
        "status": "pending-approval",
        "input": inputs,
    }
    plan["content_sha256"] = content_hash(plan)
    snapshot = {
        "record": old,
        "record_bytes": record_raw,
        "certificates": [certificate],
        "certificate_bytes": [certificate_raw],
    }
    return service, plan, snapshot


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, plan, snapshot = prepared(agent)
        store = GraphBootstrapPrecommit(service._transactions)
        published = store.publish(plan, snapshot)
        cases.append(
            (
                "G1A1-01-fixed-bounded-bundle-published",
                published.get("ok") is True
                and store.path == agent / "project/orchestration/maintenance/graph-bootstrap-precommit"
                and {path.name for path in store.path.iterdir()}
                == {"plan.json", "record.json", "candidate.json", "admissions"},
            )
        )

        shutil.rmtree(agent / "_runtime/orchestration")
        loaded, error = store.load(expected_plan=plan)
        cases.append(
            (
                "G1A1-02-runtime-loss-loads-exact-bytes",
                error is None
                and loaded is not None
                and loaded["record_bytes"] == snapshot["record_bytes"]
                and loaded["certificate_bytes"] == snapshot["certificate_bytes"]
                and loaded["candidate"] == plan["input"]["candidate"],
            )
        )

        inventory, inventory_error = service._transactions._record_inventory(
            "graph", "graph_id"
        )
        cases.append(
            (
                "G1A1-03-precommit-is-not-current-or-history",
                inventory_error is None
                and [record["graph_id"] for _target, record in inventory]
                == [snapshot["record"]["graph_id"]],
            )
        )
        cases.append(
            (
                "G1A1-04-same-plan-publish-idempotent",
                store.publish(plan, snapshot).get("reason_codes")
                == ["GRAPH_BOOTSTRAP_PRECOMMIT_UNCHANGED"],
            )
        )

        conflicting = json.loads(json.dumps(plan))
        conflicting["input"]["expires_at"] = "2026-08-30T13:02:00Z"
        conflicting["plan_id"] = _hash(canonical_bytes(conflicting["input"]))[:24]
        conflicting["content_sha256"] = content_hash(conflicting)
        conflict = store.publish(conflicting, snapshot)
        cases.append(
            (
                "G1A1-05-competing-precommit-rejected",
                conflict.get("reason_codes") == ["GRAPH_MAINTENANCE_RECOVERY_REQUIRED"],
            )
        )

        certificate_path = next((store.path / "admissions").glob("*.json"))
        certificate_raw = certificate_path.read_bytes()
        certificate_path.write_text("{}\n", encoding="utf-8")
        _tampered, tamper_error = store.load()
        cases.append(
            (
                "G1A1-06-tampered-precommit-fails-closed",
                tamper_error == "GRAPH_MAINTENANCE_PRECOMMIT_INVALID",
            )
        )
        certificate_path.write_bytes(certificate_raw)
        cleared = store.clear(plan["plan_id"])
        cases.append(
            (
                "G1A1-07-atomic-clear-removes-authoritative-path",
                cleared.get("ok") is True and not store.path.exists(),
            )
        )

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
