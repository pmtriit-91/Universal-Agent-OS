#!/usr/bin/env python3
"""Regression checks for bounded aggregate-eval failure diagnostics."""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from typing import Any


RUNNER = Path(__file__).with_name("run-agent-os-evals.py")
SPEC = importlib.util.spec_from_file_location("agent_os_eval_runner", RUNNER)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("eval runner cannot be loaded")
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)


def main() -> None:
    structured = runner.failure_diagnostics(
        {
            "parsed": {
                "ok": False,
                "passed": 1,
                "total": 2,
                "results": [
                    {"id": "passing-child", "passed": True},
                    {
                        "id": "failing-child",
                        "passed": False,
                        "error": "token=private-value",
                        "reason_codes": ["CHILD_FAILED"],
                    },
                ],
            },
            "stdout": "raw structured output",
            "stderr": "",
        }
    )
    failed_results = structured.get("child_result", {}).get("failed_results", [])
    case_structured = runner.failure_diagnostics(
        {
            "parsed": {
                "ok": False,
                "cases": [
                    {"id": "passing-case", "passed": True},
                    {"id": "failing-case", "passed": False},
                ],
            },
            "stdout": "raw case output",
            "stderr": "",
        }
    )
    failed_cases = case_structured.get("child_result", {}).get("failed_results", [])
    unparsed = runner.failure_diagnostics(
        {
            "parsed": {},
            "stdout": "plain failure output",
            "stderr": "password=hunter2 traceback",
        }
    )
    bounded = runner.failure_diagnostics(
        {
            "parsed": {},
            "stdout": "x" * (runner.DIAGNOSTIC_TEXT_LIMIT + 100),
            "stderr": "",
        }
    )
    results: list[dict[str, Any]] = [
        {
            "id": "structured-output-keeps-only-failed-child",
            "passed": bool(
                len(failed_results) == 1
                and failed_results[0].get("id") == "failing-child"
                and "passing-child" not in json.dumps(structured)
                and len(failed_cases) == 1
                and failed_cases[0].get("id") == "failing-case"
                and "passing-case" not in json.dumps(case_structured)
            ),
        },
        {
            "id": "diagnostics-redact-sensitive-assignments",
            "passed": bool(
                "private-value" not in json.dumps(structured)
                and "hunter2" not in json.dumps(unparsed)
                and "[REDACTED]" in json.dumps(structured)
                and "[REDACTED]" in json.dumps(unparsed)
            ),
        },
        {
            "id": "unparsed-output-is-bounded",
            "passed": len(bounded.get("stdout_tail", "")) <= runner.DIAGNOSTIC_TEXT_LIMIT,
        },
    ]
    passed = sum(1 for result in results if result["passed"])
    output = {
        "ok": passed == len(results),
        "passed": passed,
        "total": len(results),
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
