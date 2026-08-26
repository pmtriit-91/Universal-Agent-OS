"""Focused interrupted durable-admission recovery and legacy disposition checks."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import content_hash, document_bytes
from multi_agent_orchestration.leases import issue_lease
from multi_agent_orchestration.recovery import plan_recovery
from multi_agent_orchestration.service import OrchestrationService

SHA_A, SHA_B = "a" * 64, "b" * 64
HEAD = "c" * 40
T0, T1 = "2026-08-26T03:00:00Z", "2026-08-26T03:01:00Z"


def has(result: dict, code: str) -> bool:
    return not result.get("ok") and code in result.get("reason_codes", [])


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n", encoding="utf-8")


def configured(agent: Path) -> tuple[OrchestrationService, dict, dict]:
    snapshot = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}
    task = {"id": "task_one", "title": "Bounded", "owner": "worker-one", "scope": ["src/example.py"], "base_commit": HEAD, "status": "active", "claimed_at": T0, "updated_at": T0, "evidence": []}
    ledger = {"schema_version": 2, "project_id": "universal-agent-os", "tasks": [task], "index": {"schema_version": 2, "path": "task-ledger/index.json", "sha256": SHA_A}}
    registry = {"capabilities": {"standard_feature": {"mode": "STANDARD"}}, "vendor_skills": {}}
    oracle = {"oracle_id": "d2b", "kind": "tests", "reference": "tests/d2b", "sha256": SHA_A}
    service = OrchestrationService(agent, lambda: HEAD, lambda: datetime(2026, 8, 26, 3, tzinfo=timezone.utc))
    service._canonical_authority_inputs = lambda: (snapshot, ledger, registry)
    authority = service.evaluate_authority({}, {}, {}, task_id="task_one", current_commit=HEAD, capability_id="standard_feature", acceptance_oracle=oracle)
    binding = {**{field: authority["bindings"][field] for field in ("project_id", "task_id", "task_sha256", "scope_sha256")}, "authority_sha256": authority["authority_sha256"]}
    return service, binding, snapshot


def issue(service: OrchestrationService, binding: dict) -> dict:
    return service.lease("issue", [], binding=binding, holder_id="worker-one", issued_at=T0, expires_at="2026-08-26T04:00:00Z")["lease"]


def transactions(agent: Path) -> list[tuple[Path, dict, dict]]:
    result = []
    for receipt_path in (agent / "_runtime/orchestration/transactions").glob("*/receipt.json"):
        receipt = json.loads(receipt_path.read_text())
        admission_path = receipt_path.parent / "admission-index.json"
        if receipt.get("admission") and admission_path.is_file():
            result.append((receipt_path.parent, receipt, json.loads(admission_path.read_text())))
    return result


def latest_lease_transaction(agent: Path, lease_id: str) -> tuple[Path, dict, dict]:
    matches = [item for item in transactions(agent) if item[1].get("admission", {}).get("record_id") == lease_id]
    return max(matches, key=lambda item: json.loads((agent / "project/orchestration" / item[2]["certificate_path"]).read_text())["admission_sequence"])


def remove_terminal(directory: Path) -> None:
    (directory / "receipt.json").unlink()


def remove_certificate(agent: Path, admission: dict) -> None:
    (agent / "project/orchestration" / admission["certificate_path"]).unlink()


def main() -> int:
    cases: list[tuple[str, bool]] = []
    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        before = issue(service, binding)
        service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
        directory, _, admission = latest_lease_transaction(agent, before["lease_id"])
        remove_terminal(directory)
        remove_certificate(agent, admission)
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        target = agent / f"project/orchestration/leases/{before['lease_id']}.json"
        cases.append(("D2B-01-record-window-restores-before", planned["plan"]["input"]["action"] == "restore" and recovered.get("ok") and target.read_bytes() == (directory / "backup.bin").read_bytes()))
        cases.append(("D2B-02-restored-prior-pair-admitted", recovered["receipt"]["semantic_re_admission"] == "admitted" and service.plan_state(f"leases/{before['lease_id']}.json", before, SHA_A).get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, admission = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        remove_certificate(agent, admission)
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        cases.append(("D2B-03-create-window-deletes-record", planned["plan"]["input"]["action"] == "delete" and recovered.get("ok") and not (agent / f"project/orchestration/leases/{lease['lease_id']}.json").exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        before = issue(service, binding)
        service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
        directory, _, admission = latest_lease_transaction(agent, before["lease_id"])
        remove_terminal(directory)
        remove_certificate(agent, admission)
        target = agent / f"project/orchestration/leases/{before['lease_id']}.json"
        target.write_bytes((directory / "backup.bin").read_bytes())
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        cases.append(("D2B-04-before-without-after-certificate-noop", planned["plan"]["input"]["action"] == "noop" and recovered.get("ok") and service.plan_state(f"leases/{before['lease_id']}.json", before, SHA_A).get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, _ = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        direct = plan_recovery(agent / "project/orchestration", agent / "_runtime/orchestration", directory.name)
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        cases.append(("D2B-05-valid-pair-finalizes", has(direct, "RECOVERY_ADMISSION_AUTHORITY_UNAVAILABLE") and planned["plan"]["input"]["action"] == "finalize" and recovered["receipt"]["status"] == "finalized" and recovered["receipt"]["membership_outcome"] == "durable-pair-preserved"))
        cases.append(("D2B-06-finalized-pair-remains-admitted", service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A).get("ok") and has(service.plan_recovery(directory.name), "RECOVERY_ALREADY_TERMINAL")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        before = issue(service, binding)
        service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
        directory, _, _ = latest_lease_transaction(agent, before["lease_id"])
        remove_terminal(directory)
        target = agent / f"project/orchestration/leases/{before['lease_id']}.json"
        target.write_bytes((directory / "backup.bin").read_bytes())
        cases.append(("D2B-07-dormant-certificate-conflicts", has(service.plan_recovery(directory.name), "RECOVERY_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, admission = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        certificate = agent / "project/orchestration" / admission["certificate_path"]
        certificate.write_bytes(certificate.read_bytes() + b" ")
        cases.append(("D2B-08-tampered-certificate-conflicts", has(service.plan_recovery(directory.name), "RECOVERY_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, admission = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        certificate_name = Path(admission["certificate_path"]).name
        admission["certificate_path"] = f"admissions/lease/lease-{'f' * 24}/{certificate_name}"
        admission["content_sha256"] = content_hash(admission)
        write_json(directory / "admission-index.json", admission)
        cases.append(("D2B-09-wrong-record-admission-index-rejected", has(service.plan_recovery(directory.name), "RECOVERY_ADMISSION_INDEX_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, admission = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        planned = service.plan_recovery(directory.name)
        remove_certificate(agent, admission)
        cases.append(("D2B-10-plan-stales-on-certificate-loss", has(service.apply_recovery(planned["plan"], True), "RECOVERY_PLAN_STALE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, snapshot = configured(agent)
        lease = issue(service, binding)
        directory, _, _ = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        snapshot["project_id"] = "copied-project"
        cases.append(("D2B-11-cross-project-finalize-rejected", has(service.plan_recovery(directory.name), "RECOVERY_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, _ = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        (directory / "admission-index.json").unlink()
        planned = service.plan_recovery(directory.name)
        recovered = service.apply_recovery(planned["plan"], True)
        cases.append(("D2B-12-unindexed-valid-pair-finalizes", planned["plan"]["input"]["action"] == "finalize" and recovered["receipt"]["membership_outcome"] == "durable-pair-preserved" and service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A).get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        directory, _, admission = latest_lease_transaction(agent, lease["lease_id"])
        remove_terminal(directory)
        (directory / "admission-index.json").unlink()
        certificate = agent / "project/orchestration" / admission["certificate_path"]
        tampered = json.loads(certificate.read_text())
        tampered["record_sha256"] = SHA_A
        write_json(certificate, tampered)
        cases.append(("D2B-13-unindexed-invalid-certificate-conflicts", has(service.plan_recovery(directory.name), "RECOVERY_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue_lease([], binding, "legacy-worker", T0, "2026-08-26T04:00:00Z")["lease"]
        target = agent / f"project/orchestration/leases/{lease['lease_id']}.json"
        write_json(target, lease)
        receipt = {"schema_version": 1, "transaction_id": "d" * 24, "plan_id": "e" * 24, "plan_sha256": SHA_A, "status": "applied", "target": f"leases/{lease['lease_id']}.json", "before_sha256": None, "after_sha256": hashlib.sha256(document_bytes(lease)).hexdigest(), "admission": {"kind": "lease", "record_id": lease["lease_id"]}, "applied_at": T0}
        receipt["content_sha256"] = content_hash(receipt)
        write_json(agent / "_runtime/orchestration/transactions" / ("d" * 24) / "receipt.json", receipt)
        cases.append(("D2B-14-legacy-receipt-only-not-promoted", has(service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A), "LEASE_ADMISSION_STATE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        shutil.rmtree(agent / "_runtime/orchestration")
        cases.append(("D2B-15-runtime-tree-loss-keeps-membership", service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A).get("ok")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        before = issue(service, binding)
        service.lease("heartbeat", before, generation=1, heartbeat_at=T1)
        directory, _, admission = latest_lease_transaction(agent, before["lease_id"])
        remove_terminal(directory)
        remove_certificate(agent, admission)
        prior_path = next((agent / f"project/orchestration/admissions/lease/{before['lease_id']}").glob("*.json"))
        prior = json.loads(prior_path.read_text())
        prior["record_sha256"] = SHA_A
        write_json(prior_path, prior)
        cases.append(("D2B-16-invalid-prior-lineage-blocks-rollback", has(service.plan_recovery(directory.name), "RECOVERY_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding, _ = configured(agent)
        lease = issue(service, binding)
        runtime = agent / "_runtime/orchestration"
        obsolete = runtime / "transactions"
        for sequence in range(1025):
            directory = obsolete / f"obsolete-{sequence:04d}"
            directory.mkdir(parents=True, exist_ok=True)
            (directory / "receipt.json").write_text("{corrupt", encoding="utf-8")
        admitted = service.plan_state(f"leases/{lease['lease_id']}.json", lease, SHA_A)
        cases.append(("D2B-17-obsolete-corrupt-runtime-does-not-poison-membership", admitted.get("ok") is True))

        shutil.rmtree(runtime)
        heartbeat = service.lease("heartbeat", lease, generation=1, heartbeat_at=T1)
        current = heartbeat.get("lease", {})
        current_state = service.plan_state(f"leases/{lease['lease_id']}.json", current, SHA_A)
        cases.append(("D2B-18-runtime-ceiling-prune-recreates-without-outage", heartbeat.get("ok") is True and runtime.is_dir() and current_state.get("ok") is True))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
