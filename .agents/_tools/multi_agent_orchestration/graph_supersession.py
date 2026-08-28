"""Composite canonical graph supersession with immutable prior history."""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
from pathlib import Path
from typing import Any

from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.contracts import (
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_record,
    validate_retirement_receipt,
)
from multi_agent_orchestration.retirement import RetirementTransactions
from multi_agent_orchestration.transactions import (
    OrchestrationTransactions,
    _atomic,
    _hash,
    _json_bytes,
)

TXID = re.compile(r"^[0-9a-f]{24}$")


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


class GraphSupersessionTransactions:
    def __init__(
        self,
        transactions: OrchestrationTransactions,
        retirement: RetirementTransactions,
    ) -> None:
        self.transactions, self.retirement = transactions, retirement

    @staticmethod
    def required(plan: Any) -> bool:
        inputs = plan.get("input", {}) if isinstance(plan, dict) else {}
        return (
            inputs.get("target") == "graph.json"
            and inputs.get("before_sha256") is not None
            and inputs.get("before_sha256") != inputs.get("after_sha256")
        )

    def _snapshot(
        self,
        plan: dict[str, Any],
        before: bytes,
        transaction_id: str,
        context_sha256: str,
    ) -> dict[str, Any]:
        try:
            old = json.loads(before.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return _failure("GRAPH_SUPERSESSION_PRIOR_INVALID")
        new = plan["input"]["document"]
        if (
            validate_record("graph", old)
            or validate_record("graph", new)
            or old["project_id"] != new["project_id"]
            or old["graph_id"] == new["graph_id"]
            or new["generation"] <= old["generation"]
        ):
            return _failure("GRAPH_SUPERSESSION_INVALID")
        exact, error = self.transactions._exact_record(
            "graph", "graph_id", old["graph_id"], expected=old
        )
        authority = self.transactions._authority()
        certificates, certificate_error = self.transactions._certificates(
            "graph", old["graph_id"]
        )
        if (
            error is not None
            or exact is None
            or exact[0] != "graph.json"
            or authority is None
            or certificate_error is not None
            or not certificates
            or not self.transactions._admission(
                "graph", "graph.json", old, authority
            ).get("ok")
        ):
            return _failure("GRAPH_SUPERSESSION_PRIOR_NOT_ADMITTED")
        prepared = self.transactions._prepare_certificate(
            "replace-orchestration-json",
            "graph",
            "graph.json",
            new,
            before,
            transaction_id,
            plan["plan_id"],
            context_sha256,
        )
        if not prepared.get("ok"):
            return prepared
        closure = {
            "kind": "admitted-successor",
            "reference": prepared["path"],
            "sha256": _hash(document_bytes(prepared["certificate"])),
        }
        guards = {
            "record_kind": "graph",
            "record_id": old["graph_id"],
            "original_target": "graph.json",
            "record_sha256": _hash(before),
            "record_content_sha256": old["content_sha256"],
            "admission_files": [],
            "eligibility": "graph-superseded",
            "closure_proof": closure,
        }
        snapshot = {
            "record": old,
            "record_bytes": before,
            "certificates": sorted(
                certificates, key=lambda item: item["admission_sequence"]
            ),
            "authority": {
                field: authority[field]
                for field in (
                    "project_id",
                    "binding_sha256",
                    "genesis_revision",
                    "genesis_source_sha256",
                )
            },
            "guards": guards,
        }
        retirement_plan = {
            "plan_id": plan["plan_id"],
            "input": {**guards, "authority": snapshot["authority"]},
        }
        receipt = self.retirement._receipt(retirement_plan, snapshot, transaction_id)
        if validate_retirement_receipt(
            receipt,
            record=old,
            certificates=snapshot["certificates"],
            authority=snapshot["authority"],
        ):
            return _failure("RETIREMENT_RECEIPT_INVALID")
        return {
            "ok": True,
            "snapshot": snapshot,
            "prepared": prepared,
            "retirement": receipt,
        }

    def apply(
        self,
        plan: Any,
        state_sha256: str,
        context_sha256: str,
        *,
        test_fail_stage: str | None = None,
    ) -> dict[str, Any]:
        validated, error = self.transactions._validate(plan)
        target, before, guard_error = (
            self.transactions._guards(validated, state_sha256)
            if validated is not None
            else (None, None, error)
        )
        if (
            validated is None
            or target is None
            or before is None
            or not self.required(validated)
        ):
            return _failure(guard_error or "GRAPH_SUPERSESSION_PLAN_INVALID")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(
                self.transactions.runtime / "apply.lock",
                f"graph-supersession:{validated['plan_id']}",
            )
        except TransactionLockError as caught:
            return _failure(caught.reason_code)
        try:
            target, before, guard_error = self.transactions._guards(
                validated, state_sha256
            )
            if target is None or before is None:
                return _failure(guard_error or "GRAPH_SUPERSESSION_PLAN_STALE")
            transaction_id = secrets.token_hex(12)
            captured = self._snapshot(validated, before, transaction_id, context_sha256)
            if not captured.get("ok"):
                return captured
            snapshot, prepared, retirement = (
                captured["snapshot"],
                captured["prepared"],
                captured["retirement"],
            )
            history_relative = f"history/graph/{snapshot['record']['graph_id']}"
            history = self.transactions._target(history_relative)
            old_admissions = self.transactions._target(
                f"admissions/graph/{snapshot['record']['graph_id']}"
            )
            new_certificate = self.transactions._target(prepared["path"])
            if (
                history is None
                or history.exists()
                or old_admissions is None
                or new_certificate is None
            ):
                return _failure("GRAPH_SUPERSESSION_HISTORY_CONFLICT")
            directory = self.transactions.runtime / "transactions" / transaction_id
            staging = directory / "graph-history"
            _atomic(staging / "record.json", before)
            admission_files = []
            for certificate in snapshot["certificates"]:
                name = Path(admission_certificate_path(certificate)).name
                _atomic(staging / "admissions" / name, document_bytes(certificate))
                admission_files.append(
                    {
                        "path": admission_certificate_path(certificate),
                        "sha256": _hash(document_bytes(certificate)),
                    }
                )
            _atomic(staging / "retirement.json", document_bytes(retirement))
            index = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": validated["plan_id"],
                "plan_sha256": validated["content_sha256"],
                "target": "graph.json",
                "old_record_id": snapshot["record"]["graph_id"],
                "old_sha256": _hash(before),
                "new_record_id": validated["input"]["document"]["graph_id"],
                "new_sha256": validated["input"]["after_sha256"],
                "old_admission_files": admission_files,
                "new_certificate_path": prepared["path"],
                "new_certificate_sha256": _hash(
                    document_bytes(prepared["certificate"])
                ),
                "history_target": history_relative,
                "retirement_sha256": _hash(document_bytes(retirement)),
            }
            index["content_sha256"] = content_hash(index)
            _atomic(directory / "graph-supersession-index.json", _json_bytes(index))
            if (
                test_fail_stage == "after-stage"
                and os.environ.get("AGENT_OS_TEST_MODE") == "1"
            ):
                raise OSError("injected graph supersession interruption")
            history.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, history)
            if (
                test_fail_stage == "after-history"
                and os.environ.get("AGENT_OS_TEST_MODE") == "1"
            ):
                raise OSError("injected graph supersession interruption")
            _atomic(target, document_bytes(validated["input"]["document"]))
            if (
                test_fail_stage == "after-replace"
                and os.environ.get("AGENT_OS_TEST_MODE") == "1"
            ):
                raise OSError("injected graph supersession interruption")
            self.transactions._commit_certificate(
                prepared,
                new_certificate,
                validated["input"]["document"],
                {"available": True, **snapshot["authority"]},
            )
            if (
                test_fail_stage == "after-certificate"
                and os.environ.get("AGENT_OS_TEST_MODE") == "1"
            ):
                raise OSError("injected graph supersession interruption")
            shutil.rmtree(old_admissions)
            receipt = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": validated["plan_id"],
                "status": "applied",
                "history_target": history_relative,
                "retirement_id": retirement["retirement_id"],
                "successor_id": index["new_record_id"],
            }
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "graph-supersession-receipt.json", _json_bytes(receipt))
            return {"ok": True, "receipt": receipt, "retirement": retirement}
        except OSError:
            return _failure("GRAPH_SUPERSESSION_APPLY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)

    def _recovery(self, transaction_id: str) -> dict[str, Any]:
        if TXID.fullmatch(transaction_id) is None:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_NOT_FOUND")
        directory = self.transactions.runtime / "transactions" / transaction_id
        index_path = directory / "graph-supersession-index.json"
        if not index_path.is_file() or index_path.is_symlink():
            return _failure("GRAPH_SUPERSESSION_RECOVERY_NOT_FOUND")
        if (directory / "graph-supersession-receipt.json").exists() or (
            directory / "graph-supersession-recovery-receipt.json"
        ).exists():
            return _failure("GRAPH_SUPERSESSION_RECOVERY_ALREADY_TERMINAL")
        try:
            index = json.loads(index_path.read_text())
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_INDEX_INVALID")
        fields = {
            "schema_version",
            "transaction_id",
            "plan_id",
            "plan_sha256",
            "target",
            "old_record_id",
            "old_sha256",
            "new_record_id",
            "new_sha256",
            "old_admission_files",
            "new_certificate_path",
            "new_certificate_sha256",
            "history_target",
            "retirement_sha256",
            "content_sha256",
        }
        certificate_prefix = (
            f"admissions/graph/{index.get('new_record_id')}/"
            if isinstance(index, dict)
            else ""
        )
        if (
            not isinstance(index, dict)
            or set(index) != fields
            or index.get("schema_version") != 1
            or index.get("content_sha256") != content_hash(index)
            or index.get("transaction_id") != transaction_id
            or index.get("target") != "graph.json"
            or index.get("history_target")
            != f"history/graph/{index.get('old_record_id')}"
            or not str(index.get("new_certificate_path", "")).startswith(
                certificate_prefix
            )
        ):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_INDEX_INVALID")
        target = self.transactions._target("graph.json")
        history = self.transactions._target(index.get("history_target"))
        old_admissions = self.transactions._target(
            f"admissions/graph/{index.get('old_record_id')}"
        )
        new_certificate = self.transactions._target(index.get("new_certificate_path"))
        current = self.transactions._current(target) if target is not None else None
        certificate = (
            self.transactions._current(new_certificate)
            if new_certificate is not None
            else None
        )
        if (
            history is None
            or old_admissions is None
            or current is None
            or certificate is None
        ):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        authority = self.transactions._authority()
        try:
            current_document = (
                json.loads(current[0].decode("utf-8"))
                if current[0] is not None
                else None
            )
        except (UnicodeDecodeError, json.JSONDecodeError):
            current_document = None
        old_files = index.get("old_admission_files")
        old_admissions_valid = (
            isinstance(old_files, list)
            and old_admissions.is_dir()
            and not old_admissions.is_symlink()
            and {
                str(path.relative_to(self.transactions.storage)): _hash(
                    path.read_bytes()
                )
                for path in old_admissions.iterdir()
                if path.is_file() and not path.is_symlink()
            }
            == {
                item.get("path"): item.get("sha256")
                for item in old_files
                if isinstance(item, dict)
            }
        )
        if history.exists():
            bundle, bundle_error = self.transactions._history_bundle(
                "graph", str(index["old_record_id"])
            )
            history_valid = (
                bundle_error is None
                and bundle is not None
                and _hash(document_bytes(bundle["retirement"]))
                == index["retirement_sha256"]
            )
            if not history_valid:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        successor_admitted = (
            isinstance(current_document, dict)
            and current_document.get("graph_id") == index["new_record_id"]
            and authority is not None
            and self.transactions._admission(
                "graph", "graph.json", current_document, authority
            ).get("ok")
        )
        if (
            not history.exists()
            and current[1] == index["old_sha256"]
            and certificate[1] is None
            and old_admissions_valid
        ):
            action = "discard-staging"
        elif (
            history.exists()
            and current[1] == index["old_sha256"]
            and certificate[1] is None
            and old_admissions_valid
        ):
            action = "discard-history"
        elif (
            history.exists()
            and current[1] == index["new_sha256"]
            and certificate[1] is None
            and old_admissions_valid
        ):
            action = "restore-old"
        elif (
            history.exists()
            and current[1] == index["new_sha256"]
            and certificate[1] == index["new_certificate_sha256"]
            and successor_admitted
        ):
            action = "finish-removal"
        else:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        inputs = {
            "operation": "recover-graph-supersession",
            "transaction_id": transaction_id,
            "index_sha256": _hash(index_path.read_bytes()),
            "action": action,
            "current_sha256": current[1],
            "certificate_sha256": certificate[1],
        }
        plan_id = _hash(canonical_bytes(inputs))[:24]
        plan = {
            "schema_version": 1,
            "plan_id": plan_id,
            "status": "pending-approval",
            "input": inputs,
        }
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan, "index": index}

    def plan_recovery(self, transaction_id: str) -> dict[str, Any]:
        result = self._recovery(transaction_id)
        return {"ok": True, "plan": result["plan"]} if result.get("ok") else result

    def apply_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        transaction_id = (
            plan.get("input", {}).get("transaction_id")
            if isinstance(plan, dict)
            else None
        )
        current = self._recovery(str(transaction_id))
        if not current.get("ok") or current.get("plan") != plan:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
        try:
            lock = acquire_transaction_lock(
                self.transactions.runtime / "apply.lock",
                f"graph-supersession-recovery:{plan['plan_id']}",
            )
        except TransactionLockError as caught:
            return _failure(caught.reason_code)
        try:
            current = self._recovery(str(transaction_id))
            if not current.get("ok") or current.get("plan") != plan:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
            index, action = current["index"], plan["input"]["action"]
            history = self.transactions._target(index["history_target"])
            old_admissions = self.transactions._target(
                f"admissions/graph/{index['old_record_id']}"
            )
            directory = self.transactions.runtime / "transactions" / str(transaction_id)
            if action == "discard-staging":
                shutil.rmtree(directory / "graph-history", ignore_errors=True)
            elif action == "discard-history":
                shutil.rmtree(history)
            elif action == "restore-old":
                _atomic(
                    self.transactions._target("graph.json"),
                    (history / "record.json").read_bytes(),
                )
                shutil.rmtree(history)
            elif action == "finish-removal" and old_admissions.exists():
                shutil.rmtree(old_admissions)
            receipt = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": plan["plan_id"],
                "status": "recovered",
                "action": action,
            }
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(
                directory / "graph-supersession-recovery-receipt.json",
                _json_bytes(receipt),
            )
            return {"ok": True, "receipt": receipt}
        except OSError:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)
