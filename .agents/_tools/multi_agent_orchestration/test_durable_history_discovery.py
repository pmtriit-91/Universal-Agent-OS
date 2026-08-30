#!/usr/bin/env python3
"""DR1 focused exact, bounded and read-only durable HISTORY discovery."""

from __future__ import annotations

import hashlib
import json
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import canonical_bytes, content_hash, document_bytes
from multi_agent_orchestration.durable_history import discover_durable_history
from multi_agent_orchestration.test_attempt_history_retry import failed_attempt, retry
from multi_agent_orchestration.test_graph_history_retirement import admit as admit_graph
from multi_agent_orchestration.test_graph_history_retirement import fixture as graph_fixture
from multi_agent_orchestration.test_graph_history_retirement import graph
from multi_agent_orchestration.test_history_bundle import retired_fixture
from multi_agent_orchestration.test_live_inventory import fixture, has, state
from multi_agent_orchestration.test_validation_completion_history import handoff_proof, succeeded


def authority(service):
    value = service._transactions._authority()
    assert value is not None
    return value


def rehash_retirement(receipt: dict) -> None:
    seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
    receipt["retirement_id"] = "retirement-" + hashlib.sha256(canonical_bytes(seed)).hexdigest()[:24]
    receipt["content_sha256"] = content_hash(receipt)


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        before = state(agent)
        found = discover_durable_history(storage, "lease", closed["lease_id"], authority(service))
        expected_target = f"leases/{closed['lease_id']}.json"
        cases.append(("DR1-01-exact-history-discovered", found.get("ok") is True and found.get("record") == closed))
        cases.append(("DR1-02-receipt-target-authority-bound", found.get("original_target") == expected_target and all(found.get("authority", {}).get(field) == authority(service).get(field) for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256"))))
        cases.append(("DR1-03-lineage-and-hashes-returned", len(found.get("certificates", [])) == 2 and len(found.get("admission_files", [])) == 2 and found.get("retirement_sha256") == hashlib.sha256(document_bytes(found["retirement"])).hexdigest()))
        cases.append(("DR1-04-discovery-is-read-only", state(agent) == before))
        cases.append(("DR1-05-missing-exact-history-local", has(discover_durable_history(storage, "lease", "lease-" + "f" * 24, authority(service)), "DURABLE_HISTORY_NOT_FOUND")))
        cases.append(("DR1-06-kind-id-shape-fails-closed", has(discover_durable_history(storage, "graph", closed["lease_id"], authority(service)), "DURABLE_HISTORY_TARGET_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        history = storage / f"history/lease/{closed['lease_id']}"
        shadow = history.parent / "shadow"
        shutil.copytree(history, shadow)
        shutil.rmtree(history)
        history.symlink_to(shadow, target_is_directory=True)
        cases.append(("DR1-07-symlink-bundle-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], authority(service)), "DURABLE_HISTORY_PATH_UNSAFE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        history = storage / f"history/lease/{closed['lease_id']}"
        (history / "extra.json").write_text("{}\n", encoding="utf-8")
        cases.append(("DR1-08-extra-member-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], authority(service)), "DURABLE_HISTORY_BUNDLE_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        history = storage / f"history/lease/{closed['lease_id']}"
        receipt_path = history / "retirement.json"
        receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
        receipt["original_target"] = f"leases/lease-{'e' * 24}.json"
        rehash_retirement(receipt)
        receipt_path.write_bytes(document_bytes(receipt))
        cases.append(("DR1-09-original-target-id-mismatch-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], authority(service)), "DURABLE_HISTORY_TARGET_MISMATCH")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        history = storage / f"history/lease/{closed['lease_id']}"
        certificate = next((history / "admissions").glob("*.json"))
        certificate.rename(certificate.with_name("admission-" + "0" * 24 + ".json"))
        cases.append(("DR1-10-certificate-filename-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], authority(service)), "DURABLE_HISTORY_ADMISSION_INVALID")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        wrong = {**authority(service), "project_id": "other-project"}
        cases.append(("DR1-11-cross-authority-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], wrong), "DURABLE_HISTORY_AUTHORITY_MISMATCH")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _, closed, _ = retired_fixture(agent)
        storage = agent / "project/orchestration"
        history = storage / f"history/lease/{closed['lease_id']}"
        (history / "record.json").write_text("{}\n", encoding="utf-8")
        cases.append(("DR1-12-record-tamper-rejected", has(discover_durable_history(storage, "lease", closed["lease_id"], authority(service)), "DURABLE_HISTORY_RECORD_INVALID")))

    with TemporaryDirectory() as temporary:
        storage = Path(temporary) / "orchestration"
        storage.mkdir()
        (storage / "history").write_text("not-a-directory\n", encoding="utf-8")
        minimum_authority = {
            "project_id": "universal-agent-os",
            "binding_sha256": "a" * 64,
            "genesis_revision": 2,
            "genesis_source_sha256": "b" * 64,
        }
        cases.append(("DR1-13-intermediate-file-rejected", has(discover_durable_history(storage, "lease", "lease-" + "f" * 24, minimum_authority), "DURABLE_HISTORY_PATH_UNSAFE")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = graph_fixture(agent)
        first, second = graph(service, authorities, binding, 1), graph(service, authorities, binding, 2)
        admit_graph(service, f"graphs/{first['graph_id']}.json", first)
        admit_graph(service, "graph.json", second)
        service.apply_retirement(service.plan_retirement("graph", first["graph_id"])["plan"], True)
        found = discover_durable_history(agent / "project/orchestration", "graph", first["graph_id"], authority(service))
        cases.append(("DR1-14-graph-bundle-compatible", found.get("ok") is True and found.get("original_target") == f"graphs/{first['graph_id']}.json"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        lease, predecessor = failed_attempt(service, binding)
        retry(service, predecessor, lease)
        service.apply_retirement(service.plan_retirement("attempt", predecessor["attempt_id"])["plan"], True)
        found = discover_durable_history(agent / "project/orchestration", "attempt", predecessor["attempt_id"], authority(service))
        cases.append(("DR1-15-attempt-bundle-compatible", found.get("ok") is True and found.get("record", {}).get("status") == "failed"))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, binding = fixture(agent)
        proof = handoff_proof(agent)
        _lease, _attempt, validation = succeeded(service, binding)
        service.apply_retirement(service.plan_retirement("validation", validation["validation_id"], closure_proof=proof)["plan"], True)
        found = discover_durable_history(agent / "project/orchestration", "validation", validation["validation_id"], authority(service))
        cases.append(("DR1-16-validation-bundle-compatible", found.get("ok") is True and found.get("retirement", {}).get("closure_proof") == proof))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
