#!/usr/bin/env python3
"""R2.7 strict singular bound-identifier mutation boundary."""

from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration.contracts import (
    IDENTIFIERS,
    canonical_bytes,
    classify_state_mutation_target,
    content_hash,
    state_record_kind,
    validate_state_mutation_preflight,
)
from multi_agent_orchestration.transactions import OrchestrationTransactions
from test_live_inventory import HEAD, SHA_A, fixture

NONCANONICAL = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
MISMATCH = "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"


def has(result: dict[str, Any], code: str) -> bool:
    return code in result.get("reason_codes", [])


def snapshot(root: Path) -> dict[str, str]:
    if not root.exists():
        return {}
    return {
        str(path.relative_to(root)): (
            "directory" if path.is_dir() else hashlib.sha256(path.read_bytes()).hexdigest()
        )
        for path in sorted(root.rglob("*"))
    }


def transactions(root: Path) -> tuple[OrchestrationTransactions, Path, Path]:
    storage, runtime = root / "state", root / "runtime"
    storage.mkdir()
    return OrchestrationTransactions(storage, runtime, lambda: HEAD), storage, runtime


def manual_plan(target: str, document: dict[str, Any]) -> dict[str, Any]:
    created = datetime(2026, 9, 4, tzinfo=timezone.utc)
    after = (json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    inputs = {
        "operation": "replace-orchestration-json",
        "target": target,
        "git_head": HEAD,
        "state_sha256": SHA_A,
        "before_sha256": None,
        "after_sha256": hashlib.sha256(after).hexdigest(),
        "document": document,
        "created_at": created.isoformat().replace("+00:00", "Z"),
        "expires_at": (created + timedelta(days=3650)).isoformat().replace("+00:00", "Z"),
    }
    plan = {
        "schema_version": 1,
        "plan_id": hashlib.sha256(canonical_bytes(inputs)).hexdigest()[:24],
        "status": "pending-approval",
        "input": inputs,
    }
    plan["content_sha256"] = content_hash(plan)
    return plan


def invalid_documents(kind: str) -> tuple[dict[str, Any], ...]:
    identifier = IDENTIFIERS[kind]
    other = next(value for key, value in IDENTIFIERS.items() if key != kind)
    return (
        {},
        {identifier: None},
        {other: "graph-" + "1" * 24},
        {identifier: True},
        {identifier: 1},
        {identifier: {}},
        {identifier: []},
        {identifier: ""},
        {identifier: f"{kind}-bad"},
    )


def main() -> int:
    cases: list[tuple[str, bool]] = []

    invalid_matrix = all(
        validate_state_mutation_preflight(f"{kind}.json", document) == [NONCANONICAL]
        for kind in IDENTIFIERS
        for document in invalid_documents(kind)
    )
    cases.append(("I1-01-four-kind-singular-invalid-matrix", invalid_matrix))

    positive = all(
        validate_state_mutation_preflight(
            f"{kind}.json", {identifier: f"{kind}-" + "2" * 24}
        ) == []
        for kind, identifier in IDENTIFIERS.items()
    )
    cases.append(("I1-02-four-kind-singular-positive", positive))

    plural_precedence = all(
        validate_state_mutation_preflight(
            f"{kind}s/{kind}-{'3' * 24}.json", document
        ) == [MISMATCH]
        for kind in IDENTIFIERS
        for document in ({}, {IDENTIFIERS[kind]: None})
    )
    cases.append(("I1-03-direct-plural-missing-null-precedence", plural_precedence))

    malformed_plural = all(
        validate_state_mutation_preflight(
            f"{kind}s/bad.json", {identifier: "bad"}
        ) == [NONCANONICAL]
        for kind, identifier in IDENTIFIERS.items()
    )
    cases.append(("I1-04-matching-malformed-plural", malformed_plural))

    tolerant = all(
        state_record_kind(f"{kind}.json") == kind
        and classify_state_mutation_target(f"{kind}.json")["classification"]
        == "canonical-singular"
        for kind in IDENTIFIERS
    )
    cases.append(("I1-05-tolerant-path-classification", tolerant))

    generic = validate_state_mutation_preflight(
        "nested/payload.json", {"graph_id": None}
    ) == []
    cases.append(("I1-06-generic-content-authority-neutral", generic))

    for label, document in (("absent", {}), ("null", {"graph_id": None})):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            service, storage, runtime = transactions(root)
            before = snapshot(root)
            planned = service.plan("graph.json", document, SHA_A)
            cases.append(
                (
                    f"I1-{len(cases)+1:02d}-raw-plan-{label}-zero-residue",
                    has(planned, NONCANONICAL)
                    and snapshot(root) == before
                    and not runtime.exists()
                    and not (storage / "graph.json").exists(),
                )
            )

        with TemporaryDirectory() as temporary:
            service, _storage, runtime = transactions(Path(temporary))
            validated, error = service._validate(manual_plan("graph.json", document))
            cases.append(
                (
                    f"I1-{len(cases)+1:02d}-manual-validate-{label}",
                    validated is None and error == NONCANONICAL and not runtime.exists(),
                )
            )

        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            service, storage, runtime = transactions(root)
            before = snapshot(root)
            plan = manual_plan("graph.json", document)
            raw = service.apply(plan, True, SHA_A)
            admitted = service.apply(
                plan,
                True,
                SHA_A,
                admission={
                    "kind": "graph",
                    "record_id": document.get("graph_id"),
                    "context_authority_sha256": SHA_A,
                },
            )
            cases.append(
                (
                    f"I1-{len(cases)+1:02d}-both-applies-{label}-zero-residue",
                    has(raw, NONCANONICAL)
                    and has(admitted, NONCANONICAL)
                    and snapshot(root) == before
                    and not runtime.exists()
                    and not (storage / "graph.json").exists(),
                )
            )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        service, _storage, runtime = transactions(root)
        runtime.mkdir()
        (runtime / "stable.json").write_text('{"stable":true}\n', encoding="utf-8")
        before = snapshot(root)
        rejected = all(
            has(service.apply(manual_plan(f"{kind}.json", {}), True, SHA_A), NONCANONICAL)
            for kind in IDENTIFIERS
        )
        cases.append(("I1-13-existing-runtime-preserved", rejected and snapshot(root) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        public, _binding = fixture(agent)
        closed = all(
            has(public.plan_state(f"{kind}.json", {}, SHA_A), NONCANONICAL)
            and has(public.apply_state(manual_plan(f"{kind}.json", {}), True, SHA_A), NONCANONICAL)
            for kind in IDENTIFIERS
        )
        cases.append(("I1-14-public-service-four-kind", closed and not (agent / "_runtime/orchestration").exists()))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        service, storage, runtime = transactions(root)
        defended = True
        for kind, identifier in IDENTIFIERS.items():
            document: dict[str, Any] = {}
            prepared = service._prepare_certificate(
                "replace-orchestration-json", kind, f"{kind}.json", document,
                None, "1" * 24, "2" * 24, SHA_A,
            )
            committed = service._commit_record(
                "replace-orchestration-json", kind, identifier,
                f"{kind}.json", document, SHA_A,
            )
            defended = defended and has(prepared, NONCANONICAL) and has(committed, NONCANONICAL)
        cases.append(
            (
                "I1-15-internal-prepare-commit-defense",
                defended and not runtime.exists() and not (storage / "admissions").exists(),
            )
        )

    with TemporaryDirectory() as temporary:
        service, storage, runtime = transactions(Path(temporary))
        document = {"graph_id": None, "value": 1}
        planned = service.plan("nested/payload.json", document, SHA_A)
        applied = service.apply(planned.get("plan"), True, SHA_A)
        cases.append(
            (
                "I1-16-generic-transaction-remains-legal",
                planned.get("ok") is True
                and applied.get("ok") is True
                and json.loads((storage / "nested/payload.json").read_text()) == document
                and not (storage / "admissions").exists()
                and len(list((runtime / "transactions").glob("*/receipt.json"))) == 1,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
