#!/usr/bin/env python3
"""Transactional capability assembly, activation, update, and rollback.

The lifecycle never executes candidate code. An agent prepares a bounded assembly
document, the operator reviews an exact multi-file diff, and one explicit apply
confirmation atomically updates the release authorities plus an internally
consistent working-baseline manifest. Verified-release provenance still requires
the separate content and generated-manifest commits defined by release policy.
"""

from __future__ import annotations

import argparse
import base64
import difflib
import fnmatch
import hashlib
import hmac
import json
import os
import re
import stat
import subprocess
import tempfile
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

from agent_os_capabilities import INTEGRATION_MODES, tokens, trigger_matches_text
from agent_os_paths import portable_relative, safe_join
from agent_os_research import FULL_COMMIT, normalized_receipt_hash, validate_candidate

DEFAULT_ROOT = Path(__file__).resolve().parents[1]
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
PLAN_ID = re.compile(r"^[0-9a-f]{24}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")
SCRIPT_SUFFIXES = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".bat", ".cmd", ".exe"}
ALLOWED_MODES = {"vendor-pin", "adapt-local-skill", "adapt-local-principles"}
ALLOWED_STATES = {"active", "manual-only", "disabled", "quarantined", "deprecated"}
PERMISSION_FIELDS = {"filesystem", "shell", "git", "network", "secrets", "external_state"}
USAGE_CONFIDENCE = {"low", "medium", "high"}
USAGE_OUTCOMES = {"selected", "declined", "completed", "failed"}
USAGE_MAX_TASK_BYTES = 65536
USAGE_MAX_EVIDENCE_ITEMS = 8
USAGE_MAX_EVIDENCE_BYTES = 4096
USAGE_MAX_STORED_RECEIPT_BYTES = 4096
TELEMETRY_KEY_BYTES = 32
TELEMETRY_KEY_DPAPI_PREFIX = b"agent-os-dpapi-v1\0"
TELEMETRY_KEY_DPAPI_ENTROPY = b"agent-os-telemetry-key-v2"
USAGE_RECEIPT_FIELDS = {
    "schema_version",
    "receipt_id",
    "capability_id",
    "capability_version",
    "router_version",
    "task_hash",
    "task_hash_algorithm",
    "selected_at",
    "confidence",
    "evidence_hashes",
    "evidence_hash_algorithm",
    "outcome",
    "raw_prompt_stored",
    "raw_evidence_stored",
    "content_sha256",
}

REGISTRY = "routing/capability-registry.json"
DESCRIPTORS = "routing/capability-descriptors.json"
CAPABILITY_DECISIONS = "routing/capability-decisions.json"
LIFECYCLE_LEDGER = "routing/capability-lifecycle.json"
CANDIDATES = "research/candidate-registry.json"
RESEARCH_DECISIONS = "research/decision-history.json"
VENDOR_LOCK = "vendor/vendor-lock.json"
ROUTING_CORPUS = "evals/capability-lifecycle-routing.json"
MANIFEST = "_manifest/base-release-manifest.json"

CONTROL_DOCUMENTS = {
    REGISTRY,
    DESCRIPTORS,
    CAPABILITY_DECISIONS,
    LIFECYCLE_LEDGER,
    CANDIDATES,
    RESEARCH_DECISIONS,
    VENDOR_LOCK,
    ROUTING_CORPUS,
    MANIFEST,
}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def iso_time(value: datetime) -> str:
    return value.replace(microsecond=0).isoformat().replace("+00:00", "Z")


def parse_time(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def sha256_bytes(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def windows_dpapi(
    content: bytes,
    *,
    protect: bool,
    diagnostics: list[str] | None = None,
) -> bytes | None:
    """Protect or unprotect bytes for the current Windows user via DPAPI."""
    if os.name != "nt":
        return None
    try:
        import ctypes
        from ctypes import wintypes

        class DataBlob(ctypes.Structure):
            _fields_ = [
                ("cbData", wintypes.DWORD),
                ("pbData", ctypes.POINTER(ctypes.c_char)),
            ]

        def blob(value: bytes) -> tuple[DataBlob, Any]:
            buffer = ctypes.create_string_buffer(value)
            return (
                DataBlob(
                    len(value),
                    ctypes.cast(buffer, ctypes.POINTER(ctypes.c_char)),
                ),
                buffer,
            )

        input_blob, input_buffer = blob(content)
        entropy_blob, entropy_buffer = blob(TELEMETRY_KEY_DPAPI_ENTROPY)
        output_blob = DataBlob()
        crypt32 = ctypes.WinDLL("crypt32", use_last_error=True)
        crypt32.CryptProtectData.argtypes = [
            ctypes.POINTER(DataBlob),
            wintypes.LPCWSTR,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(DataBlob),
        ]
        crypt32.CryptProtectData.restype = wintypes.BOOL
        crypt32.CryptUnprotectData.argtypes = [
            ctypes.POINTER(DataBlob),
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.POINTER(DataBlob),
        ]
        crypt32.CryptUnprotectData.restype = wintypes.BOOL
        operation = (
            crypt32.CryptProtectData
            if protect
            else crypt32.CryptUnprotectData
        )
        description = "Universal Agent OS telemetry key" if protect else None
        ctypes.set_last_error(0)
        succeeded = operation(
            ctypes.byref(input_blob),
            description,
            ctypes.cast(ctypes.byref(entropy_blob), ctypes.c_void_p),
            None,
            None,
            0x1,
            ctypes.byref(output_blob),
        )
        _ = input_buffer, entropy_buffer
        if not succeeded or not output_blob.pbData:
            if diagnostics is not None:
                action = "PROTECT" if protect else "UNPROTECT"
                diagnostics.append(f"DPAPI_{action}_FAILED_{ctypes.get_last_error()}")
            return None
        result = ctypes.string_at(output_blob.pbData, output_blob.cbData)
        try:
            return result
        finally:
            try:
                local_free = ctypes.WinDLL("kernel32", use_last_error=True).LocalFree
                local_free.argtypes = [ctypes.c_void_p]
                local_free.restype = ctypes.c_void_p
                local_free(ctypes.cast(output_blob.pbData, ctypes.c_void_p))
            except Exception:
                # The protected result remains valid. Cleanup failure is bounded
                # to this allocation and must not downgrade storage to plaintext.
                if diagnostics is not None:
                    diagnostics.append("DPAPI_LOCAL_FREE_EXCEPTION")
    except Exception as error:
        # The FFI boundary is security-sensitive: any platform/signature failure
        # must disable telemetry rather than expose or persist an unprotected key.
        if diagnostics is not None:
            action = "PROTECT" if protect else "UNPROTECT"
            diagnostics.append(f"DPAPI_{action}_EXCEPTION_{type(error).__name__}")
        return None


def canonical_hash(value: Any) -> str:
    encoded = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(encoded)


def load_json(path: Path, default: Any) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return deepcopy(default)


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, ensure_ascii=False, indent=2) + "\n").encode("utf-8")


def atomic_bytes(path: Path, content: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="wb", dir=path.parent, prefix=f".{path.name}.", suffix=".tmp", delete=False) as handle:
        handle.write(content)
        temporary = Path(handle.name)
    temporary.replace(path)


def atomic_json(path: Path, value: Any) -> None:
    atomic_bytes(path, json_bytes(value))


def encoded(content: bytes | None) -> str | None:
    return base64.b64encode(content).decode("ascii") if content is not None else None


def decoded(value: str | None) -> bytes | None:
    return base64.b64decode(value.encode("ascii"), validate=True) if value is not None else None


def safe_relative(value: str) -> str:
    return portable_relative(value)


def receipt_hash(receipt: dict[str, Any]) -> str:
    return canonical_hash({key: value for key, value in receipt.items() if key != "content_sha256"})


def receipt_valid(receipt: dict[str, Any]) -> bool:
    return receipt.get("content_sha256") == receipt_hash(receipt)


def usage_receipt_errors(receipt: Any) -> list[str]:
    """Validate the exact privacy-safe activation receipt contract.

    Schema v1 receipts are intentionally rejected: their ``evidence`` field may
    contain raw operator or prompt-derived text. Callers must ignore them rather
    than project that data onto any read surface.
    """
    if not isinstance(receipt, dict):
        return ["USAGE_RECEIPT_NOT_OBJECT"]
    errors: list[str] = []
    if set(receipt) != USAGE_RECEIPT_FIELDS:
        errors.append("USAGE_RECEIPT_FIELDS_INVALID")
    if receipt.get("schema_version") != 2:
        errors.append("USAGE_RECEIPT_SCHEMA_UNSAFE")
    if not isinstance(receipt.get("receipt_id"), str) or PLAN_ID.fullmatch(receipt["receipt_id"]) is None:
        errors.append("USAGE_RECEIPT_ID_INVALID")
    if not isinstance(receipt.get("capability_id"), str) or SAFE_ID.fullmatch(receipt["capability_id"]) is None:
        errors.append("USAGE_CAPABILITY_ID_INVALID")
    for field in ("capability_version", "router_version"):
        value = receipt.get(field)
        if not isinstance(value, str) or not value or len(value) > 64:
            errors.append(f"USAGE_{field.upper()}_INVALID")
    for field in ("task_hash",):
        value = receipt.get(field)
        if not isinstance(value, str) or SHA256.fullmatch(value) is None:
            errors.append(f"USAGE_{field.upper()}_INVALID")
    if receipt.get("task_hash_algorithm") != "hmac-sha256-v2":
        errors.append("USAGE_TASK_HASH_ALGORITHM_INVALID")
    selected_at = receipt.get("selected_at")
    try:
        parsed_at = parse_time(selected_at) if isinstance(selected_at, str) else None
    except ValueError:
        parsed_at = None
    if parsed_at is None or parsed_at.tzinfo is None:
        errors.append("USAGE_SELECTED_AT_INVALID")
    if receipt.get("confidence") not in USAGE_CONFIDENCE:
        errors.append("USAGE_CONFIDENCE_INVALID")
    evidence_hashes = receipt.get("evidence_hashes")
    evidence_hashes_valid = isinstance(evidence_hashes, list)
    if evidence_hashes_valid:
        evidence_hashes_valid = (
            len(evidence_hashes) <= USAGE_MAX_EVIDENCE_ITEMS
            and all(isinstance(item, str) and SHA256.fullmatch(item) is not None for item in evidence_hashes)
            and len(evidence_hashes) == len(set(evidence_hashes))
        )
    if not evidence_hashes_valid:
        errors.append("USAGE_EVIDENCE_HASHES_INVALID")
    if receipt.get("evidence_hash_algorithm") != "hmac-sha256-v2":
        errors.append("USAGE_EVIDENCE_HASH_ALGORITHM_INVALID")
    if receipt.get("outcome") not in USAGE_OUTCOMES:
        errors.append("USAGE_OUTCOME_INVALID")
    if receipt.get("raw_prompt_stored") is not False:
        errors.append("USAGE_RAW_PROMPT_FLAG_INVALID")
    if receipt.get("raw_evidence_stored") is not False:
        errors.append("USAGE_RAW_EVIDENCE_FLAG_INVALID")
    if not isinstance(receipt.get("content_sha256"), str) or SHA256.fullmatch(receipt["content_sha256"]) is None:
        errors.append("USAGE_CONTENT_HASH_INVALID")
    elif not receipt_valid(receipt):
        errors.append("USAGE_CONTENT_HASH_MISMATCH")
    return errors


