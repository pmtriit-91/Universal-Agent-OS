#!/usr/bin/env python3
"""B4b-b focused validation closure and completion non-reauthorization checks."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_context_memory import receipt_hash
from multi_agent_orchestration.contracts import document_bytes
from multi_agent_orchestration.test_live_inventory import (
    BUDGET,
    EVIDENCE,
    ORACLE,
    PRODUCER,
    SHA_A,
    VALIDATOR,
    fixture,
    has,
    issue,
)


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def handoff_proof(agent: Path, task_id: str = "task_one", suffix: str = "1", *, commit_receipt: bool = True) -> dict:
    root = agent.parent
    if not (root / ".git").exists():
        git(root, "init", "-q")
        git(root, "config", "user.email", "agent-os@example.invalid")
        git(root, "config", "user.name", "Agent OS Test")
        write_json(agent / "project/project-binding.json", {"project_id": "universal-agent-os"})
        (root / "proof.txt").write_text("durable handoff proof\n", encoding="utf-8")
        git(root, "add", ".agents/project/project-binding.json", "proof.txt")
        git(root, "commit", "-qm", "proof base")
    base = git(root, "rev-parse", "HEAD")
    proof_sha = hashlib.sha256((root / "proof.txt").read_bytes()).hexdigest()
    handoff_id = f"handoff-{suffix * 24}"
    receipt = {
        "schema_version": 2,
        "id": handoff_id,
        "project_id": "universal-agent-os",
        "task_id": task_id,
        "from_owner": "Agent OS Test",
        "to_owner": None,
        "base_commit": base,
        "created_at": "2026-08-27T05:10:00Z",
        "verified_outcomes": ["Durable completion or resolution handoff exists."],
        "unresolved_risks": [],
        "next_action": "Retire exact orchestration validation after proof verification.",
        "evidence": [{"path": "proof.txt", "sha256": proof_sha, "git_commit": base}],
        "content_sha256": "",
    }
    receipt["content_sha256"] = receipt_hash(receipt)
    path = agent / f"project/context/handoffs/{handoff_id}.json"
    write_json(path, receipt)
    if commit_receipt:
        git(root, "add", str(path.relative_to(root)))
        git(root, "commit", "-qm", f"handoff {suffix}")
    reference = str(path.relative_to(agent))
    return {"kind": "context-handoff", "reference": reference, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def succeeded(service, binding):
    lease = issue(service, binding, 0)["lease"]
    attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    attempt = service.attempt("transition", attempt, lease=lease, target="running", observed_at="2026-08-27T05:00:02Z")["attempt"]
    evidence = [{"reference": EVIDENCE[0]["reference"], "sha256": EVIDENCE[0]["sha256"]}]
    attempt = service.attempt("transition", attempt, lease=lease, target="succeeded", observed_at="2026-08-27T05:00:03Z", evidence_refs=evidence)["attempt"]
    validation = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")["validation"]
    return lease, attempt, validation


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        lease, attempt, validation = succeeded(service, binding)
        cases.append(("B4BB-01-live-completion-is-eligible", service.completion_eligibility(attempt, validation, lease).get("ok") is True))
        cases.append(("B4BB-02-validation-proof-required", has(service.plan_retirement("validation", validation["validation_id"]), "RETIREMENT_PROOF_REQUIRED")))
        cases.append(("B4BB-03-validation-before-attempt-order", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof={"kind": "completion", "reference": "history/validation/validation-" + "f" * 24 + "/retirement.json", "sha256": SHA_A}), "RETIREMENT_DEPENDENCY_LIVE")))
        plan = service.plan_retirement("validation", validation["validation_id"], closure_proof=proof)["plan"]
        retired_validation = service.apply_retirement(plan, True)
        cases.append(("B4BB-04-canonical-handoff-retires-validation", retired_validation.get("ok") is True and retired_validation["retirement"]["closure_proof"] == proof))
        cases.append(("B4BB-05-archived-validation-cannot-complete", has(service.completion_eligibility(attempt, validation, lease), "ORCHESTRATION_RECORD_RETIRED")))
        completion_proof = {"kind": "completion", "reference": f"history/validation/{validation['validation_id']}/retirement.json", "sha256": hashlib.sha256(document_bytes(retired_validation["retirement"])).hexdigest()}
        cases.append(("B4BB-06-succeeded-attempt-proof-required", has(service.plan_retirement("attempt", attempt["attempt_id"]), "RETIREMENT_PROOF_REQUIRED")))
        attempt_plan = service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=completion_proof)["plan"]
        retired_attempt = service.apply_retirement(attempt_plan, True)
        cases.append(("B4BB-07-attempt-binds-validation-history", retired_attempt.get("ok") is True and retired_attempt["retirement"]["closure_proof"] == completion_proof))
        cases.append(("B4BB-08-archived-attempt-cannot-complete", has(service.completion_eligibility(attempt, validation, lease), "ORCHESTRATION_RECORD_RETIRED")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        wrong_task = handoff_proof(agent, "other_task", "2")
        _lease, _attempt, validation = succeeded(service, binding)
        cases.append(("B4BB-09-cross-task-handoff-rejected", has(service.plan_retirement("validation", validation["validation_id"], closure_proof=wrong_task), "RETIREMENT_PROOF_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        uncommitted = handoff_proof(agent, commit_receipt=False)
        _lease, _attempt, validation = succeeded(service, binding)
        cases.append(("B4BB-10-uncommitted-handoff-rejected", has(service.plan_retirement("validation", validation["validation_id"], closure_proof=uncommitted), "RETIREMENT_PROOF_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        lease = issue(service, binding, 0)["lease"]
        attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        validation = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "fail")["validation"]
        retired = service.apply_retirement(service.plan_retirement("validation", validation["validation_id"], closure_proof=proof)["plan"], True)
        cases.append(("B4BB-11-negative-validation-handoff-closure", retired.get("ok") is True and retired["retirement"]["eligibility"] == "validation-closed"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        _lease, attempt, passed = succeeded(service, binding)
        service.apply_retirement(service.plan_retirement("validation", passed["validation_id"], closure_proof=proof)["plan"], True)
        failed = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "fail")["validation"]
        retired = service.apply_retirement(service.plan_retirement("validation", failed["validation_id"], closure_proof=proof)["plan"], True)
        completion_proof = {"kind": "completion", "reference": f"history/validation/{failed['validation_id']}/retirement.json", "sha256": hashlib.sha256(document_bytes(retired["retirement"])).hexdigest()}
        cases.append(("B4BB-12-negative-history-cannot-close-success", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=completion_proof), "RETIREMENT_PROOF_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        _lease, _attempt, validation = succeeded(service, binding)
        plan = service.plan_retirement("validation", validation["validation_id"], closure_proof=proof)["plan"]
        interrupted = service.apply_retirement(plan, True, test_fail_stage="after-publish")
        transaction_id = next((agent / "_runtime/orchestration/transactions").glob("*/retirement-index.json")).parent.name
        recovery = service.plan_retirement_recovery(transaction_id)
        recovered = service.apply_retirement_recovery(recovery["plan"], True)
        cases.append(("B4BB-13-validation-retirement-recovery", has(interrupted, "RETIREMENT_APPLY_INTERRUPTED") and recovery["plan"]["input"]["action"] == "finish-removal" and recovered.get("ok") is True))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
