"""Acceptance-oracle validation with explicit validator correlation."""

from __future__ import annotations

import re
from copy import deepcopy
from typing import Any

from multi_agent_orchestration.conflicts import (
    _valid_oracle,
    detect_conflicts,
    merge_evidence,
)
from multi_agent_orchestration.contracts import content_hash, validate_record

SHA = re.compile(r"^[0-9a-f]{64}$")
PROFILE_FIELDS = {"context_sha256", "model_id", "oracle_id", "evidence_set_sha256"}
RELATIONS = {"independent", "partially-correlated", "correlated", "unknown"}


def _fail(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def _profile(value: Any) -> bool:
    return isinstance(value, dict) and set(value) == PROFILE_FIELDS and SHA.fullmatch(str(value["context_sha256"])) is not None and SHA.fullmatch(str(value["evidence_set_sha256"])) is not None and all(isinstance(value[key], str) and 1 <= len(value[key]) <= 128 for key in ("model_id", "oracle_id"))


def assess_relation(producer: Any, validator: Any) -> dict[str, Any]:
    if not _profile(producer) or not _profile(validator):
        return {"ok": False, "relation": "unknown", "correlation_basis": "profile-invalid", "reason_codes": ["CORRELATION_PROFILE_INVALID"]}
    same = sorted(key for key in PROFILE_FIELDS if producer[key] == validator[key])
    different = sorted(PROFILE_FIELDS - set(same))
    relation = "correlated" if not different else "independent" if not same else "partially-correlated"
    basis = f"same:{','.join(same) or 'none'};different:{','.join(different) or 'none'}"
    return {"ok": True, "relation": relation, "correlation_basis": basis, "reason_codes": ["CORRELATION_VALID"]}


def build_validation(
    attempt: Any,
    oracle: Any,
    evidence: Any,
    producer_profile: Any,
    validator_profile: Any,
    claimed_relation: str,
    disposition: str,
    *,
    reason_codes: list[str] | None = None,
    conflicts: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    if validate_record("attempt", attempt):
        return _fail("VALIDATION_ATTEMPT_INVALID")
    if not _valid_oracle(oracle):
        return _fail("VALIDATION_ORACLE_INVALID")
    merged = merge_evidence([evidence] if isinstance(evidence, list) else evidence)
    if not merged.get("ok"):
        return _fail(merged.get("reason_codes", ["EVIDENCE_INVALID"])[0])
    relation = assess_relation(producer_profile, validator_profile)
    if not relation.get("ok"):
        return _fail("CORRELATION_PROFILE_INVALID")
    if claimed_relation not in RELATIONS or claimed_relation != relation["relation"]:
        return _fail("VALIDATOR_RELATION_MISMATCH")
    scanned = detect_conflicts(merged["evidence"])
    if not scanned.get("ok"):
        return _fail(scanned.get("reason_codes", ["EVIDENCE_INVALID"])[0])
    conflict_set = scanned["conflicts"]
    if conflicts is not None and conflicts != conflict_set:
        return _fail("VALIDATION_CONFLICT_SET_MISMATCH")
    if disposition not in {"pass", "fail", "escalate"}:
        return _fail("VALIDATION_DISPOSITION_INVALID")
    if disposition == "pass" and conflict_set:
        return _fail("VALIDATION_CONFLICT_UNRESOLVED")
    reasons = reason_codes or ([] if claimed_relation == "independent" else ["VALIDATOR_CORRELATED"])
    if len(reasons) > 32 or len(reasons) != len(set(reasons)) or any(re.fullmatch(r"[A-Z][A-Z0-9_]{2,63}", str(code)) is None for code in reasons):
        return _fail("VALIDATION_REASON_INVALID")
    seed = {"attempt_id": attempt["attempt_id"], "oracle": oracle, "evidence": merged["evidence"], "relation": claimed_relation, "disposition": disposition, "conflicts": conflict_set}
    record = {
        "schema_version": 1,
        "project_id": attempt["project_id"],
        "validation_id": f"validation-{content_hash(seed)[:24]}",
        "task_id": attempt["task_id"],
        "attempt_id": attempt["attempt_id"],
        "acceptance_oracle": deepcopy(oracle),
        "evidence": deepcopy(merged["evidence"]),
        "validator_relation": claimed_relation,
        "correlation_basis": relation["correlation_basis"],
        "disposition": disposition,
        "reason_codes": reasons,
        "conflicts": deepcopy(conflict_set),
        "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        "content_sha256": "",
    }
    record["content_sha256"] = content_hash(record)
    if validate_record("validation", record):
        return _fail("VALIDATION_RECORD_INVALID")
    return {"ok": True, "reason_codes": ["VALIDATION_VALID"], "validation": record}
