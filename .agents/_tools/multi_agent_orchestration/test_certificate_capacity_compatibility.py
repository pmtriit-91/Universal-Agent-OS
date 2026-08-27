#!/usr/bin/env python3
"""A3a legacy lineage, reserve recovery and four-kind compatibility proof."""

from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    ADMISSION_PROGRESS_LIMIT,
    admission_certificate_path,
    build_admission_certificate,
    document_bytes,
)
from multi_agent_orchestration.test_certificate_capacity_transactions import (
    BUDGET,
    HEAD,
    SHA_A,
    fixture,
    authority,
    certificates,
    has,
    issue,
    set_limits,
    snapshot,
)

T0 = "2026-08-27T03:00:00Z"
ORACLE = {"oracle_id": "a3a", "kind": "tests", "reference": "tests/a3a", "sha256": SHA_A}
EVIDENCE = [{"evidence_id": "run-one", "kind": "test", "reference": "artifacts/a3a.json", "sha256": "b" * 64, "git_commit": HEAD}]
PRODUCER = {"context_sha256": SHA_A, "model_id": "model-a", "oracle_id": "oracle-a", "evidence_set_sha256": SHA_A}
VALIDATOR = {"context_sha256": "b" * 64, "model_id": "model-b", "oracle_id": "oracle-b", "evidence_set_sha256": "b" * 64}


def append_legacy(agent: Path, kind: str, record: dict, target: str, count: int) -> None:
    lineage = certificates(agent, kind, record[f"{kind}_id"])
    previous = lineage[-1]["content_sha256"]
    context = lineage[-1]["context_authority_sha256"]
    authority_document = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": "b" * 64}
    for sequence in range(len(lineage) + 1, count + 1):
        built = build_admission_certificate(kind, target, record, authority_document, operation="legacy-progress", transaction_id=f"{sequence:024x}", plan_id=f"{sequence + count:024x}", context_authority_sha256=context, admission_sequence=sequence, previous_certificate_sha256=previous, admitted_at=T0)
        certificate = built["certificate"]
        path = agent / "project/orchestration" / admission_certificate_path(certificate)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(document_bytes(certificate))
        previous = certificate["content_sha256"]


def latest_transaction(agent: Path, record_id: str) -> tuple[Path, dict]:
    candidates = []
    for receipt_path in (agent / "_runtime/orchestration/transactions").glob("*/receipt.json"):
        receipt = json.loads(receipt_path.read_text())
        if receipt.get("admission", {}).get("record_id") == record_id:
            certificate = json.loads((agent / "project/orchestration" / receipt["admission"]["certificate_path"]).read_text())
            candidates.append((receipt_path.parent, receipt, certificate["admission_sequence"]))
    directory, receipt, _ = max(candidates, key=lambda item: item[2])
    return directory, receipt


