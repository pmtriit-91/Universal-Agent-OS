#!/usr/bin/env python3
"""Portable path validation shared by Agent OS release and transaction tools."""

from __future__ import annotations

import re
from pathlib import Path, PurePosixPath


WINDOWS_DRIVE = re.compile(r"^[A-Za-z]:($|[/\\])")


def portable_relative(value: str, *, canonical: bool = False) -> str:
    """Return a normalized repository-relative path or reject it on every OS."""
    if not isinstance(value, str) or not value or "\x00" in value:
        raise ValueError("path is empty or contains NUL")
    if value.startswith(("/", "\\", "~")) or WINDOWS_DRIVE.match(value):
        raise ValueError(f"absolute or home-relative path is forbidden: {value}")
    normalized = value.replace("\\", "/")
    if canonical and normalized != value:
        raise ValueError(f"path must use canonical forward slashes: {value}")
    raw_parts = normalized.split("/")
    if any(part in {"", ".", ".."} for part in raw_parts):
        raise ValueError(f"unsafe relative path: {value}")
    candidate = PurePosixPath(normalized)
    if not candidate.parts:
        raise ValueError(f"unsafe relative path: {value}")
    return candidate.as_posix()


def safe_join(root: Path, value: str, *, canonical: bool = False) -> Path:
    """Join a portable relative path while defending against symlink-parent escape."""
    relative = portable_relative(value, canonical=canonical)
    resolved_root = root.resolve()
    destination = root.joinpath(*PurePosixPath(relative).parts)
    resolved_parent = destination.parent.resolve()
    if resolved_parent != resolved_root and resolved_root not in resolved_parent.parents:
        raise ValueError(f"path escapes root: {value}")
    return destination
