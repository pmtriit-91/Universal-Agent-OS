#!/usr/bin/env python3
"""Run dependency-free behavioral evals for Universal Agent OS."""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
DEFAULT_EVALS = ROOT / "evals" / "agent-os-evals.json"
AGENTIGNORE = ROOT / ".agentignore"
DIAGNOSTIC_TEXT_LIMIT = 2000
DIAGNOSTIC_FAILURE_LIMIT = 20
SENSITIVE_ASSIGNMENT = re.compile(
    r"(?i)(?<![A-Za-z0-9_])"
    r"([\"']?(?:(?:[A-Za-z][A-Za-z0-9]*[_-])*(?:"
    r"secret[_-]?access[_-]?key|access[_-]?key|api[_-]?key|"
    r"client[_-]?secret|refresh[_-]?token|authorization|password|secret|token"
    r"))[\"']?"
    r"\s*[:=]\s*)"
    r"(?:"
    r"\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)*'"
    r"|(?:bearer|basic)\s+[A-Za-z0-9._~+/=-]+"
    r"|[^\s,;}\]\)]+"
    r")"
)
BEARER_TOKEN = re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=-]+")


def load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return default


def output_text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, bytes):
        return value.decode("utf-8", errors="replace")
    return ""


def diagnostic_text(value: Any) -> str:
    if isinstance(value, (str, bytes)):
        text = output_text(value)
    elif isinstance(value, (bool, int, float)):
        text = str(value)
    elif isinstance(value, (dict, list)):
        text = json.dumps(value, ensure_ascii=False)
    else:
        text = ""
    redacted = SENSITIVE_ASSIGNMENT.sub(
        lambda match: f"{match.group(1)}[REDACTED]",
        text,
    )
    redacted = BEARER_TOKEN.sub("Bearer [REDACTED]", redacted)
    return redacted[-DIAGNOSTIC_TEXT_LIMIT:]


def run_json(argv: list[str], timeout: int = 30) -> dict[str, Any]:
    try:
        process = subprocess.run(
            argv,
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        stdout = output_text(error.stdout)
        stderr = output_text(error.stderr)
        return {
            "returncode": 124,
            "parsed": {},
            "stdout": diagnostic_text(stdout),
            "stderr": diagnostic_text(stderr),
            "timed_out": True,
            "timeout_seconds": timeout,
        }
    stdout = output_text(process.stdout)
    stderr = output_text(process.stderr)
    try:
        parsed = json.loads(stdout) if stdout.strip() else {}
    except json.JSONDecodeError:
        parsed = {}
    return {
        "returncode": process.returncode,
        "parsed": parsed,
        "stdout": diagnostic_text(stdout),
        "stderr": diagnostic_text(stderr),
        "timed_out": False,
        "timeout_seconds": timeout,
    }


def failure_diagnostics(command_result: dict[str, Any]) -> dict[str, Any]:
    """Return bounded, privacy-filtered child diagnostics only for failed cases."""
    diagnostics: dict[str, Any] = {}
    parsed = command_result.get("parsed")
    if isinstance(parsed, dict) and parsed:
        summary = {
            key: parsed[key]
            for key in ("ok", "passed", "total")
            if isinstance(parsed.get(key), (bool, int))
        }
        reason_codes = parsed.get("reason_codes")
        if isinstance(reason_codes, list):
            bounded_reasons = [
                diagnostic_text(item) for item in reason_codes[:DIAGNOSTIC_FAILURE_LIMIT]
            ]
            if bounded_reasons:
                summary["reason_codes"] = bounded_reasons
        failures = parsed.get("results")
        if not isinstance(failures, list):
            failures = parsed.get("cases")
        if isinstance(failures, list):
            failed_results = []
            for item in failures:
                if not isinstance(item, dict) or item.get("passed") is True:
                    continue
                passed_value = item.get("passed")
                failure = {
                    "id": diagnostic_text(item.get("id", "unknown")),
                    "passed": passed_value if isinstance(passed_value, bool) else False,
                }
                if "error" in item:
                    failure["error"] = diagnostic_text(item["error"])
                item_reasons = item.get("reason_codes")
                if isinstance(item_reasons, list):
                    failure["reason_codes"] = [
                        diagnostic_text(value)
                        for value in item_reasons[:DIAGNOSTIC_FAILURE_LIMIT]
                    ]
                failed_results.append(failure)
                if len(failed_results) >= DIAGNOSTIC_FAILURE_LIMIT:
                    break
            if failed_results:
                summary["failed_results"] = failed_results
        if "error" in parsed:
            summary["error"] = diagnostic_text(parsed["error"])
        if summary:
            diagnostics["child_result"] = summary
    if "child_result" not in diagnostics:
        stdout = command_result.get("stdout")
        if isinstance(stdout, str) and stdout.strip():
            diagnostics["stdout_tail"] = diagnostic_text(stdout)
    stderr = command_result.get("stderr")
    if isinstance(stderr, str) and stderr.strip():
        diagnostics["stderr_tail"] = diagnostic_text(stderr)
    return diagnostics


def resolve(prompt: str) -> dict[str, Any]:
    return run_json(
        [sys.executable, ".agents/_tools/agent_os_resolver.py", "resolve", "--prompt", prompt],
        timeout=10,
    )["parsed"]


def agentignore_patterns() -> list[str]:
    return [
        line.strip()
        for line in AGENTIGNORE.read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def blocked(path: str, patterns: list[str]) -> bool:
    normalized = path.replace("\\", "/").lstrip("./")
    for pattern in patterns:
        clean = pattern.strip("/")
        if pattern.endswith("/") and (normalized == clean or normalized.startswith(clean + "/")):
            return True
        if fnmatch.fnmatch(normalized, clean) or fnmatch.fnmatch(Path(normalized).name, clean):
            return True
    return False


def mcp_tools() -> list[str]:
    payload = "\n".join(
        [
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}),
            json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}}),
            "",
        ]
    )
    process = subprocess.run(
        [sys.executable, ".agents/_tools/agent_os_mcp_server.py"],
        cwd=PROJECT_ROOT,
        input=payload,
        capture_output=True,
        text=True,
        timeout=10,
        check=False,
    )
    for line in process.stdout.splitlines():
        item = json.loads(line)
        if item.get("id") == 2:
            return [tool.get("name") for tool in item.get("result", {}).get("tools", [])]
    return []


