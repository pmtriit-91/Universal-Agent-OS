#!/usr/bin/env python3
"""Canonical dependency-free lifecycle engine for Universal Agent OS."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from agent_os_paths import portable_relative, safe_join
from agent_os_genesis import doctor as genesis_doctor
from agent_os_genesis_transactions import GenesisService

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
VERSION = "9.1.0"
POLICY_PATH = ROOT / "core" / "contracts" / "ownership-policy.json"
MANIFEST_PATH = ROOT / "_manifest" / "base-release-manifest.json"
BINDING_PATH = ROOT / "project" / "project-binding.json"
FINGERPRINT_PATH = ROOT / "project" / "adapter-fingerprint.json"
PROJECT_MEMORY_PATH = ROOT / "skills" / "project-memory" / "SKILL.md"
VENDOR_LOCK_PATH = ROOT / "vendor" / "vendor-lock.json"
ROOT_BRIDGE_PATH = PROJECT_ROOT / "AGENTS.md"
UPDATE_RUNTIME_ROOT = ROOT / "_runtime" / "updates"
PROTECTED_APPLICATION_SCOPES = (
    "project/**",
    "skills/project-memory/**",
    "skills/project-local/**",
)
FORBIDDEN_UPDATE_SCOPES = (
    *PROTECTED_APPLICATION_SCOPES,
    "_runtime/**",
    "_telemetry/*.jsonl",
    "**/__pycache__/**",
    "**/*.pyc",
    "**/.DS_Store",
)

SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
FULL_COMMIT = re.compile(r"^[a-f0-9]{40}$")
FULL_SHA256 = re.compile(r"^[a-f0-9]{64}$")
ALLOWED_RUNNERS = {
    "npm-script",
    "pnpm-script",
    "yarn-script",
    "bun-script",
    "make-target",
    "task-target",
}
TEXT_SUFFIXES = {
    "",
    ".css",
    ".html",
    ".js",
    ".json",
    ".jsx",
    ".md",
    ".mjs",
    ".py",
    ".sh",
    ".toml",
    ".ts",
    ".tsx",
    ".txt",
    ".yaml",
    ".yml",
}


def load_json(path: Path, default: Any = None) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return default


def dump(data: Any) -> None:
    print(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=False))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def canonical_sha256(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return sha256_bytes(payload.encode("utf-8"))


def normalized_binding_sections(binding: dict[str, Any]) -> dict[str, Any]:
    repository = binding.get("repository", {}) if isinstance(binding.get("repository"), dict) else {}
    workspaces = binding.get("workspaces", []) if isinstance(binding.get("workspaces"), list) else []
    commands = binding.get("commands", []) if isinstance(binding.get("commands"), list) else []
    context_entrypoints = (
        binding.get("context_entrypoints", [])
        if isinstance(binding.get("context_entrypoints"), list)
        else []
    )
    normalized_workspaces = []
    for workspace in workspaces:
        if not isinstance(workspace, dict):
            normalized_workspaces.append(workspace)
            continue
        normalized_workspaces.append(
            {
                "id": workspace.get("id"),
                "path": workspace.get("path"),
                "root_markers": sorted(workspace.get("root_markers", []), key=str),
            }
        )
    normalized_commands = [command for command in commands]
    normalized_workspaces.sort(key=lambda item: str(item.get("id", "")) if isinstance(item, dict) else "")
    normalized_commands.sort(key=lambda item: str(item.get("id", "")) if isinstance(item, dict) else "")
    return {
        "project_identity": {
            "project_id": binding.get("project_id"),
            "repository": {
                "kind": repository.get("kind"),
                "root_markers": sorted(repository.get("root_markers", []), key=str),
                "remote_aliases": sorted(repository.get("remote_aliases", []), key=str),
            },
            "workspaces": normalized_workspaces,
        },
        "commands": normalized_commands,
        "context_entrypoints": sorted(context_entrypoints, key=str),
    }


def expected_adapter_digests(binding: dict[str, Any]) -> dict[str, str]:
    sections = normalized_binding_sections(binding)
    return {name: canonical_sha256(value) for name, value in sections.items()}


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def git_output(*args: str) -> str | None:
    try:
        process = subprocess.run(
            ["git", *args],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if process.returncode != 0:
        return None
    return process.stdout.strip()


def ownership_policy(root: Path = ROOT) -> dict[str, Any]:
    policy = load_json(root / "core" / "contracts" / "ownership-policy.json", {})
    if not isinstance(policy, dict):
        return {}
    return policy


def matches_scope(relative: str, scope: str) -> bool:
    if scope.endswith("/**"):
        prefix = scope[:-3].rstrip("/")
        return relative == prefix or relative.startswith(prefix + "/")
    return fnmatch.fnmatch(relative, scope)


def classify(relative: str, policy: dict[str, Any]) -> str:
    if relative == policy.get("manifest_self"):
        return "manifest"
    for scope in policy.get("application_owned_scopes", []):
        if matches_scope(relative, scope):
            return "application"
    for scope in policy.get("runtime_scopes", []):
        if matches_scope(relative, scope):
            return "runtime"
    top = relative.split("/", 1)[0]
    if top in set(policy.get("release_owned_roots", [])):
        return "release"
    return "unclassified"


def symlink_within_release(path: Path, root: Path) -> bool:
    try:
        resolved = path.resolve(strict=False)
        return resolved == root.resolve() or root.resolve() in resolved.parents
    except OSError:
        return False


def collect_release_entries(root: Path = ROOT) -> tuple[dict[str, dict[str, Any]], list[str]]:
    policy = ownership_policy(root)
    entries: dict[str, dict[str, Any]] = {}
    unclassified: list[str] = []
    if not policy:
        return entries, ["OWNERSHIP_POLICY_UNREADABLE"]

    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        relative = path.relative_to(root).as_posix()
        owner = classify(relative, policy)
        if owner == "unclassified" and (path.is_file() or path.is_symlink()):
            unclassified.append(relative)
            continue
        if owner != "release":
            continue
        if path.is_symlink():
            target = os.readlink(path)
            entries[relative] = {
                "path": relative,
                "type": "symlink",
                "sha256": sha256_bytes(target.encode("utf-8")),
                "target": target,
                "target_within_release": symlink_within_release(path, root),
            }
        elif path.is_file():
            entries[relative] = {
                "path": relative,
                "type": "file",
                "sha256": sha256_file(path),
            }
    return entries, sorted(unclassified)


def collect_release_entries_at_commit(
    commit: str,
    root: Path = ROOT,
) -> tuple[dict[str, dict[str, Any]], list[str]]:
    """Read release-owned bytes from an exact Git commit without checking it out."""
    policy = ownership_policy(root)
    if not policy:
        raise ValueError("OWNERSHIP_POLICY_UNREADABLE")
    try:
        root_prefix = root.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
        tree_process = subprocess.run(
            ["git", "ls-tree", "-rz", "--full-tree", commit, "--", root_prefix],
            cwd=PROJECT_ROOT,
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        raise ValueError("SOURCE_COMMIT_TREE_UNAVAILABLE") from exc
    if tree_process.returncode != 0:
        raise ValueError("SOURCE_COMMIT_TREE_UNAVAILABLE")

    entries: dict[str, dict[str, Any]] = {}
    unclassified: list[str] = []
    blob_candidates: list[tuple[str, str, str]] = []
    tree_prefix = root_prefix.rstrip("/") + "/"
    try:
        for record in tree_process.stdout.split(b"\0"):
            if not record:
                continue
            metadata, raw_path = record.split(b"\t", 1)
            mode, object_type, object_id = metadata.decode("ascii").split()
            path = raw_path.decode("utf-8")
            if not path.startswith(tree_prefix):
                continue
            relative = path[len(tree_prefix) :]
            owner = classify(relative, policy)
            if owner == "unclassified":
                unclassified.append(relative)
                continue
            if owner != "release":
                continue
            if object_type != "blob" or not (mode.startswith("100") or mode == "120000"):
                raise ValueError("SOURCE_COMMIT_ENTRY_UNSUPPORTED")
            blob_candidates.append((relative, mode, object_id))
    except (UnicodeDecodeError, ValueError) as exc:
        if isinstance(exc, ValueError) and str(exc).startswith("SOURCE_COMMIT_"):
            raise
        raise ValueError("SOURCE_COMMIT_TREE_UNREADABLE") from exc

    try:
        blob_process = subprocess.run(
            ["git", "cat-file", "--batch"],
            cwd=PROJECT_ROOT,
            input="".join(f"{object_id}\n" for _, _, object_id in blob_candidates).encode(
                "ascii"
            ),
            capture_output=True,
            timeout=30,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise ValueError("SOURCE_COMMIT_BLOB_UNAVAILABLE") from exc
    if blob_process.returncode != 0:
        raise ValueError("SOURCE_COMMIT_BLOB_UNAVAILABLE")

    cursor = 0
    try:
        for relative, mode, expected_object_id in blob_candidates:
            header_end = blob_process.stdout.index(b"\n", cursor)
            header = blob_process.stdout[cursor:header_end].decode("ascii").split()
            cursor = header_end + 1
            if (
                len(header) != 3
                or header[0] != expected_object_id
                or header[1] != "blob"
            ):
                raise ValueError("SOURCE_COMMIT_BLOB_UNREADABLE")
            size = int(header[2])
            content = blob_process.stdout[cursor : cursor + size]
            cursor += size
            if len(content) != size or blob_process.stdout[cursor : cursor + 1] != b"\n":
                raise ValueError("SOURCE_COMMIT_BLOB_UNREADABLE")
            cursor += 1
            if mode == "120000":
                target = content.decode("utf-8")
                entries[relative] = {
                    "path": relative,
                    "type": "symlink",
                    "sha256": sha256_bytes(content),
                    "target": target,
                }
            else:
                entries[relative] = {
                    "path": relative,
                    "type": "file",
                    "sha256": sha256_bytes(content),
                }
    except (UnicodeDecodeError, ValueError) as exc:
        if isinstance(exc, ValueError) and str(exc).startswith("SOURCE_COMMIT_"):
            raise
        raise ValueError("SOURCE_COMMIT_BLOB_UNREADABLE") from exc
    return entries, sorted(unclassified)


def configured_remote_urls() -> list[str]:
    remote_output = git_output("remote")
    if remote_output is None:
        return []
    urls: set[str] = set()
    for remote in remote_output.splitlines():
        name = remote.strip()
        if not name:
            continue
        for arguments in (
            ("remote", "get-url", "--all", name),
            ("remote", "get-url", "--push", "--all", name),
        ):
            output = git_output(*arguments)
            if output:
                urls.update(line.strip() for line in output.splitlines() if line.strip())
    return sorted(urls)


def verified_release_provenance(
    source_locator: str,
    source_commit: str,
    current_entries: dict[str, dict[str, Any]],
) -> dict[str, Any]:
    """Prove that verified-release provenance names the exact local Git snapshot."""
    reasons: list[str] = []
    repository_head = git_output("rev-parse", "--verify", "HEAD^{commit}")
    resolved_commit = git_output("rev-parse", "--verify", f"{source_commit}^{{commit}}")
    remotes = configured_remote_urls()

    if repository_head is None or FULL_COMMIT.fullmatch(repository_head) is None:
        reasons.append("REPOSITORY_HEAD_UNAVAILABLE")
    if resolved_commit is None or resolved_commit != source_commit:
        reasons.append("SOURCE_COMMIT_NOT_FOUND")
    elif repository_head is not None and source_commit != repository_head:
        reasons.append("SOURCE_COMMIT_NOT_HEAD")
    if source_locator not in remotes:
        reasons.append("SOURCE_LOCATOR_NOT_CONFIGURED_REMOTE")

    missing: list[str] = []
    extra: list[str] = []
    changed: list[str] = []
    committed_unclassified: list[str] = []
    if not reasons:
        try:
            committed_entries, committed_unclassified = collect_release_entries_at_commit(
                source_commit
            )
        except ValueError as exc:
            reasons.append(str(exc))
        else:
            missing = sorted(set(committed_entries) - set(current_entries))
            extra = sorted(set(current_entries) - set(committed_entries))
            changed = sorted(
                path
                for path in set(committed_entries) & set(current_entries)
                if committed_entries[path].get("type") != current_entries[path].get("type")
                or committed_entries[path].get("sha256") != current_entries[path].get("sha256")
                or committed_entries[path].get("target") != current_entries[path].get("target")
            )
            if committed_unclassified:
                reasons.append("SOURCE_COMMIT_UNCLASSIFIED_STABLE_PATH")
            if missing or extra or changed:
                reasons.append("RELEASE_TREE_NOT_EXACT_HEAD")

    return {
        "ok": not reasons,
        "repository_head": repository_head,
        "configured_remote_count": len(remotes),
        "missing": missing,
        "extra": extra,
        "changed": changed,
        "committed_unclassified": committed_unclassified,
        "reason_codes": list(dict.fromkeys(reasons)),
    }


def manifest_entries(manifest: dict[str, Any]) -> tuple[dict[str, dict[str, Any]], list[str]]:
    errors: list[str] = []
    raw_entries = manifest.get("entries")
    if not isinstance(raw_entries, list):
        return {}, ["MANIFEST_ENTRIES_INVALID"]
    parsed: dict[str, dict[str, Any]] = {}
    for index, entry in enumerate(raw_entries):
        if not isinstance(entry, dict):
            errors.append(f"MANIFEST_ENTRY_INVALID:{index}")
            continue
        path = entry.get("path")
        digest = entry.get("sha256")
        entry_type = entry.get("type")
        try:
            normalized = portable_relative(path, canonical=True)
        except (TypeError, ValueError):
            normalized = None
        if not isinstance(path, str) or normalized != path or path in parsed:
            errors.append(f"MANIFEST_ENTRY_PATH_INVALID:{index}")
            continue
        if entry_type not in {"file", "symlink"} or not isinstance(digest, str) or not FULL_SHA256.fullmatch(digest):
            errors.append(f"MANIFEST_ENTRY_METADATA_INVALID:{path}")
            continue
        parsed[path] = entry
    return parsed, errors


def verify_release_tree(root: Path) -> dict[str, Any]:
    try:
        release_root = root.expanduser().resolve(strict=True)
    except OSError:
        return {"ok": False, "reason_codes": ["SOURCE_RELEASE_MISSING"]}
    if not release_root.is_dir():
        return {"ok": False, "reason_codes": ["SOURCE_RELEASE_NOT_DIRECTORY"]}

    manifest_path = release_root / "_manifest" / "base-release-manifest.json"
    manifest = load_json(manifest_path, None)
    policy = ownership_policy(release_root)
    reasons: list[str] = []
    if not isinstance(manifest, dict):
        return {"ok": False, "reason_codes": ["SOURCE_MANIFEST_MISSING"]}
    if not policy:
        return {"ok": False, "reason_codes": ["SOURCE_OWNERSHIP_POLICY_MISSING"]}

    expected, schema_errors = manifest_entries(manifest)
    current, unclassified = collect_release_entries(release_root)
    missing = sorted(set(expected) - set(current))
    extra = sorted(set(current) - set(expected))
    changed = sorted(
        path
        for path in set(expected) & set(current)
        if expected[path].get("type") != current[path].get("type")
        or expected[path].get("sha256") != current[path].get("sha256")
        or expected[path].get("target") != current[path].get("target")
    )
    protected = sorted(
        path
        for path in expected
        if any(matches_scope(path, scope) for scope in FORBIDDEN_UPDATE_SCOPES)
    )
    unsafe_symlinks = sorted(
        path
        for path, entry in current.items()
        if entry.get("type") == "symlink" and entry.get("target_within_release") is not True
    )
    if manifest.get("schema_version") != 1 or manifest.get("hash_algorithm") != "sha256":
        reasons.append("SOURCE_MANIFEST_SCHEMA_INVALID")
    if not isinstance(manifest.get("agent_os_version"), str) or not manifest.get("agent_os_version"):
        reasons.append("SOURCE_VERSION_INVALID")
    if not isinstance(manifest.get("release_id"), str) or not manifest.get("release_id"):
        reasons.append("SOURCE_RELEASE_ID_INVALID")
    if schema_errors:
        reasons.append("SOURCE_MANIFEST_ENTRIES_INVALID")
    if unclassified:
        reasons.append("SOURCE_UNCLASSIFIED_STABLE_PATH")
    if missing or extra or changed:
        reasons.append("SOURCE_MANIFEST_MISMATCH")
    if protected:
        reasons.append("SOURCE_PROTECTED_SCOPE_DECLARED")
    if unsafe_symlinks:
        reasons.append("SOURCE_SYMLINK_OUTSIDE_RELEASE")

    provenance = manifest.get("provenance") if isinstance(manifest.get("provenance"), dict) else {}
    trusted_for_apply = (
        provenance.get("status") == "verified-release"
        and isinstance(provenance.get("source_locator"), str)
        and bool(provenance.get("source_locator"))
        and isinstance(provenance.get("source_commit"), str)
        and FULL_COMMIT.fullmatch(provenance.get("source_commit")) is not None
        and provenance.get("created_from_repository_head") == provenance.get("source_commit")
    )
    if provenance.get("status") == "verified-release" and not trusted_for_apply:
        reasons.append("SOURCE_PROVENANCE_INVALID")
    return {
        "ok": not reasons,
        "root": str(release_root),
        "agent_os_version": manifest.get("agent_os_version"),
        "release_id": manifest.get("release_id"),
        "provenance_status": provenance.get("status"),
        "trusted_for_apply": trusted_for_apply,
        "entries": len(expected),
        "missing": missing,
        "extra": extra,
        "changed": changed,
        "protected": protected,
        "unsafe_symlinks": unsafe_symlinks,
        "unclassified": unclassified,
        "schema_errors": schema_errors,
        "reason_codes": list(dict.fromkeys(reasons)),
        "manifest_entries": expected,
    }


def collect_application_entries(root: Path = ROOT) -> dict[str, dict[str, Any]]:
    entries: dict[str, dict[str, Any]] = {}
    for path in sorted(root.rglob("*"), key=lambda item: item.as_posix()):
        if not (path.is_file() or path.is_symlink()):
            continue
        relative = path.relative_to(root).as_posix()
        if not any(matches_scope(relative, scope) for scope in PROTECTED_APPLICATION_SCOPES):
            continue
        if path.is_symlink():
            target = os.readlink(path)
            entries[relative] = {
                "path": relative,
                "type": "symlink",
                "sha256": sha256_bytes(target.encode("utf-8")),
                "target": target,
            }
        else:
            entries[relative] = {
                "path": relative,
                "type": "file",
                "sha256": sha256_file(path),
            }
    return entries


def dirty_agent_paths() -> dict[str, list[str]]:
    try:
        process = subprocess.run(
            ["git", "status", "--porcelain=v1", "--untracked-files=all", "--", ".agents"],
            cwd=PROJECT_ROOT,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        output = process.stdout if process.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        output = ""
    policy = ownership_policy()
    grouped: dict[str, list[str]] = {"release": [], "application": [], "runtime": [], "unclassified": []}
    for line in output.splitlines():
        raw = line[3:] if len(line) >= 4 else line
        candidates = raw.split(" -> ") if " -> " in raw else [raw]
        for candidate in candidates:
            normalized = candidate.strip().strip('"').replace("\\", "/")
            if normalized.startswith(".agents/"):
                normalized = normalized[len(".agents/") :]
            owner = classify(normalized, policy)
            if owner == "manifest":
                owner = "release"
            grouped.setdefault(owner, []).append(normalized)
    return {name: sorted(set(paths)) for name, paths in grouped.items()}


def plan_update(args: argparse.Namespace) -> dict[str, Any]:
    source = verify_release_tree(Path(args.source))
    source_entries = source.pop("manifest_entries", {})
    if not source.get("ok"):
        return {
            "ok": False,
            "reason_codes": ["SOURCE_RELEASE_INVALID", *source.get("reason_codes", [])],
            "source": source,
            "writes_performed": False,
        }

    current_manifest = load_json(MANIFEST_PATH, None)
    if not isinstance(current_manifest, dict):
        return {
            "ok": False,
            "reason_codes": ["CURRENT_MANIFEST_MISSING"],
            "source": source,
            "writes_performed": False,
        }
    current_entries, schema_errors = manifest_entries(current_manifest)
    if schema_errors:
        return {
            "ok": False,
            "reason_codes": ["CURRENT_MANIFEST_SCHEMA_INVALID"],
            "schema_errors": schema_errors,
            "source": source,
            "writes_performed": False,
        }

    added = sorted(set(source_entries) - set(current_entries))
    removed = sorted(set(current_entries) - set(source_entries))
    modified = sorted(
        path
        for path in set(source_entries) & set(current_entries)
        if source_entries[path].get("type") != current_entries[path].get("type")
        or source_entries[path].get("sha256") != current_entries[path].get("sha256")
        or source_entries[path].get("target") != current_entries[path].get("target")
    )
    dirty = dirty_agent_paths()
    application_entries = collect_application_entries()
    blockers: list[str] = []
    if not source.get("trusted_for_apply"):
        blockers.append("SOURCE_PROVENANCE_UNVERIFIED")
    if dirty.get("release"):
        blockers.append("DIRTY_RELEASE_PATHS")
    if dirty.get("unclassified"):
        blockers.append("UNCLASSIFIED_DIRTY_PATHS")

    protected_inventory = canonical_sha256(
        [application_entries[path] for path in sorted(application_entries)]
    )
    source_manifest_path = Path(source["root"]) / "_manifest" / "base-release-manifest.json"
    plan_inputs = {
        "source_manifest_sha256": sha256_file(source_manifest_path),
        "target_manifest_sha256": sha256_file(MANIFEST_PATH),
        "target_git_head": git_output("rev-parse", "HEAD"),
        "release_diff": {"added": added, "modified": modified, "removed": removed},
        "protected_inventory_sha256": protected_inventory,
    }
    plan_id = canonical_sha256(plan_inputs)[:24]
    return {
        "ok": True,
        "mode": "read-only-plan",
        "plan_id": plan_id,
        "plan_inputs": plan_inputs,
        "ready_to_apply": not blockers,
        "apply_supported": True,
        "reason_codes": blockers,
        "source": source,
        "target": {
            "agent_os_version": current_manifest.get("agent_os_version"),
            "release_id": current_manifest.get("release_id"),
            "entries": len(current_entries),
        },
        "release_diff": {"added": added, "modified": modified, "removed": removed},
        "dirty_paths": dirty,
        "protected_application": {
            "scopes": list(PROTECTED_APPLICATION_SCOPES),
            "entries": len(application_entries),
            "inventory_sha256": protected_inventory,
        },
        "writes_performed": False,
    }


def update_relative_path(root: Path, relative: str) -> Path:
    return safe_join(root, relative, canonical=True)


def remove_update_path(path: Path) -> None:
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.is_dir():
        shutil.rmtree(path)


def copy_update_path(source: Path, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    remove_update_path(destination)
    if source.is_symlink():
        os.symlink(os.readlink(source), destination)
    elif source.is_file():
        shutil.copy2(source, destination)
    else:
        raise ValueError(f"source update entry is missing: {source}")


def atomic_json(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=path.parent,
        prefix=f".{path.name}.",
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(path)


def backup_update_paths(transaction_root: Path, paths: list[str]) -> list[dict[str, Any]]:
    index: list[dict[str, Any]] = []
    payload_root = transaction_root / "backup"
    for relative in paths:
        current = update_relative_path(ROOT, relative)
        existed = current.is_file() or current.is_symlink()
        record: dict[str, Any] = {"path": relative, "existed": existed}
        if existed:
            record["type"] = "symlink" if current.is_symlink() else "file"
            backup = update_relative_path(payload_root, relative)
            copy_update_path(current, backup)
            if current.is_symlink():
                record["sha256"] = sha256_bytes(os.readlink(current).encode("utf-8"))
                record["target"] = os.readlink(current)
            else:
                record["sha256"] = sha256_file(current)
        index.append(record)
    atomic_json(transaction_root / "backup-index.json", {"entries": index})
    return index


def restore_update_backup(transaction_root: Path, index: list[dict[str, Any]]) -> None:
    payload_root = transaction_root / "backup"
    for record in reversed(index):
        relative = str(record["path"])
        current = update_relative_path(ROOT, relative)
        remove_update_path(current)
        if record.get("existed"):
            backup = update_relative_path(payload_root, relative)
            copy_update_path(backup, current)


def current_entry_digest(relative: str) -> dict[str, Any] | None:
    path = update_relative_path(ROOT, relative)
    if path.is_symlink():
        target = os.readlink(path)
        return {
            "type": "symlink",
            "sha256": sha256_bytes(target.encode("utf-8")),
            "target": target,
        }
    if path.is_file():
        return {"type": "file", "sha256": sha256_file(path)}
    return None


def apply_update(args: argparse.Namespace) -> dict[str, Any]:
    if not args.confirm:
        return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"], "writes_performed": False}
    plan = plan_update(args)
    if not plan.get("ok") or not plan.get("ready_to_apply"):
        return {
            "ok": False,
            "reason_codes": ["UPDATE_PLAN_BLOCKED", *plan.get("reason_codes", [])],
            "plan": plan,
            "writes_performed": False,
        }
    if args.plan_id != plan.get("plan_id"):
        return {
            "ok": False,
            "reason_codes": ["UPDATE_PLAN_STALE"],
            "expected_plan_id": plan.get("plan_id"),
            "writes_performed": False,
        }

    source_root = Path(plan["source"]["root"])
    diff = plan["release_diff"]
    touched = sorted(
        set(diff["added"] + diff["modified"] + diff["removed"])
        | {"_manifest/base-release-manifest.json"}
    )
    transaction_id = sha256_bytes(os.urandom(32) + args.plan_id.encode("utf-8"))[:24]
    transaction_root = UPDATE_RUNTIME_ROOT / transaction_id
    try:
        transaction_root.mkdir(parents=True, exist_ok=False)
        backup_index = backup_update_paths(transaction_root, touched)
    except Exception as exc:
        return {
            "ok": False,
            "transaction_id": transaction_id,
            "reason_codes": ["UPDATE_BACKUP_FAILED"],
            "error": str(exc),
            "writes_performed": False,
        }
    protected_before = plan["protected_application"]["inventory_sha256"]
    receipt: dict[str, Any] = {
        "schema_version": 1,
        "transaction_id": transaction_id,
        "plan_id": args.plan_id,
        "status": "applying",
        "started_at": utc_now(),
        "source": {
            "root": str(source_root),
            "release_id": plan["source"].get("release_id"),
            "manifest_sha256": plan["plan_inputs"]["source_manifest_sha256"],
        },
        "target_before": plan["target"],
        "release_diff": diff,
        "protected_inventory_before": protected_before,
        "touched_paths": touched,
    }
    atomic_json(transaction_root / "receipt.json", receipt)

    operation_count = 0
    try:
        for relative in diff["removed"]:
            remove_update_path(update_relative_path(ROOT, relative))
            operation_count += 1
            if args.test_fail_after and os.environ.get("AGENT_OS_TEST_MODE") == "1" and operation_count >= args.test_fail_after:
                raise RuntimeError("injected update failure")
        for relative in diff["added"] + diff["modified"]:
            source_path = update_relative_path(source_root, relative)
            target_path = update_relative_path(ROOT, relative)
            copy_update_path(source_path, target_path)
            operation_count += 1
            if args.test_fail_after and os.environ.get("AGENT_OS_TEST_MODE") == "1" and operation_count >= args.test_fail_after:
                raise RuntimeError("injected update failure")

        copy_update_path(
            source_root / "_manifest" / "base-release-manifest.json",
            MANIFEST_PATH,
        )
        post_core = verify_core()
        application_after = collect_application_entries()
        protected_after = canonical_sha256(
            [application_after[path] for path in sorted(application_after)]
        )
        if not post_core.get("ok"):
            raise RuntimeError("post-apply Core verification failed")
        if protected_after != protected_before:
            raise RuntimeError("protected application inventory changed")

        expected_after = {
            relative: current_entry_digest(relative)
            for relative in touched
        }
        receipt.update(
            {
                "status": "applied",
                "completed_at": utc_now(),
                "protected_inventory_after": protected_after,
                "expected_after": expected_after,
                "post_verify_core": post_core,
            }
        )
        atomic_json(transaction_root / "receipt.json", receipt)
        return {
            "ok": True,
            "transaction_id": transaction_id,
            "plan_id": args.plan_id,
            "release_diff": diff,
            "protected_inventory_preserved": True,
            "post_verify_core": post_core,
            "writes_performed": True,
        }
    except Exception as exc:
        rollback_error: str | None = None
        try:
            restore_update_backup(transaction_root, backup_index)
        except Exception as restore_error:
            rollback_error = str(restore_error)
        rollback_core = verify_core()
        application_after = collect_application_entries()
        protected_after = canonical_sha256(
            [application_after[path] for path in sorted(application_after)]
        )
        receipt.update(
            {
                "status": "rollback_failed" if rollback_error else "rolled_back_after_failure",
                "completed_at": utc_now(),
                "error": str(exc),
                "rollback_error": rollback_error,
                "rollback_core": rollback_core,
                "protected_inventory_after": protected_after,
            }
        )
        atomic_json(transaction_root / "receipt.json", receipt)
        return {
            "ok": False,
            "transaction_id": transaction_id,
            "reason_codes": [
                "UPDATE_APPLY_FAILED",
                "UPDATE_ROLLBACK_FAILED" if rollback_error else "UPDATE_ROLLED_BACK",
            ],
            "error": str(exc),
            "rollback_error": rollback_error,
            "rollback_core_ok": rollback_core.get("ok") is True,
            "protected_inventory_preserved": protected_after == protected_before,
            "writes_performed": True,
        }


def rollback_update(args: argparse.Namespace) -> dict[str, Any]:
    if not args.confirm:
        return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"], "writes_performed": False}
    if not re.fullmatch(r"[a-f0-9]{24}", args.transaction_id or ""):
        return {"ok": False, "reason_codes": ["TRANSACTION_ID_INVALID"], "writes_performed": False}
    transaction_root = UPDATE_RUNTIME_ROOT / args.transaction_id
    receipt = load_json(transaction_root / "receipt.json", None)
    backup = load_json(transaction_root / "backup-index.json", None)
    if not isinstance(receipt, dict) or not isinstance(backup, dict):
        return {"ok": False, "reason_codes": ["TRANSACTION_NOT_FOUND"], "writes_performed": False}
    if receipt.get("status") != "applied":
        return {"ok": False, "reason_codes": ["TRANSACTION_NOT_APPLIED"], "writes_performed": False}
    expected_after = receipt.get("expected_after")
    if not isinstance(expected_after, dict) or any(
        current_entry_digest(relative) != expected
        for relative, expected in expected_after.items()
    ):
        return {"ok": False, "reason_codes": ["ROLLBACK_TARGET_CHANGED"], "writes_performed": False}
    index = backup.get("entries")
    if not isinstance(index, list):
        return {"ok": False, "reason_codes": ["TRANSACTION_BACKUP_INVALID"], "writes_performed": False}

    try:
        restore_update_backup(transaction_root, index)
    except Exception as exc:
        receipt.update({"status": "rollback_failed", "rollback_error": str(exc), "rolled_back_at": utc_now()})
        atomic_json(transaction_root / "receipt.json", receipt)
        return {
            "ok": False,
            "reason_codes": ["ROLLBACK_APPLY_FAILED"],
            "error": str(exc),
            "writes_performed": True,
        }
    post_core = verify_core()
    application_after = collect_application_entries()
    protected_after = canonical_sha256(
        [application_after[path] for path in sorted(application_after)]
    )
    protected_ok = protected_after == receipt.get("protected_inventory_before")
    if not post_core.get("ok") or not protected_ok:
        return {
            "ok": False,
            "reason_codes": ["ROLLBACK_VERIFICATION_FAILED"],
            "post_verify_core": post_core,
            "protected_inventory_preserved": protected_ok,
            "writes_performed": True,
        }
    receipt.update({"status": "rolled_back", "rolled_back_at": utc_now()})
    atomic_json(transaction_root / "receipt.json", receipt)
    return {
        "ok": True,
        "transaction_id": args.transaction_id,
        "post_verify_core": post_core,
        "protected_inventory_preserved": True,
        "writes_performed": True,
    }


def verify_vendors() -> dict[str, Any]:
    lock = load_json(VENDOR_LOCK_PATH, {})
    errors: list[dict[str, Any]] = []
    verified = 0
    validated_research_records = 0
    packages = lock.get("packages", []) if isinstance(lock, dict) else []
    if not isinstance(packages, list):
        packages = []
    if not packages:
        errors.append({"code": "VENDOR_LOCK_EMPTY"})

    for package in packages:
        package_id = package.get("id", "unknown") if isinstance(package, dict) else "unknown"
        package_root = package.get("root") if isinstance(package, dict) else None
        commit = package.get("commit") if isinstance(package, dict) else None
        license_id = package.get("license") if isinstance(package, dict) else None
        license_path = package.get("license_path") if isinstance(package, dict) else None
        files = package.get("files", {}) if isinstance(package, dict) else {}
        if not isinstance(package_root, str) or not package_root.startswith("vendor/") or ".." in Path(package_root).parts:
            errors.append({"code": "VENDOR_ROOT_INVALID", "package": package_id})
            package_root = None
        if not isinstance(commit, str) or not FULL_COMMIT.fullmatch(commit):
            errors.append({"code": "VENDOR_COMMIT_INVALID", "package": package_id})
        if not isinstance(license_id, str) or not license_id:
            errors.append({"code": "VENDOR_LICENSE_MISSING", "package": package_id})
        if not isinstance(files, dict) or not files:
            errors.append({"code": "VENDOR_FILE_ALLOWLIST_EMPTY", "package": package_id})
            continue
        if not isinstance(license_path, str) or license_path not in files:
            errors.append({"code": "VENDOR_LICENSE_NOT_ALLOWLISTED", "package": package_id})
        allowlisted = {str(relative) for relative in files}
        if package_root:
            root_path = ROOT / package_root
            if not root_path.is_dir():
                errors.append({"code": "VENDOR_ROOT_MISSING", "package": package_id, "path": package_root})
            else:
                actual = {
                    path.relative_to(ROOT).as_posix()
                    for path in root_path.rglob("*")
                    if path.is_file() or path.is_symlink()
                }
                for relative in sorted(actual - allowlisted):
                    errors.append({"code": "VENDOR_FILE_NOT_ALLOWLISTED", "package": package_id, "path": relative})
        for relative, expected in files.items():
            path = ROOT / str(relative)
            if not path.is_file():
                errors.append({"code": "VENDOR_FILE_MISSING", "package": package_id, "path": relative})
                continue
            if path.is_symlink():
                errors.append({"code": "VENDOR_SYMLINK_FORBIDDEN", "package": package_id, "path": relative})
                continue
            actual = sha256_file(path)
            if actual != expected:
                errors.append(
                    {
                        "code": "VENDOR_FILE_CHANGED",
                        "package": package_id,
                        "path": relative,
                        "expected": expected,
                        "actual": actual,
                    }
                )
                continue
            verified += 1

    research_sources = lock.get("research_sources", []) if isinstance(lock, dict) else []
    if not isinstance(research_sources, list):
        errors.append({"code": "RESEARCH_SOURCES_INVALID"})
        research_sources = []
    allowed_integrations = {"adapt-local-skill", "adapt-local-principles", "research-only"}
    for source in research_sources:
        error_count_before = len(errors)
        source_id = source.get("id", "unknown") if isinstance(source, dict) else "unknown"
        repository = source.get("repository") if isinstance(source, dict) else None
        commit = source.get("commit") if isinstance(source, dict) else None
        license_id = source.get("license") if isinstance(source, dict) else None
        integration = source.get("integration") if isinstance(source, dict) else None
        files_inspected = source.get("files_inspected", {}) if isinstance(source, dict) else {}
        local_influence = source.get("local_influence", []) if isinstance(source, dict) else []
        if not isinstance(repository, str) or not repository.startswith("https://github.com/"):
            errors.append({"code": "RESEARCH_REPOSITORY_INVALID", "source": source_id})
        if not isinstance(commit, str) or not FULL_COMMIT.fullmatch(commit):
            errors.append({"code": "RESEARCH_COMMIT_INVALID", "source": source_id})
        if not isinstance(license_id, str) or not license_id:
            errors.append({"code": "RESEARCH_LICENSE_MISSING", "source": source_id})
        if integration not in allowed_integrations:
            errors.append({"code": "RESEARCH_INTEGRATION_INVALID", "source": source_id})
        if not isinstance(files_inspected, dict) or not files_inspected:
            errors.append({"code": "RESEARCH_INSPECTION_EMPTY", "source": source_id})
        else:
            for upstream_path, digest in files_inspected.items():
                if not isinstance(upstream_path, str) or not upstream_path or not isinstance(digest, str) or not FULL_SHA256.fullmatch(digest):
                    errors.append({"code": "RESEARCH_INSPECTION_INVALID", "source": source_id, "path": upstream_path})
        if not isinstance(local_influence, list) or not local_influence:
            errors.append({"code": "RESEARCH_LOCAL_INFLUENCE_EMPTY", "source": source_id})
        else:
            for relative in local_influence:
                if not isinstance(relative, str) or ".." in Path(relative).parts or not (ROOT / relative).is_file():
                    errors.append({"code": "RESEARCH_LOCAL_INFLUENCE_MISSING", "source": source_id, "path": relative})
        if len(errors) == error_count_before:
            validated_research_records += 1
    return {
        "ok": not errors,
        "verified_files": verified,
        "validated_research_records": validated_research_records,
        "errors": errors,
    }


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        return {}, [f"SKILL_UNREADABLE:{path}:{exc}"]
    lines = content.splitlines()
    if not lines or lines[0] != "---":
        return {}, [f"SKILL_FRONTMATTER_MISSING:{path}"]
    try:
        end = lines.index("---", 1)
    except ValueError:
        return {}, [f"SKILL_FRONTMATTER_UNCLOSED:{path}"]
    metadata: dict[str, str] = {}
    current_key: str | None = None
    for line in lines[1:end]:
        if line.startswith((" ", "\t")):
            if current_key == "description":
                metadata[current_key] = (metadata.get(current_key, "") + " " + line.strip()).strip()
            continue
        if ":" not in line:
            continue
        key, value = line.split(":", 1)
        current_key = key.strip()
        metadata[current_key] = value.strip().strip("'\"")
    return metadata, []


def validate_skills() -> dict[str, Any]:
    errors: list[dict[str, Any]] = []
    checked = 0
    roots = [ROOT / "skills", ROOT / "vendor"]
    for skill_file in sorted(path for base in roots for path in base.rglob("SKILL.md")):
        relative = skill_file.relative_to(ROOT).as_posix()
        if relative.startswith("skills/project-memory/") or relative.startswith("skills/project-local/"):
            continue
        metadata, parse_errors = parse_frontmatter(skill_file)
        if parse_errors:
            errors.extend({"code": item, "path": relative} for item in parse_errors)
            continue
        name = metadata.get("name", "")
        description = metadata.get("description", "")
        line_count = len(skill_file.read_text(encoding="utf-8").splitlines())
        if not SKILL_NAME.fullmatch(name):
            errors.append({"code": "SKILL_NAME_INVALID", "path": relative, "name": name})
        if not description:
            errors.append({"code": "SKILL_DESCRIPTION_MISSING", "path": relative})
        if line_count > 500:
            errors.append({"code": "SKILL_TOO_LARGE", "path": relative, "lines": line_count})
        checked += 1
    return {"ok": not errors, "checked": checked, "errors": errors}


def verify_core() -> dict[str, Any]:
    manifest = load_json(MANIFEST_PATH, {})
    if not isinstance(manifest, dict) or not manifest:
        return {
            "ok": False,
            "reason_codes": ["CORE_MANIFEST_MISSING"],
            "manifest": MANIFEST_PATH.relative_to(ROOT).as_posix(),
        }
    expected, schema_errors = manifest_entries(manifest)
    current, unclassified = collect_release_entries()
    missing = sorted(set(expected) - set(current))
    extra = sorted(set(current) - set(expected))
    changed = sorted(
        path
        for path in set(expected) & set(current)
        if expected[path].get("type") != current[path].get("type")
        or expected[path].get("sha256") != current[path].get("sha256")
        or expected[path].get("target") != current[path].get("target")
    )
    unsafe_symlinks = sorted(
        path
        for path, entry in current.items()
        if entry.get("type") == "symlink" and entry.get("target_within_release") is not True
    )
    reasons: list[str] = []
    if schema_errors:
        reasons.append("CORE_MANIFEST_SCHEMA_INVALID")
    if unclassified:
        reasons.append("UNCLASSIFIED_STABLE_PATH")
    if missing or extra or changed:
        reasons.append("CORE_MANIFEST_MISMATCH")
    if unsafe_symlinks:
        reasons.append("CORE_SYMLINK_OUTSIDE_RELEASE")
    if manifest.get("agent_os_version") != VERSION:
        reasons.append("CORE_VERSION_MISMATCH")
    vendors = verify_vendors()
    skills = validate_skills()
    if not vendors["ok"]:
        reasons.append("VENDOR_LOCK_MISMATCH")
    if not skills["ok"]:
        reasons.append("SKILL_VALIDATION_FAILED")
    return {
        "ok": not reasons,
        "agent_os_version": VERSION,
        "manifest_release_id": manifest.get("release_id"),
        "manifest_entries": len(expected),
        "current_entries": len(current),
        "missing": missing,
        "extra": extra,
        "changed": changed,
        "unsafe_symlinks": unsafe_symlinks,
        "unclassified": unclassified,
        "schema_errors": schema_errors,
        "vendor_integrity": vendors,
        "skill_validation": skills,
        "reason_codes": list(dict.fromkeys(reasons)),
    }


def safe_relative(raw: Any) -> tuple[Path | None, str | None]:
    if not isinstance(raw, str) or not raw.strip():
        return None, "PATH_EMPTY"
    candidate = Path(raw)
    if candidate.is_absolute() or ".." in candidate.parts:
        return None, "PATH_OUTSIDE_PROJECT"
    resolved = (PROJECT_ROOT / candidate).resolve()
    project_root = PROJECT_ROOT.resolve()
    if resolved != project_root and project_root not in resolved.parents:
        return None, "PATH_OUTSIDE_PROJECT"
    return resolved, None


def contains_absolute_or_secret(value: Any, path: str = "$") -> list[str]:
    findings: list[str] = []
    if isinstance(value, dict):
        for key, child in value.items():
            key_lower = str(key).lower()
            if any(token in key_lower for token in ("secret", "password", "token", "api_key", "apikey")):
                findings.append(f"SENSITIVE_FIELD:{path}.{key}")
            findings.extend(contains_absolute_or_secret(child, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, child in enumerate(value):
            findings.extend(contains_absolute_or_secret(child, f"{path}[{index}]"))
    elif isinstance(value, str):
        if value.startswith(("/", "~/")) or re.match(r"^[A-Za-z]:[\\/]", value):
            findings.append(f"ABSOLUTE_PATH:{path}")
    return findings


def valid_timestamp(value: Any) -> bool:
    if not isinstance(value, str) or not value:
        return False
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return parsed.tzinfo is not None


def unique_string_list(value: Any, *, non_empty: bool = False) -> bool:
    if not isinstance(value, list) or (non_empty and not value):
        return False
    return all(isinstance(item, str) and item for item in value) and len(value) == len(set(value))


def resolve_json_pointer(document: Any, pointer: str) -> tuple[Any, str | None]:
    if pointer == "":
        return document, None
    if not pointer.startswith("/"):
        return None, "JSON_POINTER_INVALID"
    current = document
    for raw_token in pointer[1:].split("/"):
        token = raw_token.replace("~1", "/").replace("~0", "~")
        if isinstance(current, dict) and token in current:
            current = current[token]
            continue
        if isinstance(current, list) and token.isdigit() and int(token) < len(current):
            current = current[int(token)]
            continue
        return None, "JSON_POINTER_MISSING"
    return current, None


def validate_binding(binding: dict[str, Any]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    allowed_binding_fields = {
        "schema_version",
        "project_id",
        "repository",
        "workspaces",
        "commands",
        "context_entrypoints",
        "created_at",
        "last_verified_at",
        "last_verified_commit",
    }
    unknown_binding_fields = sorted(set(binding) - allowed_binding_fields)
    if unknown_binding_fields:
        errors.append(f"binding contains unsupported fields: {', '.join(unknown_binding_fields)}")
    if binding.get("schema_version") != 1:
        errors.append("schema_version must equal 1")
    project_id = binding.get("project_id")
    if not isinstance(project_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{1,127}", project_id):
        errors.append("project_id is invalid")
    for field in ("created_at", "last_verified_at"):
        if not valid_timestamp(binding.get(field)):
            errors.append(f"{field} must be an ISO-8601 timestamp")
    last_verified_commit = binding.get("last_verified_commit")
    if last_verified_commit is not None and (
        not isinstance(last_verified_commit, str) or not FULL_COMMIT.fullmatch(last_verified_commit)
    ):
        errors.append("last_verified_commit must be a full Git commit or null")

    repository = binding.get("repository")
    if not isinstance(repository, dict) or repository.get("kind") not in {"git", "directory"}:
        errors.append("repository.kind must be git or directory")
        repository = {}
    else:
        unknown_repository_fields = sorted(set(repository) - {"kind", "root_markers", "remote_aliases"})
        if unknown_repository_fields:
            errors.append(f"repository contains unsupported fields: {', '.join(unknown_repository_fields)}")
    markers = repository.get("root_markers", [])
    if not unique_string_list(markers, non_empty=True):
        errors.append("repository.root_markers must be a non-empty unique list")
        markers = []
    for marker in markers:
        path, path_error = safe_relative(marker)
        if path_error or path is None or not path.exists():
            errors.append(f"root marker missing or unsafe: {marker}")
    remote_aliases = repository.get("remote_aliases", [])
    if not unique_string_list(remote_aliases):
        errors.append("repository.remote_aliases must be a unique list")
        remote_aliases = []

    workspace_ids = {"."}
    workspace_paths = {".": PROJECT_ROOT.resolve()}
    workspaces = binding.get("workspaces", [])
    if not isinstance(workspaces, list):
        errors.append("workspaces must be a list")
        workspaces = []
    for index, workspace in enumerate(workspaces):
        if not isinstance(workspace, dict):
            errors.append(f"workspace {index} must be an object")
            continue
        if set(workspace) - {"id", "path", "root_markers"}:
            errors.append(f"workspace {index} contains unsupported fields")
        workspace_id = workspace.get("id")
        workspace_path = workspace.get("path")
        workspace_markers = workspace.get("root_markers")
        if not isinstance(workspace_id, str) or not workspace_id or workspace_id in workspace_ids:
            errors.append(f"workspace {index} id is invalid or duplicated")
            continue
        workspace_ids.add(workspace_id)
        resolved_workspace, workspace_error = safe_relative(workspace_path)
        if workspace_error or resolved_workspace is None or not resolved_workspace.is_dir():
            errors.append(f"workspace {workspace_id} path is missing or unsafe")
            continue
        workspace_paths[workspace_id] = resolved_workspace
        if not unique_string_list(workspace_markers, non_empty=True):
            errors.append(f"workspace {workspace_id} root_markers must be a non-empty list")
            continue
        for marker in workspace_markers:
            marker_path, marker_error = safe_relative(str(Path(str(workspace_path)) / str(marker)))
            if marker_error or marker_path is None or not marker_path.exists():
                errors.append(f"workspace {workspace_id} marker missing or unsafe: {marker}")

    commands = binding.get("commands")
    if not isinstance(commands, list):
        errors.append("commands must be a list")
        commands = []
    command_ids: set[str] = set()
    command_fields = {"id", "workspace", "runner", "script", "evidence", "risk", "requires_confirmation"}
    required_command_fields = {"id", "workspace", "runner", "script", "evidence", "risk"}
    for index, command in enumerate(commands):
        if not isinstance(command, dict):
            errors.append(f"command {index} must be an object")
            continue
        missing_fields = sorted(required_command_fields - set(command))
        if missing_fields:
            errors.append(f"command {index} is missing fields: {', '.join(missing_fields)}")
        if set(command) - command_fields:
            errors.append(f"command {index} contains unsupported fields")
        command_id = command.get("id")
        if not isinstance(command_id, str) or not command_id or command_id in command_ids:
            errors.append(f"command {index} id is invalid or duplicated")
        else:
            command_ids.add(command_id)
        if command.get("workspace") not in workspace_ids:
            errors.append(f"command {index} references an unknown workspace")
        runner = command.get("runner")
        if runner not in ALLOWED_RUNNERS:
            errors.append(f"command {index} uses an unsupported runner")
        script = command.get("script")
        if not isinstance(script, str) or not script:
            errors.append(f"command {index} script is invalid")
        evidence = command.get("evidence")
        evidence_path, separator, pointer = evidence.partition("#") if isinstance(evidence, str) else ("", "", "")
        path, path_error = safe_relative(evidence_path)
        if path_error or path is None or not path.is_file():
            errors.append(f"command {index} evidence is missing or unsafe")
        elif runner in {"npm-script", "pnpm-script", "yarn-script", "bun-script"}:
            declared_workspace = workspace_paths.get(command.get("workspace"))
            if declared_workspace is None or (
                path != declared_workspace and declared_workspace not in path.parents
            ):
                errors.append(f"command {index} evidence is outside its declared workspace")
            document = load_json(path, None)
            resolved, pointer_error = resolve_json_pointer(document, pointer if separator else "")
            escaped_script = script.replace("~", "~0").replace("/", "~1") if isinstance(script, str) else ""
            expected_pointer = f"/scripts/{escaped_script}"
            if pointer_error or not isinstance(resolved, str) or pointer != expected_pointer:
                errors.append(f"command {index} evidence does not resolve the declared package script")
        risk = command.get("risk")
        if risk not in {"read_only", "non_destructive", "destructive"}:
            errors.append(f"command {index} risk is invalid")
        if risk == "destructive" and command.get("requires_confirmation") is not True:
            errors.append(f"command {index} is destructive without confirmation")
        if "requires_confirmation" in command and not isinstance(command.get("requires_confirmation"), bool):
            errors.append(f"command {index} requires_confirmation must be boolean")

    context_entrypoints = binding.get("context_entrypoints", [])
    if not unique_string_list(context_entrypoints):
        errors.append("context_entrypoints must be a unique list")
        context_entrypoints = []
    for entrypoint in context_entrypoints:
        path, path_error = safe_relative(entrypoint)
        if path_error or path is None or not path.is_file():
            errors.append(f"context entrypoint missing or unsafe: {entrypoint}")

    errors.extend(contains_absolute_or_secret(binding))
    if repository.get("kind") == "git" and git_output("rev-parse", "--show-toplevel") is None:
        errors.append("repository declares git but Git metadata is unavailable")
    if remote_aliases:
        remotes = git_output("remote", "-v") or ""
        if not any(str(alias) in remotes for alias in remote_aliases):
            warnings.append("No configured Git remote matches repository.remote_aliases")

    if PROJECT_MEMORY_PATH.is_file() and isinstance(project_id, str):
        memory = PROJECT_MEMORY_PATH.read_text(encoding="utf-8", errors="ignore")
        associations = re.findall(r"^Project ID:\s*`([^`]+)`\s*$", memory, flags=re.MULTILINE)
        if associations != [project_id]:
            errors.append("Project Memory project association is missing or mismatched")
    return errors, warnings


def validate_fingerprint(binding: dict[str, Any]) -> list[str]:
    if not FINGERPRINT_PATH.is_file():
        return ["adapter fingerprint is missing"]
    fingerprint = load_json(FINGERPRINT_PATH, None)
    if not isinstance(fingerprint, dict):
        return ["adapter fingerprint is not valid JSON object data"]
    errors: list[str] = []
    allowed_fields = {
        "schema_version",
        "project_id",
        "binding_schema_version",
        "algorithm",
        "digests",
        "verified_at",
        "verified_commit",
    }
    if set(fingerprint) - allowed_fields:
        errors.append("adapter fingerprint contains unsupported fields")
    if fingerprint.get("schema_version") != 1:
        errors.append("adapter fingerprint schema_version must equal 1")
    if fingerprint.get("project_id") != binding.get("project_id"):
        errors.append("adapter fingerprint project_id mismatch")
    if fingerprint.get("binding_schema_version") != binding.get("schema_version"):
        errors.append("adapter fingerprint binding schema mismatch")
    if fingerprint.get("algorithm") != "sha256":
        errors.append("adapter fingerprint algorithm must be sha256")
    if not valid_timestamp(fingerprint.get("verified_at")):
        errors.append("adapter fingerprint verified_at is invalid")
    elif fingerprint.get("verified_at") != binding.get("last_verified_at"):
        errors.append("adapter fingerprint verified_at does not match binding verification metadata")
    verified_commit = fingerprint.get("verified_commit")
    if verified_commit is not None and (
        not isinstance(verified_commit, str) or not FULL_COMMIT.fullmatch(verified_commit)
    ):
        errors.append("adapter fingerprint verified_commit must be a full Git commit or null")
    elif verified_commit != binding.get("last_verified_commit"):
        errors.append("adapter fingerprint verified_commit does not match binding verification metadata")
    digests = fingerprint.get("digests")
    expected = expected_adapter_digests(binding)
    if not isinstance(digests, dict) or set(digests) != set(expected):
        errors.append("adapter fingerprint digests are incomplete")
    else:
        for name, expected_digest in expected.items():
            actual_digest = digests.get(name)
            if not isinstance(actual_digest, str) or not FULL_SHA256.fullmatch(actual_digest):
                errors.append(f"adapter fingerprint digest is invalid: {name}")
            elif actual_digest != expected_digest:
                errors.append(f"adapter fingerprint digest mismatch: {name}")
    errors.extend(contains_absolute_or_secret(fingerprint))
    return errors


def adapter_reason_codes(errors: list[str]) -> list[str]:
    reasons: list[str] = []
    if any("project association" in error or "project_id mismatch" in error for error in errors):
        reasons.append("PROJECT_IDENTITY_MISMATCH")
    if any(error.startswith("command ") for error in errors):
        reasons.append("COMMAND_EVIDENCE_MISSING")
    if any("context entrypoint" in error for error in errors):
        reasons.append("CONTEXT_ENTRY_MISSING")
    if any("fingerprint" in error for error in errors):
        reasons.append("ADAPTER_FINGERPRINT_INVALID")
    if errors:
        reasons.append("ADAPTER_VALIDATION_FAILED")
    return reasons


def verify_adapter() -> dict[str, Any]:
    if not BINDING_PATH.exists():
        return {
            "ok": False,
            "state": "UNBOUND",
            "binding": BINDING_PATH.relative_to(ROOT).as_posix(),
            "reason_codes": ["BINDING_MISSING"],
            "errors": [],
            "warnings": [],
        }
    binding = load_json(BINDING_PATH, None)
    if not isinstance(binding, dict):
        return {
            "ok": False,
            "state": "DEGRADED",
            "reason_codes": ["BINDING_SCHEMA_INVALID"],
            "errors": ["Binding is not valid JSON object data."],
            "warnings": [],
        }

    errors, warnings = validate_binding(binding)
    errors.extend(validate_fingerprint(binding))
    return {
        "ok": not errors,
        "state": "BOUND" if not errors else "DEGRADED",
        "project_id": binding.get("project_id"),
        "reason_codes": adapter_reason_codes(errors),
        "errors": errors,
        "warnings": warnings,
        "fingerprint": FINGERPRINT_PATH.relative_to(ROOT).as_posix(),
        "expected_digests": expected_adapter_digests(binding),
    }


def verify_bridge() -> dict[str, Any]:
    if not ROOT_BRIDGE_PATH.is_file():
        return {"ok": False, "reason_code": "CLIENT_BRIDGE_MISSING", "path": "AGENTS.md"}
    try:
        content = ROOT_BRIDGE_PATH.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return {"ok": False, "reason_code": "CLIENT_BRIDGE_INVALID", "path": "AGENTS.md"}
    if ".agents/AGENTS.md" not in content:
        return {"ok": False, "reason_code": "CLIENT_BRIDGE_INVALID", "path": "AGENTS.md"}
    return {"ok": True, "path": "AGENTS.md"}


def doctor() -> dict[str, Any]:
    core = verify_core()
    adapter = verify_adapter()
    bridge = verify_bridge()
    genesis_source = genesis_doctor()
    genesis_projection = GenesisService().projection_status()
    reasons = [*core.get("reason_codes", []), *adapter.get("reason_codes", [])]
    if not bridge.get("ok"):
        reasons.append(str(bridge.get("reason_code")))
    if adapter.get("state") == "UNBOUND":
        state = "UNBOUND"
    elif core.get("ok") and adapter.get("ok") and bridge.get("ok"):
        state = "BOUND"
    else:
        state = "DEGRADED"
    return {
        "ok": state == "BOUND",
        "state": state,
        "agent_os_version": VERSION,
        "reason_codes": list(dict.fromkeys(reasons)),
        "core": core,
        "adapter": adapter,
        "client_bridge": bridge,
        "genesis": {
            "source": genesis_source,
            "projection": genesis_projection,
            "constitutional_authority_available": (
                genesis_source.get("state") == "confirmed"
                and genesis_projection.get("ok") is True
            ),
        },
        "allowed": ["read-only audit", "doctor", "verify-core", "verify-adapter"]
        if state != "BOUND"
        else ["normal capabilities remain subject to user intent and safety policy"],
        "blocked": ["Project Memory authority", "adapter commands", "project mutation"]
        if state != "BOUND"
        else [],
    }


def purity_scan(entries: dict[str, dict[str, Any]], forbidden_tokens: list[str]) -> list[dict[str, str]]:
    tokens = sorted({token.strip().lower() for token in forbidden_tokens if token.strip()})
    if not tokens:
        return []
    findings: list[dict[str, str]] = []
    for relative, entry in entries.items():
        if entry.get("type") != "file":
            continue
        path = ROOT / relative
        if path.suffix.lower() not in TEXT_SUFFIXES or path.stat().st_size > 1024 * 1024:
            continue
        try:
            content = path.read_text(encoding="utf-8", errors="ignore").lower()
        except OSError:
            continue
        for token in tokens:
            if token in content:
                findings.append({"path": relative, "token": token})
    return findings


def build_manifest(args: argparse.Namespace) -> dict[str, Any]:
    if not args.confirm:
        return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
    has_source_locator = bool(args.source_locator)
    has_source_commit = bool(args.source_commit)
    if has_source_locator != has_source_commit:
        return {
            "ok": False,
            "reason_codes": ["SOURCE_PROVENANCE_ARGUMENTS_INCOMPLETE"],
        }
    entries, unclassified = collect_release_entries()
    if unclassified:
        return {
            "ok": False,
            "reason_codes": ["UNCLASSIFIED_STABLE_PATH"],
            "unclassified": unclassified,
        }
    unsafe_symlinks = sorted(
        path
        for path, entry in entries.items()
        if entry.get("type") == "symlink" and entry.get("target_within_release") is not True
    )
    if unsafe_symlinks:
        return {
            "ok": False,
            "reason_codes": ["CORE_SYMLINK_OUTSIDE_RELEASE"],
            "unsafe_symlinks": unsafe_symlinks,
        }
    findings = purity_scan(entries, args.forbid_token or [])
    if findings:
        return {
            "ok": False,
            "reason_codes": ["RELEASE_PURITY_FAILED"],
            "findings": findings,
        }
    policy = ownership_policy()
    repository_head = git_output("rev-parse", "HEAD")
    provenance_status = "verified-release" if has_source_locator else "working-baseline"
    if provenance_status == "verified-release":
        provenance_check = verified_release_provenance(
            args.source_locator,
            args.source_commit,
            entries,
        )
        if not provenance_check["ok"]:
            return {
                "ok": False,
                "reason_codes": provenance_check["reason_codes"],
                "provenance_check": provenance_check,
            }
        repository_head = provenance_check["repository_head"]
    manifest = {
        "schema_version": 1,
        "agent_os_version": VERSION,
        "release_id": args.release_id,
        "created_at": utc_now(),
        "hash_algorithm": "sha256",
        "provenance": {
            "status": provenance_status,
            "source_locator": args.source_locator,
            "source_commit": args.source_commit,
            "created_from_repository_head": (
                args.source_commit
                if provenance_status == "verified-release"
                else repository_head
            ),
        },
        "excluded_scopes": [
            *policy.get("application_owned_scopes", []),
            *policy.get("runtime_scopes", []),
        ],
        "vendor_lock": "vendor/vendor-lock.json",
        "entries": [entries[path] for path in sorted(entries)],
    }
    MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=MANIFEST_PATH.parent,
        prefix=".base-release-manifest.",
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(manifest, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(MANIFEST_PATH)
    return {
        "ok": True,
        "manifest": MANIFEST_PATH.relative_to(ROOT).as_posix(),
        "release_id": args.release_id,
        "provenance_status": provenance_status,
        "entries": len(entries),
    }


def build_adapter_fingerprint(args: argparse.Namespace) -> dict[str, Any]:
    if not args.confirm:
        return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
    binding = load_json(BINDING_PATH, None)
    if not isinstance(binding, dict):
        return {"ok": False, "reason_codes": ["BINDING_SCHEMA_INVALID"]}
    errors, warnings = validate_binding(binding)
    if errors:
        return {
            "ok": False,
            "reason_codes": adapter_reason_codes(errors),
            "errors": errors,
            "warnings": warnings,
        }
    fingerprint = {
        "schema_version": 1,
        "project_id": binding.get("project_id"),
        "binding_schema_version": binding.get("schema_version"),
        "algorithm": "sha256",
        "digests": expected_adapter_digests(binding),
        "verified_at": binding.get("last_verified_at"),
        "verified_commit": binding.get("last_verified_commit"),
    }
    FINGERPRINT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(
        mode="w",
        encoding="utf-8",
        dir=FINGERPRINT_PATH.parent,
        prefix=".adapter-fingerprint.",
        suffix=".tmp",
        delete=False,
    ) as handle:
        json.dump(fingerprint, handle, ensure_ascii=False, indent=2)
        handle.write("\n")
        temp_path = Path(handle.name)
    temp_path.replace(FINGERPRINT_PATH)
    return {
        "ok": True,
        "fingerprint": FINGERPRINT_PATH.relative_to(ROOT).as_posix(),
        "project_id": binding.get("project_id"),
        "digests": fingerprint["digests"],
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Universal Agent OS lifecycle engine")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("doctor")
    subparsers.add_parser("verify-core")
    subparsers.add_parser("verify-adapter")
    subparsers.add_parser("verify-vendors")
    subparsers.add_parser("validate-skills")

    update_parser = subparsers.add_parser("plan-update")
    update_parser.add_argument("--source", required=True)

    apply_parser = subparsers.add_parser("apply-update")
    apply_parser.add_argument("--source", required=True)
    apply_parser.add_argument("--plan-id", required=True)
    apply_parser.add_argument("--confirm", action="store_true")
    apply_parser.add_argument("--test-fail-after", type=int, default=0, help=argparse.SUPPRESS)

    rollback_parser = subparsers.add_parser("rollback-update")
    rollback_parser.add_argument("--transaction-id", required=True)
    rollback_parser.add_argument("--confirm", action="store_true")

    fingerprint_parser = subparsers.add_parser("build-adapter-fingerprint")
    fingerprint_parser.add_argument("--confirm", action="store_true")

    manifest_parser = subparsers.add_parser("build-manifest")
    manifest_parser.add_argument("--release-id", required=True)
    manifest_parser.add_argument("--source-locator")
    manifest_parser.add_argument("--source-commit")
    manifest_parser.add_argument("--forbid-token", action="append", default=[])
    manifest_parser.add_argument("--confirm", action="store_true")

    args = parser.parse_args()
    if args.command == "doctor":
        result = doctor()
    elif args.command == "verify-core":
        result = verify_core()
    elif args.command == "verify-adapter":
        result = verify_adapter()
    elif args.command == "verify-vendors":
        result = verify_vendors()
    elif args.command == "validate-skills":
        result = validate_skills()
    elif args.command == "plan-update":
        result = plan_update(args)
    elif args.command == "apply-update":
        result = apply_update(args)
    elif args.command == "rollback-update":
        result = rollback_update(args)
    elif args.command == "build-adapter-fingerprint":
        result = build_adapter_fingerprint(args)
    elif args.command == "build-manifest":
        if args.source_commit and not FULL_COMMIT.fullmatch(args.source_commit):
            result = {"ok": False, "reason_codes": ["SOURCE_COMMIT_INVALID"]}
        else:
            result = build_manifest(args)
    else:
        result = {"ok": False, "reason_codes": ["COMMAND_NOT_IMPLEMENTED"]}
    dump(result)
    sys.exit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
