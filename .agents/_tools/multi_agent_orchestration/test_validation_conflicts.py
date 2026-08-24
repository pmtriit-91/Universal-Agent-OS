#!/usr/bin/env python3
"""Focused provenance, correlation and conflict-resolution checks."""

from __future__ import annotations

import json
import sys
from copy import deepcopy
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt
from multi_agent_orchestration.conflicts import (
    detect_conflicts,
    merge_evidence,
    plan_resolution,
)
from multi_agent_orchestration.contracts import validate_record
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.validation import assess_relation, build_validation

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "c" * 64
COMMIT = "d" * 40


def has(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def main() -> int:
    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_A, "authority_sha256": SHA_A}
    lease = issue_lease([], binding, "worker-one", "2026-08-22T05:00:00Z", "2026-08-22T05:10:00Z")["lease"]
    attempt = create_attempt(lease, {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}, "2026-08-22T05:00:01Z", SHA_A)["attempt"]
    oracle = {"oracle_id": "focused-tests", "kind": "test-suite", "reference": "tests/focused", "sha256": SHA_A}
    evidence = {"evidence_id": "test-run", "kind": "test", "reference": "artifacts/test.json", "sha256": SHA_B, "git_commit": COMMIT}
    producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
    same = deepcopy(producer)
    partial = {**producer, "context_sha256": SHA_B}
    separate = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
    cases: list[tuple[str, bool]] = []
    cases.append(("C01-correlated", assess_relation(producer, same)["relation"] == "correlated"))
    cases.append(("C02-partial", assess_relation(producer, partial)["relation"] == "partially-correlated"))
    cases.append(("C03-independent", assess_relation(producer, separate)["relation"] == "independent"))
    false_independent = build_validation(attempt, oracle, [evidence], producer, same, "independent", "pass")
    cases.append(("C04-false-independence", has(false_independent, "VALIDATOR_RELATION_MISMATCH")))
    built = build_validation(attempt, oracle, [evidence], producer, separate, "independent", "pass")
    record = built["validation"]
    cases.append(("C05-valid-record", built.get("ok") and not validate_record("validation", record)))
    cases.append(("C06-deterministic", built == build_validation(attempt, oracle, [evidence], producer, separate, "independent", "pass")))
    bad_oracle = {**oracle, "sha256": "bad"}
    cases.append(("C07-oracle-invalid", has(build_validation(attempt, bad_oracle, [evidence], producer, separate, "independent", "pass"), "VALIDATION_ORACLE_INVALID")))
    bad_attempt = deepcopy(attempt); bad_attempt["content_sha256"] = SHA_C
    cases.append(("C08-attempt-invalid", has(build_validation(bad_attempt, oracle, [evidence], producer, separate, "independent", "pass"), "VALIDATION_ATTEMPT_INVALID")))
    merged = merge_evidence([[evidence], [deepcopy(evidence)]])
    cases.append(("C09-exact-dedup", merged.get("ok") and merged["evidence"] == [evidence]))
    identity_conflict = {**evidence, "sha256": SHA_C}
    cases.append(("C10-identity-conflict", has(merge_evidence([[evidence], [identity_conflict]]), "EVIDENCE_CONFLICT")))
    same_claim = {**evidence, "evidence_id": "second-run", "sha256": SHA_C}
    detected = detect_conflicts([evidence, same_claim])
    cases.append(("C11-claim-conflict", detected.get("ok") and len(detected["conflicts"]) == 1))
    cases.append(("C12-pass-conflict-blocked", has(build_validation(attempt, oracle, [evidence, same_claim], producer, separate, "independent", "pass", conflicts=detected["conflicts"]), "VALIDATION_CONFLICT_UNRESOLVED")))
    cases.append(("C12b-omitted-conflict-derived-and-blocked", has(build_validation(attempt, oracle, [evidence, same_claim], producer, separate, "independent", "pass"), "VALIDATION_CONFLICT_UNRESOLVED")))
    resolution = plan_resolution(detected["conflicts"], oracle)
    cases.append(("C13-resolution-plan", resolution.get("ok") and resolution["plan"]["status"] == "requires-evidence"))
    cases.append(("C14-no-semantic-merge", "semantic-merge" not in resolution["plan"]["actions"] and "owner-decision-if-unresolved" in resolution["plan"]["actions"]))
    cases.append(("C15-empty-resolution-rejected", has(plan_resolution([], oracle), "CONFLICT_SET_EMPTY")))
    correlated = build_validation(attempt, oracle, [evidence], producer, same, "correlated", "pass")
    cases.append(("C16-explicit-correlation", correlated.get("ok") and correlated["validation"]["validator_relation"] == "correlated"))
    invalid_evidence = {**evidence, "reference": "../private"}
    cases.append(("C17-invalid-evidence", has(merge_evidence([[invalid_evidence]]), "EVIDENCE_INVALID")))
    cases.append(("C18-privacy-floor", record["privacy"] == {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False}))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
