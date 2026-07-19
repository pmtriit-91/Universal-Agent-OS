#!/usr/bin/env python3
"""Unified dependency-free CLI over Agent OS domain and transaction services."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any

from agent_os_domain import overview, research_snapshot, settings_snapshot, skill_show, skills_list, simulate
from agent_os_lifecycle import doctor
from agent_os_transactions import TransactionService

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent


def run_json(arguments: list[str]) -> dict[str, Any]:
    result = subprocess.run([sys.executable, *arguments], cwd=PROJECT_ROOT, capture_output=True, text=True, timeout=120, check=False)
    try:
        return json.loads(result.stdout)
    except json.JSONDecodeError:
        return {"ok": False, "error": {"code": "INVALID_TOOL_OUTPUT", "message": result.stderr[-2000:]}}


def main() -> None:
    parser = argparse.ArgumentParser(prog="agent-os", description="Universal Agent OS command line")
    top = parser.add_subparsers(dest="area", required=True)
    top.add_parser("doctor")

    skills = top.add_parser("skills").add_subparsers(dest="action", required=True)
    skills.add_parser("list")
    for action in ("show", "explain"):
        command = skills.add_parser(action)
        command.add_argument("capability")
    simulation = skills.add_parser("simulate")
    simulation.add_argument("prompt")

    research = top.add_parser("research").add_subparsers(dest="action", required=True)
    research.add_parser("status")
    discover = research.add_parser("discover")
    discover.add_argument("--connector", choices=["github", "notebooklm", "local", "mcp-skill-index"], required=True)
    discover.add_argument("--source", required=True)
    discover.add_argument("--candidate-id", required=True)
    discover.add_argument("--repository", required=True)
    discover.add_argument("--commit", default="")
    discover.add_argument("--license", default="")
    discover.add_argument("--positive", action="append", default=[])
    discover.add_argument("--negative", action="append", default=[])
    compare = research.add_parser("compare")
    compare.add_argument("candidate_file")

    update = top.add_parser("update").add_subparsers(dest="action", required=True)
    plan_update = update.add_parser("plan")
    plan_update.add_argument("source")
    apply_update = update.add_parser("apply")
    apply_update.add_argument("source")
    apply_update.add_argument("--plan", required=True)
    apply_update.add_argument("--confirm", action="store_true")
    rollback = update.add_parser("rollback")
    rollback.add_argument("--transaction", required=True)
    rollback.add_argument("--confirm", action="store_true")

    settings = top.add_parser("settings").add_subparsers(dest="action", required=True)
    settings.add_parser("show")
    serve = settings.add_parser("serve")
    serve.add_argument("--port", type=int, default=0)
    serve.add_argument("--session-seconds", type=int, default=1800)
    plan_settings = settings.add_parser("plan")
    plan_settings.add_argument("input")
    apply_settings = settings.add_parser("apply")
    apply_settings.add_argument("--plan", required=True)
    apply_settings.add_argument("--confirm", action="store_true")

    args = parser.parse_args()
    if args.area == "doctor":
        result = doctor()
    elif args.area == "skills" and args.action == "list":
        result = skills_list()
    elif args.area == "skills" and args.action in {"show", "explain"}:
        result = skill_show(args.capability)
    elif args.area == "skills" and args.action == "simulate":
        result = simulate(args.prompt)
    elif args.area == "research" and args.action == "status":
        result = research_snapshot()
    elif args.area == "research" and args.action == "discover":
        command = [
            ".agents/_tools/agent_os_research.py", "discover", "--connector", args.connector,
            "--source", args.source, "--candidate-id", args.candidate_id, "--repository", args.repository,
        ]
        if args.commit:
            command.extend(["--commit", args.commit])
        if args.license:
            command.extend(["--license", args.license])
        for prompt in args.positive:
            command.extend(["--positive", prompt])
        for prompt in args.negative:
            command.extend(["--negative", prompt])
        result = run_json(command)
    elif args.area == "research" and args.action == "compare":
        result = run_json([".agents/_tools/agent_os_research.py", "compare", "--candidate-file", args.candidate_file])
    elif args.area == "update":
        command = [".agents/_tools/agent_os_lifecycle.py"]
        if args.action == "plan":
            command.extend(["plan-update", "--source", args.source])
        elif args.action == "apply":
            command.extend(["apply-update", "--source", args.source, "--plan-id", args.plan])
            if args.confirm:
                command.append("--confirm")
        else:
            command.extend(["rollback-update", "--transaction-id", args.transaction])
            if args.confirm:
                command.append("--confirm")
        result = run_json(command)
    elif args.area == "settings" and args.action == "show":
        result = settings_snapshot()
    elif args.area == "settings" and args.action == "serve":
        os.execv(sys.executable, [sys.executable, str(ROOT / "_tools" / "agent_os_control_center.py"), "--port", str(args.port), "--session-seconds", str(args.session_seconds)])
    elif args.area == "settings" and args.action == "plan":
        try:
            desired = json.loads(Path(args.input).expanduser().read_text(encoding="utf-8"))
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            result = {"ok": False, "error": {"code": "SETTINGS_INPUT_INVALID", "message": str(exc)}}
        else:
            result = TransactionService().plan_settings(desired)
    elif args.area == "settings" and args.action == "apply":
        result = TransactionService().apply_settings(args.plan, args.confirm)
    else:
        result = {"ok": False, "error": {"code": "COMMAND_NOT_IMPLEMENTED"}}

    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
