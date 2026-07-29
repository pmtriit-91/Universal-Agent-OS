#!/usr/bin/env python3
"""Deferred W6 shard for dependency-ordered restore."""

from __future__ import annotations

import json

DEFERRED_CASE = {
    "id": "dependency-ordered-restore",
    "target": "AOS15-W6",
    "implementation_task": "P1b",
    "executable": False,
    "status": "deferred",
}


def main() -> int:
    print(
        json.dumps(
            {
                "event": "shard_result",
                "shard_id": "dependency-order",
                "ok": False,
                "reason_code": "W6_CASE_DEFERRED",
                "registered_cases": 1,
                "executable_cases": 0,
                "passed_cases": 0,
                "case": DEFERRED_CASE,
            },
            separators=(",", ":"),
        )
    )
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
