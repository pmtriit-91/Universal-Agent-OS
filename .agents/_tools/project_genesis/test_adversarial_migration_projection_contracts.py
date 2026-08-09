#!/usr/bin/env python3
"""Focused Project Genesis adversarial migration and projection contracts."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

TOOLS_ROOT = Path(__file__).resolve().parents[1]
ROOT = TOOLS_ROOT.parent
CORPUS = ROOT / "evals" / "project-genesis-adversarial.json"
AGGREGATE = TOOLS_ROOT / "test-project-genesis-adversarial.py"
sys.path.insert(0, str(TOOLS_ROOT))
SLICE_START = 43
SLICE_STOP = 49
CASE_IDS = (
    "migration-apply-is-not-confirmation",
    "migration-plan-stale",
    "migration-partial-write",
    "projection-source-drift",
    "projection-nonconfirmed-disclosure",
    "initializer-materializes-binding",
)
CASE_IDS_SHA256 = "8fafb7be67b8c0be8eb4579c51a5402b7190d3bcd838f024a7ace8fd74483978"


def transaction_runner() -> Callable[[dict[str, Any]], bool]:
    spec = importlib.util.spec_from_file_location("project_genesis_adversarial_root", AGGREGATE)
    if spec is None or spec.loader is None:
        raise ImportError("aggregate adversarial runner unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    runner = getattr(module, "run_transaction_case", None)
    if not callable(runner):
        raise TypeError("aggregate transaction runner unavailable")
    return runner


def selected_cases(corpus: object) -> tuple[list[dict[str, Any]], list[str]]:
    errors: list[str] = []
    if not isinstance(corpus, dict) or corpus.get("schema_version") != 1:
        return [], ["CORPUS_SCHEMA_INVALID"]
    cases = corpus.get("cases")
    if not isinstance(cases, list):
        return [], ["CORPUS_CASES_INVALID"]
    selected = cases[SLICE_START:SLICE_STOP]
    if len(selected) != len(CASE_IDS) or not all(isinstance(case, dict) for case in selected):
        return [], ["FOCUSED_SLICE_INVALID"]
    typed = [case for case in selected if isinstance(case, dict)]
    identifiers = tuple(case.get("id") for case in typed)
    digest = hashlib.sha256("\n".join(CASE_IDS).encode()).hexdigest()
    if identifiers != CASE_IDS or digest != CASE_IDS_SHA256:
        errors.append("FOCUSED_CASE_ORDER_INVALID")
    if any(case.get("kind") not in {"migration-contract", "projection-contract"} for case in typed):
        errors.append("FOCUSED_CASE_KIND_INVALID")
    if any(case.get("executable") is not True for case in typed):
        errors.append("FOCUSED_CASE_EXECUTABILITY_INVALID")
    return typed, errors


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    cases, errors = selected_cases(corpus)
    runner = transaction_runner() if not errors else None
    results = (
        [{"id": case["id"], "passed": runner(case)} for case in cases]  # type: ignore[misc]
        if runner is not None
        else []
    )
    ok = not errors and len(results) == len(CASE_IDS) and all(item["passed"] for item in results)
    output = {
        "ok": ok,
        "passed": sum(1 for item in results if item["passed"]),
        "total": len(results),
        "case_ids_sha256": CASE_IDS_SHA256,
        "errors": errors,
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if ok else 2)


if __name__ == "__main__":
    main()
