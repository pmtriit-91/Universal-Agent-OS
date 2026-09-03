#!/usr/bin/env python3
"""V1 integrated O1-O16 local invariant verification for AOS-17 R2.6."""

from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from test_graph_legacy_bootstrap import SHA_A, fixture, graph, has

TARGET_REASON = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
DRIVERS = {
    "identifier_contract": ("test_canonical_mutation_targets.py", 16),
    "transaction_enforcement": ("test_identifier_transaction_enforcement.py", 20),
    "legacy_target_regression": ("test_mutation_target_transactions.py", 15),
    "state_boundary": ("test_state_target_boundary_alignment.py", 20),
    "bootstrap_detector": ("test_graph_bootstrap_detector.py", 19),
    "exact_bound_bootstrap": ("test_graph_exact_bound_bootstrap.py", 5),
    "singular_supersession": ("test_graph_supersession_transaction.py", 8),
    "portability_recovery": ("test_portability_recovery.py", 19),
    "retirement_alignment": ("test_retirement_transaction.py", 18),
    "admission_lineage": ("test_admission_lineage.py", 5),
    "certificate_transactions": ("test_certificate_capacity_transactions.py", 15),
    "certificate_compatibility": ("test_certificate_capacity_compatibility.py", 17),
    "f01a_precommit": ("test_graph_bootstrap_precommit.py", 4),
    "f01a_storage": ("test_graph_precommit_storage.py", 7),
    "f01b_terminal_recovery": ("test_graph_repair_terminal_recovery.py", 5),
    "f03_older_lease_cleanup": ("test_older_lease_retirement_cleanup.py", 8),
    "f06_truthful_replay": ("test_graph_repair_replay.py", 7),
    "f02_handoff_contract": ("test_attempt_handoff_closure.py", 18),
}


def snapshot(root: Path) -> dict[str, tuple[str, str | None]]:
    if not root.exists():
        return {}
    result: dict[str, tuple[str, str | None]] = {}
    for path in root.rglob("*"):
        relative = str(path.relative_to(root))
        if path.is_dir():
            result[relative] = ("directory", None)
        elif path.is_file():
            result[relative] = (
                "file",
                hashlib.sha256(path.read_bytes()).hexdigest(),
            )
    return result


def run_driver(name: str, filename: str, expected: int) -> dict[str, Any]:
    started = time.monotonic()
    process = subprocess.Popen(
        [sys.executable, str(HERE / filename)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    while True:
        try:
            stdout, stderr = process.communicate(timeout=10)
            break
        except subprocess.TimeoutExpired:
            elapsed = int(time.monotonic() - started)
            print(f"heartbeat V1 {name} {elapsed}s", file=sys.stderr, flush=True)
            if elapsed >= 120:
                os.killpg(process.pid, signal.SIGKILL)
                stdout, stderr = process.communicate()
                return {
                    "ok": False,
                    "passed": 0,
                    "total": expected,
                    "reason": "TIMEOUT",
                    "stderr": stderr[-1000:],
                }
    try:
        payload = json.loads(stdout)
    except json.JSONDecodeError:
        return {
            "ok": False,
            "passed": 0,
            "total": expected,
            "reason": "OUTPUT_INVALID",
            "stderr": stderr[-1000:],
        }
    valid = (
        process.returncode == 0
        and payload.get("ok") is True
        and payload.get("passed") == expected
        and payload.get("total") == expected
    )
    return {
        "ok": valid,
        "passed": payload.get("passed", 0),
        "total": payload.get("total", expected),
        "returncode": process.returncode,
        "duration_ms": int((time.monotonic() - started) * 1000),
        "stdout_sha256": hashlib.sha256(stdout.encode()).hexdigest(),
    }


def same_id_lineage() -> bool:
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        candidate = graph(
            service,
            authorities,
            binding,
            1,
            "2026-09-03T09:50:00Z",
        )
        record_id = candidate["graph_id"]
        baseline = snapshot(agent)
        rejected = service.plan_state(
            f"graphs/nested/{record_id}.json", candidate, SHA_A
        )
        if not has(rejected, TARGET_REASON) or snapshot(agent) != baseline:
            return False
        canonical_target = f"graphs/{record_id}.json"
        planned = service.plan_state(canonical_target, candidate, SHA_A)
        applied = (
            service.apply_state(planned["plan"], True, SHA_A)
            if planned.get("ok")
            else planned
        )
        certificate_root = (
            agent / f"project/orchestration/admissions/graph/{record_id}"
        )
        certificates = list(certificate_root.glob("*.json"))
        return bool(
            applied.get("ok") is True
            and (agent / f"project/orchestration/{canonical_target}").is_file()
            and len(certificates) == 1
            and json.loads(certificates[0].read_text(encoding="utf-8"))["target"]
            == canonical_target
        )


def main() -> int:
    driver_results = {
        name: run_driver(name, filename, expected)
        for name, (filename, expected) in DRIVERS.items()
    }
    ok = lambda name: driver_results[name]["ok"]
    closed = all(
        ok(name)
        for name in (
            "f01a_precommit",
            "f01a_storage",
            "f01b_terminal_recovery",
            "f03_older_lease_cleanup",
            "f06_truthful_replay",
            "f02_handoff_contract",
        )
    )
    root_a = ok("certificate_transactions") and ok("certificate_compatibility")
    oracles = {
        "O1": ok("identifier_contract"),
        "O2": ok("identifier_contract") and ok("transaction_enforcement"),
        "O3": ok("transaction_enforcement"),
        "O4": ok("transaction_enforcement"),
        "O5": ok("transaction_enforcement"),
        "O6": ok("transaction_enforcement"),
        "O7": ok("transaction_enforcement"),
        "O8": ok("singular_supersession"),
        "O9": ok("identifier_contract") and ok("transaction_enforcement"),
        "O10": ok("transaction_enforcement") and ok("legacy_target_regression"),
        "O11": ok("state_boundary") and ok("portability_recovery"),
        "O12": ok("bootstrap_detector"),
        "O13": ok("exact_bound_bootstrap"),
        "O14": same_id_lineage() and ok("admission_lineage"),
        "O15": ok("bootstrap_detector") and ok("exact_bound_bootstrap"),
        "O16": root_a and closed and ok("retirement_alignment"),
    }
    failed = [oracle for oracle, passed in oracles.items() if not passed]
    driver_passed = sum(item["passed"] for item in driver_results.values())
    driver_total = sum(item["total"] for item in driver_results.values())
    timeout_count = sum(item.get("reason") == "TIMEOUT" for item in driver_results.values())
    result = {
        "ok": not failed and all(item["ok"] for item in driver_results.values()),
        "passed": len(oracles) - len(failed),
        "total": len(oracles),
        "failed": failed,
        "oracles": oracles,
        "driver_results": driver_results,
        "focused_driver_cases": {"passed": driver_passed, "total": driver_total},
        "automatic_retry_count": 0,
        "hosted_dispatch_count": 0,
        "timeout_count": timeout_count,
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
