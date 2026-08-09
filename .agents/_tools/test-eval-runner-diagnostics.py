#!/usr/bin/env python3
"""Regression checks for bounded aggregate-eval failure diagnostics."""

from __future__ import annotations

import json
from typing import Any

from eval_diagnostics.test_support import (
    runner,
    sensitive_scenarios,
    structured_scenarios,
)


def main() -> None:
    (
        structured,
        failed_results,
        case_structured,
        failed_cases,
        unparsed,
        bounded,
        unrecognized,
        many_failures,
        evaluated,
        timeout_result,
        limited_failures,
    ) = structured_scenarios()
    (
        sensitive_results,
        false_positive_source,
        false_positive_result,
    ) = sensitive_scenarios()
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
                and "invalid-passed-private" not in json.dumps(structured)
                and "hunter2" not in json.dumps(unparsed)
                and "bearer-private" not in json.dumps(unparsed)
                and "json-private" not in json.dumps(unparsed)
                and "[REDACTED]" in json.dumps(structured)
                and "[REDACTED]" in json.dumps(unparsed)
            ),
        },
        {
            "id": "redaction-precedes-bounded-tail",
            "passed": bool(
                len(bounded.get("stdout_tail", "")) <= runner.DIAGNOSTIC_TEXT_LIMIT
                and ("s" * 100) not in bounded.get("stdout_tail", "")
                and "[REDACTED]" in bounded.get("stdout_tail", "")
            ),
        },
        {
            "id": "unrecognized-json-falls-back-to-output",
            "passed": unrecognized.get("stdout_tail") == "fallback detail",
        },
        {
            "id": "failed-child-count-is-bounded",
            "passed": bool(
                len(limited_failures) == runner.DIAGNOSTIC_FAILURE_LIMIT
                and limited_failures[-1].get("id") == "failure-19"
                and "failure-20" not in json.dumps(many_failures)
            ),
        },
        {
            "id": "evaluate-attaches-safe-child-diagnostics",
            "passed": bool(
                evaluated.get("passed") is False
                and evaluated.get("returncode") == 2
                and evaluated.get("diagnostics", {})
                .get("child_result", {})
                .get("failed_results", [{}])[0]
                .get("id")
                == "child"
                and "end-to-end-private" not in json.dumps(evaluated)
                and "[REDACTED]" in json.dumps(evaluated)
            ),
        },
        {
            "id": "timeout-keeps-decoded-partial-output",
            "passed": bool(
                timeout_result.get("timed_out") is True
                and timeout_result.get("returncode") == 124
                and "timeout-detail" in timeout_result.get("stdout", "")
                and "timeout-private" not in timeout_result.get("stderr", "")
                and "[REDACTED]" in timeout_result.get("stderr", "")
            ),
        },
        *[
            {
                "id": f"redacts-{fixture_id}-without-consuming-safe-suffix",
                "passed": bool(
                    private_value not in redacted
                    and safe_suffix in redacted
                    and "[REDACTED]" in redacted
                ),
            }
            for fixture_id, redacted, private_value, safe_suffix in sensitive_results
        ],
        {
            "id": "credential-like-words-are-not-false-positives",
            "passed": false_positive_result == false_positive_source,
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
