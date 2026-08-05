#!/usr/bin/env python3
"""Twelve focused checks for the Git/worktree file-growth ratchet."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from agent_os_capacity import check_growth

TOOL = Path(__file__).with_name("agent_os_capacity.py")


def git(root: Path, *arguments: str) -> str:
    command = ["git", *arguments]
    return subprocess.check_output(command, cwd=root, text=True, timeout=10).strip()


def write(root: Path, relative: str, content: bytes) -> None:
    target = root / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(content)


def main() -> None:
    cases: list[dict[str, Any]] = []

    def check(identifier: str, passed: bool) -> None:
        cases.append({"id": identifier, "passed": bool(passed)})

    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        git(root, "init", "-q")
        git(root, "config", "user.name", "Agent OS Test")
        git(root, "config", "user.email", "agent-os@example.invalid")
        baseline = {
            ".agents/_tools/existing.py": b"x\n",
            ".agents/_tools/group/caller.py": b"x\n",
            ".agents/_tools/tooling_topology/topology.json": (
                json.dumps(
                    {
                        "direct_root_exceptions": [
                            {
                                "name": "approved.py",
                                "owner": "fixture-owner",
                                "role": "stable-public-entrypoint",
                                "caller_path": "group/caller.py",
                            }
                        ]
                    }
                )
                + "\n"
            ).encode(),
            "src/large.py": b"x\n" * 1001,
            "src/small.py": b"x\n",
            "docs/status.md": b"x\n",
            "data/state.bin": b"12",
            "build/projection.json": b"{}\n",
        }

        def restore() -> None:
            (root / "extra.txt").unlink(missing_ok=True)
            (root / ".agents/_tools/new.py").unlink(missing_ok=True)
            (root / ".agents/_tools/approved.py").unlink(missing_ok=True)
            (root / ".agents/_tools/group/new.py").unlink(missing_ok=True)
            for relative, content in baseline.items():
                target = root / relative
                if target.is_dir():
                    shutil.rmtree(target)
                write(root, relative, content)

        restore()
        git(root, "add", ".")
        git(root, "commit", "-qm", "baseline")
        envelope = {
            "schema_version": 1,
            "base_commit": git(root, "rev-parse", "HEAD"),
            "budgets": {
                "oversized_source_test_lines": 1000,
                "source_test_growth_lines": 2,
                "documentation_growth_lines": 2,
                "data_growth_bytes": 2,
                "max_file_bytes": 200000,
            },
            "paths": [
                {"path": "src/large.py", "artifact_class": "source-test"},
                {"path": "src/small.py", "artifact_class": "source-test"},
                {"path": "docs/status.md", "artifact_class": "documentation"},
                {"path": "data/state.bin", "artifact_class": "data"},
                {"path": "build/projection.json", "artifact_class": "generated"},
            ],
        }
        result = check_growth(root, envelope)
        check(
            "clean-baseline-is-admitted", result["ok"] and len(result["generated"]) == 1
        )
        input_path = root / ".git" / "growth-envelope.json"
        input_path.write_text(json.dumps(envelope), encoding="utf-8")
        cli = subprocess.run(
            [
                sys.executable,
                str(TOOL),
                "check-growth",
                "--input",
                str(input_path),
                "--root",
                str(root),
            ],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        check(
            "cli-admits-clean-baseline",
            cli.returncode == 0 and json.loads(cli.stdout)["state"] == "ADMITTED",
        )

        write(root, "src/small.py", baseline["src/small.py"] + b"x\n")
        write(root, "docs/status.md", baseline["docs/status.md"] + b"x\n")
        write(root, "data/state.bin", baseline["data/state.bin"] + b"3")
        write(root, "build/projection.json", b"x" * 1000)
        result = check_growth(root, envelope)
        check(
            "bounded-class-growth-is-admitted",
            result["ok"] and result["generated"][0]["current_bytes"] == 1000,
        )
        restore()

        write(root, "src/large.py", baseline["src/large.py"] + b"x\n")
        result = check_growth(root, envelope)
        check(
            "oversized-growth-stops-with-path",
            result["reason_codes"] == ["CAPACITY_OVERSIZED_SOURCE_TEST_GROWTH"]
            and result["offending_paths"] == ["src/large.py"],
        )
        restore()

        failures = []
        for relative, extra in (
            ("src/small.py", b"x\n" * 3),
            ("docs/status.md", b"x\n" * 3),
            ("data/state.bin", b"123"),
        ):
            write(root, relative, baseline[relative] + extra)
            failures.extend(check_growth(root, envelope)["reason_codes"])
            restore()
        check("all-class-budgets-fail-closed", len(set(failures)) == 3)

        write(root, "extra.txt", b"x\n")
        result = check_growth(root, envelope)
        check(
            "undeclared-change-stops-with-path",
            result["offending_paths"] == ["extra.txt"],
        )
        restore()

        (root / "data/state.bin").unlink()
        (root / "data/state.bin").mkdir()
        invalid = check_growth(root, {"schema_version": 1})
        nonregular = check_growth(root, envelope)
        check(
            "invalid-envelope-and-nonregular-path-block",
            invalid["reason_codes"] == ["CAPACITY_ENVELOPE_INVALID"]
            and nonregular["reason_codes"] == ["CAPACITY_PATH_NOT_REGULAR"],
        )
        restore()

        invalid_base = {**envelope, "base_commit": "not-a-commit"}
        result = check_growth(root, invalid_base)
        check(
            "invalid-base-is-blocked",
            result["reason_codes"] == ["CAPACITY_BASE_COMMIT_INVALID"],
        )

        write(root, "data/state.bin", b"x" * 200001)
        result = check_growth(root, envelope)
        check(
            "byte-bound-is-enforced",
            result["reason_codes"] == ["CAPACITY_FILE_BYTE_LIMIT_EXCEEDED"]
            and result["offending_paths"] == ["data/state.bin"],
        )
        restore()

        tools_envelope = {
            **envelope,
            "paths": [
                {
                    "path": ".agents/_tools/existing.py",
                    "artifact_class": "source-test",
                }
            ],
        }
        write(
            root,
            ".agents/_tools/existing.py",
            baseline[".agents/_tools/existing.py"] + b"x\n",
        )
        result = check_growth(root, tools_envelope)
        check(
            "existing-tools-root-file-change-is-admitted",
            result["ok"] and result["root_cardinality"]["state"] == "ADMITTED",
        )
        restore()

        write(root, ".agents/_tools/approved.py", b"x\n")
        approved_envelope = {
            **tools_envelope,
            "paths": [
                *tools_envelope["paths"],
                {
                    "path": ".agents/_tools/approved.py",
                    "artifact_class": "source-test",
                },
            ],
        }
        admitted = check_growth(root, approved_envelope)
        tight_envelope = {
            **approved_envelope,
            "budgets": {
                **approved_envelope["budgets"],
                "source_test_growth_lines": 0,
            },
        }
        budget_blocked = check_growth(root, tight_envelope)
        check(
            "base-approved-root-entrypoint-keeps-capacity-guards",
            admitted["ok"]
            and admitted["root_cardinality"]["approved_direct_files"]
            == ["approved.py"]
            and budget_blocked["reason_codes"]
            == ["CAPACITY_SOURCE_TEST_GROWTH_BUDGET_EXCEEDED"],
        )
        restore()

        write(root, ".agents/_tools/new.py", b"x\n")
        direct_envelope = {
            **tools_envelope,
            "paths": [
                *tools_envelope["paths"],
                {
                    "path": ".agents/_tools/new.py",
                    "artifact_class": "source-test",
                },
            ],
        }
        result = check_growth(root, direct_envelope)
        check(
            "direct-tools-file-addition-stops-with-root-reasons",
            result["state"] == "STOP_AND_SPLIT"
            and result["reason_codes"]
            == ["ROOT_DIRECT_FILE_ADDED", "ROOT_DIRECT_FILE_CARDINALITY_GROWTH"]
            and result["offending_paths"] == [".agents/_tools/new.py"],
        )

    done = sum(1 for item in cases if item["passed"])
    total = len(cases)
    output = {"ok": done == total, "passed": done, "total": total, "results": cases}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
