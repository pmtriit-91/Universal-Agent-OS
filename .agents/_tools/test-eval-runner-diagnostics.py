#!/usr/bin/env python3
"""Regression checks for bounded aggregate-eval failure diagnostics."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path
from typing import Any


RUNNER = Path(__file__).with_name("run-agent-os-evals.py")
SPEC = importlib.util.spec_from_file_location("agent_os_eval_runner", RUNNER)
if SPEC is None or SPEC.loader is None:
    raise RuntimeError("eval runner cannot be loaded")
runner = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(runner)

SENSITIVE_FIXTURES = [
    (
        "openai-api-key",
        "OPENAI_API_KEY=sk-openai-private status=openai-kept",
        "sk-openai-private",
        "status=openai-kept",
    ),
    (
        "github-token",
        '"GITHUB_TOKEN": "ghp_github-private", "status": "github-kept"',
        "ghp_github-private",
        '"status": "github-kept"',
    ),
    (
        "aws-secret-access-key",
        "AWS_SECRET_ACCESS_KEY='aws/private+key='; region=aws-kept",
        "aws/private+key=",
        "region=aws-kept",
    ),
    (
        "client-secret",
        "client_secret=client-private next=client-kept",
        "client-private",
        "next=client-kept",
    ),
    (
        "refresh-token",
        "refresh-token: refresh-private, next=refresh-kept",
        "refresh-private",
        "next=refresh-kept",
    ),
    (
        "authorization-bearer",
        "Authorization: Bearer auth-private; trace=auth-kept",
        "auth-private",
        "trace=auth-kept",
    ),
    (
        "standalone-bearer",
        "request failed with bearer direct-private retry=bearer-kept",
        "direct-private",
        "retry=bearer-kept",
    ),
]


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
                        "passed": "token=invalid-passed-private",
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
            "stderr": (
                'password=hunter2 Authorization: Bearer bearer-private '
                '{"token": "json-private"} traceback'
            ),
        }
    )
    bounded = runner.failure_diagnostics(
        {
            "parsed": {},
            "stdout": "OPENAI_API_KEY="
            + ("s" * (runner.DIAGNOSTIC_TEXT_LIMIT + 1000)),
            "stderr": "",
        }
    )
    unrecognized = runner.failure_diagnostics(
        {
            "parsed": {"unexpected": "shape"},
            "stdout": "fallback detail",
            "stderr": "",
        }
    )
    many_failures = runner.failure_diagnostics(
        {
            "parsed": {
                "ok": False,
                "results": [
                    {"id": f"failure-{index}", "passed": False}
                    for index in range(runner.DIAGNOSTIC_FAILURE_LIMIT + 5)
                ],
            },
            "stdout": "",
            "stderr": "",
        }
    )
    evaluated = runner.evaluate(
        {
            "id": "end-to-end-failure",
            "type": "command",
            "argv": [
                sys.executable,
                "-c",
                (
                    "import json; "
                    "print(json.dumps({'ok': False, 'results': "
                    "[{'id': 'child', 'passed': False, "
                    "'error': 'secret=end-to-end-private'}]})); "
                    "raise SystemExit(2)"
                ),
            ],
            "expected_ok": True,
        },
        [],
    )
    timeout_result = runner.run_json(
        [
            sys.executable,
            "-c",
            (
                "import sys, time; "
                "print('timeout-detail', flush=True); "
                "sys.stderr.write('token=timeout-private\\n'); "
                "sys.stderr.flush(); "
                "time.sleep(2)"
            ),
        ],
        timeout=1,
    )
    limited_failures = many_failures.get("child_result", {}).get(
        "failed_results", []
    )
    sensitive_results = [
        (
            fixture_id,
            runner.diagnostic_text(source),
            private_value,
            safe_suffix,
        )
        for fixture_id, source, private_value, safe_suffix in SENSITIVE_FIXTURES
    ]
    false_positive_source = (
        "tokenizer=word monkey=banana authorization_code=safe "
        "client_secretary=safe refresh_tokenizer=safe"
    )
    false_positive_result = runner.diagnostic_text(false_positive_source)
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
