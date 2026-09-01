#!/usr/bin/env python3
"""T1 strict state-target enforcement at generic and internal transaction boundaries."""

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
from multi_agent_orchestration.transactions import OrchestrationTransactions
from test_live_inventory import HEAD, SHA_A, fixture
from test_plural_identity import graph

REASON = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
IDENTIFIERS = {
    "graph": "graph_id",
    "lease": "lease_id",
    "attempt": "attempt_id",
    "validation": "validation_id",
}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def snapshot(root: Path) -> dict[str, str]:
    if not root.exists():
        return {}
    result: dict[str, str] = {}
    for path in root.rglob("*"):
        relative = str(path.relative_to(root))
        result[relative] = (
            "directory"
            if path.is_dir()
            else hashlib.sha256(path.read_bytes()).hexdigest()
        )
    return result


def graph_fixture(agent: Path):
    (agent / "project/orchestration").mkdir(parents=True)
    service, binding = fixture(agent)
    return service._transactions, graph(service, binding, 1)


def manual_target(plan: dict, target: str) -> dict:
    candidate = copy.deepcopy(plan)
    candidate["input"]["target"] = target
    candidate["plan_id"] = hashlib.sha256(
        canonical_bytes(candidate["input"])
    ).hexdigest()[:24]
    candidate["content_sha256"] = content_hash(candidate)
    return candidate


def main() -> int:
    cases: list[tuple[str, bool]] = []

    for kind, identifier in IDENTIFIERS.items():
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            store, runtime = root / "store", root / "runtime"
            store.mkdir()
            transactions = OrchestrationTransactions(store, runtime, lambda: HEAD)
            record_id = f"{kind}-" + "1" * 24
            document = {identifier: record_id}
            before = snapshot(root)
            nested = transactions.plan(
                f"{kind}s/nested/{record_id}.json", document, SHA_A
            )
            cases.append(
                (
                    f"T1-{len(cases) + 1:02d}-{kind}-nested-plan-zero-write",
                    has(nested, REASON) and snapshot(root) == before,
                )
            )
            shadow = transactions.plan(f"shadow/{kind}.json", document, SHA_A)
            cases.append(
                (
                    f"T1-{len(cases) + 1:02d}-{kind}-shadow-plan-zero-write",
                    has(shadow, REASON) and snapshot(root) == before,
                )
            )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transactions, record = graph_fixture(agent)
        canonical = transactions.plan(
            f"graphs/{record['graph_id']}.json", record, SHA_A
        )["plan"]
        candidate = manual_target(
            canonical, f"graphs/nested/{record['graph_id']}.json"
        )
        before = snapshot(agent)
        result = transactions.apply(
            candidate,
            True,
            SHA_A,
            admission={
                "kind": "graph",
                "record_id": record["graph_id"],
                "context_authority_sha256": SHA_A,
            },
        )
        cases.append(
            (
                "T1-09-manually-constructed-apply-zero-write",
                has(result, REASON) and snapshot(agent) == before,
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transactions, record = graph_fixture(agent)
        before = snapshot(agent)
        prepared = transactions._prepare_certificate(
            "replace-orchestration-json",
            "graph",
            f"graphs/nested/{record['graph_id']}.json",
            record,
            None,
            "1" * 24,
            "2" * 24,
            SHA_A,
        )
        cases.append(
            (
                "T1-10-prepare-certificate-defense-zero-write",
                has(prepared, REASON) and snapshot(agent) == before,
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transactions, record = graph_fixture(agent)
        before = snapshot(agent)
        committed = transactions._commit_record(
            "replace-orchestration-json",
            "graph",
            "graph_id",
            f"graphs/nested/{record['graph_id']}.json",
            record,
            SHA_A,
        )
        cases.append(
            (
                "T1-11-internal-commit-defense-zero-write",
                has(committed, REASON) and snapshot(agent) == before,
            )
        )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        store, runtime = root / "store", root / "runtime"
        store.mkdir()
        transactions = OrchestrationTransactions(store, runtime, lambda: HEAD)
        planned = transactions.plan("nested/payload.json", {"value": 1}, SHA_A)
        applied = transactions.apply(planned.get("plan"), True, SHA_A)
        cases.append(
            (
                "T1-12-generic-non-state-nested-remains-legal",
                planned.get("ok") is True
                and applied.get("ok") is True
                and json.loads((store / "nested/payload.json").read_text())
                == {"value": 1},
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transactions, record = graph_fixture(agent)
        target = f"graphs/{record['graph_id']}.json"
        planned = transactions.plan(target, record, SHA_A)
        applied = transactions.apply(
            planned.get("plan"),
            True,
            SHA_A,
            admission={
                "kind": "graph",
                "record_id": record["graph_id"],
                "context_authority_sha256": SHA_A,
            },
        )
        cases.append(
            (
                "T1-13-canonical-direct-plural-admission-remains-legal",
                planned.get("ok") is True
                and applied.get("ok") is True
                and (agent / f"project/orchestration/{target}").is_file()
                and any(
                    (
                        agent
                        / f"project/orchestration/admissions/graph/{record['graph_id']}"
                    ).glob("*.json")
                ),
            )
        )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        store, runtime = root / "store", root / "runtime"
        store.mkdir()
        transactions = OrchestrationTransactions(store, runtime, lambda: HEAD)
        record_id = "graph-" + "3" * 24
        identity = transactions.plan(
            "graphs/alias.json", {"graph_id": record_id}, SHA_A
        )
        cases.append(
            (
                "T1-14-plural-identity-reason-preserved",
                has(identity, "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"),
            )
        )

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        transactions, record = graph_fixture(agent)
        planned = transactions.plan("nested/payload.json", record, SHA_A)
        before = snapshot(agent)
        applied = transactions.apply(
            planned.get("plan"),
            True,
            SHA_A,
            admission={
                "kind": "graph",
                "record_id": record["graph_id"],
                "context_authority_sha256": SHA_A,
            },
        )
        cases.append(
            (
                "T1-15-explicit-state-admission-rejects-generic-target",
                has(applied, REASON) and snapshot(agent) == before,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(
        json.dumps(
            {
                "ok": not failed,
                "passed": len(cases) - len(failed),
                "total": len(cases),
                "failed": failed,
            },
            indent=2,
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
