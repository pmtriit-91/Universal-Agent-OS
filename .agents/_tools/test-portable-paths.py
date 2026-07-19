#!/usr/bin/env python3
"""Cross-platform path safety checks independent of the host operating system."""

from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from agent_os_paths import portable_relative, safe_join


def accepted(value: str, expected: str, canonical: bool = False) -> bool:
    try:
        return portable_relative(value, canonical=canonical) == expected
    except ValueError:
        return False


def rejected(value: str, canonical: bool = False) -> bool:
    try:
        portable_relative(value, canonical=canonical)
    except ValueError:
        return True
    return False


def main() -> None:
    results: list[dict[str, object]] = []
    results.append({"id": "posix-relative", "passed": accepted("core/contracts/policy.json", "core/contracts/policy.json", True)})
    results.append({"id": "windows-separators-normalized-for-input", "passed": accepted("docs\\guide.md", "docs/guide.md")})
    results.append({"id": "manifest-backslashes-rejected", "passed": rejected("core\\policy.json", True)})
    blocked = [
        "../escape",
        "a/../../escape",
        "/absolute/path",
        "~/home/path",
        "C:\\Windows\\system32",
        "D:/secrets.txt",
        "\\\\server\\share\\file",
        "./ambiguous",
        "a/./ambiguous",
        "bad\x00path",
    ]
    results.append({"id": "cross-platform-absolute-and-traversal-blocked", "passed": all(rejected(item) for item in blocked)})
    with tempfile.TemporaryDirectory(prefix="agent-os-portable-path-") as temporary:
        root = Path(temporary)
        inside = safe_join(root, "nested/file.txt")
        inside.parent.mkdir(parents=True)
        inside.write_text("fixture\n", encoding="utf-8")
        results.append({"id": "safe-join-contained", "passed": inside.resolve().is_relative_to(root.resolve())})
    passed = sum(1 for result in results if result["passed"])
    output = {"ok": passed == len(results), "passed": passed, "total": len(results), "results": results}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
