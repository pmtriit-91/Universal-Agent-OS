#!/usr/bin/env python3
"""R2.7 document-aware singular recovery identity boundary."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import IDENTIFIERS, canonical_bytes, content_hash
from multi_agent_orchestration.recovery import (
    apply_recovery,
    plan_recovery,
    recovery_candidate,
)

CONFLICT = "RECOVERY_NONCANONICAL_STATE_CONFLICT"


def has(result: dict[str, Any], code: str) -> bool:
    return code in result.get("reason_codes", [])


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()


def snapshot(root: Path) -> dict[str, tuple[str, str | None]]:
    return {
        str(path.relative_to(root)): (
            "directory" if path.is_dir() else "file",
            None if path.is_dir() else hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        for path in sorted(root.rglob("*"))
    }


def journal(
    root: Path,
    txid: str,
    kind: str,
    before: bytes | None,
    after: bytes,
) -> tuple[Path, Path, dict[str, Any]]:
    storage, runtime = root / "state", root / "runtime"
    storage.mkdir()
    target = f"{kind}.json"
    (storage / target).write_bytes(after)
    directory = runtime / "transactions" / txid
    directory.mkdir(parents=True)
    index = {
        "schema_version": 1,
        "transaction_id": txid,
        "plan_id": "b" * 24,
        "plan_sha256": "c" * 64,
        "target": target,
        "before_sha256": None if before is None else hashlib.sha256(before).hexdigest(),
        "after_sha256": hashlib.sha256(after).hexdigest(),
        "existed": before is not None,
    }
    index["content_sha256"] = content_hash(index)
    if before is not None:
        (directory / "backup.bin").write_bytes(before)
    (directory / "backup-index.json").write_bytes(json_bytes(index))
    inputs = {
        "operation": "recover-interrupted-orchestration-transaction",
        "transaction_id": txid,
        "target": target,
        "index_sha256": hashlib.sha256((directory / "backup-index.json").read_bytes()).hexdigest(),
        "admission_index_sha256": None,
        "certificate_path": None,
        "certificate_sha256": None,
        "current_sha256": index["after_sha256"],
        "before_sha256": index["before_sha256"],
        "after_sha256": index["after_sha256"],
        "backup_sha256": index["before_sha256"],
        "action": "restore" if before is not None else "delete",
    }
    plan = {
        "schema_version": 1,
        "plan_id": hashlib.sha256(canonical_bytes(inputs)).hexdigest()[:24],
        "status": "pending-approval",
        "input": inputs,
    }
    plan["content_sha256"] = content_hash(plan)
    return storage, runtime, plan


def canonical(kind: str, digit: str) -> bytes:
    return json_bytes({IDENTIFIERS[kind]: f"{kind}-" + digit * 24})


def main() -> int:
    cases: list[tuple[str, bool]] = []

    for label, build in (("missing", lambda kind: json_bytes({})), ("null", lambda kind: json_bytes({IDENTIFIERS[kind]: None}))):
        passed = True
        for offset, kind in enumerate(IDENTIFIERS, start=1):
            with TemporaryDirectory() as temporary:
                root = Path(temporary)
                txid = f"{offset:x}" * 24
                storage, runtime, legacy = journal(root, txid, kind, None, build(kind))
                before = snapshot(root)
                planned = plan_recovery(storage, runtime, txid)
                applied = apply_recovery(storage, runtime, legacy, True)
                passed = passed and has(planned, CONFLICT) and has(applied, CONFLICT)
                passed = passed and snapshot(root) == before
                passed = passed and not (runtime / "transactions" / txid / "recovery-receipt.json").exists()
                passed = passed and not (storage / "admissions").exists() and not (storage / "currentness.json").exists()
        cases.append((f"R1-{len(cases)+1:02d}-four-kind-{label}-preserved", passed))

    invalid_values = (True, 1, {}, [], "", "graph-bad")
    invalid = True
    for offset, value in enumerate(invalid_values, start=5):
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            txid = f"{offset:x}" * 24
            storage, runtime, _legacy = journal(root, txid, "graph", None, json_bytes({"graph_id": value}))
            before = snapshot(root)
            invalid = invalid and has(plan_recovery(storage, runtime, txid), CONFLICT) and snapshot(root) == before
    cases.append(("R1-03-noncanonical-identity-matrix", invalid))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "b" * 24
        storage, runtime, legacy = journal(root, txid, "graph", canonical("graph", "1"), json_bytes({}))
        before = snapshot(root)
        planned = plan_recovery(storage, runtime, txid)
        applied = apply_recovery(storage, runtime, legacy, True)
        candidate = recovery_candidate(storage, runtime, legacy)
        cases.append((
            "R1-04-malformed-after-valid-backup-preserved",
            has(planned, CONFLICT) and has(applied, CONFLICT) and has(candidate, CONFLICT)
            and snapshot(root) == before and not (runtime / "transactions" / txid / "recovery-receipt.json").exists(),
        ))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "c" * 24
        storage, runtime, legacy = journal(root, txid, "graph", json_bytes({"graph_id": None}), canonical("graph", "2"))
        before = snapshot(root)
        planned = plan_recovery(storage, runtime, txid)
        applied = apply_recovery(storage, runtime, legacy, True)
        cases.append((
            "R1-05-malformed-backup-valid-after-preserved",
            has(planned, CONFLICT) and has(applied, CONFLICT) and snapshot(root) == before
            and not (runtime / "transactions" / txid / "recovery-receipt.json").exists(),
        ))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "d" * 24
        prior, after = canonical("graph", "3"), canonical("graph", "4")
        storage, runtime, _legacy = journal(root, txid, "graph", prior, after)
        planned = plan_recovery(storage, runtime, txid)
        applied = apply_recovery(storage, runtime, planned.get("plan"), True)
        cases.append((
            "R1-06-canonical-restore-positive",
            planned.get("ok") is True and planned["plan"]["input"]["action"] == "restore"
            and applied.get("ok") is True and (storage / "graph.json").read_bytes() == prior
            and (runtime / "transactions" / txid / "recovery-receipt.json").is_file(),
        ))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "e" * 24
        storage, runtime, _legacy = journal(root, txid, "graph", None, canonical("graph", "5"))
        planned = plan_recovery(storage, runtime, txid)
        applied = apply_recovery(storage, runtime, planned.get("plan"), True)
        cases.append((
            "R1-07-canonical-delete-positive",
            planned.get("ok") is True and planned["plan"]["input"]["action"] == "delete"
            and applied.get("ok") is True and not (storage / "graph.json").exists()
            and (runtime / "transactions" / txid / "recovery-receipt.json").is_file(),
        ))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "f" * 24
        storage, runtime, _legacy = journal(root, txid, "graph", canonical("graph", "6"), canonical("graph", "7"))
        (storage / "graph.json").write_bytes(canonical("graph", "6"))
        planned = plan_recovery(storage, runtime, txid)
        applied = apply_recovery(storage, runtime, planned.get("plan"), True)
        cases.append((
            "R1-08-canonical-noop-positive",
            planned.get("ok") is True and planned["plan"]["input"]["action"] == "noop"
            and applied.get("ok") is True and (storage / "graph.json").read_bytes() == canonical("graph", "6"),
        ))

    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        txid = "9" * 24
        storage, runtime, _legacy = journal(root, txid, "graph", json_bytes({}), canonical("graph", "8"))
        (storage / "graph.json").write_bytes(json_bytes({}))
        before = snapshot(root)
        cases.append((
            "R1-09-malformed-noop-preserved-without-receipt",
            has(plan_recovery(storage, runtime, txid), CONFLICT) and snapshot(root) == before
            and not (runtime / "transactions" / txid / "recovery-receipt.json").exists(),
        ))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
