#!/usr/bin/env python3
"""V1 integrated O1-O16 local invariant verification for AOS-17 R2.5."""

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
    "target_contract": ("test_canonical_mutation_targets.py", 16),
    "transaction_boundary": ("test_mutation_target_transactions.py", 15),
    "state_boundary": ("test_state_target_boundary_alignment.py", 20),
    "bootstrap_detector": ("test_graph_bootstrap_detector.py", 19),
    "exact_bound_bootstrap": ("test_graph_exact_bound_bootstrap.py", 5),
    "singular_supersession": ("test_graph_supersession_transaction.py", 8),
    "portability_recovery": ("test_portability_recovery.py", 19),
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
            result[relative] = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
    return result


def durable_files(root: Path) -> dict[str, str]:
    return {
        str(path.relative_to(root)): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in root.rglob("*")
        if path.is_file() and path.name != "apply.lock"
    }


def run_driver(name: str, filename: str, expected: int) -> dict[str, Any]:
    command = [sys.executable, str(HERE / filename)]
    started = time.monotonic()
    process = subprocess.Popen(
        command,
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


def composition() -> dict[str, bool]:
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        candidate = graph(service, authorities, binding, 1, "2026-08-30T12:01:00Z")
        record_id = candidate["graph_id"]
        baseline = snapshot(agent)
        targets = {
            "O1": f"graphs/nested/{record_id}.json",
            "O2": f"graphs/a/b/{record_id}.json",
            "O3": "shadow/graph.json",
            "O4": "graphs/nested/graph.json",
        }
        observations: dict[str, bool] = {}
        for oracle, target in targets.items():
            result = service.plan_state(target, candidate, SHA_A)
            observations[oracle] = has(result, TARGET_REASON) and snapshot(agent) == baseline

        repeated_ok = True
        for generation in range(2, 6):
            item = graph(
                service,
                authorities,
                binding,
                generation,
                f"2026-08-30T12:01:{generation:02d}Z",
            )
            target = f"graphs/nested/{item['graph_id']}.json"
            repeated_ok = repeated_ok and has(
                service.plan_state(target, item, SHA_A), TARGET_REASON
            ) and snapshot(agent) == baseline
        observations["O5"] = repeated_ok

        restarted, fresh_authorities, fresh_binding = fixture(agent)
        rebuilt = graph(
            restarted,
            fresh_authorities,
            fresh_binding,
            1,
            "2026-08-30T12:01:00Z",
        )
        observations["O8"] = (
            rebuilt == candidate
            and has(restarted.ready_set(rebuilt, []), "GRAPH_CURRENT_MEMBERSHIP_REQUIRED")
            and durable_files(agent) == {}
            and not (agent / "_runtime/orchestration/transactions").exists()
        )

        canonical_target = f"graphs/{record_id}.json"
        planned = service.plan_state(canonical_target, candidate, SHA_A)
        applied = (
            service.apply_state(planned["plan"], True, SHA_A)
            if planned.get("ok")
            else planned
        )
        certificate_root = agent / f"project/orchestration/admissions/graph/{record_id}"
        certificates = list(certificate_root.glob("*.json"))
        canonical_only = (
            applied.get("ok") is True
            and (agent / f"project/orchestration/{canonical_target}").is_file()
            and len(certificates) == 1
            and json.loads(certificates[0].read_text(encoding="utf-8"))["target"]
            == canonical_target
        )
        observations["O7"] = canonical_only
        inventory, inventory_error = service._transactions._record_inventory(
            "graph", "graph_id"
        )
        observations["O11"] = (
            canonical_only
            and inventory_error is None
            and inventory == [(canonical_target, candidate)]
            and service.ready_set(candidate, []).get("ready") == ["task_one"]
            and not (agent / "project/orchestration/shadow/graph.json").exists()
        )
        return observations


def main() -> int:
    driver_results = {
        name: run_driver(name, filename, expected)
        for name, (filename, expected) in DRIVERS.items()
    }
    composed = composition()
    ok = lambda name: driver_results[name]["ok"]
    oracles = {
        "O1": composed.get("O1", False),
        "O2": composed.get("O2", False),
        "O3": composed.get("O3", False),
        "O4": composed.get("O4", False),
        "O5": composed.get("O5", False),
        "O6": ok("transaction_boundary"),
        "O7": composed.get("O7", False),
        "O8": composed.get("O8", False),
        "O9": ok("bootstrap_detector"),
        "O10": ok("exact_bound_bootstrap"),
        "O11": composed.get("O11", False),
        "O12": ok("target_contract") and ok("transaction_boundary"),
        "O13": ok("singular_supersession"),
        "O14": ok("transaction_boundary"),
        "O15": ok("transaction_boundary"),
        "O16": ok("state_boundary") and ok("portability_recovery"),
    }
    failed = [oracle for oracle, passed in oracles.items() if not passed]
    driver_passed = sum(item["passed"] for item in driver_results.values())
    driver_total = sum(item["total"] for item in driver_results.values())
    print(
        json.dumps(
            {
                "ok": not failed and all(item["ok"] for item in driver_results.values()),
                "passed": len(oracles) - len(failed),
                "total": len(oracles),
                "failed": failed,
                "oracles": oracles,
                "driver_results": driver_results,
                "focused_driver_cases": {"passed": driver_passed, "total": driver_total},
                "automatic_retry_count": 0,
                "hosted_dispatch_count": 0,
            },
            indent=2,
            sort_keys=True,
        )
    )
    return 0 if not failed and all(item["ok"] for item in driver_results.values()) else 1


if __name__ == "__main__":
    raise SystemExit(main())
