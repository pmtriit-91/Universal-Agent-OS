#!/usr/bin/env python3
"""Focused capacity admission checks."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.capacity import admit_capacity


def need() -> dict:
    return {"paths": 4, "source_test_lines": 300, "cases": 12, "seconds": 120, "concurrency": 1}


def envelope() -> dict:
    return {"max_paths": 6, "max_source_test_lines": 420, "max_cases": 18, "max_seconds": 300, "max_concurrency": 3, "allocated_concurrency": 1}


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def changed(value: dict, key: str, replacement) -> dict:
    result = deepcopy(value)
    result[key] = replacement
    return result


def main() -> int:
    base_need, base_envelope = need(), envelope()
    first = admit_capacity(base_need, base_envelope)
    second = admit_capacity(deepcopy(base_need), deepcopy(base_envelope))
    cases = [
        ("C01-admitted", first.get("ok") is True and first.get("disposition") == "admit"),
        ("C02-deterministic", first == second),
        ("C03-path-limit", has(admit_capacity(changed(base_need, "paths", 7), base_envelope), "CAPACITY_PATHS_EXCEEDED")),
        ("C04-line-limit", has(admit_capacity(changed(base_need, "source_test_lines", 421), base_envelope), "CAPACITY_LINES_EXCEEDED")),
        ("C05-case-limit", has(admit_capacity(changed(base_need, "cases", 19), base_envelope), "CAPACITY_CASES_EXCEEDED")),
        ("C06-time-limit", has(admit_capacity(changed(base_need, "seconds", 301), base_envelope), "CAPACITY_TIME_EXCEEDED")),
        ("C07-concurrency-limit", has(admit_capacity(changed(base_need, "concurrency", 3), base_envelope), "CAPACITY_CONCURRENCY_EXCEEDED")),
        ("C08-no-elastic-budget", has(admit_capacity(base_need, changed(base_envelope, "max_paths", 3)), "CAPACITY_PATHS_EXCEEDED")),
        ("C09-negative-invalid", has(admit_capacity(changed(base_need, "cases", -1), base_envelope), "CAPACITY_NEED_INVALID")),
        ("C10-extra-need-field", has(admit_capacity({**base_need, "priority": "high"}, base_envelope), "CAPACITY_NEED_INVALID")),
        ("C11-extra-envelope-field", has(admit_capacity(base_need, {**base_envelope, "elastic": True}), "CAPACITY_ENVELOPE_INVALID")),
        ("C12-full-allocation-blocks", has(admit_capacity(base_need, changed(base_envelope, "allocated_concurrency", 3)), "CAPACITY_CONCURRENCY_EXCEEDED")),
    ]
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
