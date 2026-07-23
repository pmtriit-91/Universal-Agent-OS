#!/usr/bin/env python3
"""Focused AOS-14 W3 fixtures for Project Genesis lifecycle derivation."""

from __future__ import annotations

import hashlib
import json
import tempfile
from copy import deepcopy
from pathlib import Path
from typing import Any, Callable

from agent_os_genesis import DECISION_SLOTS, REQUIRED_SLOTS, canonical_hash, doctor


STAMP = "2026-07-23T00:00:00Z"


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def fixture(base: Path) -> tuple[Path, dict[str, Any]]:
    project = base / "fixture"
    root = project / ".agents"
    root.joinpath("project").mkdir(parents=True)
    project.joinpath("README.md").write_text("# Fixture\n", encoding="utf-8")
    digest = hashlib.sha256(project.joinpath("README.md").read_bytes()).hexdigest()
    write_json(root / "project/project-binding.json", {"schema_version": 1, "project_id": "fixture-project"})
    write_json(root / "_manifest/base-release-manifest.json", {"schema_version": 1, "entries": []})
    claims: dict[str, list[dict[str, Any]]] = {}
    for slot in REQUIRED_SLOTS:
        value: Any = [] if slot in {"assumptions", "unknowns"} else f"Confirmed {slot}"
        authority = "binding" if slot == "identity" else "project-decision" if slot in DECISION_SLOTS else "user-confirmed"
        claim = {
            "claim_id": f"{slot.replace('_', '-')}-v1",
            "value": value,
            "authority": authority,
            "confidence": "verified" if authority in {"binding", "project-decision"} else "confirmed",
            "evidence": [{"kind": "repository-file", "ref": "README.md", "sha256": digest, "git_commit": None}],
            "supersedes": [],
            "created_at": STAMP,
            "updated_at": STAMP,
        }
        if authority in {"binding", "user-confirmed"}:
            claim["confirmation"] = {"event_id": f"confirm-{claim['claim_id']}", "confirmed_by": "owner", "confirmed_at": STAMP, "basis_sha256": canonical_hash(value)}
        claims[slot] = [claim]
    document = {
        "schema_version": 1,
        "project_id": "fixture-project",
        "document_id": "genesis-fixture-project",
        "revision": 1,
        "claims": claims,
        "extensions": {},
        "created_at": STAMP,
        "updated_at": STAMP,
    }
    return root, document


def derive(mutator: Callable[[Path, dict[str, Any]], None] | None = None, write: bool = True) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="agent-os-genesis-") as temporary:
        root, document = fixture(Path(temporary))
        if mutator:
            mutator(root, document)
        if write:
            write_json(root / "project/genesis.json", document)
        return doctor(root)


def main() -> None:
    cases: list[tuple[str, bool]] = []
    cases.append(("missing", derive(write=False).get("state") == "missing"))

    def invalid(root: Path, document: dict[str, Any]) -> None:
        document["unexpected"] = True
    invalid_result = derive(invalid)
    cases.append(("invalid-is-draft", invalid_result.get("state") == "draft" and "GENESIS_DOCUMENT_INVALID" in invalid_result.get("reason_codes", [])))

    def contaminated(root: Path, document: dict[str, Any]) -> None:
        document["project_id"] = "other-project"
    cases.append(("contaminated", derive(contaminated).get("state") == "contaminated"))

    def conflicting(root: Path, document: dict[str, Any]) -> None:
        competing = deepcopy(document["claims"]["problem"][0])
        competing["claim_id"] = "problem-v2"
        competing["value"] = "Incompatible problem"
        competing["confirmation"]["event_id"] = "confirm-problem-v2"
        competing["confirmation"]["basis_sha256"] = canonical_hash(competing["value"])
        document["claims"]["problem"].append(competing)
    cases.append(("conflicting", derive(conflicting).get("state") == "conflicting"))

    def stale(root: Path, document: dict[str, Any]) -> None:
        document["claims"]["problem"][0]["confirmation"]["basis_sha256"] = "0" * 64
    cases.append(("stale", derive(stale).get("state") == "stale"))

    def draft(root: Path, document: dict[str, Any]) -> None:
        document["claims"]["problem"][0].pop("confirmation")
        document["claims"]["problem"][0]["authority"] = "git-evidence"
        document["claims"]["problem"][0]["confidence"] = "inferred"
    cases.append(("draft", derive(draft).get("state") == "draft"))
    confirmed = derive()
    cases.append(("confirmed", confirmed.get("state") == "confirmed" and confirmed.get("ok") is True))

    ok = all(passed for _, passed in cases)
    print(json.dumps({"ok": ok, "cases": [{"id": name, "passed": passed} for name, passed in cases]}, indent=2))
    raise SystemExit(0 if ok else 2)


if __name__ == "__main__":
    main()
