#!/usr/bin/env python3
"""Dependency-free, read-only Project Genesis lifecycle doctor."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path, PurePosixPath
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT.parent
GENESIS_PATH = ROOT / "project" / "genesis.json"
BINDING_PATH = ROOT / "project" / "project-binding.json"
MANIFEST_PATH = ROOT / "_manifest" / "base-release-manifest.json"

REQUIRED_SLOTS = (
    "identity", "problem", "primary_user", "why_now", "input",
    "core_transformation", "output", "desired_outcome", "success",
    "acceptance_evidence", "failure_conditions", "scope", "non_goals",
    "invariants", "constraints", "assumptions", "unknowns",
)
PRODUCT_SLOTS = {
    "problem", "primary_user", "why_now", "input", "core_transformation",
    "output", "desired_outcome", "success", "failure_conditions", "non_goals",
    "invariants",
}
DECISION_SLOTS = {"acceptance_evidence", "scope", "constraints", "assumptions", "unknowns"}
COLLECTION_SLOTS = {"invariants", "constraints", "assumptions", "unknowns"}
AUTHORITIES = {"binding", "user-confirmed", "project-decision", "git-evidence", "research-only", "historical"}
CONFIDENCES = {"confirmed", "verified", "inferred", "unknown"}
SAFE_ID = re.compile(r"^[a-z0-9][a-z0-9._-]{1,127}$")
SHA256 = re.compile(r"^[a-f0-9]{64}$")
GIT_COMMIT = re.compile(r"^[a-f0-9]{40}$")
DATE_TIME = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?Z$")
EVIDENCE_KINDS = {"repository-file", "binding", "decision-receipt", "confirmation-receipt", "research-artifact", "historical-record"}
SECRET = re.compile(r"(?:BEGIN [A-Z ]*PRIVATE KEY|(?:api[_-]?key|token|password|secret)\s*[:=])", re.IGNORECASE)


def canonical_hash(value: Any) -> str:
    payload = json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def portable_ref(value: Any) -> bool:
    if not isinstance(value, str) or not value or value.startswith(("/", "~")) or "\\" in value:
        return False
    return ".." not in PurePosixPath(value).parts


def document_errors(document: Any) -> list[str]:
    errors: list[str] = []
    if not isinstance(document, dict):
        return ["document must be an object"]
    expected = {"schema_version", "project_id", "document_id", "revision", "claims", "extensions", "created_at", "updated_at"}
    if set(document) != expected:
        errors.append("top-level keys do not match the schema")
    if document.get("schema_version") != 1:
        errors.append("schema_version must equal 1")
    if not SAFE_ID.fullmatch(str(document.get("project_id", ""))) or not SAFE_ID.fullmatch(str(document.get("document_id", ""))):
        errors.append("project_id and document_id must be portable identifiers")
    if not isinstance(document.get("revision"), int) or document.get("revision", 0) < 1:
        errors.append("revision must be a positive integer")
    if not DATE_TIME.fullmatch(str(document.get("created_at", ""))) or not DATE_TIME.fullmatch(str(document.get("updated_at", ""))):
        errors.append("created_at and updated_at must be UTC date-times")
    claims = document.get("claims")
    if not isinstance(claims, dict) or set(claims) != set(REQUIRED_SLOTS):
        errors.append("claims must contain exactly the required core slots")
        return errors
    for slot, history in claims.items():
        if not isinstance(history, list):
            errors.append(f"claims.{slot} must be an array")
            continue
        for index, claim in enumerate(history):
            prefix = f"claims.{slot}[{index}]"
            required = {"claim_id", "value", "authority", "confidence", "evidence", "supersedes", "created_at", "updated_at"}
            if not isinstance(claim, dict) or not required.issubset(claim) or set(claim) - (required | {"confirmation"}):
                errors.append(f"{prefix} has invalid keys")
                continue
            if not SAFE_ID.fullmatch(str(claim.get("claim_id", ""))):
                errors.append(f"{prefix}.claim_id is invalid")
            if claim.get("authority") not in AUTHORITIES or claim.get("confidence") not in CONFIDENCES:
                errors.append(f"{prefix} authority or confidence is invalid")
            if not isinstance(claim.get("supersedes"), list) or len(set(claim.get("supersedes", []))) != len(claim.get("supersedes", [])):
                errors.append(f"{prefix}.supersedes is invalid")
            evidence = claim.get("evidence")
            if not isinstance(evidence, list) or not evidence:
                errors.append(f"{prefix}.evidence must be non-empty")
            else:
                for item in evidence:
                    if not isinstance(item, dict) or set(item) != {"kind", "ref", "sha256", "git_commit"}:
                        errors.append(f"{prefix}.evidence item is invalid")
                    elif item.get("kind") not in EVIDENCE_KINDS or not portable_ref(item.get("ref")) or not SHA256.fullmatch(str(item.get("sha256", ""))) or (item.get("git_commit") is not None and not GIT_COMMIT.fullmatch(str(item.get("git_commit")))):
                        errors.append(f"{prefix}.evidence provenance is invalid")
            confirmation = claim.get("confirmation")
            if confirmation is not None and (
                not isinstance(confirmation, dict)
                or set(confirmation) != {"event_id", "confirmed_by", "confirmed_at", "basis_sha256"}
                or confirmation.get("confirmed_by") != "owner"
                or not SAFE_ID.fullmatch(str(confirmation.get("event_id", "")))
                or not DATE_TIME.fullmatch(str(confirmation.get("confirmed_at", "")))
                or not SHA256.fullmatch(str(confirmation.get("basis_sha256", "")))
            ):
                errors.append(f"{prefix}.confirmation is invalid")
            if SECRET.search(json.dumps(claim.get("value"), ensure_ascii=False)):
                errors.append(f"{prefix}.value resembles secret material")
            if not DATE_TIME.fullmatch(str(claim.get("created_at", ""))) or not DATE_TIME.fullmatch(str(claim.get("updated_at", ""))):
                errors.append(f"{prefix} timestamps are invalid")
    extensions = document.get("extensions")
    if not isinstance(extensions, dict):
        errors.append("extensions must be an object")
    else:
        for namespace, extension in extensions.items():
            if not re.fullmatch(r"[a-z0-9][a-z0-9.-]{1,127}", namespace) or not isinstance(extension, dict) or set(extension) != {"schema_ref", "owner", "required_for_confirmation", "value"} or not isinstance(extension.get("schema_ref"), str) or not extension.get("schema_ref") or extension.get("owner") != "application" or not isinstance(extension.get("required_for_confirmation"), bool):
                errors.append(f"extension {namespace} has an invalid envelope")
    return errors


def graph_result(claims: dict[str, list[dict[str, Any]]]) -> tuple[dict[str, list[dict[str, Any]]], list[str]]:
    active: dict[str, list[dict[str, Any]]] = {}
    errors: list[str] = []
    global_slots: dict[str, str] = {}
    for slot, history in claims.items():
        by_id: dict[str, dict[str, Any]] = {}
        superseded: set[str] = set()
        for claim in history:
            claim_id = claim["claim_id"]
            if claim_id in global_slots:
                errors.append(f"duplicate claim_id {claim_id}")
            global_slots[claim_id] = slot
            by_id[claim_id] = claim
        for claim in history:
            for target in claim["supersedes"]:
                if target not in by_id:
                    errors.append(f"{claim['claim_id']} supersedes missing or cross-slot claim {target}")
                superseded.add(target)
        visiting: set[str] = set()
        visited: set[str] = set()
        def visit(claim_id: str) -> None:
            if claim_id in visiting:
                errors.append(f"supersession cycle at {claim_id}")
                return
            if claim_id in visited:
                return
            visiting.add(claim_id)
            for target in by_id[claim_id]["supersedes"]:
                if target in by_id:
                    visit(target)
            visiting.remove(claim_id)
            visited.add(claim_id)
        for claim_id in by_id:
            visit(claim_id)
        leaves = [claim for claim_id, claim in by_id.items() if claim_id not in superseded]
        if slot not in COLLECTION_SLOTS and len(leaves) > 1:
            signatures = {(claim["authority"], canonical_hash(claim["value"])) for claim in leaves}
            if len(signatures) > 1:
                errors.append(f"active incompatible claims in singleton slot {slot}")
        active[slot] = leaves
    return active, errors


def doctor(root: Path = ROOT, genesis_path: Path | None = None) -> dict[str, Any]:
    project_root = root.parent
    path = genesis_path or root / "project" / "genesis.json"
    result: dict[str, Any] = {"ok": False, "state": "missing", "path": path.relative_to(project_root).as_posix() if path.is_relative_to(project_root) else str(path), "reason_codes": [], "errors": [], "stale": []}
    if not path.is_file():
        result["reason_codes"] = ["GENESIS_MISSING"]
        return result
    try:
        document = load_json(path)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        result.update(state="draft", reason_codes=["GENESIS_DOCUMENT_INVALID"], errors=[str(exc)])
        return result
    errors = document_errors(document)
    if errors:
        result.update(state="draft", reason_codes=["GENESIS_DOCUMENT_INVALID"], errors=errors)
        return result
    binding_path = root / "project" / "project-binding.json"
    try:
        binding = load_json(binding_path)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        binding = {}
    contamination: list[str] = []
    if document["project_id"] != binding.get("project_id"):
        contamination.append("Genesis project_id does not match verified binding")
    manifest_path = root / "_manifest" / "base-release-manifest.json"
    try:
        manifest = load_json(manifest_path)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        manifest = {}
    if any(item.get("path") == "project/genesis.json" for item in manifest.get("entries", []) if isinstance(item, dict)):
        contamination.append("actual Project Genesis appears in the release manifest")
    for history in document["claims"].values():
        for claim in history:
            for evidence in claim["evidence"]:
                if evidence["kind"] == "repository-file" and not (project_root / evidence["ref"]).resolve().is_relative_to(project_root.resolve()):
                    contamination.append(f"cross-project evidence {evidence['ref']}")
    if contamination:
        result.update(state="contaminated", reason_codes=["GENESIS_PROJECT_CONTAMINATION"], errors=contamination)
        return result
    active, graph_errors = graph_result(document["claims"])
    if graph_errors:
        result.update(state="conflicting", reason_codes=["GENESIS_CLAIM_GRAPH_CONFLICT"], errors=graph_errors)
        return result
    stale: list[str] = []
    for slot, claims in active.items():
        for claim in claims:
            confirmation = claim.get("confirmation")
            if confirmation and confirmation["basis_sha256"] != canonical_hash(claim["value"]):
                stale.append(f"confirmation basis drift: {slot}/{claim['claim_id']}")
            for evidence in claim["evidence"]:
                if evidence["kind"] == "repository-file":
                    evidence_path = project_root / evidence["ref"]
                    if not evidence_path.is_file() or sha256_file(evidence_path) != evidence["sha256"]:
                        stale.append(f"evidence drift: {slot}/{claim['claim_id']}:{evidence['ref']}")
    if stale:
        result.update(state="stale", reason_codes=["GENESIS_EVIDENCE_OR_CONFIRMATION_STALE"], stale=stale)
        return result
    draft: list[str] = []
    for slot in REQUIRED_SLOTS:
        claims = active[slot]
        if not claims:
            draft.append(f"required claim missing: {slot}")
            continue
        for claim in claims:
            authority = claim["authority"]
            confirmation = claim.get("confirmation")
            if slot == "identity":
                accepted = authority == "binding" and confirmation is not None
            elif slot in PRODUCT_SLOTS:
                accepted = authority == "user-confirmed" and confirmation is not None and claim["confidence"] == "confirmed"
            elif slot in DECISION_SLOTS:
                accepted = (authority == "user-confirmed" and confirmation is not None) or authority == "project-decision"
            else:
                accepted = False
            if not accepted:
                draft.append(f"claim lacks confirmation authority: {slot}/{claim['claim_id']}")
            if slot == "unknowns" and isinstance(claim["value"], list):
                if any(isinstance(item, dict) and item.get("impact") == "constitutional" for item in claim["value"]):
                    draft.append(f"constitutional unknown remains: {claim['claim_id']}")
    if draft:
        result.update(state="draft", reason_codes=["GENESIS_CONFIRMATION_INCOMPLETE"], errors=draft, revision=document["revision"], source_sha256=sha256_file(path))
        return result
    result.update(ok=True, state="confirmed", reason_codes=[], revision=document["revision"], source_sha256=sha256_file(path), active_claim_ids={slot: [claim["claim_id"] for claim in claims] for slot, claims in active.items()})
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Project Genesis lifecycle doctor")
    parser.add_argument("command", choices=["doctor"])
    parser.add_argument("--root", type=Path, default=ROOT)
    parser.add_argument("--genesis", type=Path)
    args = parser.parse_args()
    result = doctor(args.root.resolve(), args.genesis.resolve() if args.genesis else None)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
