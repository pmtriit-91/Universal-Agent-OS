#!/usr/bin/env python3
"""Focused Project Genesis lifecycle derivation contracts."""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path
from typing import Any

TOOLS_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS_ROOT))

from agent_os_genesis import confirmation_ref
from project_genesis.test_support import RECEIPT_ID, derive


def main() -> None:
    cases: list[tuple[str, bool]] = []
    cases.append(("missing", derive(write=False).get("state") == "missing"))

    def invalid(root: Path, document: dict[str, Any]) -> None:
        document["unexpected"] = True

    invalid_result = derive(invalid)
    cases.append(
        (
            "invalid-is-draft",
            invalid_result.get("state") == "draft"
            and "GENESIS_DOCUMENT_INVALID" in invalid_result.get("reason_codes", []),
        )
    )

    def contaminated(root: Path, document: dict[str, Any]) -> None:
        document["project_id"] = "other-project"

    cases.append(("contaminated", derive(contaminated).get("state") == "contaminated"))

    def conflicting(root: Path, document: dict[str, Any]) -> None:
        competing = deepcopy(document["claims"]["problem"][0])
        competing["claim_id"] = "problem-v2"
        competing["value"] = "Incompatible problem"
        document["claims"]["problem"].append(competing)

    cases.append(("conflicting", derive(conflicting).get("state") == "conflicting"))

    def stale(root: Path, document: dict[str, Any]) -> None:
        document["claims"]["problem"][0]["confirmation"]["basis_sha256"] = "0" * 64

    cases.append(("stale", derive(stale).get("state") == "stale"))

    def missing_receipt(root: Path, document: dict[str, Any]) -> None:
        (root.parent / confirmation_ref(RECEIPT_ID)).unlink()

    cases.append(("missing-receipt-is-stale", derive(missing_receipt).get("state") == "stale"))

    def draft(root: Path, document: dict[str, Any]) -> None:
        document["claims"]["problem"][0].pop("confirmation")
        document["claims"]["problem"][0]["authority"] = "git-evidence"
        document["claims"]["problem"][0]["confidence"] = "inferred"

    cases.append(("draft", derive(draft).get("state") == "draft"))
    confirmed = derive()
    cases.append(("confirmed", confirmed.get("state") == "confirmed" and confirmed.get("ok") is True))

    def empty_uncertainty(root: Path, document: dict[str, Any]) -> None:
        document["claims"]["assumptions"] = []
        document["claims"]["unknowns"] = []

    empty_uncertainty_result = derive(empty_uncertainty)
    cases.append(
        (
            "empty-uncertainty-is-confirmed",
            empty_uncertainty_result.get("state") == "confirmed"
            and empty_uncertainty_result.get("ok") is True,
        )
    )

    ok = all(passed for _, passed in cases)
    print(json.dumps({"ok": ok, "cases": [{"id": name, "passed": passed} for name, passed in cases]}, indent=2))
    raise SystemExit(0 if ok else 2)


if __name__ == "__main__":
    main()
