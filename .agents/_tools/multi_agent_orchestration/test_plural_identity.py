#!/usr/bin/env python3
"""I1 focused plural target/document identity invariant."""

from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import canonical_bytes, content_hash
from test_live_inventory import (
    BUDGET,
    EVIDENCE,
    ORACLE,
    PRODUCER,
    SHA_A,
    VALIDATOR,
    fixture,
    issue,
)

REASON = "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"
IDENTIFIERS = {
    "graph": "graph_id",
    "lease": "lease_id",
    "attempt": "attempt_id",
    "validation": "validation_id",
}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def graph(service, binding: dict, generation: int) -> dict:
    nodes = [
        {
            "task_id": "task_one",
            "task_sha256": binding["task_sha256"],
            "scope_sha256": binding["scope_sha256"],
            "depends_on": [],
        }
    ]
    return service.build_graph(
        "universal-agent-os",
        SHA_A,
        "c" * 40,
        generation,
        f"2026-08-27T05:00:0{generation}Z",
        nodes,
        authorities_by_task={"task_one": binding["authority_sha256"]},
    )["graph"]


def persist(service, target: str, document: dict) -> dict:
    planned = service.plan_state(target, document, SHA_A)
    assert planned.get("ok") is True, planned
    return service.apply_state(planned["plan"], True, SHA_A)


def populated(agent: Path) -> tuple[object, dict[str, dict]]:
    (agent / "project/orchestration").mkdir(parents=True)
    service, binding = fixture(agent)
    graph_record = graph(service, binding, 1)
    assert persist(service, f"graphs/{graph_record['graph_id']}.json", graph_record).get("ok")
    lease = issue(service, binding, 0)["lease"]
    attempt = service.attempt(
        "create",
        lease,
        budget=BUDGET,
        created_at="2026-08-27T05:00:01Z",
        evidence_tuple_sha256=SHA_A,
    )["attempt"]
    attempt = service.attempt(
        "transition",
        attempt,
        lease=lease,
        target="running",
        observed_at="2026-08-27T05:00:02Z",
    )["attempt"]
    evidence_refs = [
        {"reference": EVIDENCE[0]["reference"], "sha256": EVIDENCE[0]["sha256"]}
    ]
    attempt = service.attempt(
        "transition",
        attempt,
        lease=lease,
        target="succeeded",
        observed_at="2026-08-27T05:00:03Z",
        evidence_refs=evidence_refs,
    )["attempt"]
    validation = service.validate(
        attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass"
    )["validation"]
    return service, {
        "graph": graph_record,
        "lease": lease,
        "attempt": attempt,
        "validation": validation,
    }


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service, binding = fixture(agent)
        candidate = graph(service, binding, 1)
        before = agent.exists() and sorted(str(path) for path in agent.rglob("*"))
        planned = service.plan_state("graphs/alias.json", candidate, SHA_A)
        after = agent.exists() and sorted(str(path) for path in agent.rglob("*"))
        cases.append(("I1-01-public-plan-rejects-zero-write", has(planned, REASON) and before == after))

        valid = service.plan_state(f"graphs/{candidate['graph_id']}.json", candidate, SHA_A)
        forged = copy.deepcopy(valid["plan"])
        forged["input"]["target"] = "graphs/alias.json"
        forged["plan_id"] = hashlib.sha256(canonical_bytes(forged["input"])).hexdigest()[:24]
        forged["content_sha256"] = content_hash(forged)
        applied = service.apply_state(forged, True, SHA_A)
        transaction_root = agent / "_runtime/orchestration/transactions"
        cases.append(
            (
                "I1-02-public-apply-rejects-before-residue",
                has(applied, REASON)
                and not (agent / "project/orchestration/graphs/alias.json").exists()
                and not (agent / "project/orchestration/admissions/graph").exists()
                and not transaction_root.exists(),
            )
        )

    for kind, identifier in IDENTIFIERS.items():
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, records = populated(agent)
            record = records[kind]
            original = agent / f"project/orchestration/{kind}s/{record[identifier]}.json"
            alias = agent / f"project/orchestration/{kind}s/alias.json"
            original.rename(alias)
            _inventory, inventory_error = service._transactions._record_inventory(kind, identifier)
            _matched, exact_error = service._transactions._exact_record(kind, identifier, "alias")
            cases.append(
                (
                    f"I1-{len(cases) + 1:02d}-{kind}-persisted-mismatch-closed",
                    inventory_error == REASON and exact_error == REASON,
                )
            )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service, binding = fixture(agent)
        first, second = graph(service, binding, 1), graph(service, binding, 2)
        applied_first = persist(service, "graph.json", first)
        applied_second = persist(service, "graph.json", second)
        cases.append(
            (
                "I1-07-canonical-singular-supersession-legal",
                applied_first.get("ok") is True
                and applied_second.get("ok") is True
                and service._transactions.admitted_record("graph", second).get("ok") is True
                and (agent / f"project/orchestration/history/graph/{first['graph_id']}").is_dir(),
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
