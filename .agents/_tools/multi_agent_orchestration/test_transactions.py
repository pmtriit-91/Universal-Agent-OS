#!/usr/bin/env python3
"""Focused guarded orchestration transaction checks."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_transaction_lock import acquire_transaction_lock, release_transaction_lock
from multi_agent_orchestration.transactions import OrchestrationTransactions

HEAD = "b" * 40
STATE = "a" * 64
NOW = datetime(2026, 8, 22, 4, 0, tzinfo=timezone.utc)


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        root = Path(temporary)
        store, runtime = root / "store", root / "runtime"
        store.mkdir()
        head = [HEAD]
        state = [STATE]
        service = OrchestrationTransactions(store, runtime, lambda: head[0], lambda: NOW)
        target = store / "records/current.json"
        target.parent.mkdir()
        target.write_text('{"generation":0}\n', encoding="utf-8")
        before_snapshot = sorted(str(path.relative_to(root)) for path in root.rglob("*"))
        planned = service.plan("records/current.json", {"generation": 1}, state[0])
        after_snapshot = sorted(str(path.relative_to(root)) for path in root.rglob("*"))
        plan = planned["plan"]
        cases.append(("C01-plan-read-only", planned.get("ok") and before_snapshot == after_snapshot))
        cases.append(("C02-no-confirm-no-write", has(service.apply(plan, False, state[0]), "WRITE_CONFIRMATION_REQUIRED") and read(target)["generation"] == 0 and not runtime.exists()))

        stale_head = deepcopy(plan)
        head[0] = "c" * 40
        cases.append(("C03-head-guard", has(service.apply(stale_head, True, state[0]), "STALE_GIT_HEAD") and read(target)["generation"] == 0))
        head[0] = HEAD
        cases.append(("C04-state-guard", has(service.apply(plan, True, "d" * 64), "STALE_ORCHESTRATION_STATE") and read(target)["generation"] == 0))
        tampered = deepcopy(plan)
        tampered["input"]["document"]["generation"] = 9
        cases.append(("C05-plan-tamper", has(service.apply(tampered, True, state[0]), "PLAN_INTEGRITY_FAILED") and read(target)["generation"] == 0))
        target.write_text('{"generation":99}\n', encoding="utf-8")
        cases.append(("C06-target-stale", has(service.apply(plan, True, state[0]), "STALE_TARGET") and read(target)["generation"] == 99))
        target.write_text('{"generation":0}\n', encoding="utf-8")

        os.environ["AGENT_OS_TEST_MODE"] = "1"
        failed = service.apply(plan, True, state[0], test_fail_stage="after-backup")
        cases.append(("C07-fail-before-replace", has(failed, "APPLY_FAILED_ROLLED_BACK") and read(target)["generation"] == 0))
        failed_after = service.apply(plan, True, state[0], test_fail_stage="after-replace")
        cases.append(("C08-fail-after-replace", has(failed_after, "APPLY_FAILED_ROLLED_BACK") and target.read_bytes() == b'{"generation":0}\n'))
        os.environ.pop("AGENT_OS_TEST_MODE", None)

        applied = service.apply(plan, True, state[0])
        receipt = applied.get("receipt", {})
        directory = runtime / "transactions" / receipt.get("transaction_id", "missing")
        cases.append(("C09-atomic-apply", applied.get("ok") and read(target) == {"generation": 1}))
        cases.append(("C10-backup-exact", (directory / "backup.bin").read_bytes() == b'{"generation":0}\n' and read(directory / "backup-index.json")["before_sha256"] == plan["input"]["before_sha256"]))
        cases.append(("C11-terminal-receipt", read(directory / "receipt.json") == receipt and receipt.get("status") == "applied" and len(receipt.get("content_sha256", "")) == 64))
        cases.append(("C12-replay-stale", has(service.apply(plan, True, state[0]), "STALE_TARGET")))

        missing = service.plan("records/new.json", {"generation": 1}, state[0])["plan"]
        created = service.apply(missing, True, state[0])
        cases.append(("C13-create-target", created.get("ok") and read(store / "records/new.json")["generation"] == 1))
        cases.append(("C14-traversal-rejected", has(service.plan("../escape.json", {}, state[0]), "TRANSACTION_PATH_UNSAFE")))
        cases.append(("C15-non-json-rejected", has(service.plan("records/bad.json", {"bad": float("nan")}, state[0]), "TRANSACTION_DOCUMENT_INVALID")))
        symlink = store / "linked"
        symlink.symlink_to(root / "outside", target_is_directory=True)
        cases.append(("C16-symlink-rejected", has(service.plan("linked/out.json", {}, state[0]), "TRANSACTION_PATH_UNSAFE")))

        busy_plan = service.plan("records/busy.json", {}, state[0])["plan"]
        lock = acquire_transaction_lock(runtime / "apply.lock", "test-holder")
        try:
            busy = service.apply(busy_plan, True, state[0])
        finally:
            release_transaction_lock(lock)
        cases.append(("C17-shared-lock", has(busy, "TRANSACTION_LOCK_BUSY") and not (store / "records/busy.json").exists()))

    failed_cases = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed_cases, "passed": len(cases) - len(failed_cases), "total": len(cases), "failed": failed_cases}, indent=2))
    return 0 if not failed_cases else 1


if __name__ == "__main__":
    sys.exit(main())
