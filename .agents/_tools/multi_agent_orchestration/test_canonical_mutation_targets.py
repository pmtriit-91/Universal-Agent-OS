#!/usr/bin/env python3
"""C1 canonical path and schema-derived record-identifier contract."""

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
    validate_record_identifier,
    validate_state_document,
    validate_state_mutation_target,
)

NONCANONICAL = "ORCHESTRATION_STATE_TARGET_NONCANONICAL"
IDENTIFIER_INVALID = "ORCHESTRATION_RECORD_IDENTIFIER_INVALID"
MISMATCH = "ORCHESTRATION_TARGET_IDENTITY_MISMATCH"
KINDS = ("graph", "lease", "attempt", "validation")
IDS = {kind: f"{kind}-0123456789abcdef01234567" for kind in KINDS}


def malformed_ids(kind: str) -> tuple[str, ...]:
    return (
        "bad",
        f"other-{'0' * 24}",
        f"{kind}-{'0' * 23}",
        f"{kind}-{'0' * 25}",
        f"{kind}-{'0' * 23}g",
        f"{kind}-{'A' * 24}",
    )


def main() -> int:
    cases: list[tuple[str, bool]] = []

    for kind in KINDS:
        record_id = IDS[kind]
        cases.append(
            (
                f"C1-{len(cases) + 1:02d}-{kind}-identifier-schema",
                not validate_record_identifier(kind, record_id)
                and all(
                    validate_record_identifier(kind, candidate)
                    == [IDENTIFIER_INVALID]
                    for candidate in malformed_ids(kind)
                ),
            )
        )

    for kind in KINDS:
        record_id = IDS[kind]
        singular = classify_state_mutation_target(
            f"{kind}.json", kind=kind, record_id=record_id
        )
        plural = classify_state_mutation_target(
            f"{kind}s/{record_id}.json", kind=kind, record_id=record_id
        )
        cases.append(
            (
                f"C1-{len(cases) + 1:02d}-{kind}-canonical-targets",
                singular["classification"] == "canonical-singular"
                and plural["classification"] == "canonical-direct-plural"
                and not validate_state_mutation_target(
                    f"{kind}.json", kind=kind, record_id=record_id
                )
                and not validate_state_mutation_target(
                    f"{kind}s/{record_id}.json",
                    kind=kind,
                    record_id=record_id,
                ),
            )
        )

    for kind in KINDS:
        malformed = malformed_ids(kind)[0]
        cases.append(
            (
                f"C1-{len(cases) + 1:02d}-{kind}-malformed-targets",
                validate_state_mutation_target(
                    f"{kind}s/{malformed}.json",
                    kind=kind,
                    record_id=malformed,
                )
                == [NONCANONICAL]
                and validate_state_mutation_target(
                    f"{kind}.json", kind=kind, record_id=malformed
                )
                == [NONCANONICAL],
            )
        )

    cases.append(
        (
            "C1-13-matching-malformed-stem-and-document",
            all(
                validate_state_document(
                    f"{kind}s/bad.json", {f"{kind}_id": "bad"}
                )
                == [NONCANONICAL]
                for kind in KINDS
            ),
        )
    )
    cases.append(
        (
            "C1-14-canonical-filename-document-mismatch",
            all(
                validate_state_document(
                    f"{kind}s/{IDS[kind]}.json",
                    {f"{kind}_id": f"{kind}-{'f' * 24}"},
                )
                == [MISMATCH]
                for kind in KINDS
            ),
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
            "C1-16-tolerant-historical-classifier-unchanged",
            all(
                state_record_kind(f"{kind}s/nested/{IDS[kind]}.json") == kind
                and state_record_kind(f"shadow/{kind}.json") == kind
                for kind in KINDS
            ),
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
