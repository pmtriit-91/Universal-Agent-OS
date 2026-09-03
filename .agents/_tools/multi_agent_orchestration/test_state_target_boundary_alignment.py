#!/usr/bin/env python3
"""S1 service, certificate and recovery alignment for strict state targets."""

from __future__ import annotations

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

from multi_agent_orchestration.contracts import (
    _certificate_id,
    build_admission_certificate,
    canonical_bytes,
    content_hash,
    state_record_kind,
    validate_admission_certificate,
    validate_retirement_receipt,
)
from multi_agent_orchestration.recovery import apply_recovery, plan_recovery
from test_live_inventory import SHA_A
from test_plural_identity import populated

TARGET_REASON = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
RECOVERY_REASON = "RECOVERY_NONCANONICAL_STATE_CONFLICT"
IDENTIFIERS = {
    "graph": "graph_id",
    "lease": "lease_id",
    "attempt": "attempt_id",
    "validation": "validation_id",
}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def json_bytes(value: dict) -> bytes:
    return (
        json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    ).encode()


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def snapshot(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): (
            "directory"
            if path.is_dir()
            else hashlib.sha256(path.read_bytes()).hexdigest()
        )
        for path in root.rglob("*")
    }


def recovery_fixture(
    root: Path,
    transaction_id: str,
    target: str,
    before: bytes | None,
    after: bytes,
    action: str,
) -> tuple[Path, Path, dict]:
    storage, runtime = root / "state", root / "runtime"
    storage.mkdir()
    target_path = storage / target
    target_path.parent.mkdir(parents=True)
    target_path.write_bytes(after)
    directory = runtime / "transactions" / transaction_id
    directory.mkdir(parents=True)
    index = {
        "schema_version": 1,
        "transaction_id": transaction_id,
        "plan_id": "b" * 24,
        "plan_sha256": "c" * 64,
        "target": target,
        "before_sha256": (
            None if before is None else hashlib.sha256(before).hexdigest()
        ),
        "after_sha256": hashlib.sha256(after).hexdigest(),
        "existed": before is not None,
    }
    index["content_sha256"] = content_hash(index)
    if before is not None:
        (directory / "backup.bin").write_bytes(before)
    write_json(directory / "backup-index.json", index)
    inputs = {
        "operation": "recover-interrupted-orchestration-transaction",
        "transaction_id": transaction_id,
        "target": target,
        "index_sha256": hashlib.sha256(
            (directory / "backup-index.json").read_bytes()
        ).hexdigest(),
        "admission_index_sha256": None,
        "certificate_path": None,
        "certificate_sha256": None,
        "current_sha256": index["after_sha256"],
        "before_sha256": index["before_sha256"],
        "after_sha256": index["after_sha256"],
        "backup_sha256": index["before_sha256"],
        "action": action,
    }
    plan_id = hashlib.sha256(canonical_bytes(inputs)).hexdigest()[:24]
    plan = {
        "schema_version": 1,
        "plan_id": plan_id,
        "status": "pending-approval",
        "input": inputs,
    }
    plan["content_sha256"] = content_hash(plan)
    return storage, runtime, plan


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, records = populated(agent)
        for kind, identifier in IDENTIFIERS.items():
            record = records[kind]
            target = f"{kind}s/nested/{record[identifier]}.json"
            validated = service._validate_state_authority(target, record)
            cases.append(
                (
                    f"S1-{len(cases) + 1:02d}-{kind}-service-validation",
                    has(validated, TARGET_REASON),
                )
            )

        graph_record = records["graph"]
        graph_target = f"graphs/nested/{graph_record['graph_id']}.json"
        service._graph_repair.mutation_guard = lambda: {
            "ok": False,
            "reason_codes": ["GRAPH_GUARD_CALLED_TOO_EARLY"],
        }
        planned = service.plan_state(graph_target, graph_record, SHA_A)
        cases.append(("S1-05-public-plan-rejects-before-graph-guard", has(planned, TARGET_REASON)))
        applied = service.apply_state(
            {"input": {"target": graph_target, "document": graph_record}},
            True,
            SHA_A,
        )
        cases.append(("S1-06-public-apply-rejects-before-graph-guard", has(applied, TARGET_REASON)))

        authority = service._transactions._authority()
        for kind, identifier in IDENTIFIERS.items():
            record = records[kind]
            target = f"{kind}s/nested/{record[identifier]}.json"
            built = build_admission_certificate(
                kind,
                target,
                record,
                authority,
                operation="replace-orchestration-json",
                transaction_id="1" * 24,
                plan_id="2" * 24,
                context_authority_sha256=SHA_A,
                admission_sequence=1,
                previous_certificate_sha256=None,
                admitted_at="2026-08-27T05:00:09Z",
            )
            cases.append(
                (
                    f"S1-{len(cases) + 1:02d}-{kind}-certificate-build",
                    has(built, TARGET_REASON),
                )
            )

        canonical = build_admission_certificate(
            "graph",
            f"graphs/{graph_record['graph_id']}.json",
            graph_record,
            authority,
            operation="replace-orchestration-json",
            transaction_id="3" * 24,
            plan_id="4" * 24,
            context_authority_sha256=SHA_A,
            admission_sequence=1,
            previous_certificate_sha256=None,
            admitted_at="2026-08-27T05:00:10Z",
        )["certificate"]
        canonical["target"] = graph_target
        canonical["certificate_id"] = _certificate_id(canonical)
        canonical["content_sha256"] = content_hash(canonical)
        cases.append(
            (
                "S1-11-preexisting-certificate-self-binding-rejects",
                TARGET_REASON in validate_admission_certificate(canonical),
            )
        )
        retirement = {
            "record_kind": "graph",
            "record_id": graph_record["graph_id"],
            "original_target": graph_target,
        }
        cases.append(
            (
                "S1-12-retirement-target-binding-rejects",
                TARGET_REASON in validate_retirement_receipt(retirement),
            )
        )

    graph_id = "graph-" + "9" * 24
    noncanonical = f"graphs/nested/{graph_id}.json"
    after = b'{"generation":1}\n'
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        storage, runtime, legacy_plan = recovery_fixture(
            root, "5" * 24, noncanonical, None, after, "delete"
        )
        before_state = snapshot(root)
        planned = plan_recovery(storage, runtime, "5" * 24)
        cases.append(
            (
                "S1-13-prefixed-recovery-plan-conflicts-byte-exact",
                has(planned, RECOVERY_REASON) and snapshot(root) == before_state,
            )
        )
        applied = apply_recovery(storage, runtime, legacy_plan, True)
        cases.append(
            (
                "S1-14-prefixed-recovery-apply-conflicts-byte-exact",
                has(applied, RECOVERY_REASON)
                and snapshot(root) == before_state
                and not (runtime / "transactions" / ("5" * 24) / "recovery-receipt.json").exists(),
            )
        )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        before = b'{"generation":0}\n'
        storage, runtime, _legacy_plan = recovery_fixture(
            root, "6" * 24, noncanonical, before, after, "restore"
        )
        before_state = snapshot(root)
        planned = plan_recovery(storage, runtime, "6" * 24)
        cases.append(
            (
                "S1-15-prefixed-restore-preserves-current-and-backup",
                has(planned, RECOVERY_REASON) and snapshot(root) == before_state,
            )
        )

    cases.append(
        (
            "S1-16-tolerant-historical-classifier-unchanged",
            state_record_kind(noncanonical) == "graph",
        )
    )

    direct_malformed = "graphs/bad.json"
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        storage, runtime, manual_plan = recovery_fixture(
            root, "7" * 24, direct_malformed, None, after, "delete"
        )
        before_state = snapshot(root)
        planned = plan_recovery(storage, runtime, "7" * 24)
        applied = apply_recovery(storage, runtime, manual_plan, True)
        cases.append(
            (
                "S1-17-direct-malformed-recovery-plan-and-apply-preserve-bytes",
                has(planned, RECOVERY_REASON)
                and has(applied, RECOVERY_REASON)
                and snapshot(root) == before_state
                and not (runtime / "transactions" / ("7" * 24) / "recovery-receipt.json").exists(),
            )
        )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        before = b'{"generation":0}\n'
        storage, runtime, manual_plan = recovery_fixture(
            root, "8" * 24, direct_malformed, before, after, "restore"
        )
        before_state = snapshot(root)
        applied = apply_recovery(storage, runtime, manual_plan, True)
        cases.append(
            (
                "S1-18-direct-malformed-restore-preserves-current-and-backup",
                has(applied, RECOVERY_REASON) and snapshot(root) == before_state,
            )
        )

    malformed_certificate = dict(canonical)
    malformed_certificate["target"] = direct_malformed
    malformed_certificate["record_id"] = "bad"
    malformed_certificate["certificate_id"] = _certificate_id(malformed_certificate)
    malformed_certificate["content_sha256"] = content_hash(malformed_certificate)
    malformed_retirement = {
        "record_kind": "graph",
        "record_id": "bad",
        "original_target": direct_malformed,
    }
    cases.append(
        (
            "S1-19-matching-malformed-certificate-and-retirement-reject",
            TARGET_REASON in validate_admission_certificate(malformed_certificate)
            and TARGET_REASON in validate_retirement_receipt(malformed_retirement),
        )
    )

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        canonical_target = f"graphs/{graph_id}.json"
        storage, runtime, _manual_plan = recovery_fixture(
            root, "9" * 24, canonical_target, None, after, "delete"
        )
        before_state = snapshot(root)
        planned = plan_recovery(storage, runtime, "9" * 24)
        cases.append(
            (
                "S1-20-canonical-direct-recovery-remains-legal-and-read-only",
                planned.get("ok") is True and snapshot(root) == before_state,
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
