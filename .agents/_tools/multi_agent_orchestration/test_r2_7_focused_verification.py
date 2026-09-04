#!/usr/bin/env python3
"""Supervised focused O1-O18 verification for AOS-17 R2.7."""

from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent

DRIVERS = {
    "singular_identity": ("test_r2_7_singular_identity.py", 16),
    "recovery_identity": ("test_r2_7_recovery_identity.py", 9),
    "service_transactions": ("test_service_transactions.py", 15),
    "exact_bound_bootstrap": ("test_graph_exact_bound_bootstrap.py", 5),
    "bootstrap_detector": ("test_graph_bootstrap_detector.py", 19),
    "certificate_transactions": ("test_certificate_capacity_transactions.py", 15),
    "certificate_compatibility": ("test_certificate_capacity_compatibility.py", 17),
    "r2_6_focused": ("test_r2_6_focused_verification.py", 16),
    "r2_5_focused": ("test_r2_5_focused_verification.py", 16),
}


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


def main() -> int:
    results = {
        name: run_driver(name, filename, expected)
        for name, (filename, expected) in DRIVERS.items()
    }
    ok = lambda name: results[name]["ok"]
    singular = ok("singular_identity")
    recovery = ok("recovery_identity")
    service = ok("service_transactions")
    oracles = {
        "O1": singular,
        "O2": singular,
        "O3": singular,
        "O4": singular,
        "O5": singular,
        "O6": singular,
        "O7": singular,
        "O8": singular,
        "O9": singular and service,
        "O10": singular,
        "O11": singular,
        "O12": singular,
        "O13": singular,
        "O14": recovery,
        "O15": recovery,
        "O16": singular and recovery,
        "O17": ok("exact_bound_bootstrap") and ok("bootstrap_detector"),
        "O18": (
            ok("r2_6_focused")
            and ok("r2_5_focused")
            and ok("certificate_transactions")
            and ok("certificate_compatibility")
        ),
    }
    failed = [name for name, passed in oracles.items() if not passed]
    result = {
        "ok": not failed and all(item["ok"] for item in results.values()),
        "passed": len(oracles) - len(failed),
        "total": len(oracles),
        "failed": failed,
        "oracles": oracles,
        "driver_results": results,
        "focused_driver_cases": {
            "passed": sum(item["passed"] for item in results.values()),
            "total": sum(item["total"] for item in results.values()),
        },
        "automatic_retry_count": 0,
        "hosted_dispatch_count": 0,
        "timeout_count": sum(
            item.get("reason") == "TIMEOUT" for item in results.values()
        ),
    }
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
