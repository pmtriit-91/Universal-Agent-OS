"""Focused durable membership contract checks for AOS17-R2.1 D1."""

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
    ADMISSION_PROGRESS_LIMIT,
    admission_certificate_path,
    admitted_certificate,
    build_admission_certificate,
    content_hash,
    validate_admission_certificate,
)

ROOT = Path(__file__).resolve().parents[3]
SCHEMA = ROOT / ".agents/core/contracts/orchestration-admission.schema.json"
SHA = "a" * 64
AUTHORITY = {
    "project_id": "universal-agent-os",
    "binding_sha256": "b" * 64,
    "genesis_revision": 2,
    "genesis_source_sha256": "c" * 64,
}
TARGET = "graphs/graph-0123456789abcdef01234567.json"


def graph(generation: int) -> dict:
    value = {
        "schema_version": 1,
        "project_id": "universal-agent-os",
        "graph_id": "graph-0123456789abcdef01234567",
        "source_ledger_sha256": SHA,
        "source_commit": "d" * 40,
        "generation": generation,
        "created_at": "2026-08-25T12:00:00Z",
        "nodes": [{"task_id": "task_one", "task_sha256": SHA, "scope_sha256": SHA, "depends_on": []}],
        "privacy": {
            "contains_raw_conversation": False,
            "contains_private_chain_of_thought": False,
            "contains_credentials": False,
            "contains_unredacted_private_data": False,
        },
    }
    value["content_sha256"] = content_hash(value)
    return value


def issue(record: dict, sequence: int, previous: str | None = None) -> dict:
    result = build_admission_certificate(
        "graph",
        TARGET,
        record,
        AUTHORITY,
        operation="canonical-graph-admit",
        transaction_id=f"{sequence:024x}",
        plan_id=f"{sequence + 10:024x}",
        context_authority_sha256="e" * 64,
        admission_sequence=sequence,
        previous_certificate_sha256=previous,
        admitted_at="2026-08-25T12:00:00Z",
    )
    if not result.get("ok"):
        raise AssertionError(result)
    return result["certificate"]


