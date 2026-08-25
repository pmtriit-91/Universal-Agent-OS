"""Focused rejection matrix for reconstructed orchestration completion artifacts."""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.attempts import create_attempt
from multi_agent_orchestration.contracts import content_hash, validate_record
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.service import OrchestrationService
from multi_agent_orchestration.validation import build_validation

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "c" * 64
COMMIT = "d" * 40
T0, T1, T2 = "2026-08-25T01:00:00Z", "2026-08-25T01:01:00Z", "2026-08-25T01:02:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and result.get("reason_codes") == [code]


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service = OrchestrationService(agent, lambda: COMMIT, lambda: datetime(2026, 8, 25, 1, tzinfo=timezone.utc))
        snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
        task = {"id": "task_one", "title": "Bounded task", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": COMMIT, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
        ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
        registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
        oracle = {"oracle_id": "focused", "kind": "tests", "reference": "tests/focused", "sha256": SHA_A}
        service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
        authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=COMMIT, capability_id="standard_feature", acceptance_oracle=oracle)
        binding = {**{key: authority["bindings"][key] for key in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
        admitted_lease = service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-25T02:00:00Z")["lease"]
        fabricated_lease = issue_lease([], binding, "fabricator", T0, "2026-08-25T02:00:00Z")["lease"]
        reconstructed_lease = dict(admitted_lease, heartbeat_at=T1)
        reconstructed_lease["content_sha256"] = content_hash(reconstructed_lease)
        budget = {"max_seconds": 300, "max_cases": 20, "max_source_test_lines": 400, "max_paths": 4}
        cases.append(("C01-fabricated-real-authority-lease-rejected", not validate_record("lease", reconstructed_lease) and has(service.lease("heartbeat", reconstructed_lease, generation=1, heartbeat_at=T2), "LEASE_NOT_ADMITTED") and has(service.attempt("create", fabricated_lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_A), "LEASE_NOT_ADMITTED")))

        fabricated_attempt = create_attempt(admitted_lease, budget, T0, SHA_B)["attempt"]
        evidence = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/run.json", "sha256": SHA_B, "git_commit": COMMIT}]
        producer = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
        validator = {"context_sha256": SHA_B, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": SHA_B}
        cases.append(("C02-fabricated-attempt-rejected", has(service.validate(fabricated_attempt, oracle, evidence, producer, validator, "independent", "pass"), "ATTEMPT_NOT_ADMITTED")))

        initial = service.attempt("create", admitted_lease, budget=budget, created_at=T0, evidence_tuple_sha256=SHA_A)["attempt"]
        refs = [{"reference": "artifacts/run.json", "sha256": SHA_B}]
        running = service.attempt("transition", initial, lease=admitted_lease, target="running", observed_at=T1, evidence_refs=refs)["attempt"]
        succeeded = service.attempt("transition", running, lease=admitted_lease, target="succeeded", observed_at=T2)["attempt"]
        reconstructed = build_validation(succeeded, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        cases.append(("C03-reconstructed-pass-validation-not-completion-truth", has(service.completion_eligibility(succeeded, reconstructed, admitted_lease), "VALIDATION_NOT_ADMITTED")))

        conflicting = [*evidence, {**evidence[0], "evidence_id": "run-two", "sha256": SHA_C}]
        bypass = dict(reconstructed, evidence=conflicting, conflicts=[])
        bypass["content_sha256"] = content_hash(bypass)
        construction = service.validate(succeeded, oracle, conflicting, producer, validator, "independent", "pass", conflicts=[])
        cases.append(("C04-exact-conflict-construction-not-bypassable", not validate_record("validation", bypass) and has(construction, "VALIDATION_CONFLICT_SET_MISMATCH") and has(service.completion_eligibility(succeeded, bypass, admitted_lease), "VALIDATION_NOT_ADMITTED")))

        canonical = service.validate(succeeded, oracle, evidence, producer, validator, "independent", "pass")["validation"]
        eligible = service.completion_eligibility(succeeded, canonical, admitted_lease)
        cases.append(("C05-valid-canonical-admitted-chain-completes", eligible.get("ok") and eligible.get("attempt_id") == succeeded["attempt_id"] and succeeded["status"] == "succeeded"))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
