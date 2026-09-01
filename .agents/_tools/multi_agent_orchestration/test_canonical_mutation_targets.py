#!/usr/bin/env python3
"""C1 exact orchestration state mutation-target grammar contract."""

from __future__ import annotations

import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    classify_state_mutation_target,
    state_record_kind,
    validate_state_mutation_target,
)

REASON = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
IDS = {
    "graph": "graph-0123456789abcdef01234567",
    "lease": "lease-0123456789abcdef01234567",
    "attempt": "attempt-0123456789abcdef01234567",
    "validation": "validation-0123456789abcdef01234567",
}


def main() -> int:
    cases: list[tuple[str, bool]] = []
    for kind, record_id in IDS.items():
        singular = classify_state_mutation_target(
            f"{kind}.json", kind=kind, record_id=record_id
        )
        plural = classify_state_mutation_target(
            f"{kind}s/{record_id}.json", kind=kind, record_id=record_id
        )
        cases.extend(
            [
                (
                    f"C1-{len(cases) + 1:02d}-{kind}-singular",
                    singular == {
                        "classification": "canonical-singular",
                        "kind": kind,
                        "record_id": record_id,
                    }
                    and not validate_state_mutation_target(
                        f"{kind}.json", kind=kind, record_id=record_id
                    ),
                ),
                (
                    f"C1-{len(cases) + 2:02d}-{kind}-plural",
                    plural == {
                        "classification": "canonical-direct-plural",
                        "kind": kind,
                        "record_id": record_id,
                    }
                    and not validate_state_mutation_target(
                        f"{kind}s/{record_id}.json",
                        kind=kind,
                        record_id=record_id,
                    ),
                ),
            ]
        )

    graph_id = IDS["graph"]
    negatives = [
        f"graphs/nested/{graph_id}.json",
        f"graphs/a/b/{graph_id}.json",
        "shadow/graph.json",
        "graphs/nested/graph.json",
        "graphs/other-0123456789abcdef01234567.json",
        "graphs/unexpected-child",
    ]
    for target in negatives:
        parsed = classify_state_mutation_target(
            target, kind="graph", record_id=graph_id
        )
        cases.append(
            (
                f"C1-{len(cases) + 1:02d}-noncanonical",
                parsed["classification"] == "noncanonical-state"
                and parsed["kind"] == "graph"
                and validate_state_mutation_target(
                    target, kind="graph", record_id=graph_id
                )
                == [REASON],
            )
        )

    cases.append(
        (
            "C1-15-generic-nested-remains-generic",
            classify_state_mutation_target("nested/payload.json")
            == {
                "classification": "generic-non-state",
                "kind": None,
                "record_id": None,
            },
        )
    )
    cases.append(
        (
            "C1-16-tolerant-classifier-unchanged",
            state_record_kind(f"graphs/nested/{graph_id}.json") == "graph"
            and state_record_kind("shadow/graph.json") == "graph",
        )
    )

    failed = [name for name, passed in cases if not passed]
    print(
        json.dumps(
            {
                "ok": not failed,
                "passed": len(cases) - len(failed),
                "total": len(cases),
                "failed": failed,
            },
            indent=2,
        )
    )
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