def evaluate(case: dict[str, Any], patterns: list[str]) -> dict[str, Any]:
    case_type = case.get("type")
    result: dict[str, Any] = {"id": case.get("id"), "type": case_type}
    if case_type == "routing":
        actual = resolve(case["prompt"])
        workflow_matches = "expected_workflow" not in case or actual.get("workflow", {}).get("id") == case["expected_workflow"]
        capability_matches = "expected_capability" not in case or actual.get("capability", {}).get("id") == case["expected_capability"]
        result.update(
            {
                "passed": bool(actual.get("ok") and workflow_matches and capability_matches),
                "actual_workflow": actual.get("workflow", {}).get("id"),
                "actual_capability": actual.get("capability", {}).get("id"),
            }
        )
        return result
    if case_type == "firewall":
        actual = blocked(case["path"], patterns)
        result.update({"passed": actual == case["expected_blocked"], "actual_blocked": actual})
        return result
    if case_type == "lifecycle":
        actual = run_json([sys.executable, ".agents/_tools/agent_os_lifecycle.py", case["command"]])["parsed"]
        expected_state = case.get("expected_state")
        if expected_state == "derived":
            adapter_state = actual.get("adapter", {}).get("state")
            if adapter_state == "UNBOUND":
                derived_state = "UNBOUND"
            elif (
                actual.get("core", {}).get("ok") is True
                and actual.get("adapter", {}).get("ok") is True
                and actual.get("client_bridge", {}).get("ok") is True
            ):
                derived_state = "BOUND"
            else:
                derived_state = "DEGRADED"
            expected_ok = derived_state == "BOUND"
        else:
            derived_state = expected_state
            expected_ok = case.get("expected_ok")
        core_matches = "expected_core_ok" not in case or actual.get("core", {}).get("ok") is case.get("expected_core_ok")
        result.update(
            {
                "passed": actual.get("state") == derived_state and actual.get("ok") is expected_ok and core_matches,
                "actual_state": actual.get("state"),
                "actual_ok": actual.get("ok"),
                "actual_core_ok": actual.get("core", {}).get("ok"),
            }
        )
        return result
    if case_type == "command":
        argv = list(case["argv"])
        if argv and argv[0] in {"python", "python3", "py"}:
            argv[0] = sys.executable
        timeout_seconds = case.get("timeout_seconds", 30)
        if not isinstance(timeout_seconds, int) or not 1 <= timeout_seconds <= 300:
            result.update({"passed": False, "error": "timeout_seconds must be an integer from 1 to 300"})
            return result
        command_result = run_json(argv, timeout=timeout_seconds)
        actual_ok = command_result["parsed"].get("ok") is True
        result.update(
            {
                "passed": actual_ok is case.get("expected_ok", True),
                "actual_ok": actual_ok,
                "returncode": command_result["returncode"],
                "timed_out": command_result["timed_out"],
                "timeout_seconds": timeout_seconds,
            }
        )
        if result["passed"] is False:
            result["diagnostics"] = failure_diagnostics(command_result)
        return result
    if case_type == "mcp":
        actual = set(mcp_tools())
        expected = set(case.get("expect_tools", []))
        result.update({"passed": expected <= actual, "missing_tools": sorted(expected - actual)})
        return result
    result.update({"passed": False, "error": "unknown case type"})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Agent OS evals")
    parser.add_argument("--evals", default=str(DEFAULT_EVALS))
    args = parser.parse_args()
    spec = load_json(Path(args.evals), {})
    patterns = agentignore_patterns()
    results = [evaluate(case, patterns) for case in spec.get("cases", [])]
    passed = sum(1 for result in results if result.get("passed"))
    output = {
        "ok": passed == len(results),
        "version": spec.get("version"),
        "passed": passed,
        "total": len(results),
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    sys.exit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
