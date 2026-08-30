"""Composite canonical graph supersession with immutable prior history."""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
from itertools import islice
from pathlib import Path
from typing import Any

from agent_os_transaction_lock import (
    TransactionLockError,
    acquire_transaction_lock,
    release_transaction_lock,
)
from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    MAX_BYTES,
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_record,
    validate_retirement_receipt,
)
from multi_agent_orchestration.durable_history import discover_durable_history
from multi_agent_orchestration.retirement import RetirementTransactions
from multi_agent_orchestration.transactions import (
    OrchestrationTransactions,
    _atomic,
    _hash,
    _json_bytes,
)

TXID = re.compile(r"^[0-9a-f]{24}$")
SHA256 = re.compile(r"^[0-9a-f]{64}$")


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

    def _recovery_bundle_valid(
        self,
        directory: Path,
        index: dict[str, Any],
        transaction_id: str,
    ) -> bool:
        if (
            directory.is_symlink()
            or not directory.is_dir()
            or {path.name for path in directory.iterdir()}
            != {"record.json", "admissions", "retirement.json"}
        ):
            return False
        archive = directory / "admissions"
        if archive.is_symlink() or not archive.is_dir():
            return False
        paths = sorted(archive.iterdir())
        if not paths or any(
            path.is_symlink()
            or not path.is_file()
            or path.suffix != ".json"
            or path.stat().st_size > MAX_BYTES
            for path in paths
        ):
            return False
        try:
            record_bytes = (directory / "record.json").read_bytes()
            retirement_bytes = (directory / "retirement.json").read_bytes()
            record = json.loads(record_bytes.decode("utf-8"))
            retirement = json.loads(retirement_bytes.decode("utf-8"))
            certificates = [
                json.loads(path.read_text(encoding="utf-8")) for path in paths
            ]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return False
        authority = self.transactions._authority()
        closure = {
            "kind": "admitted-successor",
            "reference": index["new_certificate_path"],
            "sha256": index["new_certificate_sha256"],
        }
        return (
            isinstance(record, dict)
            and isinstance(retirement, dict)
            and authority is not None
            and _hash(record_bytes) == index["old_sha256"]
            and _hash(retirement_bytes) == index["retirement_sha256"]
            and retirement.get("transaction_id") == transaction_id
            and retirement.get("plan_id") == index["plan_id"]
            and retirement.get("record_id") == index["old_record_id"]
            and retirement.get("record_sha256") == index["old_sha256"]
            and retirement.get("original_target") == "graph.json"
            and retirement.get("closure_proof") == closure
            and all(
                isinstance(certificate, dict)
                and path.name == f"{certificate.get('certificate_id')}.json"
                for path, certificate in zip(paths, certificates)
            )
            and not validate_retirement_receipt(
                retirement,
                record=record,
                certificates=certificates,
                authority=authority,
            )
        )

    def _recovery(self, transaction_id: str) -> dict[str, Any]:
        if TXID.fullmatch(transaction_id) is None:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_NOT_FOUND")
        directory = self.transactions.runtime / "transactions" / transaction_id
        index_path = directory / "graph-supersession-index.json"
        if (
            self.transactions.runtime.is_symlink()
            or directory.is_symlink()
            or not directory.is_dir()
            or not index_path.is_file()
            or index_path.is_symlink()
            or index_path.stat().st_size > MAX_BYTES
        ):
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
        if not isinstance(index, dict):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_INDEX_INVALID")
        old_id, new_id = index.get("old_record_id"), index.get("new_record_id")
        certificate_prefix = f"admissions/graph/{new_id}/"
        old_files = index.get("old_admission_files")
        old_files_valid = (
            isinstance(old_files, list)
            and bool(old_files)
            and len(old_files)
            == len({item.get("path") for item in old_files if isinstance(item, dict)})
            and all(
                isinstance(item, dict)
                and set(item) == {"path", "sha256"}
                and isinstance(item["path"], str)
                and re.fullmatch(
                    rf"admissions/graph/{re.escape(str(old_id))}/admission-[0-9a-f]{{24}}\.json",
                    item["path"],
                )
                is not None
                and isinstance(item["sha256"], str)
                and SHA256.fullmatch(item["sha256"]) is not None
                for item in old_files
            )
        )
        if (
            set(index) != fields
            or index.get("schema_version") != 1
            or index.get("content_sha256") != content_hash(index)
            or index.get("transaction_id") != transaction_id
            or index.get("target") != "graph.json"
            or not isinstance(old_id, str)
            or not isinstance(new_id, str)
            or old_id == new_id
            or re.fullmatch(r"graph-[0-9a-f]{24}", old_id) is None
            or re.fullmatch(r"graph-[0-9a-f]{24}", new_id) is None
            or TXID.fullmatch(str(index.get("plan_id", ""))) is None
            or any(
                SHA256.fullmatch(str(index.get(field, ""))) is None
                for field in (
                    "plan_sha256",
                    "old_sha256",
                    "new_sha256",
                    "new_certificate_sha256",
                    "retirement_sha256",
                )
            )
            or index.get("history_target") != f"history/graph/{old_id}"
            or re.fullmatch(
                rf"{re.escape(certificate_prefix)}admission-[0-9a-f]{{24}}\.json",
                str(index.get("new_certificate_path", "")),
            )
            is None
            or not old_files_valid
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
        old_admissions_valid = (
            old_admissions.is_dir()
            and not old_admissions.is_symlink()
            and all(
                path.is_file() and not path.is_symlink()
                for path in old_admissions.iterdir()
            )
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
        bundle = history if history.exists() else directory / "graph-history"
        if not self._recovery_bundle_valid(bundle, index, transaction_id):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        admission = (
            self.transactions._admission(
                "graph", "graph.json", current_document, authority
            )
            if isinstance(current_document, dict) and authority is not None
            else _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        )
        admitted_certificate = admission.get("certificate", {})
        successor_admitted = (
            current_document.get("graph_id") == index["new_record_id"]
            if isinstance(current_document, dict)
            else False
        ) and (
            admission.get("ok") is True
            and admitted_certificate.get("transaction_id") == transaction_id
            and admitted_certificate.get("plan_id") == index["plan_id"]
            and admission_certificate_path(admitted_certificate)
            == index["new_certificate_path"]
            and _hash(document_bytes(admitted_certificate))
            == index["new_certificate_sha256"]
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
            target = self.transactions._target("graph.json")
            new_certificate = self.transactions._target(index["new_certificate_path"])
            if (
                history is None
                or old_admissions is None
                or target is None
                or new_certificate is None
            ):
                return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
            directory = self.transactions.runtime / "transactions" / str(transaction_id)
            if action == "discard-staging":
                shutil.rmtree(directory / "graph-history", ignore_errors=True)
            elif action == "discard-history":
                shutil.rmtree(history)
            elif action == "restore-old":
                _atomic(
                    target,
                    (history / "record.json").read_bytes(),
                )
                shutil.rmtree(history)
            elif action == "finish-removal" and old_admissions.exists():
                shutil.rmtree(old_admissions)
            target_state = self.transactions._current(target)
            if action == "finish-removal":
                postcondition = (
                    target_state is not None
                    and target_state[1] == index["new_sha256"]
                    and history.is_dir()
                    and not history.is_symlink()
                    and not old_admissions.exists()
                    and self.transactions._current(new_certificate)[1]
                    == index["new_certificate_sha256"]
                )
            else:
                try:
                    restored = (
                        json.loads(target_state[0].decode("utf-8"))
                        if target_state is not None and target_state[0] is not None
                        else None
                    )
                except (UnicodeDecodeError, json.JSONDecodeError):
                    restored = None
                authority = self.transactions._authority()
                postcondition = (
                    target_state is not None
                    and target_state[1] == index["old_sha256"]
                    and not history.exists()
                    and isinstance(restored, dict)
                    and authority is not None
                    and self.transactions._admission(
                        "graph", "graph.json", restored, authority
                    ).get("ok")
                    is True
                )
            if not postcondition:
                raise OSError("graph supersession recovery postcondition failed")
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

    def _durable_recovery(self, record_id: Any) -> dict[str, Any]:
        authority = self.transactions._authority()
        if authority is None:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        history = discover_durable_history(
            self.transactions.storage, "graph", record_id, authority
        )
        if not history.get("ok"):
            return history
        retirement, old = history["retirement"], history["record"]
        closure = retirement.get("closure_proof")
        parts = Path(str(closure.get("reference") if isinstance(closure, dict) else "")).parts
        if (
            history["original_target"] != "graph.json"
            or retirement.get("eligibility") != "graph-superseded"
            or not isinstance(closure, dict)
            or closure.get("kind") != "admitted-successor"
            or len(parts) != 4
            or parts[:2] != ("admissions", "graph")
            or re.fullmatch(r"graph-[0-9a-f]{24}", parts[2]) is None
            or re.fullmatch(r"admission-[0-9a-f]{24}\.json", parts[3]) is None
            or SHA256.fullmatch(str(closure.get("sha256"))) is None
        ):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        new_id = parts[2]
        target = self.transactions._target("graph.json")
        old_admissions = self.transactions._target(f"admissions/graph/{record_id}")
        new_certificate = self.transactions._target(str(closure["reference"]))
        if target is None or old_admissions is None or new_certificate is None:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        target_state = self.transactions._current(target)
        certificate_state = self.transactions._current(new_certificate)
        if target_state is None or target_state[0] is None or certificate_state is None:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        try:
            current = json.loads(target_state[0].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        expected = {item["path"]: item["sha256"] for item in history["admission_files"]}
        remaining: list[dict[str, str]] = []
        old_admissions_present = old_admissions.exists()
        if old_admissions_present:
            if old_admissions.is_symlink() or not old_admissions.is_dir():
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            try:
                paths = list(islice(old_admissions.iterdir(), ADMISSION_PHYSICAL_LIMIT + 1))
            except OSError:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            if len(paths) > ADMISSION_PHYSICAL_LIMIT:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            for path in paths:
                relative = str(path.relative_to(self.transactions.storage))
                if (
                    path.is_symlink()
                    or not path.is_file()
                    or relative not in expected
                    or _hash(path.read_bytes()) != expected[relative]
                ):
                    return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
                remaining.append({"path": relative, "sha256": expected[relative]})
        remaining.sort(key=lambda item: item["path"])
        if target_state[1] == history["record_sha256"]:
            if (
                certificate_state[1] is not None
                or len(remaining) != len(expected)
                or not self.transactions._admission("graph", "graph.json", old, authority).get("ok")
            ):
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            action = "discard-history"
        elif isinstance(current, dict) and current.get("graph_id") == new_id:
            if certificate_state[1] is None:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            admitted = self.transactions._admission("graph", "graph.json", current, authority)
            if (
                certificate_state[1] != closure["sha256"]
                or not admitted.get("ok")
                or admission_certificate_path(admitted.get("certificate")) != closure["reference"]
            ):
                return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
            if not old_admissions_present:
                return {
                    "ok": True,
                    "terminal": {
                        "status": "finalized",
                        "record_kind": "graph",
                        "record_id": record_id,
                        "history_retirement_sha256": history["retirement_sha256"],
                    },
                }
            action = "finish-removal"
        else:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_STATE_CONFLICT")
        guards = {
            "operation": "recover-durable-graph-supersession",
            "record_id": record_id,
            "successor_id": new_id,
            "action": action,
            "history_retirement_sha256": history["retirement_sha256"],
            "bundle_guard_sha256": history["bundle_guard_sha256"],
            "current_sha256": target_state[1],
            "successor_certificate_sha256": certificate_state[1],
            "remaining_old_admissions": remaining,
            "authority": history["authority"],
        }
        return {"ok": True, "guards": guards}

    def plan_durable_recovery(self, record_id: Any) -> dict[str, Any]:
        state = self._durable_recovery(record_id)
        if not state.get("ok") or "terminal" in state:
            return state
        plan_id = _hash(canonical_bytes(state["guards"]))[:24]
        plan = {
            "schema_version": 1,
            "plan_id": plan_id,
            "status": "pending-approval",
            "input": state["guards"],
        }
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    def apply_durable_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        record_id = plan.get("input", {}).get("record_id") if isinstance(plan, dict) else None
        current = self.plan_durable_recovery(record_id)
        if current.get("plan") != plan:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(
                self.transactions.runtime / "apply.lock",
                f"durable-graph-supersession-recovery:{plan['plan_id']}",
            )
        except TransactionLockError as caught:
            return _failure(caught.reason_code)
        try:
            current = self.plan_durable_recovery(record_id)
            if current.get("plan") != plan:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
            action = plan["input"]["action"]
            history = self.transactions._target(f"history/graph/{record_id}")
            old_admissions = self.transactions._target(f"admissions/graph/{record_id}")
            if history is None or old_admissions is None:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_PLAN_STALE")
            if action == "discard-history":
                shutil.rmtree(history)
                authority = self.transactions._authority()
                exact, error = self.transactions._exact_record("graph", "graph_id", record_id)
                verified = (
                    error is None
                    and exact is not None
                    and exact[0] == "graph.json"
                    and authority is not None
                    and self.transactions._admission("graph", "graph.json", exact[1], authority).get("ok")
                )
            else:
                shutil.rmtree(old_admissions)
                terminal = self._durable_recovery(record_id)
                verified = terminal.get("terminal", {}).get("status") == "finalized"
            if not verified:
                return _failure("GRAPH_SUPERSESSION_RECOVERY_VERIFY_FAILED")
            receipt = {
                "schema_version": 1,
                "transaction_id": secrets.token_hex(12),
                "recovery_plan_id": plan["plan_id"],
                "recovery_plan_sha256": plan["content_sha256"],
                "record_id": record_id,
                "status": "restored" if action == "discard-history" else "finalized",
                "action": action,
            }
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(
                self.transactions.runtime / "durable-graph-supersession-recovery" / plan["plan_id"] / "receipt.json",
                _json_bytes(receipt),
            )
            return {"ok": True, "receipt": receipt}
        except OSError:
            return _failure("GRAPH_SUPERSESSION_RECOVERY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)
