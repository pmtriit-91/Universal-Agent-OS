#!/usr/bin/env python3
"""Deferred W6 shard for the clean-clone release proof."""

from __future__ import annotations

import json

DEFERRED_CASE = {
    "id": "C26",
    "target": "AOS15-W6",
    "implementation_task": "P2c",
    "executable": False,
    "status": "deferred",
}


def main() -> int:
    print(
        json.dumps(
            {
                "event": "shard_result",
                "shard_id": "clean-clone",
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