def evaluate() -> list[tuple[str, bool]]:
    first_record = graph(1)
    first = issue(first_record, 1)
    second_record = graph(2)
    second = issue(second_record, 2, first["content_sha256"])
    copied_authority = {**AUTHORITY, "project_id": "copied-project"}
    copied_record = {**first_record, "project_id": "copied-project"}
    copied_record["content_sha256"] = content_hash(copied_record)

    tampered = deepcopy(second)
    tampered["operation"] = "manual-copy"
    broken_chain = deepcopy(second)
    broken_chain["previous_certificate_sha256"] = "f" * 64
    broken_chain["certificate_id"] = "admission-" + hashlib.sha256(
        json.dumps({key: value for key, value in broken_chain.items() if key not in {"certificate_id", "content_sha256"}}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()[:24]
    broken_chain["content_sha256"] = content_hash(broken_chain)
    cross_record = deepcopy(second)
    cross_record["record_id"] = "graph-fedcba9876543210fedcba98"
    cross_record["certificate_id"] = "admission-" + hashlib.sha256(
        json.dumps({key: value for key, value in cross_record.items() if key not in {"certificate_id", "content_sha256"}}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()[:24]
    cross_record["content_sha256"] = content_hash(cross_record)
    cross_kind_id = deepcopy(first)
    cross_kind_id["record_id"] = "lease-0123456789abcdef01234567"
    cross_kind_id["certificate_id"] = "admission-" + hashlib.sha256(
        json.dumps({key: value for key, value in cross_kind_id.items() if key not in {"certificate_id", "content_sha256"}}, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()[:24]
    cross_kind_id["content_sha256"] = content_hash(cross_kind_id)

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    lineage: list[dict] = []
    previous = None
    latest_record = first_record
    for sequence in range(1, 4098):
        latest_record = graph(sequence)
        certificate = issue(latest_record, sequence, previous)
        lineage.append(certificate)
        previous = certificate["content_sha256"]
    caller_class_rejected = False
    try:
        build_admission_certificate(
            "graph",
            TARGET,
            first_record,
            AUTHORITY,
            operation="canonical-graph-admit",
            operation_class="progress",
            transaction_id="1" * 24,
            plan_id="2" * 24,
            context_authority_sha256="e" * 64,
            admission_sequence=1,
            previous_certificate_sha256=None,
            admitted_at="2026-08-25T12:00:00Z",
        )
    except TypeError:
        caller_class_rejected = True
    beyond_physical = build_admission_certificate(
        "graph",
        TARGET,
        graph(4098),
        AUTHORITY,
        operation="canonical-graph-admit",
        transaction_id=f"{4098:024x}",
        plan_id=f"{4108:024x}",
        context_authority_sha256="e" * 64,
        admission_sequence=4098,
        previous_certificate_sha256=lineage[-1]["content_sha256"],
        admitted_at="2026-08-25T12:00:00Z",
    )
    cases = [
        ("D1-01-schema-closed-draft-2020-12", schema.get("$schema", "").endswith("2020-12/schema") and schema.get("additionalProperties") is False),
        ("D1-02-valid-service-certificate", not validate_admission_certificate(first, target=TARGET, record=first_record, authority=AUTHORITY)),
        ("D1-03-deterministic-immutable-path", admission_certificate_path(first) == f"admissions/graph/{first_record['graph_id']}/{first['certificate_id']}.json"),
        ("D1-04-record-without-certificate-rejected", not admitted_certificate([], TARGET, first_record, AUTHORITY).get("ok")),
        ("D1-05-certificate-wrong-record-rejected", not admitted_certificate([first], TARGET, second_record, AUTHORITY).get("ok")),
        ("D1-06-cross-project-copy-rejected", "ADMISSION_AUTHORITY_MISMATCH" in validate_admission_certificate(first, authority=copied_authority)),
        ("D1-07-wrong-target-rejected", "ADMISSION_TARGET_MISMATCH" in validate_admission_certificate(first, target="leases/lease-0123456789abcdef01234567.json")),
        ("D1-08-tampered-certificate-rejected", "ADMISSION_CERTIFICATE_INTEGRITY_INVALID" in validate_admission_certificate(tampered)),
        ("D1-09-latest-chain-record-admitted", admitted_certificate([first, second], TARGET, second_record, AUTHORITY).get("ok") is True),
        ("D1-10-old-version-replay-rejected", not admitted_certificate([first, second], TARGET, first_record, AUTHORITY).get("ok")),
        ("D1-11-broken-predecessor-rejected", admitted_certificate([first, broken_chain], TARGET, second_record, AUTHORITY).get("reason_codes") == ["ADMISSION_CERTIFICATE_CHAIN_INVALID"]),
        ("D1-12-record-content-tamper-rejected", bool(validate_admission_certificate(first, target=TARGET, record={**first_record, "generation": 2}, authority=AUTHORITY))),
        ("D1-13-certificate-self-integrity", first["content_sha256"] == content_hash(first)),
        ("D1-14-cross-record-chain-rejected", admitted_certificate([first, cross_record], TARGET, second_record, AUTHORITY).get("reason_codes") == ["ADMISSION_CERTIFICATE_CHAIN_INVALID"]),
        ("D1-15-cross-kind-record-id-rejected", "ADMISSION_RECORD_ID_MISMATCH" in validate_admission_certificate(cross_kind_id)),
        ("D1-16-cross-project-record-rejected", "ADMISSION_RECORD_MISMATCH" in validate_admission_certificate(first, record=copied_record)),
        ("D1-17-capacity-constants-preserve-one-reserve", ADMISSION_PROGRESS_LIMIT == 4096 and ADMISSION_PHYSICAL_LIMIT == 4097),
        ("D1-18-schema-physical-limit-parity", schema["properties"]["admission_sequence"]["maximum"] == ADMISSION_PHYSICAL_LIMIT),
        ("D1-19-legacy-4096-lineage-admitted", admitted_certificate(lineage[:4096], TARGET, graph(4096), AUTHORITY).get("ok") is True),
        ("D1-20-physical-4097-lineage-admitted", admitted_certificate(lineage, TARGET, latest_record, AUTHORITY).get("ok") is True),
        ("D1-21-certificate-4098-rejected", not admitted_certificate([*lineage, first], TARGET, latest_record, AUTHORITY).get("ok")),
        ("D1-22-operation-class-not-caller-input", caller_class_rejected and "operation_class" not in schema["properties"]),
        ("D1-23-builder-rejects-sequence-4098", beyond_physical.get("reason_codes") == ["ADMISSION_CERTIFICATE_INVALID"]),
    ]
    return cases


def main() -> int:
    try:
        cases = evaluate()
    except (AssertionError, KeyError, OSError, TypeError, ValueError) as exc:
        print(json.dumps({"ok": False, "error": f"{type(exc).__name__}: {exc}"}, indent=2))
        return 1
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
