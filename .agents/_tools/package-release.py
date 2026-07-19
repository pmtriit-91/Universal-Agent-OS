#!/usr/bin/env python3
"""Package only manifest-owned Agent OS bytes and the thin root bridge."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

from agent_os_lifecycle import verify_core

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "_manifest" / "base-release-manifest.json"
BRIDGE_TEMPLATE = ROOT / "project-template" / "AGENTS.md"


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return None


def safe_path(root: Path, relative: str) -> Path:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts or not candidate.parts:
        raise ValueError(f"unsafe manifest path: {relative}")
    path = root.joinpath(*candidate.parts)
    resolved_root = root.resolve()
    resolved_parent = path.parent.resolve()
    if resolved_parent != resolved_root and resolved_root not in resolved_parent.parents:
        raise ValueError(f"manifest path escapes package root: {relative}")
    return path


def copy_entry(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    if source.is_symlink():
        os.symlink(os.readlink(source), destination)
    elif source.is_file():
        shutil.copy2(source, destination)
    else:
        raise ValueError(f"release entry is missing: {source}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Package Universal Agent OS release bytes")
    parser.add_argument("--destination", required=True)
    parser.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    if not args.confirm:
        print(json.dumps({"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}, indent=2))
        raise SystemExit(2)

    verification = verify_core()
    if not verification.get("ok"):
        print(
            json.dumps(
                {"ok": False, "reason_codes": ["CORE_VERIFICATION_FAILED"], "verification": verification},
                ensure_ascii=False,
                indent=2,
            )
        )
        raise SystemExit(2)

    destination = Path(args.destination).expanduser().resolve()
    if destination.exists() and any(destination.iterdir()):
        print(json.dumps({"ok": False, "reason_codes": ["DESTINATION_NOT_EMPTY"]}, indent=2))
        raise SystemExit(2)
    destination.mkdir(parents=True, exist_ok=True)

    manifest = load_json(MANIFEST)
    entries = manifest.get("entries") if isinstance(manifest, dict) else None
    if not isinstance(entries, list):
        print(json.dumps({"ok": False, "reason_codes": ["MANIFEST_INVALID"]}, indent=2))
        raise SystemExit(2)

    release_root = destination / ".agents"
    copied = 0
    try:
        for entry in entries:
            relative = entry.get("path") if isinstance(entry, dict) else None
            if not isinstance(relative, str):
                raise ValueError("manifest entry path is invalid")
            copy_entry(safe_path(ROOT, relative), safe_path(release_root, relative))
            copied += 1
        copy_entry(MANIFEST, release_root / "_manifest" / "base-release-manifest.json")
        copy_entry(BRIDGE_TEMPLATE, destination / "AGENTS.md")
    except Exception as exc:
        print(json.dumps({"ok": False, "reason_codes": ["PACKAGE_FAILED"], "error": str(exc)}, indent=2))
        raise SystemExit(2)

    output = {
        "ok": True,
        "destination": str(destination),
        "release_id": manifest.get("release_id"),
        "manifest_entries": len(entries),
        "copied_entries": copied,
        "root_bridge": "AGENTS.md",
        "application_scopes_included": False,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
