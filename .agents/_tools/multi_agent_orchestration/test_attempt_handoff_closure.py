#!/usr/bin/env python3
"""AC2 focused successor-or-handoff terminal attempt retirement checks."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_context_memory import receipt_hash
from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT, admission_certificate_path, build_admission_certificate, content_hash, document_bytes
from multi_agent_orchestration.test_attempt_history_retry import failed_attempt, retry
from multi_agent_orchestration.test_live_inventory import BUDGET, EVIDENCE, ORACLE, PRODUCER, SHA_A, VALIDATOR, fixture, has, issue, state


def git(root: Path, *args: str) -> str:
    result = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True, check=True)
    return result.stdout.strip()


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def handoff_proof(
    agent: Path,
    *,
    suffix: str = "1",
    project_id: str = "universal-agent-os",
    task_id: str = "task_one",
    created_at: str = "2026-08-27T05:10:00Z",
    schema_version: int = 2,
    commit_receipt: bool = True,
) -> dict:
    root = agent.parent
    if not (root / ".git").exists():
        git(root, "init", "-q")
        git(root, "config", "user.email", "agent-os@example.invalid")
        git(root, "config", "user.name", "Agent OS Test")
        write_json(agent / "project/project-binding.json", {"project_id": "universal-agent-os"})
        (root / "proof.txt").write_text("durable attempt handoff proof\n", encoding="utf-8")
        git(root, "add", ".agents/project/project-binding.json", "proof.txt")
        git(root, "commit", "-qm", "proof base")
    base = git(root, "rev-parse", "HEAD")
    proof_sha = hashlib.sha256((root / "proof.txt").read_bytes()).hexdigest()
    handoff_id = f"handoff-{suffix * 24}"
    evidence = {"path": "proof.txt", "sha256": proof_sha}
    if schema_version == 2:
        evidence["git_commit"] = base
    receipt = {
        "schema_version": schema_version,
        "id": handoff_id,
        "project_id": project_id,
        "task_id": task_id,
        "from_owner": "Agent OS Test",
        "to_owner": None,
        "base_commit": base,
        "created_at": created_at,
        "verified_outcomes": ["Durable terminal attempt resolution exists."],
        "unresolved_risks": [],
        "next_action": "Retire the exact terminal attempt after closure verification.",
        "evidence": [evidence],
        "content_sha256": "",
    }
    receipt["content_sha256"] = receipt_hash(receipt)
    path = agent / f"project/context/handoffs/{handoff_id}.json"
    write_json(path, receipt)
    if commit_receipt:
        git(root, "add", str(path.relative_to(root)))
        git(root, "commit", "-qm", f"handoff {suffix}")
    return {
        "kind": "context-handoff",
        "reference": str(path.relative_to(agent)),
        "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
    }


def cancelled_attempt(service, binding):
    lease = issue(service, binding, 0)["lease"]
    attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
    attempt = service.attempt("cancel", attempt, lease=lease, cancelled_at="2026-08-27T05:00:03Z", reason="bounded closeout")["attempt"]
    return lease, attempt


def remove_terminal_timestamp(agent: Path, attempt: dict) -> dict:
    changed = {**attempt, "ended_at": None}
    changed["content_sha256"] = content_hash(changed)
    directory = agent / f"project/orchestration/admissions/attempt/{attempt['attempt_id']}"
    certificates = [json.loads(path.read_text(encoding="utf-8")) for path in directory.glob("*.json")]
    latest = max(certificates, key=lambda item: item["admission_sequence"])
    authority = {field: latest[field] for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")}
    rebuilt = build_admission_certificate(
        "attempt", latest["target"], changed, authority,
        operation=latest["operation"], transaction_id=latest["transaction_id"], plan_id=latest["plan_id"],
        context_authority_sha256=latest["context_authority_sha256"], admission_sequence=latest["admission_sequence"],
        previous_certificate_sha256=latest["previous_certificate_sha256"], admitted_at=latest["admitted_at"],
    )["certificate"]
    (agent / f"project/orchestration/{latest['target']}").write_bytes(document_bytes(changed))
    (directory / f"{latest['certificate_id']}.json").unlink()
    (agent / f"project/orchestration/{admission_certificate_path(rebuilt)}").write_bytes(document_bytes(rebuilt))
    return changed


def main() -> int:
    os.environ["AGENT_OS_TEST_MODE"] = "1"
    cases: list[tuple[str, bool]] = [("AC2-01-production-live-limit-parity", LIVE_RECORD_LIMIT == 256)]

    for name, status, created_at in (
        ("AC2-02-failed-after-terminal-handoff", "failed", "2026-08-27T05:10:00Z"),
        ("AC2-03-cancelled-equal-terminal-handoff", "cancelled", "2026-08-27T05:00:03Z"),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, binding = fixture(agent)
            lease, attempt = failed_attempt(service, binding) if status == "failed" else cancelled_attempt(service, binding)
            proof = handoff_proof(agent, created_at=created_at)
            planned = service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof)
            applied = service.apply_retirement(planned.get("plan"), True) if planned.get("ok") else planned
            history = agent / f"project/orchestration/history/attempt/{attempt['attempt_id']}"
            cases.append((name, applied.get("ok") is True and history.is_dir() and applied["retirement"]["closure_proof"] == proof and has(service.attempt("transition", attempt, lease=lease, target="running", observed_at="2026-08-27T05:20:00Z"), "ORCHESTRATION_RECORD_RETIRED")))

    for name, options, expected in (
        ("AC2-04-wrong-project-rejects", {"project_id": "foreign-project"}, "RETIREMENT_PROOF_INVALID"),
        ("AC2-05-wrong-task-rejects", {"task_id": "other_task"}, "RETIREMENT_PROOF_INVALID"),
        ("AC2-06-preterminal-handoff-rejects", {"created_at": "2026-08-27T05:00:02Z"}, "RETIREMENT_PROOF_TEMPORAL_INVALID"),
        ("AC2-07-invalid-handoff-time-rejects", {"created_at": "invalid"}, "RETIREMENT_PROOF_TEMPORAL_INVALID"),
        ("AC2-08-legacy-v1-rejects", {"schema_version": 1}, "RETIREMENT_PROOF_INVALID"),
        ("AC2-09-uncommitted-rejects", {"commit_receipt": False}, "RETIREMENT_PROOF_INVALID"),
    ):
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, binding = fixture(agent)
            _lease, attempt = failed_attempt(service, binding)
            proof = handoff_proof(agent, **options)
            before = state(agent)
            result = service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof)
            cases.append((name, has(result, expected) and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        proof = handoff_proof(agent)
        proof["sha256"] = "f" * 64
        before = state(agent)
        cases.append(("AC2-10-wrong-proof-hash-rejects", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof), "RETIREMENT_PROOF_INVALID") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        proof = handoff_proof(agent)
        (agent / proof["reference"]).write_text("{}\n", encoding="utf-8")
        before = state(agent)
        cases.append(("AC2-11-changed-after-commit-rejects", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof), "RETIREMENT_PROOF_INVALID") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        attempt = remove_terminal_timestamp(agent, attempt)
        proof = handoff_proof(agent)
        before = state(agent)
        cases.append(("AC2-12-missing-attempt-end-rejects", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof), "RETIREMENT_PROOF_TEMPORAL_INVALID") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        before = state(agent)
        cases.append(("AC2-13-malformed-envelope-is-invalid", has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof={}), "RETIREMENT_PROOF_INVALID") and state(agent) == before))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        proof = handoff_proof(agent)
        validation = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "fail")
        cases.append(("AC2-14-live-validation-precedes-handoff", validation.get("ok") is True and has(service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof), "RETIREMENT_DEPENDENCY_LIVE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, attempt = failed_attempt(service, binding)
        successor = retry(service, attempt, lease)["attempt"]
        plan = service.plan_retirement("attempt", attempt["attempt_id"])["plan"]
        cases.append(("AC2-15-admitted-successor-remains-valid", plan["input"]["closure_proof"]["kind"] == "admitted-successor" and plan["input"]["closure_proof"]["reference"].endswith(f"/{successor['attempt_id']}.json")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, attempt = failed_attempt(service, binding)
        retry(service, attempt, lease)
        second = retry(service, attempt, lease, 5, "e" * 64)
        cases.append(("AC2-16-conflicting-successors-reject", second.get("ok") is True and has(service.plan_retirement("attempt", attempt["attempt_id"]), "RETIREMENT_DEPENDENCY_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        _lease, attempt = failed_attempt(service, binding)
        proof = handoff_proof(agent)
        planned = service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof)
        if planned.get("ok"):
            (agent / proof["reference"]).write_text("{}\n", encoding="utf-8")
            result = service.apply_retirement(planned["plan"], True)
        else:
            result = planned
        cases.append(("AC2-17-apply-revalidates-proof", has(result, "RETIREMENT_PLAN_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, attempt = failed_attempt(service, binding)
        start = datetime(2026, 8, 27, 5, 0, 10, tzinfo=timezone.utc)
        for offset in range(LIVE_RECORD_LIMIT - 1):
            created = (start + timedelta(seconds=offset)).isoformat().replace("+00:00", "Z")
            service.attempt("create", lease, budget=BUDGET, created_at=created, evidence_tuple_sha256=hashlib.sha256(created.encode()).hexdigest())
        blocked = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:05:00Z", evidence_tuple_sha256="d" * 64)
        proof = handoff_proof(agent)
        planned = service.plan_retirement("attempt", attempt["attempt_id"], closure_proof=proof)
        retired = service.apply_retirement(planned["plan"], True) if planned.get("ok") else planned
        freed = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T05:05:01Z", evidence_tuple_sha256="e" * 64)
        cases.append(("AC2-18-live-256-handoff-frees-slot", has(blocked, "LIVE_CAPACITY_EXHAUSTED") and retired.get("ok") is True and freed.get("ok") is True))

    os.environ.pop("AGENT_OS_TEST_MODE", None)
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
