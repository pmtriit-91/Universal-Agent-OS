#!/usr/bin/env python3
"""Canonical dependency-free lifecycle engine for Universal Agent OS."""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Any

from agent_os_genesis import doctor as genesis_doctor
from agent_os_genesis_transactions import GenesisService
from lifecycle import update_transaction as update_transaction_owner
from lifecycle.release_tree import (
    FORBIDDEN_UPDATE_SCOPES,  # noqa: F401 - public facade re-export
    FULL_COMMIT,
    FULL_SHA256,
    classify,  # noqa: F401 - public facade re-export
    collect_release_entries,
    collect_release_entries_at_commit,  # noqa: F401 - public facade re-export
    configured_remote_urls,  # noqa: F401 - public facade re-export
    manifest_entries,
    matches_scope,  # noqa: F401 - public facade re-export
    ownership_policy,
    symlink_within_release,  # noqa: F401 - public facade re-export
    verified_release_provenance,
    verify_release_tree,  # noqa: F401 - public facade re-export
)
from lifecycle.shared import (
    canonical_sha256,
    dump,
    git_output,
    load_json,
    sha256_bytes,  # noqa: F401 - public facade re-export
    sha256_file,
    utc_now,
)
from lifecycle.update_planning import (
    PROTECTED_APPLICATION_SCOPES,  # noqa: F401 - public facade re-export
    collect_application_entries,  # noqa: F401 - public facade re-export
    dirty_agent_paths,  # noqa: F401 - public facade re-export
    plan_update,
)
from lifecycle.update_transaction import (
    UPDATE_RUNTIME_ROOT,  # noqa: F401 - public facade re-export
    apply_update,
    atomic_json,  # noqa: F401 - public facade re-export
    backup_update_paths,  # noqa: F401 - public facade re-export
    copy_update_path,  # noqa: F401 - public facade re-export
    current_entry_digest,  # noqa: F401 - public facade re-export
    remove_update_path,  # noqa: F401 - public facade re-export
    restore_update_backup,  # noqa: F401 - public facade re-export
    rollback_update,
    update_relative_path,  # noqa: F401 - public facade re-export
)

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
SKILL_NAME = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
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


update_transaction_owner.bind_core_verifier(lambda: verify_core())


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
