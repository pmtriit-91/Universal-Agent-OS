#!/usr/bin/env python3
"""R2.6 T1b pre-runtime identifier enforcement and reason parity."""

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
    content_hash,
    state_record_kind,
    validate_record_identifier,
    validate_state_document,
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
        str(path.relative_to(root)): "directory" if path.is_dir() else hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted(root.rglob("*"))
    }


def manual_plan(target: str, document: dict[str, Any]) -> dict[str, Any]:
    created = datetime(2026, 9, 3, tzinfo=timezone.utc)
    raw = (json.dumps(document, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    inputs = {
        "operation": "replace-orchestration-json",
        "target": target,
        "git_head": HEAD,
        "state_sha256": SHA_A,
        "before_sha256": None,
        "after_sha256": hashlib.sha256(raw).hexdigest(),
        "document": document,
        "created_at": created.isoformat().replace("+00:00", "Z"),
        "expires_at": (created + timedelta(days=3650)).isoformat().replace("+00:00", "Z"),
    }
    plan = {"schema_version": 1, "plan_id": hashlib.sha256(canonical_bytes(inputs)).hexdigest()[:24], "status": "pending-approval", "input": inputs}
    plan["content_sha256"] = content_hash(plan)
    return plan


def fixture_transactions(root: Path) -> tuple[OrchestrationTransactions, Path, Path]:
    storage, runtime = root / "store", root / "runtime"
    storage.mkdir()
    return OrchestrationTransactions(storage, runtime, lambda: HEAD), storage, runtime


def malformed(kind: str, digit: str = "1") -> str:
    return f"{kind}-" + digit * 23


def main() -> int:
    cases: list[tuple[str, bool]] = []
    for kind, identifier in IDENTIFIERS.items():
        record_id = malformed(kind)
        target, document = f"{kind}s/{record_id}.json", {identifier: record_id}
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            transactions, _storage, runtime = fixture_transactions(root)
            before = snapshot(root)
            result = transactions.plan(target, document, SHA_A)
            cases.append((f"T1B-{len(cases)+1:02d}-{kind}-plan-zero-runtime", has(result, NONCANONICAL) and not runtime.exists() and snapshot(root) == before))
        with TemporaryDirectory() as temporary:
            transactions, _storage, runtime = fixture_transactions(Path(temporary))
            validated, error = transactions._validate(manual_plan(target, document))
            cases.append((f"T1B-{len(cases)+1:02d}-{kind}-validate-zero-runtime", validated is None and error == NONCANONICAL and not runtime.exists()))
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            transactions, storage, runtime = fixture_transactions(root)
            plan = manual_plan(target, document)
            before = snapshot(root)
            direct = transactions.apply(plan, True, SHA_A)
            admitted = transactions.apply(plan, True, SHA_A, admission={"kind": kind, "record_id": record_id, "context_authority_sha256": SHA_A})
            cases.append((f"T1B-{len(cases)+1:02d}-{kind}-both-applies-zero-runtime", has(direct, NONCANONICAL) and has(admitted, NONCANONICAL) and not runtime.exists() and not (storage / target).exists() and not (storage / "admissions").exists() and snapshot(root) == before))

    with TemporaryDirectory() as temporary:
        transactions, _storage, runtime = fixture_transactions(Path(temporary))
        runtime.mkdir()
        (runtime / "stable.json").write_text('{"stable":true}\n', encoding="utf-8")
        before = snapshot(runtime)
        rejected = all(
            has(transactions.apply(manual_plan(f"{kind}s/{malformed(kind, '2')}.json", {identifier: malformed(kind, '2')}), True, SHA_A), NONCANONICAL)
            for kind, identifier in IDENTIFIERS.items()
        )
        cases.append(("T1B-13-existing-runtime-preserved", rejected and snapshot(runtime) == before))

    with TemporaryDirectory() as temporary:
        transactions, _storage, runtime = fixture_transactions(Path(temporary))
        preserved = all(
            has(transactions.plan(f"{kind}s/bad.json", {identifier: f"{kind}-" + "3" * 24}, SHA_A), MISMATCH)
            for kind, identifier in IDENTIFIERS.items()
        )
        cases.append(("T1B-14-existing-mismatch-precedence", preserved and not runtime.exists()))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        transactions, storage, runtime = fixture_transactions(root)
        before = snapshot(root)
        defended = True
        for kind, identifier in IDENTIFIERS.items():
            record_id = malformed(kind, "4")
            target, document = f"{kind}s/{record_id}.json", {identifier: record_id}
            prepared = transactions._prepare_certificate("replace-orchestration-json", kind, target, document, None, "1" * 24, "2" * 24, SHA_A)
            committed = transactions._commit_record("replace-orchestration-json", kind, identifier, target, document, SHA_A)
            defended = defended and has(prepared, NONCANONICAL) and has(committed, NONCANONICAL)
        cases.append(("T1B-15-prepare-commit-defense", defended and not runtime.exists() and not (storage / "admissions").exists() and snapshot(root) == before))

    with TemporaryDirectory() as temporary:
        transactions, storage, runtime = fixture_transactions(Path(temporary))
        arbitrary = {"graph_id": "not-an-orchestration-identity", "value": 1}
        planned = transactions.plan("nested/payload.json", arbitrary, SHA_A)
        applied = transactions.apply(planned.get("plan"), True, SHA_A)
        receipts = list((runtime / "transactions").glob("*/receipt.json"))
        generic = planned.get("ok") is True and applied.get("ok") is True and json.loads((storage / "nested/payload.json").read_text()) == arbitrary
        generic = generic and state_record_kind("nested/payload.json") is None and not (storage / "admissions").exists()
        generic = generic and len(receipts) == 1 and "admission" not in json.loads(receipts[0].read_text())
        cases.append(("T1B-16-generic-remains-non-state", generic))

    with TemporaryDirectory() as temporary:
        transactions, _storage, runtime = fixture_transactions(Path(temporary))
        positive = True
        for kind, identifier in IDENTIFIERS.items():
            record_id, document = f"{kind}-" + "5" * 24, {identifier: f"{kind}-" + "5" * 24}
            positive = positive and transactions.plan(f"{kind}s/{record_id}.json", document, SHA_A).get("ok") is True
            positive = positive and transactions.plan(f"{kind}.json", document, SHA_A).get("ok") is True
        cases.append(("T1B-17-four-kind-positive-targets", positive and not runtime.exists()))

    with TemporaryDirectory() as temporary:
        transactions, _storage, runtime = fixture_transactions(Path(temporary))
        mismatch = all(
            has(transactions.plan(f"{kind}s/{kind}-{'6' * 24}.json", {identifier: f"{kind}-" + "7" * 24}, SHA_A), MISMATCH)
            for kind, identifier in IDENTIFIERS.items()
        )
        cases.append(("T1B-18-canonical-mismatch", mismatch and not runtime.exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        (agent / "project/orchestration").mkdir(parents=True)
        service, _binding = fixture(agent)
        parity = True
        for kind, identifier in IDENTIFIERS.items():
            record_id = malformed(kind, "8")
            target, document = f"{kind}s/{record_id}.json", {identifier: record_id}
            planned = service.plan_state(target, document, SHA_A)
            applied = service.apply_state(manual_plan(target, document), True, SHA_A)
            parity = parity and has(planned, NONCANONICAL) and has(applied, NONCANONICAL)
        cases.append(("T1B-19-public-four-kind-reason-parity", parity and not (agent / "_runtime/orchestration").exists()))

    with TemporaryDirectory() as temporary:
        contract_root = Path(temporary) / "missing-contracts"
        record_id = "graph-" + "9" * 24
        target, document = f"graphs/{record_id}.json", {"graph_id": record_id}
        unavailable = ["ORCHESTRATION_CONTRACT_UNAVAILABLE"]
        propagated = validate_record_identifier("graph", record_id, contract_root) == unavailable
        propagated = propagated and validate_state_mutation_preflight(target, document, contract_root=contract_root) == unavailable
        propagated = propagated and validate_state_document(target, document, contract_root) == unavailable
        propagated = propagated and validate_state_mutation_preflight("nested/payload.json", document, contract_root=contract_root) == []
        cases.append(("T1B-20-contract-unavailable-reason-precedence", propagated))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
