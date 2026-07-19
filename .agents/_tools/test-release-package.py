#!/usr/bin/env python3
"""Verify that release packaging is complete and ownership-pure."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent


def run(command: list[str], cwd: Path) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, timeout=60, check=False, env=env)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="agent-os-package-") as temporary:
        destination = Path(temporary) / "release"
        packaged = run(
            [
                sys.executable,
                ".agents/_tools/package-release.py",
                "--destination",
                str(destination),
                "--confirm",
            ],
            PROJECT_ROOT,
        )
        try:
            package_result = json.loads(packaged.stdout)
        except json.JSONDecodeError:
            package_result = {}
        verified = run(
            [sys.executable, ".agents/_tools/agent_os_lifecycle.py", "verify-core"],
            destination,
        )
        try:
            verify_result = json.loads(verified.stdout)
        except json.JSONDecodeError:
            verify_result = {}
        forbidden = [
            destination / ".agents" / "project",
            destination / ".agents" / "skills" / "project-memory",
            destination / ".agents" / "skills" / "project-local",
            destination / ".agents" / "_runtime",
        ]
        passed = bool(
            packaged.returncode == 0
            and package_result.get("ok") is True
            and package_result.get("application_scopes_included") is False
            and verified.returncode == 0
            and verify_result.get("ok") is True
            and (destination / "AGENTS.md").is_file()
            and not any(path.exists() for path in forbidden)
        )
        output = {
            "ok": passed,
            "passed": 1 if passed else 0,
            "total": 1,
            "results": [{"id": "manifest-only-release-package", "passed": passed}],
        }
        print(json.dumps(output, ensure_ascii=False, indent=2))
        raise SystemExit(0 if passed else 2)


if __name__ == "__main__":
    main()
