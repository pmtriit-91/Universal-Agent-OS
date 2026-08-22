#!/usr/bin/env python3
"""Focused interrupted-write and orphan-state recovery checks."""

from __future__ import annotations

from copy import deepcopy
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_transaction_lock import acquire_transaction_lock, release_transaction_lock
from multi_agent_orchestration.attempts import create_attempt, transition_attempt
from multi_agent_orchestration.contracts import content_hash
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.recovery import apply_recovery, plan_recovery, recover_orphans

SHA = "a" * 64
T0, T1, T2, T3 = "2026-08-22T05:00:00Z", "2026-08-22T05:01:00Z", "2026-08-22T05:02:00Z", "2026-08-22T05:03:00Z"


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def journal(storage: Path, runtime: Path, txid: str, before: bytes | None, after: bytes) -> tuple[Path, dict]:
    directory = runtime / "transactions" / txid
    directory.mkdir(parents=True)
    index = {"schema_version": 1, "transaction_id": txid, "plan_id": "b" * 24, "plan_sha256": SHA, "target": "state.json", "before_sha256": None if before is None else __import__("hashlib").sha256(before).hexdigest(), "after_sha256": __import__("hashlib").sha256(after).hexdigest(), "existed": before is not None}
    index["content_sha256"] = content_hash(index)
    if before is not None:
        (directory / "backup.bin").write_bytes(before)
    write_json(directory / "backup-index.json", index)
    (storage / "state.json").write_bytes(after)
    return directory, index


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        storage, runtime = root / "state", root / "runtime"
        storage.mkdir()
        before, after = b'{"v":0}\n', b'{"v":1}\n'
        directory, index = journal(storage, runtime, "c" * 24, before, after)
        snapshot = sorted(str(path.relative_to(root)) for path in root.rglob("*"))
        planned = plan_recovery(storage, runtime, "c" * 24)
        plan = planned["plan"]
        cases.append(("C01-plan-read-only", planned.get("ok") and plan["input"]["action"] == "restore" and snapshot == sorted(str(path.relative_to(root)) for path in root.rglob("*"))))
        cases.append(("C02-confirm-required", has(apply_recovery(storage, runtime, plan, False), "WRITE_CONFIRMATION_REQUIRED") and (storage / "state.json").read_bytes() == after))
        restored = apply_recovery(storage, runtime, plan, True)
        cases.append(("C03-update-restored", restored.get("ok") and (storage / "state.json").read_bytes() == before))
        cases.append(("C04-recovery-receipt", (directory / "recovery-receipt.json").is_file() and restored["receipt"]["status"] == "restored"))

        create_dir, _ = journal(storage, runtime, "d" * 24, None, after)
        create_plan = plan_recovery(storage, runtime, "d" * 24)["plan"]
        deleted = apply_recovery(storage, runtime, create_plan, True)
        cases.append(("C05-create-removed", deleted.get("ok") and not (storage / "state.json").exists() and (create_dir / "recovery-receipt.json").is_file()))

        noop_dir, _ = journal(storage, runtime, "e" * 24, before, after)
        (storage / "state.json").write_bytes(before)
        noop = apply_recovery(storage, runtime, plan_recovery(storage, runtime, "e" * 24)["plan"], True)
        cases.append(("C06-before-noop", noop.get("ok") and noop["receipt"]["action"] == "noop" and (noop_dir / "recovery-receipt.json").is_file()))
        corrupt_dir, corrupt = journal(storage, runtime, "f" * 24, before, after)
        corrupt["target"] = "changed.json"
        write_json(corrupt_dir / "backup-index.json", corrupt)
        cases.append(("C07-index-tamper", has(plan_recovery(storage, runtime, "f" * 24), "RECOVERY_INDEX_INVALID")))
        backup_dir, _ = journal(storage, runtime, "1" * 24, before, after)
        (backup_dir / "backup.bin").write_bytes(b"tampered")
        cases.append(("C08-backup-tamper", has(plan_recovery(storage, runtime, "1" * 24), "RECOVERY_BACKUP_INVALID")))
        _, _ = journal(storage, runtime, "2" * 24, before, after)
        (storage / "state.json").write_bytes(b"unknown")
        cases.append(("C09-ambiguous-state", has(plan_recovery(storage, runtime, "2" * 24), "RECOVERY_STATE_CONFLICT")))
        terminal_dir, _ = journal(storage, runtime, "3" * 24, before, after)
        write_json(terminal_dir / "receipt.json", {"status": "applied"})
        cases.append(("C10-terminal-blocked", has(plan_recovery(storage, runtime, "3" * 24), "RECOVERY_ALREADY_TERMINAL")))

        stale_dir, _ = journal(storage, runtime, "4" * 24, before, after)
        lock = acquire_transaction_lock(runtime / "apply.lock", "stale-owner")
        release_transaction_lock(lock)
        stale_ok = apply_recovery(storage, runtime, plan_recovery(storage, runtime, "4" * 24)["plan"], True)
        cases.append(("C11-stale-lock-reclaimed", stale_ok.get("ok") and (stale_dir / "recovery-receipt.json").is_file()))
        busy_dir, _ = journal(storage, runtime, "5" * 24, before, after)
        busy_plan = plan_recovery(storage, runtime, "5" * 24)["plan"]
        lock = acquire_transaction_lock(runtime / "apply.lock", "busy-owner")
        try:
            busy = apply_recovery(storage, runtime, busy_plan, True)
        finally:
            release_transaction_lock(lock)
        cases.append(("C12-busy-lock", has(busy, "TRANSACTION_LOCK_BUSY") and not (busy_dir / "recovery-receipt.json").exists()))

    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "authority_sha256": SHA}
    lease = issue_lease([], binding, "worker-one", T0, T2)["lease"]
    attempt = transition_attempt(create_attempt(lease, {"max_seconds": 300, "max_cases": 10, "max_source_test_lines": 300, "max_paths": 3}, T0, SHA)["attempt"], "running", T1)["attempt"]
    recovered = recover_orphans([lease], [attempt], T3)
    cases.append(("C13-expired-lease", recovered.get("ok") and recovered["leases"][0]["status"] == "expired"))
    cases.append(("C14-running-orphan-failed", recovered["attempts"][0]["status"] == "failed" and recovered["attempts"][0]["failure_reason"] == "ORPHANED_LEASE"))
    pending = create_attempt(lease, attempt["budget"], T0, SHA)["attempt"]
    pending_recovery = recover_orphans([lease], [pending], T3)
    cases.append(("C15-pending-orphan-cancelled", pending_recovery.get("ok") and pending_recovery["attempts"][0]["status"] == "cancelled"))
    cases.append(("C16-active-untouched", recover_orphans([lease], [attempt], T1)["attempts"][0] == attempt))
    bad = deepcopy(lease); bad["content_sha256"] = "0" * 64
    cases.append(("C17-invalid-record-blocked", has(recover_orphans([bad], [attempt], T3), "RECOVERY_RECORD_INVALID")))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
