"""Evidence identity merge and non-semantic conflict resolution planning."""

from __future__ import annotations

import hashlib
import re
from typing import Any

from multi_agent_orchestration.contracts import canonical_bytes, content_hash

SHA = re.compile(r"^[0-9a-f]{64}$")
COMMIT = re.compile(r"^[0-9a-f]{40}$")
SAFE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$")
REF = re.compile(r"^(?!/)(?!.*(?:^|/)\.\.(?:/|$))[A-Za-z0-9._@:+/-]{1,512}$")


def _fail(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _valid_evidence(item: Any) -> bool:
    return isinstance(item, dict) and set(item) == {"evidence_id", "kind", "reference", "sha256", "git_commit"} and SAFE.fullmatch(str(item["evidence_id"])) is not None and SAFE.fullmatch(str(item["kind"])) is not None and REF.fullmatch(str(item["reference"])) is not None and SHA.fullmatch(str(item["sha256"])) is not None and (item["git_commit"] is None or COMMIT.fullmatch(str(item["git_commit"])) is not None)


def _valid_oracle(oracle: Any) -> bool:
    return isinstance(oracle, dict) and set(oracle) == {"oracle_id", "kind", "reference", "sha256"} and SAFE.fullmatch(str(oracle["oracle_id"])) is not None and SAFE.fullmatch(str(oracle["kind"])) is not None and REF.fullmatch(str(oracle["reference"])) is not None and SHA.fullmatch(str(oracle["sha256"])) is not None


def merge_evidence(groups: Any) -> dict[str, Any]:
    if not isinstance(groups, list) or len(groups) > 32 or any(not isinstance(group, list) for group in groups):
        return _fail("EVIDENCE_INVALID")
    items = [item for group in groups for item in group]
    if not 1 <= len(items) <= 256 or any(not _valid_evidence(item) for item in items):
        return _fail("EVIDENCE_INVALID")
    merged: dict[str, dict[str, Any]] = {}
    for item in items:
        identifier = item["evidence_id"]
        if identifier in merged and merged[identifier] != item:
            return _fail("EVIDENCE_CONFLICT")
        merged[identifier] = item
    result = [merged[key] for key in sorted(merged)]
    if len(result) > 64:
        return _fail("EVIDENCE_INVALID")
    return {"ok": True, "reason_codes": ["EVIDENCE_VALID"], "evidence": result}


def detect_conflicts(evidence: Any) -> dict[str, Any]:
    merged = merge_evidence([evidence] if isinstance(evidence, list) else evidence)
    if not merged.get("ok"):
        return merged
    conflicts = []
    items = merged["evidence"]
    for left_index, left in enumerate(items):
        for right in items[left_index + 1:]:
            same_claim = (left["kind"], left["reference"], left["git_commit"]) == (right["kind"], right["reference"], right["git_commit"])
            if same_claim and left["sha256"] != right["sha256"]:
                seed = {"left": left["evidence_id"], "right": right["evidence_id"], "claim": [left["kind"], left["reference"], left["git_commit"]]}
                conflicts.append({"conflict_id": f"conflict-{content_hash(seed)[:24]}", "left_evidence_id": left["evidence_id"], "right_evidence_id": right["evidence_id"], "claim": f"{left['kind']}:{left['reference']} has divergent content hashes", "resolution_plan_id": None})
    return {"ok": True, "reason_codes": ["CONFLICT_SCAN_VALID"], "evidence": items, "conflicts": conflicts}


def plan_resolution(conflicts: Any, oracle: Any) -> dict[str, Any]:
    fields = {"conflict_id", "left_evidence_id", "right_evidence_id", "claim", "resolution_plan_id"}
    if not isinstance(conflicts, list) or not conflicts:
        return _fail("CONFLICT_SET_EMPTY")
    if len(conflicts) > 32 or not _valid_oracle(oracle) or any(not isinstance(item, dict) or set(item) != fields or not all(SAFE.fullmatch(str(item[key])) for key in ("conflict_id", "left_evidence_id", "right_evidence_id")) or not isinstance(item["claim"], str) or not 1 <= len(item["claim"]) <= 1000 for item in conflicts):
        return _fail("CONFLICT_INPUT_INVALID")
    inputs = {"conflict_ids": sorted(item["conflict_id"] for item in conflicts), "oracle": oracle, "actions": ["reproduce-from-oracle", "obtain-clean-context-validation", "owner-decision-if-unresolved"]}
    plan = {"schema_version": 1, "plan_id": f"resolution-{hashlib.sha256(canonical_bytes(inputs)).hexdigest()[:24]}", "status": "requires-evidence", **inputs}
    plan["content_sha256"] = content_hash(plan)
    return {"ok": True, "plan": plan}
