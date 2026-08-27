#!/usr/bin/env python3
"""B1 focused retention schema, integrity and authority contract checks."""

from __future__ import annotations

import hashlib
import json
import sys
from copy import deepcopy
from pathlib import Path

TOOLS = Path(__file__).resolve().parents[1]
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    CONTRACT_ROOT,
    LIVE_RECORD_LIMIT,
    build_admission_certificate,
    content_hash,
    document_bytes,
    validate_lease_generation_head,
    validate_retirement_receipt,
)
from multi_agent_orchestration.leases import expire_lease, issue_lease

SHA_A, SHA_B, SHA_C = "a" * 64, "b" * 64, "c" * 64
T0, T1 = "2026-08-27T03:00:00Z", "2026-08-27T04:00:00Z"
PRIVACY = {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False}
AUTHORITY = {"available": True, "project_id": "universal-agent-os", "binding_sha256": SHA_A, "genesis_revision": 2, "genesis_source_sha256": SHA_B}


def has(reasons: list[str], code: str) -> bool:
    return code in reasons


def retirement_id(receipt: dict) -> str:
    seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
    raw = json.dumps(seed, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return "retirement-" + hashlib.sha256(raw).hexdigest()[:24]


def fixture() -> tuple[dict, dict, list[dict], dict, dict]:
    binding = {"project_id": "universal-agent-os", "task_id": "task_one", "task_sha256": SHA_A, "scope_sha256": SHA_B, "authority_sha256": SHA_C}
    active = issue_lease([], binding, "worker-one", T0, T1)["lease"]
    lease = expire_lease(active, T1)["lease"]
    target = f"leases/{lease['lease_id']}.json"
    built = build_admission_certificate("lease", target, lease, AUTHORITY, operation="canonical-lease-expire", transaction_id="1" * 24, plan_id="2" * 24, context_authority_sha256=SHA_C, admission_sequence=1, previous_certificate_sha256=None, admitted_at=T1)
    certificate = built["certificate"]
    lineage_hash = hashlib.sha256(json.dumps([certificate["content_sha256"]], separators=(",", ":")).encode()).hexdigest()
    receipt = {
        "schema_version": 1,
        "retirement_id": "",
        "project_id": "universal-agent-os",
        "binding_sha256": SHA_A,
        "genesis_revision": 2,
        "genesis_source_sha256": SHA_B,
        "live_limit": 256,
        "record_kind": "lease",
        "record_id": lease["lease_id"],
        "original_target": target,
        "record_sha256": hashlib.sha256(document_bytes(lease)).hexdigest(),
        "record_content_sha256": lease["content_sha256"],
        "admission_count": 1,
        "latest_certificate_id": certificate["certificate_id"],
        "latest_certificate_path": f"admissions/lease/{lease['lease_id']}/{certificate['certificate_id']}.json",
        "latest_certificate_sha256": hashlib.sha256(document_bytes(certificate)).hexdigest(),
        "lineage_sha256": lineage_hash,
        "eligibility": "lease-terminal",
        "closure_proof": {"kind": "terminal-admission", "reference": f"admissions/lease/{lease['lease_id']}/{certificate['certificate_id']}.json", "sha256": hashlib.sha256(document_bytes(certificate)).hexdigest()},
        "transaction_id": "3" * 24,
        "plan_id": "4" * 24,
        "retired_at": "2026-08-27T04:01:00Z",
        "privacy": PRIVACY,
        "content_sha256": "",
    }
    receipt["retirement_id"] = retirement_id(receipt)
    receipt["content_sha256"] = content_hash(receipt)
    head = {
        "schema_version": 1,
        "project_id": "universal-agent-os",
        "binding_sha256": SHA_A,
        "genesis_revision": 2,
        "genesis_source_sha256": SHA_B,
        "task_id": lease["task_id"],
        "maximum_generation": lease["generation"],
        "retirement_id": receipt["retirement_id"],
        "retirement_sha256": hashlib.sha256(document_bytes(receipt)).hexdigest(),
        "previous_head_sha256": None,
        "updated_at": "2026-08-27T04:01:00Z",
        "privacy": PRIVACY,
        "content_sha256": "",
    }
    head["content_sha256"] = content_hash(head)
    return active, lease, [certificate], receipt, head


def main() -> int:
    cases: list[tuple[str, bool]] = []
    active, lease, certificates, receipt, head = fixture()
    retirement_schema = json.loads((CONTRACT_ROOT / "orchestration-retirement.schema.json").read_text())
    generation_schema = json.loads((CONTRACT_ROOT / "orchestration-lease-generation-head.schema.json").read_text())

    cases.append(("B1-01-live-limit-schema-parity", LIVE_RECORD_LIMIT == 256 and retirement_schema["properties"]["live_limit"]["const"] == LIVE_RECORD_LIMIT))
    cases.append(("B1-02-admission-physical-parity", retirement_schema["properties"]["admission_count"]["maximum"] == ADMISSION_PHYSICAL_LIMIT))
    cases.append(("B1-03-valid-terminal-retirement", validate_retirement_receipt(receipt, record=lease, certificates=certificates, authority=AUTHORITY) == []))
    cases.append(("B1-04-active-lease-not-retirable", has(validate_retirement_receipt(receipt, record=active, certificates=certificates, authority=AUTHORITY), "RETIREMENT_RECORD_INELIGIBLE")))

    released = deepcopy(lease)
    released["status"] = "released"
    released["content_sha256"] = content_hash(released)
    cases.append(("B1-05-released-semantics-not-invented", has(validate_retirement_receipt(receipt, record=released, certificates=certificates, authority=AUTHORITY), "RETIREMENT_RECORD_INELIGIBLE")))

    tampered = {**receipt, "lineage_sha256": SHA_C}
    cases.append(("B1-06-lineage-tamper-rejected", has(validate_retirement_receipt(tampered, record=lease, certificates=certificates, authority=AUTHORITY), "RETIREMENT_RECEIPT_INTEGRITY_INVALID")))
    wrong_record = {**lease, "holder_id": "intruder"}
    wrong_record["content_sha256"] = content_hash(wrong_record)
    cases.append(("B1-07-record-mismatch-rejected", has(validate_retirement_receipt(receipt, record=wrong_record, certificates=certificates, authority=AUTHORITY), "RETIREMENT_RECORD_MISMATCH")))
    cases.append(("B1-08-admission-mismatch-rejected", has(validate_retirement_receipt(receipt, record=lease, certificates=[], authority=AUTHORITY), "RETIREMENT_ADMISSION_INVALID")))
    copied_authority = {**AUTHORITY, "project_id": "copied-project"}
    cases.append(("B1-09-cross-project-authority-rejected", has(validate_retirement_receipt(receipt, record=lease, certificates=certificates, authority=copied_authority), "RETIREMENT_AUTHORITY_MISMATCH")))

    cases.append(("B1-10-valid-generation-head", validate_lease_generation_head(head, retirement=receipt, record=lease, authority=AUTHORITY) == []))
    wrong_generation = {**head, "maximum_generation": 2}
    wrong_generation["content_sha256"] = content_hash(wrong_generation)
    cases.append(("B1-11-generation-mismatch-rejected", has(validate_lease_generation_head(wrong_generation, retirement=receipt, record=lease, authority=AUTHORITY), "LEASE_GENERATION_HEAD_MISMATCH")))
    wrong_retirement = {**head, "retirement_id": "retirement-" + "f" * 24}
    wrong_retirement["content_sha256"] = content_hash(wrong_retirement)
    cases.append(("B1-12-retirement-binding-rejected", has(validate_lease_generation_head(wrong_retirement, retirement=receipt, record=lease, authority=AUTHORITY), "LEASE_GENERATION_HEAD_MISMATCH")))
    cases.append(("B1-13-generation-schema-is-closed", generation_schema.get("additionalProperties") is False and set(generation_schema["required"]) == set(head)))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