def apply_same(service: object, target: str, record: dict) -> dict:
    plan = service.plan_state(target, record, SHA_A)["plan"]
    return service.apply_state(plan, True, SHA_A)


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)
        service, _, _ = fixture(agent)
        active = issue(service)
        target = f"leases/{active['lease_id']}.json"
        append_legacy(agent, "lease", active, target, ADMISSION_PROGRESS_LIMIT)
        record_path = agent / "project/orchestration" / target
        before = record_path.read_bytes()
        blocked = service.lease("heartbeat", active, generation=1, heartbeat_at="2026-08-27T03:10:00Z")
        cases.append(("A3A-01-legacy-4096-progress-blocked", has(blocked, "ADMISSION_PROGRESS_CAPACITY_EXHAUSTED")))
        cases.append(("A3A-02-progress-reject-preserves-4096", record_path.read_bytes() == before and len(certificates(agent, "lease", active["lease_id"])) == ADMISSION_PROGRESS_LIMIT))

        original = service._transactions._commit_certificate
        service._transactions._commit_certificate = lambda *_args, **_kwargs: (_ for _ in ()).throw(OSError("injected terminal reserve failure"))
        rolled_back = service.lease("expire", active, observed_at="2026-08-27T04:00:00Z")
        service._transactions._commit_certificate = original
        cases.append(("A3A-03-reserve-failure-rolls-back", has(rolled_back, "APPLY_FAILED_ROLLED_BACK") and record_path.read_bytes() == before and len(certificates(agent, "lease", active["lease_id"])) == ADMISSION_PROGRESS_LIMIT))

        terminal = service.lease("expire", active, observed_at="2026-08-27T04:00:00Z")
        lineage = certificates(agent, "lease", active["lease_id"])
        cases.append(("A3A-04-reserve-reusable-after-rollback", terminal.get("ok") is True and terminal["lease"]["status"] == "expired"))
        cases.append(("A3A-05-terminal-lineage-exact-4097", len(lineage) == ADMISSION_PHYSICAL_LIMIT and lineage[-1]["admission_sequence"] == ADMISSION_PHYSICAL_LIMIT))

        directory, _ = latest_transaction(agent, active["lease_id"])
        (directory / "receipt.json").unlink()
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        cases.append(("A3A-06-recovery-finalizes-without-4098", planned["plan"]["input"]["action"] == "finalize" and recovered.get("ok") is True and len(certificates(agent, "lease", active["lease_id"])) == ADMISSION_PHYSICAL_LIMIT))
        shutil.rmtree(agent / "_runtime/orchestration")
        cases.append(("A3A-07-runtime-loss-preserves-4097", service.plan_state(target, terminal["lease"], SHA_A).get("ok") is True and len(certificates(agent, "lease", active["lease_id"])) == ADMISSION_PHYSICAL_LIMIT))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        pending = service.attempt("create", active, budget=BUDGET, created_at="2026-08-27T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        append_legacy(agent, "attempt", pending, f"attempts/{pending['attempt_id']}.json", 2)
        cancelled = service.attempt("cancel", pending, lease=active, cancelled_at="2026-08-27T03:00:02Z", reason="bounded closeout")
        cases.append(("A3A-08-pending-uses-terminal-reserve", cancelled.get("ok") is True and len(certificates(agent, "attempt", pending["attempt_id"])) == 3))
        retry = service.attempt("retry", cancelled["attempt"], lease=active, created_at="2026-08-27T03:00:03Z", evidence_tuple_sha256="d" * 64, reason="explicit fresh attempt")
        cases.append(("A3A-09-explicit-retry-uses-fresh-record", retry.get("ok") is True and retry["attempt"]["predecessor_attempt_id"] == pending["attempt_id"] and len(certificates(agent, "attempt", retry["attempt"]["attempt_id"])) == 1))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        pending = service.attempt("create", active, budget=BUDGET, created_at="2026-08-27T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        blocked = service.attempt("transition", pending, lease=active, target="blocked", observed_at="2026-08-27T03:00:02Z")["attempt"]
        failed = service.attempt("transition", blocked, lease=active, target="failed", observed_at="2026-08-27T03:00:03Z", reason="bounded failure")
        cases.append(("A3A-10-blocked-fails-with-reserve", failed.get("ok") is True and len(certificates(agent, "attempt", pending["attempt_id"])) == 3))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(2, 3)
        service, _, _ = fixture(agent)
        active = issue(service)
        pending = service.attempt("create", active, budget=BUDGET, created_at="2026-08-27T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        running = service.attempt("transition", pending, lease=active, target="running", observed_at="2026-08-27T03:00:02Z")["attempt"]
        succeeded = service.attempt("transition", running, lease=active, target="succeeded", observed_at="2026-08-27T03:00:03Z")
        lineage = certificates(agent, "attempt", pending["attempt_id"])
        cases.append(("A3A-11-running-succeeds-with-fresh-authority", succeeded.get("ok") is True and len(lineage) == 3 and lineage[-1]["context_authority_sha256"] == lineage[-2]["context_authority_sha256"]))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)
        service, _, _ = fixture(agent)
        binding = authority(service)
        lease = issue(service)
        attempt = service.attempt("create", lease, budget=BUDGET, created_at="2026-08-27T03:00:01Z", evidence_tuple_sha256=SHA_A)["attempt"]
        validation = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")["validation"]
        nodes = [{"task_id": "task_one", "task_sha256": binding["task_sha256"], "scope_sha256": binding["scope_sha256"], "depends_on": []}]
        graph = service.build_graph("universal-agent-os", SHA_A, HEAD, 1, T0, nodes, authorities_by_task={"task_one": binding["authority_sha256"]})["graph"]
        service.apply_state(service.plan_state("graph.json", graph, SHA_A)["plan"], True, SHA_A)
        records = (("graph", "graph.json", graph), ("lease", f"leases/{lease['lease_id']}.json", lease), ("attempt", f"attempts/{attempt['attempt_id']}.json", attempt), ("validation", f"validations/{validation['validation_id']}.json", validation))
        before = snapshot(agent)
        results = {kind: apply_same(service, target, record) for kind, target, record in records}
        cases.extend((f"A3A-{index:02d}-{kind}-same-byte-no-op", result == {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}) for index, (kind, result) in enumerate(results.items(), 12))
        cases.append(("A3A-16-four-kind-no-membership-write", snapshot(agent) == before))
        duplicate = service.validate(attempt, ORACLE, EVIDENCE, PRODUCER, VALIDATOR, "independent", "pass")
        cases.append(("A3A-17-duplicate-validation-no-op", duplicate == {"ok": True, "reason_codes": ["ORCHESTRATION_STATE_UNCHANGED"]}))

    set_limits(ADMISSION_PROGRESS_LIMIT, ADMISSION_PHYSICAL_LIMIT)
    failed_cases = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed_cases, "passed": len(cases) - len(failed_cases), "total": len(cases), "failed": failed_cases}, indent=2))
    return 0 if not failed_cases else 1


if __name__ == "__main__":
    sys.exit(main())
