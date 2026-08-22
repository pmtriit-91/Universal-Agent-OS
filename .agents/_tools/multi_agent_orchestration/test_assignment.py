#!/usr/bin/env python3
"""Focused deterministic assignment recommendation checks."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.assignment import recommend_assignment


def need() -> dict:
    return {"required_capabilities": ["python"], "preferred_capabilities": ["testing"], "minimum_capacity": 1, "maximum_cost_units": 10}


def candidate(identifier: str, capabilities: list[str], **changes) -> dict:
    value = {"candidate_id": identifier, "capabilities": capabilities, "available": True, "capacity_remaining": 2, "confidence": "high", "cost_units": 5}
    value.update(changes)
    return value


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    alpha = candidate("alpha", ["python", "testing"])
    beta = candidate("beta", ["python"])
    first = recommend_assignment(need(), [beta, alpha])
    second = recommend_assignment(deepcopy(need()), [alpha, beta])
    tie_b = candidate("bravo", ["python"])
    tie_a = candidate("alpha", ["python"])
    cases = [
        ("C01-recommend-preferred", first.get("recommendation", {}).get("candidate_id") == "alpha"),
        ("C02-input-order-independent", first == second),
        ("C03-id-tie-break", recommend_assignment(need(), [tie_b, tie_a]).get("recommendation", {}).get("candidate_id") == "alpha"),
        ("C04-confidence-tie-break", recommend_assignment(need(), [candidate("low", ["python"], confidence="low"), candidate("high", ["python"], confidence="high")]).get("recommendation", {}).get("candidate_id") == "high"),
        ("C05-cost-tie-break", recommend_assignment(need(), [candidate("costly", ["python"], cost_units=8), candidate("cheap", ["python"], cost_units=2)]).get("recommendation", {}).get("candidate_id") == "cheap"),
        ("C06-capacity-tie-break", recommend_assignment(need(), [candidate("small", ["python"], capacity_remaining=1), candidate("large", ["python"], capacity_remaining=3)]).get("recommendation", {}).get("candidate_id") == "large"),
        ("C07-unsupported", has(recommend_assignment(need(), [candidate("js", ["javascript"])]), "ASSIGNMENT_UNSUPPORTED")),
        ("C08-unavailable", has(recommend_assignment(need(), [candidate("busy", ["python"], available=False)]), "ASSIGNMENT_UNAVAILABLE")),
        ("C09-capacity-block", has(recommend_assignment(need(), [candidate("small", ["python"], capacity_remaining=0)]), "ASSIGNMENT_CAPACITY_OR_COST_UNAVAILABLE")),
        ("C10-cost-block", has(recommend_assignment(need(), [candidate("costly", ["python"], cost_units=11)]), "ASSIGNMENT_CAPACITY_OR_COST_UNAVAILABLE")),
        ("C11-invalid-need", has(recommend_assignment({**need(), "host": "cloud"}, [alpha]), "ASSIGNMENT_NEED_INVALID")),
        ("C12-invalid-candidate", has(recommend_assignment(need(), [{**alpha, "model": "x"}]), "ASSIGNMENT_CANDIDATE_INVALID")),
        ("C13-duplicate-candidate", has(recommend_assignment(need(), [alpha, deepcopy(alpha)]), "ASSIGNMENT_CANDIDATE_CONFLICT")),
        ("C14-no-candidates", has(recommend_assignment(need(), []), "ASSIGNMENT_UNSUPPORTED")),
    ]
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
