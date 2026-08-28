"""Explicit history-first retirement for bounded orchestration live state."""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
from datetime import timedelta
from pathlib import Path
from typing import Any

from agent_os_transaction_lock import TransactionLockError, acquire_transaction_lock, release_transaction_lock
from multi_agent_orchestration.contracts import (
    LIVE_RECORD_LIMIT,
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_retirement_receipt,
)
from multi_agent_orchestration.transactions import OrchestrationTransactions, _atomic, _hash, _json_bytes, _timestamp

KINDS = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
PLAN_FIELDS = {"schema_version", "plan_id", "status", "input", "content_sha256"}
INPUT_FIELDS = {"operation", "record_kind", "record_id", "original_target", "record_sha256", "record_content_sha256", "admission_files", "eligibility", "closure_proof", "authority", "expires_at"}
SAFE_ID = re.compile(r"^(graph|lease|attempt|validation)-[0-9a-f]{24}$")


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


class RetirementTransactions:
    """Plan and publish one immutable history bundle before removing live state."""

    def __init__(self, transactions: OrchestrationTransactions) -> None:
        self.transactions = transactions

    def _snapshot(self, kind: str, record_id: str) -> dict[str, Any]:
        identifier = KINDS.get(kind)
        if identifier is None or not isinstance(record_id, str) or SAFE_ID.fullmatch(record_id) is None or not record_id.startswith(f"{kind}-"):
            return _failure("RETIREMENT_TARGET_INVALID")
        if kind != "lease":
            return _failure("RETIREMENT_KIND_NOT_YET_SUPPORTED")
        exact, error = self.transactions._exact_record(kind, identifier, record_id)
        if exact is None:
            return _failure(error or "RETIREMENT_TARGET_NOT_FOUND")
        target, record = exact
        if record.get("status") not in {"expired", "revoked"}:
            return _failure("RETIREMENT_RECORD_INELIGIBLE")
        authority = self.transactions._authority()
        certificates, error = self.transactions._certificates(kind, record_id)
        admitted = self.transactions._admission(kind, target, record, authority) if authority is not None else _failure("ADMISSION_AUTHORITY_UNAVAILABLE")
        if error is not None or not admitted.get("ok") or not certificates or authority is None:
            return _failure("RETIREMENT_ADMISSION_INVALID")
        live = self.transactions._target(target)
        if live is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        current = self.transactions._current(live)
        if current is None or current[0] is None:
            return _failure("RETIREMENT_TARGET_NOT_FOUND")
        files: list[dict[str, str]] = []
        for certificate in sorted(certificates, key=lambda item: item["admission_sequence"]):
            relative = admission_certificate_path(certificate)
            path = self.transactions._target(relative)
            raw = self.transactions._current(path) if path is not None else None
            if relative is None or raw is None or raw[0] is None:
                return _failure("RETIREMENT_ADMISSION_INVALID")
            files.append({"path": relative, "sha256": raw[1]})
        certificates = sorted(certificates, key=lambda item: item["admission_sequence"])
        latest = certificates[-1]
        latest_path = admission_certificate_path(latest)
        closure = {"kind": "terminal-admission", "reference": latest_path, "sha256": _hash(document_bytes(latest))}
        return {
            "ok": True,
            "record": record,
            "record_bytes": current[0],
            "certificates": certificates,
            "authority": {field: authority[field] for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")},
            "guards": {
                "record_kind": kind,
                "record_id": record_id,
                "original_target": target,
                "record_sha256": current[1],
                "record_content_sha256": record["content_sha256"],
                "admission_files": files,
                "eligibility": "lease-terminal",
                "closure_proof": closure,
            },
        }

    def plan(self, kind: str, record_id: str, expiry_seconds: int = 900) -> dict[str, Any]:
        if type(expiry_seconds) is not int or not 1 <= expiry_seconds <= 3600:
            return _failure("RETIREMENT_EXPIRY_INVALID")
        snapshot = self._snapshot(kind, record_id)
        if not snapshot.get("ok"):
            return snapshot
        expires = (self.transactions.now() + timedelta(seconds=expiry_seconds)).isoformat().replace("+00:00", "Z")
        inputs = {"operation": "retire-orchestration-live-record", **snapshot["guards"], "authority": snapshot["authority"], "expires_at": expires}
        plan_id = _hash(canonical_bytes(inputs))[:24]
        plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    @staticmethod
    def _valid_plan(plan: Any) -> bool:
        if not isinstance(plan, dict) or set(plan) != PLAN_FIELDS or plan.get("schema_version") != 1 or plan.get("status") != "pending-approval" or not isinstance(plan.get("input"), dict):
            return False
        inputs = plan["input"]
        if set(inputs) != INPUT_FIELDS or inputs.get("operation") != "retire-orchestration-live-record" or set(inputs.get("authority", {})) != {"project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256"}:
            return False
        try:
            return plan["content_sha256"] == content_hash(plan) and plan["plan_id"] == _hash(canonical_bytes(plan["input"]))[:24]
        except (KeyError, TypeError, ValueError):
            return False

    @staticmethod
    def _retirement_id(receipt: dict[str, Any]) -> str:
        seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
        return f"retirement-{_hash(canonical_bytes(seed))[:24]}"

    def _receipt(self, plan: dict[str, Any], snapshot: dict[str, Any], transaction_id: str) -> dict[str, Any]:
        inputs = plan["input"]
        latest = snapshot["certificates"][-1]
        receipt = {
            "schema_version": 1,
            "project_id": inputs["authority"]["project_id"],
            "binding_sha256": inputs["authority"]["binding_sha256"],
            "genesis_revision": inputs["authority"]["genesis_revision"],
            "genesis_source_sha256": inputs["authority"]["genesis_source_sha256"],
            "live_limit": LIVE_RECORD_LIMIT,
            "record_kind": inputs["record_kind"],
            "record_id": inputs["record_id"],
            "original_target": inputs["original_target"],
            "record_sha256": inputs["record_sha256"],
            "record_content_sha256": inputs["record_content_sha256"],
            "admission_count": len(snapshot["certificates"]),
            "latest_certificate_id": latest["certificate_id"],
            "latest_certificate_path": admission_certificate_path(latest),
            "latest_certificate_sha256": _hash(document_bytes(latest)),
            "lineage_sha256": _hash(canonical_bytes([item["content_sha256"] for item in snapshot["certificates"]])),
            "eligibility": inputs["eligibility"],
            "closure_proof": inputs["closure_proof"],
            "transaction_id": transaction_id,
            "plan_id": plan["plan_id"],
            "retired_at": self.transactions.now().isoformat().replace("+00:00", "Z"),
            "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        }
        receipt["retirement_id"] = self._retirement_id(receipt)
        receipt["content_sha256"] = content_hash(receipt)
        return receipt

    def apply(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        if not self._valid_plan(plan):
            return _failure("RETIREMENT_PLAN_INVALID")
        expires = _timestamp(plan["input"].get("expires_at"))
        if expires is None or self.transactions.now() > expires:
            return _failure("RETIREMENT_PLAN_EXPIRED")
        snapshot = self._snapshot(plan["input"].get("record_kind"), plan["input"].get("record_id"))
        expected = {key: value for key, value in plan["input"].items() if key not in {"operation", "expires_at", "authority"}}
        if not snapshot.get("ok") or snapshot.get("guards") != expected or snapshot.get("authority") != plan["input"].get("authority"):
            return _failure("RETIREMENT_PLAN_STALE")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(self.transactions.runtime / "apply.lock", f"orchestration-retirement:{plan['plan_id']}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            snapshot = self._snapshot(plan["input"]["record_kind"], plan["input"]["record_id"])
            if not snapshot.get("ok") or snapshot.get("guards") != expected or snapshot.get("authority") != plan["input"]["authority"]:
                return _failure("RETIREMENT_PLAN_STALE")
            transaction_id = secrets.token_hex(12)
            directory = self.transactions.runtime / "transactions" / transaction_id
            staging = directory / "history"
            history_relative = f"history/{plan['input']['record_kind']}/{plan['input']['record_id']}"
            history = self.transactions._target(history_relative)
            live = self.transactions._target(plan["input"]["original_target"])
            admission_directory = self.transactions._target(f"admissions/{plan['input']['record_kind']}/{plan['input']['record_id']}")
            if history is None or live is None or admission_directory is None or history.exists() or history.is_symlink():
                return _failure("HISTORY_BUNDLE_CONFLICT")
            receipt = self._receipt(plan, snapshot, transaction_id)
            if validate_retirement_receipt(receipt, record=snapshot["record"], certificates=snapshot["certificates"], authority=snapshot["authority"]):
                return _failure("RETIREMENT_RECEIPT_INVALID")
            _atomic(staging / "record.json", snapshot["record_bytes"])
            for certificate in snapshot["certificates"]:
                _atomic(staging / "admissions" / Path(admission_certificate_path(certificate)).name, document_bytes(certificate))
            _atomic(staging / "retirement.json", _json_bytes(receipt))
            index = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan["plan_id"], "plan_sha256": plan["content_sha256"], "original_target": plan["input"]["original_target"], "record_sha256": plan["input"]["record_sha256"], "admission_files": plan["input"]["admission_files"], "history_target": history_relative, "retirement_sha256": _hash(_json_bytes(receipt))}
            index["content_sha256"] = content_hash(index)
            _atomic(directory / "retirement-index.json", _json_bytes(index))
            if test_fail_stage == "before-publish" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected failure before history publish")
            history.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, history)
            if test_fail_stage == "after-publish" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected failure after history publish")
            if _hash((history / "record.json").read_bytes()) != plan["input"]["record_sha256"] or _hash((history / "retirement.json").read_bytes()) != index["retirement_sha256"]:
                raise OSError("history verification failed")
            live.unlink()
            shutil.rmtree(admission_directory)
            runtime_receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan["plan_id"], "status": "applied", "history_target": history_relative, "retirement_id": receipt["retirement_id"], "retirement_sha256": index["retirement_sha256"]}
            runtime_receipt["content_sha256"] = content_hash(runtime_receipt)
            _atomic(directory / "retirement-transaction-receipt.json", _json_bytes(runtime_receipt))
            return {"ok": True, "receipt": runtime_receipt, "retirement": receipt}
        except OSError:
            if 'history' in locals() and not history.exists() and 'staging' in locals():
                shutil.rmtree(staging, ignore_errors=True)
            return _failure("RETIREMENT_APPLY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)