def recent_jsonl_lines(path: Path, record_limit: int) -> list[bytes]:
    """Read a bounded JSONL tail without loading an unbounded telemetry file."""
    if record_limit <= 0:
        return []
    byte_limit = record_limit * USAGE_MAX_STORED_RECEIPT_BYTES
    try:
        with path.open("rb") as handle:
            end = handle.seek(0, os.SEEK_END)
            start = max(0, end - byte_limit)
            handle.seek(start)
            content = handle.read(byte_limit)
    except OSError:
        return []
    if start:
        newline = content.find(b"\n")
        content = b"" if newline < 0 else content[newline + 1 :]
    return content.splitlines()[-record_limit:]


class CapabilityLifecycleService:
    def __init__(self, agent_root: Path = DEFAULT_ROOT, now: Callable[[], datetime] = utc_now):
        self.root = agent_root.resolve()
        self.project_root = self.root.parent
        self.runtime = self.root / "_runtime" / "capability-lifecycle"
        self.plans = self.runtime / "plans"
        self.receipts = self.runtime / "receipts"
        self.telemetry = self.root / "_telemetry" / "activation-receipts.jsonl"
        self.telemetry_salt = self.root / "_runtime" / "telemetry" / "task-hash.key"
        self.runtime_candidates = self.root / "_runtime" / "research" / "candidates.json"
        self.runtime_decisions = self.root / "_runtime" / "research" / "decision-receipts.json"
        self.journal = self.runtime / "write-ahead-journal.json"
        self.now = now

    def path(self, relative: str) -> Path:
        relative = safe_relative(relative)
        return safe_join(self.root, relative)

    def git(self, *arguments: str) -> str | None:
        try:
            result = subprocess.run(
                ["git", *arguments], cwd=self.project_root, capture_output=True,
                text=True, timeout=10, check=False,
            )
        except (OSError, subprocess.TimeoutExpired):
            return None
        return result.stdout.strip() if result.returncode == 0 else None

    def read_bytes(self, relative: str) -> bytes | None:
        path = self.path(relative)
        return path.read_bytes() if path.is_file() else None

    def document(self, relative: str, default: Any) -> Any:
        return load_json(self.path(relative), default)

    def protected_digest(self) -> str:
        records: list[dict[str, Any]] = []
        scopes = [self.root / "project", self.root / "skills" / "project-memory", self.root / "skills" / "project-local"]
        for scope in scopes:
            if not scope.exists():
                continue
            for path in sorted(scope.rglob("*"), key=lambda item: item.as_posix()):
                if path.is_dir():
                    continue
                relative = path.relative_to(self.root).as_posix()
                if path.is_symlink():
                    records.append({"path": relative, "type": "symlink", "target": os.readlink(path)})
                elif path.is_file():
                    records.append({"path": relative, "type": "file", "sha256": sha256_bytes(path.read_bytes())})
        return canonical_hash(records)

    def budget(self) -> int:
        settings = self.document("project/skill-config.json", {})
        value = settings.get("budgets", {}).get("max_snapshot_bytes", 10 * 1024 * 1024)
        return int(value) if isinstance(value, int) and not isinstance(value, bool) else 10 * 1024 * 1024

    def runtime_candidate_records(self) -> list[dict[str, Any]]:
        document = load_json(self.runtime_candidates, {"schema_version": 1, "candidates": []})
        records = document.get("candidates") if isinstance(document, dict) else []
        return records if isinstance(records, list) else []

    def runtime_decision_records(self) -> list[dict[str, Any]]:
        document = load_json(self.runtime_decisions, {"schema_version": 1, "receipts": []})
        records = document.get("receipts") if isinstance(document, dict) else []
        return records if isinstance(records, list) else []

    def persist_runtime_candidate(self, candidate: dict[str, Any]) -> None:
        key = f"{candidate.get('id')}@{candidate.get('source', {}).get('commit')}"
        records = {
            f"{item.get('id')}@{item.get('source', {}).get('commit')}": item
            for item in self.runtime_candidate_records()
            if isinstance(item, dict)
        }
        records[key] = candidate
        atomic_json(
            self.runtime_candidates,
            {"schema_version": 1, "authority": "runtime-research-state", "candidates": [records[item] for item in sorted(records)]},
        )

    def persist_runtime_decision(self, receipt: dict[str, Any]) -> None:
        records = self.runtime_decision_records()
        if any(item.get("id") == receipt.get("id") for item in records if isinstance(item, dict)):
            return
        atomic_json(
            self.runtime_decisions,
            {"schema_version": 1, "authority": "runtime-research-history", "receipts": [*records, receipt]},
        )

    def clean_head(self) -> tuple[str | None, list[str]]:
        head = self.git("rev-parse", "HEAD")
        dirty = (self.git("status", "--porcelain") or "").splitlines()
        return head, dirty

    def base_documents(self) -> dict[str, Any]:
        return {
            REGISTRY: self.document(REGISTRY, {}),
            DESCRIPTORS: self.document(DESCRIPTORS, {"schema_version": 1, "agent_os_version": "", "capabilities": []}),
            CAPABILITY_DECISIONS: self.document(CAPABILITY_DECISIONS, {"schema_version": 1, "receipts": []}),
            LIFECYCLE_LEDGER: self.document(LIFECYCLE_LEDGER, {"schema_version": 1, "append_only": True, "receipts": []}),
            CANDIDATES: self.document(CANDIDATES, {"schema_version": 1, "authority": "research-candidates-only", "candidates": []}),
            RESEARCH_DECISIONS: self.document(RESEARCH_DECISIONS, {"schema_version": 1, "append_only": True, "receipts": []}),
            VENDOR_LOCK: self.document(VENDOR_LOCK, {"schema_version": 1, "generated_at": iso_time(self.now()), "packages": [], "research_sources": []}),
            ROUTING_CORPUS: self.document(ROUTING_CORPUS, {"schema_version": 1, "cases": []}),
        }

    def ownership(self) -> dict[str, Any]:
        return self.document("core/contracts/ownership-policy.json", {})

    @staticmethod
    def matches_scope(relative: str, scope: str) -> bool:
        if scope.endswith("/**"):
            prefix = scope[:-3].rstrip("/")
            return relative == prefix or relative.startswith(prefix + "/")
        return fnmatch.fnmatch(relative, scope)

    def owner(self, relative: str) -> str:
        policy = self.ownership()
        if relative == policy.get("manifest_self"):
            return "manifest"
        if any(self.matches_scope(relative, scope) for scope in policy.get("application_owned_scopes", [])):
            return "application"
        if any(self.matches_scope(relative, scope) for scope in policy.get("runtime_scopes", [])):
            return "runtime"
        return "release" if relative.split("/", 1)[0] in set(policy.get("release_owned_roots", [])) else "unclassified"

    def release_entries_with_overlay(self, desired: dict[str, bytes | None]) -> tuple[list[dict[str, Any]], list[str]]:
        entries: dict[str, dict[str, Any]] = {}
        unclassified: list[str] = []
        overlay = set(desired)
        for path in sorted(self.root.rglob("*"), key=lambda item: item.as_posix()):
            if not (path.is_file() or path.is_symlink()):
                continue
            relative = path.relative_to(self.root).as_posix()
            if relative in overlay:
                continue
            owner = self.owner(relative)
            if owner == "unclassified":
                unclassified.append(relative)
                continue
            if owner != "release":
                continue
            if path.is_symlink():
                target = os.readlink(path)
                resolved = path.resolve(strict=False)
                within = resolved == self.root or self.root in resolved.parents
                entries[relative] = {
                    "path": relative,
                    "type": "symlink",
                    "sha256": sha256_bytes(target.encode("utf-8")),
                    "target": target,
                    "target_within_release": within,
                }
            else:
                entries[relative] = {"path": relative, "type": "file", "sha256": sha256_bytes(path.read_bytes())}
        for relative, content in desired.items():
            owner = self.owner(relative)
            if owner == "unclassified" and content is not None:
                unclassified.append(relative)
            elif owner == "release" and content is not None:
                entries[relative] = {"path": relative, "type": "file", "sha256": sha256_bytes(content)}
        return [entries[path] for path in sorted(entries)], sorted(set(unclassified))

    def render_working_manifest(self, desired: dict[str, bytes | None], created_at: str, release_key: str) -> bytes:
        entries, unclassified = self.release_entries_with_overlay(desired)
        if unclassified:
            raise ValueError(f"unclassified stable paths: {', '.join(unclassified)}")
        unsafe = [item["path"] for item in entries if item.get("type") == "symlink" and item.get("target_within_release") is not True]
        if unsafe:
            raise ValueError(f"unsafe release symlinks: {', '.join(unsafe)}")
        policy = self.ownership()
        registry = json.loads(desired.get(REGISTRY, self.read_bytes(REGISTRY) or b"{}"))
        source_locator = self.git("remote", "get-url", "origin")
        manifest = {
            "schema_version": 1,
            "agent_os_version": registry.get("version"),
            "release_id": f"aos10-working-{release_key[:16]}",
            "created_at": created_at,
            "hash_algorithm": "sha256",
            "provenance": {
                "status": "working-baseline",
                "source_locator": source_locator,
                "source_commit": None,
                "created_from_repository_head": self.git("rev-parse", "HEAD"),
            },
            "excluded_scopes": [*policy.get("application_owned_scopes", []), *policy.get("runtime_scopes", [])],
            "vendor_lock": VENDOR_LOCK,
            "entries": entries,
        }
        return json_bytes(manifest)

    def verify_working_manifest(self) -> bool:
        manifest = self.document(MANIFEST, {})
        current_entries, unclassified = self.release_entries_with_overlay({})
        expected = manifest.get("entries") if isinstance(manifest, dict) else None
        return (
            isinstance(expected, list)
            and expected == current_entries
            and not unclassified
            and manifest.get("provenance", {}).get("status") == "working-baseline"
            and manifest.get("provenance", {}).get("source_commit") is None
        )

    def validate_candidate_for_activation(self, candidate: Any) -> list[dict[str, Any]]:
        errors = validate_candidate(candidate)
        if not isinstance(candidate, dict):
            return errors
        if candidate.get("state") != "recommended":
            errors.append({"code": "CANDIDATE_NOT_RECOMMENDED", "state": candidate.get("state")})
        if candidate.get("recommendation") not in ALLOWED_MODES:
            errors.append({"code": "INTEGRATION_MODE_NOT_ACTIVATABLE", "mode": candidate.get("recommendation")})
        recommendation = candidate.get("recommendation")
        gates = candidate.get("gate_results") if isinstance(candidate.get("gate_results"), list) else []
        for gate in gates:
            if gate.get("status") in {"block", "quarantine"}:
                if recommendation == "adapt-local-principles" and gate.get("gate") == "framework-conflict" and gate.get("status") == "block":
                    continue
                errors.append({"code": "CANDIDATE_GATE_NOT_PASSING", "gate": gate.get("gate"), "status": gate.get("status")})
        source = candidate.get("source") if isinstance(candidate.get("source"), dict) else {}
        if not FULL_COMMIT.fullmatch(str(source.get("commit", ""))):
            errors.append({"code": "FULL_COMMIT_REQUIRED"})
        if not source.get("license"):
            errors.append({"code": "LICENSE_REQUIRED"})
        allowed_licenses = set(self.document("research/research-policy.json", {}).get("license", {}).get("vendor_allowlist", []))
        if source.get("license") not in allowed_licenses:
            errors.append({"code": "LICENSE_NOT_ALLOWED", "license": source.get("license")})
        inventory = candidate.get("inventory") if isinstance(candidate.get("inventory"), dict) else {}
        files = inventory.get("files") if isinstance(inventory.get("files"), list) else []
        expected_snapshot = sha256_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode("utf-8"))
        if source.get("snapshot_sha256") != expected_snapshot:
            errors.append({"code": "CANDIDATE_SNAPSHOT_HASH_INVALID"})
        shadow = candidate.get("shadow_eval") if isinstance(candidate.get("shadow_eval"), dict) else {}
        if shadow.get("status") != "passing":
            errors.append({"code": "SHADOW_EVAL_NOT_PASSING"})
        return errors

    def validate_descriptor(self, descriptor: Any) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        required = {
            "id", "version", "lifecycle_state", "summary", "when_to_use", "not_for",
            "integration_mode", "source", "risk", "permissions", "dependencies",
            "conflicts", "token_profile", "eval", "decision_ref",
        }
        if not isinstance(descriptor, dict) or set(descriptor) != required:
            return [{"code": "DESCRIPTOR_FIELDS_INVALID"}]
        if not SAFE_ID.fullmatch(str(descriptor.get("id", ""))):
            errors.append({"code": "CAPABILITY_ID_INVALID"})
        if descriptor.get("lifecycle_state") not in ALLOWED_STATES:
            errors.append({"code": "CAPABILITY_STATE_INVALID"})
        if descriptor.get("integration_mode") not in INTEGRATION_MODES:
            errors.append({"code": "INTEGRATION_MODE_INVALID"})
        if not isinstance(descriptor.get("summary"), str) or not 10 <= len(descriptor["summary"]) <= 240:
            errors.append({"code": "SUMMARY_INVALID"})
        if not isinstance(descriptor.get("when_to_use"), list) or not descriptor["when_to_use"]:
            errors.append({"code": "WHEN_TO_USE_REQUIRED"})
        if not isinstance(descriptor.get("not_for"), list) or not descriptor["not_for"]:
            errors.append({"code": "NOT_FOR_REQUIRED"})
        permissions = descriptor.get("permissions")
        if not isinstance(permissions, dict) or set(permissions) != PERMISSION_FIELDS:
            errors.append({"code": "PERMISSIONS_INVALID"})
        evaluation = descriptor.get("eval") if isinstance(descriptor.get("eval"), dict) else {}
        if evaluation.get("status") != "passing" or not evaluation.get("case_ids"):
            errors.append({"code": "CAPABILITY_EVAL_NOT_PASSING"})
        return errors

    def inventory_files(self, candidate: dict[str, Any]) -> dict[str, str]:
        files = candidate.get("inventory", {}).get("files", [])
        return {
            str(item.get("path")): str(item.get("sha256"))
            for item in files
            if isinstance(item, dict) and item.get("type") == "file" and SHA256.fullmatch(str(item.get("sha256", "")))
        }

    def prepare_assembly_files(self, candidate: dict[str, Any], assembly: dict[str, Any], mode: str, capability_id: str) -> tuple[dict[str, bytes], list[dict[str, Any]]]:
        errors: list[dict[str, Any]] = []
        output: dict[str, bytes] = {}
        inventory = self.inventory_files(candidate)
        expected_prefix = f"vendor/{candidate['id']}/" if mode == "vendor-pin" else f"skills/{capability_id}/"
        records = assembly.get("files") if isinstance(assembly.get("files"), list) else []
        if not records:
            return {}, [{"code": "ASSEMBLY_FILES_REQUIRED"}]
        total = 0
        has_skill = False
        has_license = False
        for item in records:
            if not isinstance(item, dict):
                errors.append({"code": "ASSEMBLY_FILE_INVALID"})
                continue
            try:
                target = safe_relative(str(item.get("target", "")))
            except ValueError:
                errors.append({"code": "ASSEMBLY_TARGET_UNSAFE", "target": item.get("target")})
                continue
            if not target.startswith(expected_prefix) or target in CONTROL_DOCUMENTS:
                errors.append({"code": "ASSEMBLY_TARGET_OUTSIDE_MODE_SCOPE", "target": target})
                continue
            if Path(target).suffix.lower() in SCRIPT_SUFFIXES:
                errors.append({"code": "EXECUTABLE_CONTENT_NOT_ACTIVATABLE", "target": target})
            content_value = item.get("content")
            if not isinstance(content_value, str):
                errors.append({"code": "ASSEMBLY_CONTENT_MUST_BE_TEXT", "target": target})
                continue
            content = content_value.encode("utf-8")
            total += len(content)
            if target.endswith("/SKILL.md"):
                has_skill = True
            if Path(target).name.upper() in {"LICENSE", "LICENSE.MD", "COPYING", "NOTICE"}:
                has_license = True
            if mode == "vendor-pin":
                source_path = str(item.get("source_path", ""))
                actual = sha256_bytes(content)
                if inventory.get(source_path) != actual:
                    errors.append({"code": "VENDOR_BYTE_PROVENANCE_MISMATCH", "target": target, "source_path": source_path})
            output[target] = content
        if total > self.budget():
            errors.append({"code": "ASSEMBLY_BUDGET_EXCEEDED", "bytes": total, "maximum": self.budget()})
        if not has_skill:
            errors.append({"code": "SKILL_MD_REQUIRED"})
        if mode == "vendor-pin" and not has_license:
            errors.append({"code": "VENDOR_LICENSE_FILE_REQUIRED"})
        if mode == "adapt-local-principles":
            principles = assembly.get("derived_principles")
            upstream_hashes = set(inventory.values())
            if not isinstance(principles, list) or not principles or any(not isinstance(item, str) or len(item) < 10 for item in principles):
                errors.append({"code": "DERIVED_PRINCIPLES_REQUIRED"})
            if any(sha256_bytes(content) in upstream_hashes for content in output.values()):
                errors.append({"code": "PRINCIPLES_MODE_CANNOT_COPY_UPSTREAM_BYTES"})
        if len(output) != len(records):
            errors.append({"code": "ASSEMBLY_TARGET_DUPLICATED"})
        return output, errors

    def route_from_documents(self, prompt: str, registry: dict[str, Any], descriptors_document: dict[str, Any]) -> str:
        normalized = prompt.lower()
        prompt_tokens = tokens(prompt)
        descriptors = {item.get("id"): item for item in descriptors_document.get("capabilities", []) if isinstance(item, dict)}
        routes: dict[str, dict[str, Any]] = {}
        for group in ("capabilities", "vendor_skills"):
            for capability_id, route in (registry.get(group) or {}).items():
                if isinstance(route, dict):
                    routes[capability_id] = route
        ranked: list[tuple[int, str]] = []
        for capability_id, route in routes.items():
            descriptor = descriptors.get(capability_id, {})
            if descriptor.get("lifecycle_state") != "active":
                continue
            trigger_values = route.get("triggers", route.get("high_triggers", []))
            matches = [value for value in trigger_values if trigger_matches_text(value, normalized, prompt_tokens)]
            score = 70 + min(20, (len(matches) - 1) * 10) if matches else 0
            if capability_id.replace("_", " ").replace("-", " ") in normalized:
                score += 25
            positive = " ".join([str(descriptor.get("summary", "")), *descriptor.get("when_to_use", [])])
            score += min(25, len(prompt_tokens & tokens(positive)) * 5)
            ranked.append((max(0, min(100, score)), capability_id))
        ranked.sort(reverse=True)
        minimum = 55
        best = ranked[0] if ranked else (0, "standard_feature")
        return best[1] if best[0] >= minimum else "standard_feature"

    def validate_shadow(self, capability_id: str, registry: dict[str, Any], descriptors: dict[str, Any], routing: dict[str, Any]) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        positives = routing.get("positive") if isinstance(routing.get("positive"), list) else []
        negatives = routing.get("negative") if isinstance(routing.get("negative"), list) else []
        if not positives or not negatives:
            return [{"code": "POSITIVE_AND_NEGATIVE_ROUTING_CASES_REQUIRED"}]
        for prompt in positives:
            if not isinstance(prompt, str) or self.route_from_documents(prompt, registry, descriptors) != capability_id:
                errors.append({"code": "PROPOSED_POSITIVE_ROUTE_FAILED", "prompt_sha256": sha256_bytes(str(prompt).encode())})
        for prompt in negatives:
            if not isinstance(prompt, str) or self.route_from_documents(prompt, registry, descriptors) == capability_id:
                errors.append({"code": "PROPOSED_NEGATIVE_ROUTE_FAILED", "prompt_sha256": sha256_bytes(str(prompt).encode())})
        return errors

    def validate_snapshot(self, documents: dict[str, Any], extra_files: dict[str, bytes]) -> list[dict[str, Any]]:
        errors: list[dict[str, Any]] = []
        registry = documents[REGISTRY]
        descriptor_document = documents[DESCRIPTORS]
        descriptors = descriptor_document.get("capabilities", []) if isinstance(descriptor_document, dict) else []
        descriptor_map = {item.get("id"): item for item in descriptors if isinstance(item, dict)}
        routes = {**(registry.get("capabilities") or {}), **(registry.get("vendor_skills") or {})}
        if set(routes) != set(descriptor_map):
            errors.append({"code": "ROUTE_DESCRIPTOR_COVERAGE_INVALID", "routes": sorted(routes), "descriptors": sorted(descriptor_map)})
        known_decisions: set[str] = set()
        for receipt in documents[CAPABILITY_DECISIONS].get("receipts", []):
            if not isinstance(receipt, dict) or not receipt_valid(receipt):
                errors.append({"code": "CAPABILITY_DECISION_INVALID", "id": receipt.get("id") if isinstance(receipt, dict) else None})
            elif receipt.get("id") in known_decisions:
                errors.append({"code": "CAPABILITY_DECISION_DUPLICATED", "id": receipt.get("id")})
            else:
                known_decisions.add(receipt["id"])
        base_evals = self.document("evals/agent-os-evals.json", {})
        corpus_ids = {
            case.get("id") for case in documents[ROUTING_CORPUS].get("cases", [])
            if isinstance(case, dict) and isinstance(case.get("id"), str)
        }
        corpus_ids.update(
            case.get("id") for case in base_evals.get("cases", [])
            if isinstance(case, dict) and isinstance(case.get("id"), str)
        )
        for capability_id, descriptor in descriptor_map.items():
            errors.extend({**error, "id": capability_id} for error in self.validate_descriptor(descriptor))
            if descriptor.get("decision_ref") not in known_decisions:
                errors.append({"code": "CAPABILITY_DECISION_MISSING", "id": capability_id})
            for case_id in descriptor.get("eval", {}).get("case_ids", []):
                if case_id not in corpus_ids and not str(case_id).startswith(("route-", "router-v2-")):
                    errors.append({"code": "CAPABILITY_EVAL_CASE_MISSING", "id": capability_id, "case_id": case_id})
            for dependency in descriptor.get("dependencies", []):
                if dependency in extra_files:
                    continue
                if not self.path(str(dependency)).exists():
                    errors.append({"code": "CAPABILITY_DEPENDENCY_MISSING", "id": capability_id, "path": dependency})
        referenced_paths: set[str] = set()
        for descriptor in descriptor_map.values():
            referenced_paths.update(str(item) for item in descriptor.get("dependencies", []))
        for route in routes.values():
            referenced_paths.update(str(item) for item in route.get("load", []))
            if route.get("path"):
                referenced_paths.add(f"{route['path']}/SKILL.md")
        for relative in extra_files:
            if relative.endswith("/SKILL.md") and relative not in referenced_paths:
                errors.append({"code": "INSTALLED_SKILL_ORPHANED", "path": relative})

        packages = documents[VENDOR_LOCK].get("packages", [])
        package_ids: set[str] = set()
        package_by_root: dict[str, dict[str, Any]] = {}
        for package in packages if isinstance(packages, list) else []:
            package_id = package.get("id") if isinstance(package, dict) else None
            root = package.get("root") if isinstance(package, dict) else None
            if not isinstance(package_id, str) or package_id in package_ids or not isinstance(root, str):
                errors.append({"code": "VENDOR_PACKAGE_ID_OR_ROOT_INVALID", "id": package_id})
                continue
            package_ids.add(package_id)
            package_by_root[root] = package
            if not FULL_COMMIT.fullmatch(str(package.get("commit", ""))) or not package.get("license"):
                errors.append({"code": "VENDOR_PACKAGE_PROVENANCE_INVALID", "id": package_id})
            for relative, expected_hash in (package.get("files") or {}).items():
                content = extra_files.get(relative)
                if content is None:
                    content = self.read_bytes(relative)
                if content is None or sha256_bytes(content) != expected_hash:
                    errors.append({"code": "VENDOR_PACKAGE_FILE_HASH_INVALID", "id": package_id, "path": relative})
        for capability_id, route in (registry.get("vendor_skills") or {}).items():
            root = route.get("path") if isinstance(route, dict) else None
            package = package_by_root.get(str(root))
            descriptor = descriptor_map.get(capability_id, {})
            if not package or descriptor.get("source", {}).get("commit") != package.get("commit"):
                errors.append({"code": "VENDOR_ROUTE_PACKAGE_MISMATCH", "id": capability_id})
        lifecycle_ids: set[str] = set()
        for receipt in documents[LIFECYCLE_LEDGER].get("receipts", []):
            if not isinstance(receipt, dict) or not receipt_valid(receipt):
                errors.append({"code": "LIFECYCLE_RECEIPT_INVALID"})
            elif receipt.get("id") in lifecycle_ids:
                errors.append({"code": "LIFECYCLE_RECEIPT_DUPLICATED", "id": receipt.get("id")})
            else:
                lifecycle_ids.add(receipt["id"])
        return errors

    def build_integration(self, candidate: dict[str, Any], assembly: dict[str, Any], created_at: str) -> tuple[dict[str, bytes], dict[str, Any], list[dict[str, Any]]]:
        errors = self.validate_candidate_for_activation(candidate)
        if not isinstance(assembly, dict) or assembly.get("schema_version") != 1:
            return {}, {}, [*errors, {"code": "ASSEMBLY_SCHEMA_INVALID"}]
        if assembly.get("candidate_id") != candidate.get("id"):
            errors.append({"code": "ASSEMBLY_CANDIDATE_MISMATCH"})
        capability_id = str(assembly.get("capability_id", ""))
        if not SAFE_ID.fullmatch(capability_id):
            errors.append({"code": "CAPABILITY_ID_INVALID"})
        mode = str(assembly.get("integration_mode", ""))
        if mode not in ALLOWED_MODES or mode != candidate.get("recommendation"):
            errors.append({"code": "ASSEMBLY_INTEGRATION_MODE_INVALID", "mode": mode})
        files, file_errors = self.prepare_assembly_files(candidate, assembly, mode, capability_id)
        errors.extend(file_errors)
        if errors:
            return {}, {}, errors

        documents = self.base_documents()
        registry = deepcopy(documents[REGISTRY])
        descriptors_document = deepcopy(documents[DESCRIPTORS])
        decision_document = deepcopy(documents[CAPABILITY_DECISIONS])
        lifecycle_document = deepcopy(documents[LIFECYCLE_LEDGER])
        candidates_document = deepcopy(documents[CANDIDATES])
        research_decisions = deepcopy(documents[RESEARCH_DECISIONS])
        vendor_lock = deepcopy(documents[VENDOR_LOCK])
        corpus = deepcopy(documents[ROUTING_CORPUS])

        existing_descriptors = {
            item.get("id"): item for item in descriptors_document.get("capabilities", []) if isinstance(item, dict)
        }
        operation = "update" if capability_id in existing_descriptors else "integrate"
        if operation == "update" and existing_descriptors[capability_id].get("integration_mode") != mode:
            errors.append({"code": "UPDATE_INTEGRATION_MODE_CHANGE_REJECTED"})

        routing = assembly.get("routing") if isinstance(assembly.get("routing"), dict) else {}
        route = assembly.get("route") if isinstance(assembly.get("route"), dict) else {}
        if mode == "vendor-pin":
            required_route = {"path", "group", "role", "high_triggers"}
            if set(route) != required_route or route.get("role") != "primary" or not route.get("high_triggers"):
                errors.append({"code": "VENDOR_ROUTE_INVALID"})
        else:
            required_route = {"mode", "triggers", "load", "checks"}
            if set(route) != required_route or route.get("mode") not in {"FAST", "STANDARD", "DEEP"} or not route.get("triggers"):
                errors.append({"code": "LOCAL_ROUTE_INVALID"})
        if errors:
            return {}, {}, errors

        decision_seed = {
            "candidate_id": candidate["id"], "capability_id": capability_id,
            "snapshot": candidate["source"]["snapshot_sha256"], "created_at": created_at,
            "operation": operation, "assembly": canonical_hash(assembly),
        }
        decision_id = f"aos10-{candidate['id']}-{canonical_hash(decision_seed)[:12]}"
        rationale = str(assembly.get("rationale", ""))
        if len(rationale) < 10:
            errors.append({"code": "INTEGRATION_RATIONALE_REQUIRED"})
        decision_receipt = {
            "id": decision_id,
            "candidate_id": candidate["id"],
            "capability_ids": [capability_id],
            "decided_at": created_at,
            "decision": mode,
            "evidence": [
                f"candidate-snapshot:{candidate['source']['snapshot_sha256']}",
                "hard-gates:passed",
                "shadow-routing:passed",
            ],
            "rationale": rationale,
            "constraints": ["No upstream executable content is activated.", "Commit and push remain separately approved."],
            "supersedes": existing_descriptors.get(capability_id, {}).get("decision_ref") if operation == "update" else None,
        }
        decision_receipt["content_sha256"] = normalized_receipt_hash(decision_receipt)

        descriptor = deepcopy(assembly.get("descriptor"))
        source = candidate["source"]
        evaluation_id = f"aos10-{capability_id}-{canonical_hash(routing)[:12]}"
        descriptor.update(
            {
                "id": capability_id,
                "lifecycle_state": "active",
                "integration_mode": mode,
                "source": {
                    "kind": "vendor" if mode == "vendor-pin" else "local",
                    "repository": source.get("repository"),
                    "commit": source.get("commit"),
                    "license": source.get("license"),
                    "provenance_ref": f"routing/capability-decisions.json#{decision_id}",
                },
                "eval": {"status": "passing", "case_ids": [evaluation_id]},
                "decision_ref": decision_id,
            }
        )
        errors.extend(self.validate_descriptor(descriptor))

        existing_descriptors[capability_id] = descriptor
        descriptors_document["capabilities"] = [existing_descriptors[key] for key in sorted(existing_descriptors)]
        registry.setdefault("capabilities", {}).pop(capability_id, None)
        registry.setdefault("vendor_skills", {}).pop(capability_id, None)
        if mode == "vendor-pin":
            registry["vendor_skills"][capability_id] = route
        else:
            registry["capabilities"][capability_id] = route

        shadow_errors = self.validate_shadow(capability_id, registry, descriptors_document, routing)
        errors.extend(shadow_errors)
        if errors:
            return {}, {}, errors

        decision_document.setdefault("receipts", []).append(decision_receipt)
        candidate_after = deepcopy(candidate)
        candidate_after["target_capability_id"] = capability_id
        candidate_after["state"] = "active"
        candidate_after.setdefault("decision_history", []).extend(
            {"state": state, "at": created_at, "actor": "capability-lifecycle"}
            for state in ("approval-pending", "integrating", "active")
        )
        lifecycle_receipt = {
            "schema_version": 1,
            "id": f"lifecycle-{canonical_hash(decision_seed)[:24]}",
            "candidate_id": candidate["id"],
            "capability_id": capability_id,
            "action": operation,
            "state": "active",
            "integration_mode": mode,
            "at": created_at,
            "decision_ref": decision_id,
            "source_snapshot_sha256": source["snapshot_sha256"],
            "eval_case_ids": [evaluation_id],
            "manifest_refresh_required": True,
            "commit_created": False,
            "push_performed": False,
        }
        lifecycle_receipt["content_sha256"] = receipt_hash(lifecycle_receipt)
        lifecycle_document.setdefault("receipts", []).append(lifecycle_receipt)
        corpus_by_id = {item.get("id"): item for item in corpus.get("cases", []) if isinstance(item, dict)}
        corpus_by_id[evaluation_id] = {
            "id": evaluation_id,
            "capability_id": capability_id,
            "positive": routing["positive"],
            "negative": routing["negative"],
            "method": "proposed-portfolio-shadow-v1",
            "status": "passing",
        }
        corpus["cases"] = [corpus_by_id[key] for key in sorted(corpus_by_id)]

        if mode == "vendor-pin":
            package_id = candidate["id"]
            package_root = f"vendor/{package_id}"
            package_files = {path: sha256_bytes(content) for path, content in sorted(files.items())}
            license_paths = [path for path in package_files if Path(path).name.upper() in {"LICENSE", "LICENSE.MD", "COPYING", "NOTICE"}]
            package = {
                "id": package_id,
                "root": package_root,
                "repository": source["repository"],
                "commit": source["commit"],
                "license": source["license"],
                "license_path": license_paths[0],
                "integration": "vendor-pin",
                "excluded_upstream_components": assembly.get("excluded_upstream_components", []),
                "files": package_files,
            }
            packages = {item.get("id"): item for item in vendor_lock.get("packages", []) if isinstance(item, dict)}
            packages[package_id] = package
            vendor_lock["packages"] = [packages[key] for key in sorted(packages)]
            vendor_lock["generated_at"] = created_at

        documents = {
            REGISTRY: registry,
            DESCRIPTORS: descriptors_document,
            CAPABILITY_DECISIONS: decision_document,
            LIFECYCLE_LEDGER: lifecycle_document,
            CANDIDATES: candidates_document,
            RESEARCH_DECISIONS: research_decisions,
            VENDOR_LOCK: vendor_lock,
            ROUTING_CORPUS: corpus,
        }
        errors.extend(self.validate_snapshot(documents, files))
        if errors:
            return {}, {}, errors
        desired: dict[str, bytes | None] = {**{path: json_bytes(value) for path, value in documents.items()}, **files}
        desired[MANIFEST] = self.render_working_manifest(desired, created_at, lifecycle_receipt["id"])
        metadata = {
            "operation": f"capability-{operation}",
            "candidate_id": candidate["id"],
            "capability_id": capability_id,
            "integration_mode": mode,
            "decision_id": decision_id,
            "lifecycle_receipt_id": lifecycle_receipt["id"],
            "eval_case_id": evaluation_id,
            "candidate_sha256": canonical_hash(candidate),
            "guard_hashes": {
                relative: sha256_bytes(self.read_bytes(relative) or b"")
                for relative in (
                    "research/research-policy.json",
                    "routing/capability-policy.json",
                    "core/contracts/ownership-policy.json",
                    "evals/agent-os-evals.json",
                )
            },
            "runtime_candidate": candidate_after,
            "runtime_decision": decision_receipt,
        }
        return desired, metadata, []

    def diff_for(self, before: bytes | None, after: bytes | None, relative: str) -> str:
        before_text = (before or b"").decode("utf-8", errors="replace").splitlines(keepends=True)
        after_text = (after or b"").decode("utf-8", errors="replace").splitlines(keepends=True)
        return "".join(difflib.unified_diff(before_text, after_text, fromfile=f"a/.agents/{relative}", tofile=f"b/.agents/{relative}"))

    def create_plan(self, desired: dict[str, bytes | None], metadata: dict[str, Any], expiry_seconds: int = 900, allow_dirty: bool = False) -> dict[str, Any]:
        head, dirty = self.clean_head()
        if not head:
            return {"ok": False, "reason_codes": ["GIT_HEAD_UNAVAILABLE"]}
        if dirty and not allow_dirty:
            return {"ok": False, "reason_codes": ["DIRTY_GIT"], "dirty": dirty}
        if not 60 <= expiry_seconds <= 3600:
            return {"ok": False, "reason_codes": ["PLAN_EXPIRY_INVALID"]}
        now = self.now()
        changes: list[dict[str, Any]] = []
        exact_diff = ""
        for relative in sorted(desired):
            before = self.read_bytes(relative)
            after = desired[relative]
            if before == after:
                continue
            changes.append(
                {
                    "path": relative,
                    "before_sha256": sha256_bytes(before) if before is not None else None,
                    "after_sha256": sha256_bytes(after) if after is not None else None,
                    "before_base64": encoded(before),
                    "after_base64": encoded(after),
                }
            )
            exact_diff += self.diff_for(before, after, relative)
        if not changes:
            return {"ok": False, "reason_codes": ["NO_CHANGES"]}
        plan_input = {
            **metadata,
            "git_head": head,
            "protected_digest": self.protected_digest(),
            "created_at": iso_time(now),
            "expires_at": iso_time(now + timedelta(seconds=expiry_seconds)),
            "changes": changes,
            "allow_dirty": allow_dirty,
        }
        plan_id = canonical_hash(plan_input)[:24]
        plan = {
            "schema_version": 1,
            "plan_id": plan_id,
            "status": "pending-approval",
            "risk": "release-owned-capability-lifecycle",
            "requires": ["human-approval", "exact-diff-review", "separate-content-commit", "separate-manifest-commit"],
            "input": plan_input,
            "exact_diff": exact_diff,
            "manifest_refresh_required": True,
            "commit_preview": {"enabled": False, "commit_created": False, "push_performed": False},
        }
        atomic_json(self.plans / f"{plan_id}.json", plan)
        return {"ok": True, "plan": plan}

    def plan_integration(self, candidate: Any, assembly: Any, expiry_seconds: int | None = None) -> dict[str, Any]:
        created_at = iso_time(self.now())
        desired, metadata, errors = self.build_integration(candidate, assembly, created_at)
        if errors:
            return {"ok": False, "reason_codes": ["INTEGRATION_VALIDATION_FAILED"], "errors": errors}
        lifetime = expiry_seconds if expiry_seconds is not None else 900
        try:
            return self.create_plan(desired, metadata, lifetime)
        except (OSError, ValueError) as exc:
            return {"ok": False, "reason_codes": ["INTEGRATION_PATH_OR_IO_REJECTED"], "error": str(exc)}

    def compare_update(self, capability_id: str, candidate: Any) -> dict[str, Any]:
        descriptors = self.document(DESCRIPTORS, {}).get("capabilities", [])
        current = next((item for item in descriptors if item.get("id") == capability_id), None)
        if not isinstance(current, dict):
            return {"ok": False, "reason_codes": ["CAPABILITY_NOT_FOUND"]}
        errors = self.validate_candidate_for_activation(candidate)
        source = candidate.get("source", {}) if isinstance(candidate, dict) else {}
        current_source = current.get("source", {})
        same_pin = bool(source.get("commit") and source.get("commit") == current_source.get("commit"))
        return {
            "ok": not errors,
            "capability_id": capability_id,
            "current": {
                "version": current.get("version"),
                "commit": current_source.get("commit"),
                "license": current_source.get("license"),
                "decision_ref": current.get("decision_ref"),
            },
            "candidate": {
                "id": candidate.get("id") if isinstance(candidate, dict) else None,
                "commit": source.get("commit"),
                "license": source.get("license"),
                "snapshot_sha256": source.get("snapshot_sha256"),
                "recommendation": candidate.get("recommendation") if isinstance(candidate, dict) else None,
            },
            "same_pin": same_pin,
            "eligible_for_plan": not errors and not same_pin,
            "old_pin_remains_active_until_apply": True,
            "errors": errors,
        }

    def plan_state_change(self, capability_id: str, state: str, replacement: str | None = None, expiry_seconds: int = 900) -> dict[str, Any]:
        if not SAFE_ID.fullmatch(capability_id) or state not in ALLOWED_STATES - {"active"}:
            return {"ok": False, "reason_codes": ["STATE_CHANGE_INVALID"]}
        documents = self.base_documents()
        descriptors = documents[DESCRIPTORS].get("capabilities", [])
        target = next((item for item in descriptors if item.get("id") == capability_id), None)
        if not isinstance(target, dict):
            return {"ok": False, "reason_codes": ["CAPABILITY_NOT_FOUND"]}
        if replacement and replacement not in {item.get("id") for item in descriptors}:
            return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_NOT_FOUND"]}
        if replacement == capability_id:
            return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_SELF_REFERENCE"]}
        if replacement:
            replacement_descriptor = next(item for item in descriptors if item.get("id") == replacement)
            if replacement_descriptor.get("lifecycle_state") != "active":
                return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_NOT_ACTIVE"]}
        target["lifecycle_state"] = state
        now = iso_time(self.now())
        receipt = {
            "schema_version": 1,
            "id": f"lifecycle-{canonical_hash({'capability': capability_id, 'state': state, 'at': now})[:24]}",
            "candidate_id": None,
            "capability_id": capability_id,
            "action": "state-change",
            "state": state,
            "integration_mode": target.get("integration_mode"),
            "at": now,
            "decision_ref": target.get("decision_ref"),
            "source_snapshot_sha256": None,
            "eval_case_ids": target.get("eval", {}).get("case_ids", []),
            "replacement": replacement,
            "manifest_refresh_required": True,
            "commit_created": False,
            "push_performed": False,
        }
        receipt["content_sha256"] = receipt_hash(receipt)
        documents[LIFECYCLE_LEDGER].setdefault("receipts", []).append(receipt)
        errors = self.validate_snapshot(documents, {})
        if errors:
            return {"ok": False, "reason_codes": ["STATE_CHANGE_VALIDATION_FAILED"], "errors": errors}
        desired: dict[str, bytes | None] = {
            DESCRIPTORS: json_bytes(documents[DESCRIPTORS]),
            LIFECYCLE_LEDGER: json_bytes(documents[LIFECYCLE_LEDGER]),
        }
        desired[MANIFEST] = self.render_working_manifest(desired, now, receipt["id"])
        runtime_candidates = [
            item for item in self.runtime_candidate_records()
            if item.get("target_capability_id") == capability_id and item.get("state") == "active"
        ]
        runtime_candidate = deepcopy(runtime_candidates[-1]) if runtime_candidates else None
        if isinstance(runtime_candidate, dict) and state in {"deprecated", "quarantined"}:
            runtime_candidate["state"] = state
            runtime_candidate.setdefault("decision_history", []).append(
                {"state": state, "at": now, "actor": "capability-lifecycle"}
            )
        elif state in {"manual-only", "disabled"}:
            runtime_candidate = None
        return self.create_plan(
            desired,
            {"operation": "capability-state-change", "capability_id": capability_id, "state": state, "replacement": replacement, "runtime_candidate": runtime_candidate},
            expiry_seconds,
        )

    def acquire_lock(self) -> int | None:
        self.runtime.mkdir(parents=True, exist_ok=True)
        try:
            return os.open(self.runtime / "apply.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            return None

    def release_lock(self, descriptor: int) -> None:
        os.close(descriptor)
        try:
            (self.runtime / "apply.lock").unlink()
        except FileNotFoundError:
            pass

    def restore_changes(self, changes: list[dict[str, Any]], use_before: bool) -> bool:
        success = True
        ordered = list(reversed(changes)) if use_before else sorted(changes, key=lambda item: item.get("path") == MANIFEST)
        for item in ordered:
            path = self.path(item["path"])
            content = decoded(item["before_base64"] if use_before else item["after_base64"])
            try:
                if content is None:
                    if path.exists() or path.is_symlink():
                        path.unlink()
                else:
                    atomic_bytes(path, content)
            except OSError:
                success = False
        return success

    def write_after_changes(self, changes: list[dict[str, Any]], fail_after: int = 0, crash_after: int = 0) -> None:
        ordered = sorted(changes, key=lambda item: item.get("path") == MANIFEST)
        for index, item in enumerate(ordered, start=1):
            path = self.path(item["path"])
            content = decoded(item.get("after_base64"))
            if content is None:
                if path.exists() or path.is_symlink():
                    path.unlink()
            else:
                atomic_bytes(path, content)
            if fail_after == index and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise RuntimeError(f"injected failure after write {index}")
            if crash_after == index and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise KeyboardInterrupt(f"injected interruption after write {index}")

    def verify_changes(self, changes: list[dict[str, Any]], after: bool) -> bool:
        field = "after_sha256" if after else "before_sha256"
        for item in changes:
            content = self.read_bytes(item["path"])
            actual = sha256_bytes(content) if content is not None else None
            if actual != item.get(field):
                return False
        return True

    def apply(self, plan_id: str, confirm: bool, test_fail_after_write: bool = False, expected_operations: set[str] | None = None, test_crash_after_write: int = 0) -> dict[str, Any]:
        if not confirm:
            return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
        if not PLAN_ID.fullmatch(plan_id or ""):
            return {"ok": False, "reason_codes": ["PLAN_ID_INVALID"]}
        lock = self.acquire_lock()
        if lock is None:
            return {"ok": False, "reason_codes": ["TRANSACTION_BUSY"]}
        try:
            if self.journal.is_file():
                return {"ok": False, "reason_codes": ["RECOVERY_REQUIRED"]}
            plan_path = self.plans / f"{plan_id}.json"
            plan = load_json(plan_path, None)
            if not isinstance(plan, dict) or plan.get("plan_id") != plan_id:
                return {"ok": False, "reason_codes": ["PLAN_NOT_FOUND"]}
            if plan.get("status") != "pending-approval":
                return {"ok": False, "reason_codes": ["PLAN_NOT_PENDING"]}
            inputs = plan.get("input") if isinstance(plan.get("input"), dict) else {}
            if canonical_hash(inputs)[:24] != plan_id:
                return {"ok": False, "reason_codes": ["PLAN_INTEGRITY_FAILED"]}
            if expected_operations is not None and inputs.get("operation") not in expected_operations:
                return {"ok": False, "reason_codes": ["PLAN_OPERATION_MISMATCH"], "operation": inputs.get("operation")}
            if self.now() > parse_time(str(inputs.get("expires_at"))):
                return {"ok": False, "reason_codes": ["PLAN_EXPIRED"]}
            if self.git("rev-parse", "HEAD") != inputs.get("git_head"):
                return {"ok": False, "reason_codes": ["STALE_GIT_HEAD"]}
            if self.protected_digest() != inputs.get("protected_digest"):
                return {"ok": False, "reason_codes": ["PROTECTED_SCOPE_CHANGED"]}
            for relative, expected in (inputs.get("guard_hashes") or {}).items():
                if sha256_bytes(self.read_bytes(str(relative)) or b"") != expected:
                    return {"ok": False, "reason_codes": ["STALE_POLICY_OR_EVAL_HASH"], "path": relative}
            changes = inputs.get("changes") if isinstance(inputs.get("changes"), list) else []
            if not changes or not self.verify_changes(changes, after=False):
                return {"ok": False, "reason_codes": ["STALE_TARGET_HASH"]}
            expected_diff = "".join(
                self.diff_for(decoded(item.get("before_base64")), decoded(item.get("after_base64")), item["path"])
                for item in changes
            )
            if plan.get("exact_diff") != expected_diff:
                return {"ok": False, "reason_codes": ["PLAN_DISPLAY_DIFF_INVALID"]}
            transaction_id = canonical_hash({"plan": plan_id, "at": iso_time(self.now()), "nonce": os.urandom(16).hex()})[:24]
            receipt = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": plan_id,
                "operation": inputs.get("operation"),
                "status": "applying",
                "git_head": inputs.get("git_head"),
                "protected_digest": inputs.get("protected_digest"),
                "changes": changes,
                "applied_at": iso_time(self.now()),
                "manifest_refresh_required": True,
                "commit_created": False,
                "push_performed": False,
                "candidate_id": inputs.get("candidate_id"),
                "capability_id": inputs.get("capability_id"),
                "runtime_candidate": inputs.get("runtime_candidate"),
            }
            journal = {
                "schema_version": 1,
                "plan_id": plan_id,
                "transaction_id": transaction_id,
                "git_head": inputs.get("git_head"),
                "protected_digest": inputs.get("protected_digest"),
                "changes": changes,
                "started_at": iso_time(self.now()),
            }
            journal["content_sha256"] = receipt_hash(journal)
            atomic_json(self.journal, journal)
            try:
                failure_boundary = int(test_fail_after_write) if test_fail_after_write else 0
                self.write_after_changes(changes, failure_boundary, test_crash_after_write)
                if (
                    not self.verify_changes(changes, after=True)
                    or self.protected_digest() != inputs.get("protected_digest")
                    or not self.verify_working_manifest()
                ):
                    raise RuntimeError("post-apply byte verification failed")
                runtime_candidate = inputs.get("runtime_candidate")
                runtime_decision = inputs.get("runtime_decision")
                if isinstance(runtime_candidate, dict):
                    self.persist_runtime_candidate(runtime_candidate)
                if isinstance(runtime_decision, dict):
                    self.persist_runtime_decision(runtime_decision)
                receipt["status"] = "applied"
                receipt["verification"] = "passed"
                receipt["content_sha256"] = receipt_hash(receipt)
                plan["status"] = "applied"
                plan["transaction_id"] = transaction_id
                atomic_json(self.receipts / f"{transaction_id}.json", receipt)
                atomic_json(plan_path, plan)
                self.journal.unlink(missing_ok=True)
                return {"ok": True, "receipt": receipt}
            except Exception as exc:
                restored = self.restore_changes(changes, use_before=True)
                runtime_candidate = deepcopy(inputs.get("runtime_candidate"))
                if isinstance(runtime_candidate, dict):
                    original_history = [
                        item for item in runtime_candidate.get("decision_history", [])
                        if item.get("state") not in {"active"}
                    ]
                    if not original_history or original_history[-1].get("state") != "integrating":
                        original_history.append({"state": "integrating", "at": iso_time(self.now()), "actor": "capability-lifecycle"})
                    original_history.append({"state": "failed", "at": iso_time(self.now()), "actor": "capability-lifecycle"})
                    runtime_candidate["decision_history"] = original_history
                    runtime_candidate["state"] = "failed"
                    try:
                        self.persist_runtime_candidate(runtime_candidate)
                    except OSError:
                        pass
                receipt["status"] = "rolled-back"
                receipt["verification"] = "failed"
                receipt["error"] = str(exc)
                receipt["rollback_verified"] = restored and self.verify_changes(changes, after=False) and self.protected_digest() == inputs.get("protected_digest")
                receipt["content_sha256"] = receipt_hash(receipt)
                plan["status"] = "failed"
                plan["transaction_id"] = transaction_id
                atomic_json(self.receipts / f"{transaction_id}.json", receipt)
                atomic_json(plan_path, plan)
                if receipt["rollback_verified"]:
                    self.journal.unlink(missing_ok=True)
                return {"ok": False, "reason_codes": ["APPLY_FAILED_ROLLED_BACK"], "receipt": receipt}
        finally:
            self.release_lock(lock)

    def recover(self, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
        lock = self.acquire_lock()
        if lock is None:
            return {"ok": False, "reason_codes": ["TRANSACTION_BUSY"]}
        try:
            journal = load_json(self.journal, None)
            if not isinstance(journal, dict):
                return {"ok": False, "reason_codes": ["RECOVERY_JOURNAL_NOT_FOUND"]}
            if not receipt_valid(journal):
                return {"ok": False, "reason_codes": ["RECOVERY_JOURNAL_INVALID"]}
            changes = journal.get("changes") if isinstance(journal.get("changes"), list) else []
            restored = self.restore_changes(changes, use_before=True)
            verified = (
                restored
                and self.verify_changes(changes, after=False)
                and self.protected_digest() == journal.get("protected_digest")
            )
            receipt = {
                "schema_version": 1,
                "transaction_id": canonical_hash({"recovery_of": journal.get("transaction_id"), "at": iso_time(self.now())})[:24],
                "operation": "capability-crash-recovery",
                "status": "recovered" if verified else "recovery-failed",
                "recovery_of": journal.get("transaction_id"),
                "plan_id": journal.get("plan_id"),
                "recovered_at": iso_time(self.now()),
                "rollback_verified": verified,
                "commit_created": False,
                "push_performed": False,
            }
            receipt["content_sha256"] = receipt_hash(receipt)
            atomic_json(self.receipts / f"{receipt['transaction_id']}.json", receipt)
            if verified:
                self.journal.unlink(missing_ok=True)
            return {"ok": verified, "receipt": receipt, **({} if verified else {"reason_codes": ["RECOVERY_FAILED"]})}
        finally:
            self.release_lock(lock)

    def plan_rollback(self, transaction_id: str, expiry_seconds: int = 900) -> dict[str, Any]:
        receipt = load_json(self.receipts / f"{transaction_id}.json", None)
        if not isinstance(receipt, dict) or receipt.get("transaction_id") != transaction_id or receipt.get("status") != "applied" or not receipt_valid(receipt):
            return {"ok": False, "reason_codes": ["TRANSACTION_NOT_ROLLBACK_ELIGIBLE"]}
        changes = receipt.get("changes") if isinstance(receipt.get("changes"), list) else []
        if not self.verify_changes(changes, after=True):
            return {"ok": False, "reason_codes": ["ROLLBACK_TARGET_DIVERGED"]}
        desired = {
            item["path"]: decoded(item.get("before_base64"))
            for item in changes
            if item.get("path") not in {MANIFEST, CAPABILITY_DECISIONS, LIFECYCLE_LEDGER, ROUTING_CORPUS}
        }
        current_decisions = self.document(CAPABILITY_DECISIONS, {"schema_version": 1, "receipts": []})
        current_lifecycle = self.document(LIFECYCLE_LEDGER, {"schema_version": 1, "append_only": True, "receipts": []})
        current_corpus = self.document(ROUTING_CORPUS, {"schema_version": 1, "cases": []})
        runtime_candidate = deepcopy(receipt.get("runtime_candidate"))
        if isinstance(runtime_candidate, dict):
            runtime_candidate["state"] = "deprecated"
            runtime_candidate.setdefault("decision_history", []).append(
                {"state": "deprecated", "at": iso_time(self.now()), "actor": "capability-rollback"}
            )
        rollback_at = iso_time(self.now())
        previous_descriptor_bytes = desired.get(DESCRIPTORS)
        previous_descriptor_document = json.loads(previous_descriptor_bytes) if isinstance(previous_descriptor_bytes, bytes) else {"capabilities": []}
        previous_descriptor = next(
            (item for item in previous_descriptor_document.get("capabilities", []) if item.get("id") == receipt.get("capability_id")),
            {},
        )
        rollback_receipt = {
            "schema_version": 1,
            "id": f"lifecycle-{canonical_hash({'rollback_of': transaction_id, 'at': rollback_at})[:24]}",
            "candidate_id": receipt.get("candidate_id"),
            "capability_id": receipt.get("capability_id"),
            "action": "rollback",
            "state": previous_descriptor.get("lifecycle_state", "deprecated"),
            "integration_mode": previous_descriptor.get("integration_mode") or "native",
            "at": rollback_at,
            "decision_ref": previous_descriptor.get("decision_ref"),
            "source_snapshot_sha256": runtime_candidate.get("source", {}).get("snapshot_sha256") if isinstance(runtime_candidate, dict) else None,
            "eval_case_ids": previous_descriptor.get("eval", {}).get("case_ids", []),
            "rollback_of": transaction_id,
            "manifest_refresh_required": True,
            "commit_created": False,
            "push_performed": False,
        }
        rollback_receipt["content_sha256"] = receipt_hash(rollback_receipt)
        current_lifecycle.setdefault("receipts", []).append(rollback_receipt)
        desired[CAPABILITY_DECISIONS] = json_bytes(current_decisions)
        desired[LIFECYCLE_LEDGER] = json_bytes(current_lifecycle)
        desired[ROUTING_CORPUS] = json_bytes(current_corpus)
        desired[MANIFEST] = self.render_working_manifest(desired, rollback_at, f"rollback-{transaction_id}")
        return self.create_plan(
            desired,
            {
                "operation": "capability-rollback",
                "rollback_of": transaction_id,
                "candidate_id": receipt.get("candidate_id"),
                "capability_id": receipt.get("capability_id"),
                "runtime_candidate": runtime_candidate,
            },
            expiry_seconds,
            allow_dirty=True,
        )

    def telemetry_key(self) -> bytes | None:
        """Load or create the local telemetry HMAC key without disclosing it."""
        self.telemetry_salt.parent.mkdir(parents=True, exist_ok=True)
        if self.telemetry_salt.is_symlink():
            return None
        if not self.telemetry_salt.exists():
            descriptor: int | None = None
            try:
                key = os.urandom(TELEMETRY_KEY_BYTES)
                if os.name == "nt":
                    protected = windows_dpapi(key, protect=True)
                    if protected is None:
                        return None
                    stored = TELEMETRY_KEY_DPAPI_PREFIX + protected
                else:
                    stored = key
                descriptor = os.open(
                    self.telemetry_salt,
                    os.O_CREAT
                    | os.O_EXCL
                    | os.O_WRONLY
                    | getattr(os, "O_BINARY", 0),
                    0o600,
                )
                written = os.write(descriptor, stored)
                if written != len(stored):
                    return None
                os.fsync(descriptor)
            except FileExistsError:
                pass
            except OSError:
                return None
            finally:
                if descriptor is not None:
                    os.close(descriptor)
        if self.telemetry_salt.is_symlink() or not self.telemetry_salt.is_file():
            return None
        try:
            stored = self.telemetry_salt.read_bytes()
        except OSError:
            return None
        if os.name == "nt":
            if stored.startswith(TELEMETRY_KEY_DPAPI_PREFIX):
                key = windows_dpapi(stored[len(TELEMETRY_KEY_DPAPI_PREFIX):], protect=False)
            elif len(stored) == TELEMETRY_KEY_BYTES:
                key = stored
                protected = windows_dpapi(key, protect=True)
                if protected is None:
                    return None
                try:
                    atomic_bytes(self.telemetry_salt, TELEMETRY_KEY_DPAPI_PREFIX + protected)
                except OSError:
                    return None
            else:
                return None
        else:
            try:
                os.chmod(self.telemetry_salt, 0o600)
                if stat.S_IMODE(self.telemetry_salt.stat().st_mode) != 0o600:
                    return None
            except OSError:
                return None
            key = stored
        return key if key is not None and len(key) == TELEMETRY_KEY_BYTES else None

    @staticmethod
    def telemetry_hmac(key: bytes, domain: bytes, value: bytes) -> str:
        return hmac.new(key, b"agent-os-telemetry-v2\0" + domain + b"\0" + value, hashlib.sha256).hexdigest()

    def append_usage_receipt(self, receipt: dict[str, Any]) -> bool:
        """Append one bounded, raw-free receipt with a single OS write."""
        payload = (json.dumps(receipt, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode("utf-8")
        self.telemetry.parent.mkdir(parents=True, exist_ok=True)
        descriptor: int | None = None
        try:
            descriptor = os.open(
                self.telemetry,
                os.O_APPEND
                | os.O_CREAT
                | os.O_WRONLY
                | getattr(os, "O_BINARY", 0),
                0o600,
            )
            written = os.write(descriptor, payload)
            if written != len(payload):
                return False
            os.fsync(descriptor)
        except OSError:
            return False
        finally:
            if descriptor is not None:
                os.close(descriptor)
        return True

    def record_usage(self, capability_id: str, task: str, confidence: str, evidence: list[str], outcome: str) -> dict[str, Any]:
        descriptor_document = self.document(DESCRIPTORS, {})
        known = {item.get("id"): item for item in descriptor_document.get("capabilities", []) if isinstance(item, dict)}
        try:
            task_bytes = task.encode("utf-8") if isinstance(task, str) else b""
            evidence_bytes = (
                [item.encode("utf-8") for item in evidence]
                if isinstance(evidence, list) and all(isinstance(item, str) for item in evidence)
                else []
            )
        except UnicodeEncodeError:
            task_bytes = b""
            evidence_bytes = []
        evidence_valid = bool(
            isinstance(evidence, list)
            and len(evidence) == len(evidence_bytes)
            and len(evidence) <= USAGE_MAX_EVIDENCE_ITEMS
            and all(
                isinstance(item, str)
                and 0 < len(encoded_item) <= USAGE_MAX_EVIDENCE_BYTES
                for item, encoded_item in zip(evidence, evidence_bytes)
            )
        )
        if (
            capability_id not in known
            or confidence not in USAGE_CONFIDENCE
            or outcome not in USAGE_OUTCOMES
            or not 0 < len(task_bytes) <= USAGE_MAX_TASK_BYTES
            or not evidence_valid
        ):
            return {"ok": False, "reason_codes": ["USAGE_RECEIPT_INVALID"]}
        salt = self.telemetry_key()
        if salt is None:
            return {"ok": False, "reason_codes": ["USAGE_TELEMETRY_KEY_INVALID"]}
        selected_at = iso_time(self.now())
        evidence_hashes = list(
            dict.fromkeys(
                self.telemetry_hmac(salt, b"evidence", item)
                for item in evidence_bytes
            )
        )
        receipt = {
            "schema_version": 2,
            "receipt_id": canonical_hash({"capability": capability_id, "at": selected_at, "nonce": os.urandom(16).hex()})[:24],
            "capability_id": capability_id,
            "capability_version": known[capability_id].get("version"),
            "router_version": self.document(REGISTRY, {}).get("version"),
            "task_hash": self.telemetry_hmac(salt, b"task", task_bytes),
            "task_hash_algorithm": "hmac-sha256-v2",
            "selected_at": selected_at,
            "confidence": confidence,
            "evidence_hashes": evidence_hashes,
            "evidence_hash_algorithm": "hmac-sha256-v2",
            "outcome": outcome,
            "raw_prompt_stored": False,
            "raw_evidence_stored": False,
        }
        receipt["content_sha256"] = receipt_hash(receipt)
        if usage_receipt_errors(receipt):
            return {"ok": False, "reason_codes": ["USAGE_RECEIPT_INVALID"]}
        if not self.append_usage_receipt(receipt):
            return {"ok": False, "reason_codes": ["USAGE_TELEMETRY_WRITE_FAILED"]}
        return {"ok": True, "receipt": receipt, "raw_prompt_stored": False, "raw_evidence_stored": False}

    def usage_review(self) -> dict[str, Any]:
        descriptor_document = self.document(DESCRIPTORS, {})
        known = sorted(item.get("id") for item in descriptor_document.get("capabilities", []) if isinstance(item, dict) and item.get("id"))
        records: dict[str, list[dict[str, Any]]] = {capability_id: [] for capability_id in known}
        malformed = 0
        privacy_unsafe = 0
        if self.telemetry.is_file():
            for line in recent_jsonl_lines(self.telemetry, 10000):
                try:
                    item = json.loads(line.decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    malformed += 1
                    continue
                errors = usage_receipt_errors(item)
                if errors:
                    malformed += 1
                    if isinstance(item, dict) and (
                        item.get("schema_version") != 2
                        or "evidence" in item
                        or item.get("raw_prompt_stored") is not False
                        or item.get("raw_evidence_stored") is not False
                    ):
                        privacy_unsafe += 1
                    continue
                if item.get("capability_id") in records:
                    records[item["capability_id"]].append(item)
        summary = []
        for capability_id in known:
            items = records[capability_id]
            failed = sum(1 for item in items if item.get("outcome") in {"declined", "failed"})
            summary.append(
                {
                    "capability_id": capability_id,
                    "observations": len(items),
                    "failed_or_declined": failed,
                    "never_observed": not items,
                    "review_recommended": len(items) >= 3 and failed / len(items) >= 0.5,
                }
            )
        return {
            "ok": True,
            "summary": summary,
            "malformed_records_ignored": malformed,
            "privacy_unsafe_records_ignored": privacy_unsafe,
            "raw_prompts_stored": False,
            "raw_evidence_stored": False,
            "authority": "local-telemetry-only",
        }

    def queue(self) -> dict[str, Any]:
        plans = [load_json(path, {}) for path in sorted(self.plans.glob("*.json"))] if self.plans.is_dir() else []
        receipts = [load_json(path, {}) for path in sorted(self.receipts.glob("*.json"))] if self.receipts.is_dir() else []
        return {"ok": True, "plans": plans, "receipts": receipts, "recovery_required": self.journal.is_file()}


def main() -> None:
    parser = argparse.ArgumentParser(description="Agent OS capability lifecycle transaction engine")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan-integration")
    plan.add_argument("--candidate", required=True)
    plan.add_argument("--assembly", required=True)
    apply = sub.add_parser("apply")
    apply.add_argument("--plan", required=True)
    apply.add_argument("--confirm", action="store_true")
    compare = sub.add_parser("compare-update")
    compare.add_argument("--capability", required=True)
    compare.add_argument("--candidate", required=True)
    rollback = sub.add_parser("plan-rollback")
    rollback.add_argument("--transaction", required=True)
    rollback.add_argument("--expiry-seconds", type=int, default=900)
    state = sub.add_parser("plan-state")
    state.add_argument("--capability", required=True)
    state.add_argument("--state", required=True)
    state.add_argument("--replacement")
    usage = sub.add_parser("record-usage")
    usage.add_argument("--capability", required=True)
    usage.add_argument("--task", required=True)
    usage.add_argument("--confidence", required=True)
    usage.add_argument("--evidence", action="append", default=[])
    usage.add_argument("--outcome", required=True)
    sub.add_parser("usage-review")
    sub.add_parser("queue")
    recover = sub.add_parser("recover")
    recover.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    service = CapabilityLifecycleService()
    try:
        if args.command == "plan-integration":
            result = service.plan_integration(load_json(Path(args.candidate).expanduser().resolve(), None), load_json(Path(args.assembly).expanduser().resolve(), None))
        elif args.command == "apply":
            result = service.apply(args.plan, args.confirm)
        elif args.command == "compare-update":
            result = service.compare_update(args.capability, load_json(Path(args.candidate).expanduser().resolve(), None))
        elif args.command == "plan-rollback":
            result = service.plan_rollback(args.transaction, args.expiry_seconds)
        elif args.command == "plan-state":
            result = service.plan_state_change(args.capability, args.state, args.replacement)
        elif args.command == "record-usage":
            result = service.record_usage(args.capability, args.task, args.confidence, args.evidence, args.outcome)
        elif args.command == "usage-review":
            result = service.usage_review()
        elif args.command == "queue":
            result = service.queue()
        elif args.command == "recover":
            result = service.recover(args.confirm)
        else:
            result = {"ok": False, "reason_codes": ["COMMAND_NOT_IMPLEMENTED"]}
    except Exception as exc:
        result = {"ok": False, "error": {"code": exc.__class__.__name__, "message": str(exc)}}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
