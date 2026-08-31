"""Explicit history-first retirement for bounded orchestration live state."""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
from datetime import timedelta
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
    LIVE_RECORD_LIMIT,
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_lease_generation_head,
    validate_retirement_receipt,
)
from multi_agent_orchestration.durable_history import discover_durable_history
from multi_agent_orchestration.transactions import (
    OrchestrationTransactions,
    _atomic,
    _hash,
    _json_bytes,
    _timestamp,
)

KINDS = {"graph": "graph_id", "lease": "lease_id", "attempt": "attempt_id", "validation": "validation_id"}
PLAN_FIELDS = {"schema_version", "plan_id", "status", "input", "content_sha256"}
INPUT_FIELDS = {"operation", "record_kind", "record_id", "original_target", "record_sha256", "record_content_sha256", "admission_files", "eligibility", "closure_proof", "authority", "expires_at"}
SAFE_ID = re.compile(r"^(graph|lease|attempt|validation)-[0-9a-f]{24}$")
TXID = re.compile(r"^[0-9a-f]{24}$")
INDEX_FIELDS = {"schema_version", "transaction_id", "plan_id", "plan_sha256", "original_target", "record_sha256", "admission_files", "history_target", "retirement_sha256", "lease_generation", "content_sha256"}


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


class RetirementTransactions:
    """Plan and publish one immutable history bundle before removing live state."""

    def __init__(self, transactions: OrchestrationTransactions) -> None:
        self.transactions = transactions

    def _handoff_closure(self, record: dict[str, Any], proof: Any) -> dict[str, Any]:
        if proof is None:
            return _failure("RETIREMENT_PROOF_REQUIRED")
        if not isinstance(proof, dict) or set(proof) != {"kind", "reference", "sha256"} or proof.get("kind") != "context-handoff":
            return _failure("RETIREMENT_PROOF_INVALID")
        reference = proof.get("reference")
        parts = Path(str(reference)).parts
        if len(parts) != 4 or parts[:3] != ("project", "context", "handoffs") or not parts[3].startswith("handoff-") or not parts[3].endswith(".json"):
            return _failure("RETIREMENT_PROOF_INVALID")
        agent_root = self.transactions.storage.parent.parent
        path = agent_root.joinpath(*parts)
        if path.is_symlink() or not path.is_file() or _hash(path.read_bytes()) != proof.get("sha256"):
            return _failure("RETIREMENT_PROOF_INVALID")
        try:
            from agent_os_context_memory import ContextMemoryService

            memory = ContextMemoryService(agent_root)
            validation = memory.validate_handoffs()
            head = memory.head()
            durable = memory.validate_git_evidence_ref({"path": f".agents/{reference}", "sha256": proof["sha256"], "git_commit": head}, require_current=True) if head is not None else [{}]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError):
            return _failure("RETIREMENT_PROOF_INVALID")
        receipt_id = Path(str(reference)).stem
        receipts = validation.get("valid_receipts", []) if isinstance(validation, dict) and not validation.get("errors") else []
        matched = [item for item in receipts if item.get("id") == receipt_id and item.get("project_id") == record.get("project_id") and item.get("task_id") == record.get("task_id")]
        timestamp_invalid = any(
            item.get("code") == "HANDOFF_TIMESTAMP_INVALID" and item.get("id") == receipt_id
            for item in validation.get("errors", [])
            if isinstance(item, dict)
        )
        attempt_terminal = record.get("status") in {"failed", "cancelled"}
        if attempt_terminal and timestamp_invalid:
            return _failure("RETIREMENT_PROOF_TEMPORAL_INVALID")
        if len(matched) != 1 or durable:
            return _failure("RETIREMENT_PROOF_INVALID")
        receipt = matched[0]
        if attempt_terminal:
            if receipt.get("schema_version") != 2:
                return _failure("RETIREMENT_PROOF_INVALID")
            ended_at, created_at = _timestamp(record.get("ended_at")), _timestamp(receipt.get("created_at"))
            if ended_at is None or created_at is None or created_at < ended_at:
                return _failure("RETIREMENT_PROOF_TEMPORAL_INVALID")
        return {"ok": True, "closure_proof": proof}

    def _validation_history_closure(self, record: dict[str, Any], proof: Any) -> dict[str, Any]:
        if not isinstance(proof, dict) or set(proof) != {"kind", "reference", "sha256"} or proof.get("kind") != "completion":
            return _failure("RETIREMENT_PROOF_REQUIRED")
        parts = Path(str(proof.get("reference"))).parts
        if len(parts) != 4 or parts[:2] != ("history", "validation") or parts[3] != "retirement.json":
            return _failure("RETIREMENT_PROOF_INVALID")
        history, error = self.transactions._history_bundle("validation", parts[2])
        if error is not None or history is None:
            return _failure("RETIREMENT_PROOF_INVALID")
        validation, retirement = history["record"], history["retirement"]
        valid = (
            validation.get("attempt_id") == record.get("attempt_id")
            and validation.get("project_id") == record.get("project_id")
            and validation.get("task_id") == record.get("task_id")
            and validation.get("disposition") == "pass"
            and retirement.get("closure_proof", {}).get("kind") == "context-handoff"
            and _hash(document_bytes(retirement)) == proof.get("sha256")
        )
        return {"ok": True, "closure_proof": proof} if valid else _failure("RETIREMENT_PROOF_INVALID")

    def _snapshot(self, kind: str, record_id: str, closure_proof: Any = None) -> dict[str, Any]:
        identifier = KINDS.get(kind)
        if identifier is None or not isinstance(record_id, str) or SAFE_ID.fullmatch(record_id) is None or not record_id.startswith(f"{kind}-"):
            return _failure("RETIREMENT_TARGET_INVALID")
        if kind not in {"graph", "lease", "attempt", "validation"}:
            return _failure("RETIREMENT_KIND_NOT_YET_SUPPORTED")
        exact, error = self.transactions._exact_record(kind, identifier, record_id)
        if exact is None:
            return _failure(error or "RETIREMENT_TARGET_NOT_FOUND")
        target, record = exact
        successor: tuple[str, dict[str, Any]] | None = None
        selected_closure: dict[str, Any] | None = None
        if kind == "graph":
            if target != f"graphs/{record_id}.json":
                return _failure("RETIREMENT_RECORD_INELIGIBLE")
            graphs, graph_error = self.transactions._record_inventory("graph", "graph_id")
            if graph_error is not None:
                return _failure("RETIREMENT_DEPENDENCY_STATE_INVALID")
            canonical = [
                item
                for item in graphs
                if item[0] == "graph.json"
                and item[1].get("project_id") == record.get("project_id")
            ]
            if len(canonical) != 1 or canonical[0][1].get("graph_id") == record_id:
                return _failure("RETIREMENT_RECORD_INELIGIBLE")
            successor = canonical[0]
            eligibility = "graph-superseded"
        elif kind == "lease":
            if record.get("status") not in {"expired", "revoked"}:
                return _failure("RETIREMENT_RECORD_INELIGIBLE")
            dependent = self.transactions.lease_dependents(record)
            if not dependent.get("ok"):
                return dependent
            eligibility = "lease-terminal"
        elif kind == "attempt":
            if record.get("status") in {"pending", "running", "blocked"}:
                return _failure("RETIREMENT_RECORD_INELIGIBLE")
            if record.get("status") not in {"failed", "cancelled", "succeeded"}:
                return _failure("RETIREMENT_RECORD_INELIGIBLE")
            validations, validation_error = self.transactions._record_inventory("validation", "validation_id")
            if validation_error is not None:
                return _failure("RETIREMENT_DEPENDENCY_STATE_INVALID")
            if any(item.get("attempt_id") == record_id for _, item in validations):
                return _failure("RETIREMENT_DEPENDENCY_LIVE")
            if record.get("status") == "succeeded":
                completion = self._validation_history_closure(record, closure_proof)
                if not completion.get("ok"):
                    return completion
            else:
                attempts, attempt_error = self.transactions._record_inventory("attempt", "attempt_id")
                if attempt_error is not None:
                    return _failure("RETIREMENT_DEPENDENCY_STATE_INVALID")
                successors = sorted(
                    ((relative, item) for relative, item in attempts if item.get("predecessor_attempt_id") == record_id and all(item.get(field) == record.get(field) for field in ("project_id", "task_id"))),
                    key=lambda item: item[1]["attempt_id"],
                )
                if len(successors) > 1:
                    return _failure("RETIREMENT_DEPENDENCY_STATE_INVALID")
                if successors:
                    successor = successors[0]
                else:
                    handoff = self._handoff_closure(record, closure_proof)
                    if not handoff.get("ok"):
                        return handoff
                    selected_closure = handoff["closure_proof"]
            eligibility = "attempt-closed"
        else:
            handoff = self._handoff_closure(record, closure_proof)
            if not handoff.get("ok"):
                return handoff
            eligibility = "validation-closed"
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
        if kind == "graph":
            closure = {"kind": "admitted-successor", "reference": successor[0], "sha256": _hash(document_bytes(successor[1]))}
        elif kind == "validation" or kind == "attempt" and record.get("status") == "succeeded":
            closure = closure_proof
        elif kind == "attempt" and selected_closure is not None:
            closure = selected_closure
        else:
            closure = {"kind": "terminal-admission", "reference": latest_path, "sha256": _hash(document_bytes(latest))} if successor is None else {"kind": "admitted-successor", "reference": successor[0], "sha256": _hash(document_bytes(successor[1]))}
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
                "eligibility": eligibility,
                "closure_proof": closure,
            },
        }

    def plan(self, kind: str, record_id: str, expiry_seconds: int = 900, closure_proof: Any = None) -> dict[str, Any]:
        if type(expiry_seconds) is not int or not 1 <= expiry_seconds <= 3600:
            return _failure("RETIREMENT_EXPIRY_INVALID")
        snapshot = self._snapshot(kind, record_id, closure_proof)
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

    def _lease_generation_documents(self, snapshot: dict[str, Any], receipt: dict[str, Any]) -> dict[str, Any]:
        record, authority = snapshot["record"], snapshot["authority"]
        task_id = record["task_id"]
        floor, error = self.transactions._lease_generation_floor(task_id)
        if error is not None:
            return _failure(error)
        if floor is None:
            return _failure("LEASE_GENERATION_HEAD_CONFLICT")
        head_path = self.transactions._target(f"history/indexes/lease-generation/{task_id}.json")
        evidence_path = self.transactions._target(f"history/indexes/lease-generation-evidence/{task_id}")
        if head_path is None or evidence_path is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        prior = self.transactions._current(head_path)
        if prior is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        if floor < record["generation"]:
            head = {
                "schema_version": 1,
                **authority,
                "task_id": task_id,
                "maximum_generation": record["generation"],
                "retirement_id": receipt["retirement_id"],
                "retirement_sha256": _hash(document_bytes(receipt)),
                "previous_head_sha256": prior[1],
                "updated_at": receipt["retired_at"],
                "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
            }
            head["content_sha256"] = content_hash(head)
            if validate_lease_generation_head(head, retirement=receipt, record=record, authority=authority):
                return _failure("LEASE_GENERATION_HEAD_INVALID")
        else:
            try:
                head = json.loads(prior[0].decode("utf-8")) if prior[0] is not None else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                return _failure("LEASE_GENERATION_HEAD_INVALID")
            if not isinstance(head, dict) or head.get("maximum_generation") != floor:
                return _failure("LEASE_GENERATION_HEAD_INVALID")
        anchor = {"schema_version": 1, "project_id": authority["project_id"], "task_id": task_id, "record_id": record["lease_id"], "retirement_id": receipt["retirement_id"], "retirement_sha256": head["retirement_sha256"], "head_sha256": _hash(document_bytes(head))}
        anchor["content_sha256"] = content_hash(anchor)
        return {
            "ok": True,
            "task_id": task_id,
            "head_target": f"history/indexes/lease-generation/{task_id}.json",
            "head_before_sha256": prior[1],
            "head": head,
            "head_after_sha256": _hash(document_bytes(head)),
            "evidence_directory": f"history/indexes/lease-generation-evidence/{task_id}",
            "evidence_directory_existed": evidence_path.exists(),
            "anchor_target": f"history/indexes/lease-generation-evidence/{task_id}/{receipt['retirement_id']}.json",
            "anchor": anchor,
            "anchor_sha256": _hash(document_bytes(anchor)),
            "pending_target": f"history/indexes/lease-generation-evidence/{task_id}/pending.json",
        }

    def apply(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        if not self._valid_plan(plan):
            return _failure("RETIREMENT_PLAN_INVALID")
        expires = _timestamp(plan["input"].get("expires_at"))
        if expires is None or self.transactions.now() > expires:
            return _failure("RETIREMENT_PLAN_EXPIRED")
        snapshot = self._snapshot(plan["input"].get("record_kind"), plan["input"].get("record_id"), plan["input"].get("closure_proof"))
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
            snapshot = self._snapshot(plan["input"]["record_kind"], plan["input"]["record_id"], plan["input"].get("closure_proof"))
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
            generation = self._lease_generation_documents(snapshot, receipt) if plan["input"]["record_kind"] == "lease" else None
            if generation is not None and not generation.get("ok"):
                return generation
            pending_path = self.transactions._target(generation["pending_target"]) if generation is not None else None
            anchor_path = self.transactions._target(generation["anchor_target"]) if generation is not None else None
            head_path = self.transactions._target(generation["head_target"]) if generation is not None else None
            if generation is not None and (pending_path is None or anchor_path is None or head_path is None or self.transactions._current(pending_path) != (None, None) or self.transactions._current(anchor_path) != (None, None)):
                return _failure("LEASE_GENERATION_UPDATE_CONFLICT")
            _atomic(staging / "record.json", snapshot["record_bytes"])
            for certificate in snapshot["certificates"]:
                _atomic(staging / "admissions" / Path(admission_certificate_path(certificate)).name, document_bytes(certificate))
            _atomic(staging / "retirement.json", _json_bytes(receipt))
            index = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan["plan_id"], "plan_sha256": plan["content_sha256"], "original_target": plan["input"]["original_target"], "record_sha256": plan["input"]["record_sha256"], "admission_files": plan["input"]["admission_files"], "history_target": history_relative, "retirement_sha256": _hash(_json_bytes(receipt)), "lease_generation": generation}
            index["content_sha256"] = content_hash(index)
            _atomic(directory / "retirement-index.json", _json_bytes(index))
            pending = None
            if generation is not None:
                pending = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan["plan_id"], "record_id": plan["input"]["record_id"], "head_after_sha256": generation["head_after_sha256"]}
                pending["content_sha256"] = content_hash(pending)
                _atomic(pending_path, _json_bytes(pending))
            if test_fail_stage == "before-publish" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected failure before history publish")
            history.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, history)
            if test_fail_stage == "after-publish" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected failure after history publish")
            if generation is not None:
                _atomic(anchor_path, document_bytes(generation["anchor"]))
                if test_fail_stage == "after-head-anchor" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after generation anchor")
                _atomic(head_path, document_bytes(generation["head"]))
                pending_path.unlink()
                if test_fail_stage == "after-generation-head" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected failure after generation head")
            if _hash((history / "record.json").read_bytes()) != plan["input"]["record_sha256"] or _hash((history / "retirement.json").read_bytes()) != index["retirement_sha256"]:
                raise OSError("history verification failed")
            live.unlink()
            if test_fail_stage == "after-live-removal" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected failure after live removal")
            shutil.rmtree(admission_directory)
            runtime_receipt = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": plan["plan_id"], "status": "applied", "history_target": history_relative, "retirement_id": receipt["retirement_id"], "retirement_sha256": index["retirement_sha256"]}
            runtime_receipt["content_sha256"] = content_hash(runtime_receipt)
            _atomic(directory / "retirement-transaction-receipt.json", _json_bytes(runtime_receipt))
            return {"ok": True, "receipt": runtime_receipt, "retirement": receipt}
        except OSError:
            if 'history' in locals() and not history.exists() and 'staging' in locals():
                shutil.rmtree(staging, ignore_errors=True)
                if 'generation' in locals() and isinstance(generation, dict) and generation.get("ok") and 'pending_path' in locals() and isinstance(pending, dict):
                    try:
                        evidence_path = self.transactions._target(generation["evidence_directory"])
                        pending_state = self.transactions._current(pending_path)
                        expected_pending_sha256 = _hash(_json_bytes(pending))
                        if evidence_path is not None and pending_state is not None and pending_state[1] == expected_pending_sha256:
                            entries = list(evidence_path.iterdir()) if evidence_path.is_dir() and not evidence_path.is_symlink() else []
                            if entries == [pending_path]:
                                pending_path.unlink()
                                if not generation["evidence_directory_existed"]:
                                    evidence_path.rmdir()
                    except OSError:
                        pass
            return _failure("RETIREMENT_APPLY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)

    def _recovery_state(self, transaction_id: str) -> dict[str, Any]:
        if TXID.fullmatch(transaction_id) is None or self.transactions.runtime.is_symlink():
            return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
        directory = self.transactions.runtime / "transactions" / transaction_id
        if directory.is_symlink() or not directory.is_dir():
            return _failure("RETIREMENT_RECOVERY_NOT_FOUND")
        if (directory / "retirement-transaction-receipt.json").exists() or (directory / "retirement-recovery-receipt.json").exists():
            return _failure("RETIREMENT_RECOVERY_ALREADY_TERMINAL")
        current = self.transactions._current(directory / "retirement-index.json")
        if current is None or current[0] is None:
            return _failure("RETIREMENT_RECOVERY_INDEX_INVALID")
        try:
            index = json.loads(current[0].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return _failure("RETIREMENT_RECOVERY_INDEX_INVALID")
        if not self._valid_recovery_index(index, transaction_id):
            return _failure("RETIREMENT_RECOVERY_INDEX_INVALID")
        history = self.transactions._target(index.get("history_target"))
        live = self.transactions._target(index.get("original_target"))
        kind = Path(str(index.get("history_target"))).parts[1] if len(Path(str(index.get("history_target"))).parts) == 3 else None
        record_id = Path(str(index.get("history_target"))).parts[2] if kind is not None else None
        admissions = self.transactions._target(f"admissions/{kind}/{record_id}") if kind in KINDS and isinstance(record_id, str) else None
        if history is None or live is None or admissions is None:
            return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
        generation = index["lease_generation"]
        pending_state = anchor_state = head_state = None
        if generation is not None:
            pending = self.transactions._target(generation["pending_target"])
            anchor = self.transactions._target(generation["anchor_target"])
            head = self.transactions._target(generation["head_target"])
            if pending is None or anchor is None or head is None:
                return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
            pending_state, anchor_state, head_state = self.transactions._current(pending), self.transactions._current(anchor), self.transactions._current(head)
            if pending_state is None or anchor_state is None or head_state is None or anchor_state[1] not in {None, generation["anchor_sha256"]} or head_state[1] not in {generation["head_before_sha256"], generation["head_after_sha256"]}:
                return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
            if pending_state[0] is not None:
                try:
                    pending_document = json.loads(pending_state[0].decode("utf-8"))
                except (UnicodeDecodeError, json.JSONDecodeError):
                    return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
                expected_pending = {"schema_version": 1, "transaction_id": transaction_id, "plan_id": index["plan_id"], "record_id": record_id, "head_after_sha256": generation["head_after_sha256"]}
                if not isinstance(pending_document, dict) or pending_document.get("content_sha256") != content_hash(pending_document) or {key: value for key, value in pending_document.items() if key != "content_sha256"} != expected_pending:
                    return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
        live_state = self.transactions._current(live)
        if live_state is None or live_state[1] not in {None, index.get("record_sha256")}:
            return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
        remaining: list[dict[str, str]] = []
        if admissions.exists():
            if admissions.is_symlink() or not admissions.is_dir():
                return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
            expected = {Path(item["path"]).name: item["sha256"] for item in index.get("admission_files", []) if isinstance(item, dict) and set(item) == {"path", "sha256"}}
            paths = sorted(admissions.iterdir())
            if len(expected) != len(index.get("admission_files", [])) or any(path.is_symlink() or not path.is_file() or path.name not in expected or _hash(path.read_bytes()) != expected[path.name] for path in paths):
                return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
            remaining = [{"path": str(path.relative_to(self.transactions.storage)), "sha256": expected[path.name]} for path in paths]
        if not history.exists():
            if live_state[1] != index.get("record_sha256") or len(remaining) != len(index.get("admission_files", [])):
                return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
            if generation is not None and (anchor_state[1] is not None or head_state[1] != generation["head_before_sha256"]):
                return _failure("RETIREMENT_RECOVERY_STATE_CONFLICT")
            return {"ok": True, "action": "discard-staging", "directory": directory, "index": index, "index_sha256": current[1], "live_sha256": live_state[1], "remaining_admissions": remaining, "history_sha256": None}
        if history.is_symlink() or not history.is_dir():
            return _failure("RETIREMENT_HISTORY_INVALID")
        record_state = self.transactions._current(history / "record.json")
        receipt_state = self.transactions._current(history / "retirement.json")
        archive = history / "admissions"
        if record_state is None or record_state[0] is None or record_state[1] != index.get("record_sha256") or receipt_state is None or receipt_state[0] is None or receipt_state[1] != index.get("retirement_sha256") or archive.is_symlink() or not archive.is_dir():
            return _failure("RETIREMENT_HISTORY_INVALID")
        try:
            record = json.loads(record_state[0].decode("utf-8"))
            receipt = json.loads(receipt_state[0].decode("utf-8"))
            certificates = [json.loads(path.read_text(encoding="utf-8")) for path in sorted(archive.iterdir()) if path.is_file() and not path.is_symlink()]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return _failure("RETIREMENT_HISTORY_INVALID")
        authority = self.transactions._authority()
        if authority is None or validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=authority):
            return _failure("RETIREMENT_HISTORY_INVALID")
        expected_names = {Path(item["path"]).name for item in index["admission_files"]}
        if {path.name for path in archive.iterdir()} != expected_names:
            return _failure("RETIREMENT_HISTORY_INVALID")
        return {"ok": True, "action": "finish-removal", "directory": directory, "index": index, "index_sha256": current[1], "live_sha256": live_state[1], "remaining_admissions": remaining, "history_sha256": receipt_state[1]}

    @staticmethod
    def _valid_recovery_index(index: Any, transaction_id: str) -> bool:
        if not isinstance(index, dict) or set(index) != INDEX_FIELDS or index.get("schema_version") != 1 or index.get("transaction_id") != transaction_id:
            return False
        parts = Path(str(index.get("history_target"))).parts
        kind = parts[1] if len(parts) == 3 and parts[0] == "history" else None
        record_id = parts[2] if kind in KINDS else None
        files = index.get("admission_files")
        valid_files = (
            isinstance(files, list)
            and 1 <= len(files) <= 4097
            and all(isinstance(item, dict) and set(item) == {"path", "sha256"} and re.fullmatch(r"[0-9a-f]{64}", str(item["sha256"])) and Path(str(item["path"])).parts[:3] == ("admissions", kind, record_id) and len(Path(str(item["path"])).parts) == 4 for item in files)
            and len({item["path"] for item in files}) == len(files)
        )
        generation = index.get("lease_generation")
        generation_fields = {"ok", "task_id", "head_target", "head_before_sha256", "head", "head_after_sha256", "evidence_directory", "evidence_directory_existed", "anchor_target", "anchor", "anchor_sha256", "pending_target"}
        try:
            head_document = generation.get("head") if isinstance(generation, dict) else None
            anchor_document = generation.get("anchor") if isinstance(generation, dict) else None
            valid_generation = kind != "lease" and generation is None or (
                isinstance(generation, dict)
                and set(generation) == generation_fields
                and generation.get("ok") is True
                and isinstance(head_document, dict)
                and isinstance(anchor_document, dict)
                and generation.get("task_id") == head_document.get("task_id")
                and generation.get("head_target") == f"history/indexes/lease-generation/{generation.get('task_id')}.json"
                and generation.get("evidence_directory") == f"history/indexes/lease-generation-evidence/{generation.get('task_id')}"
            and generation.get("anchor_target") == f"{generation.get('evidence_directory')}/{anchor_document.get('retirement_id')}.json"
                and generation.get("pending_target") == f"{generation.get('evidence_directory')}/pending.json"
                and type(generation.get("evidence_directory_existed")) is bool
                and generation.get("head_after_sha256") == _hash(document_bytes(head_document))
                and generation.get("anchor_sha256") == _hash(document_bytes(anchor_document))
                and anchor_document.get("content_sha256") == content_hash(anchor_document)
                and anchor_document.get("head_sha256") == generation.get("head_after_sha256")
                and anchor_document.get("record_id") == record_id
            )
            return bool(
                record_id
                and SAFE_ID.fullmatch(record_id)
                and index.get("original_target") in {f"{kind}.json", f"{kind}s/{record_id}.json"}
                and re.fullmatch(r"[0-9a-f]{24}", str(index.get("plan_id")))
                and all(re.fullmatch(r"[0-9a-f]{64}", str(index.get(field))) for field in ("plan_sha256", "record_sha256", "retirement_sha256", "content_sha256"))
                and valid_files
                and valid_generation
                and index["content_sha256"] == content_hash(index)
            )
        except (KeyError, TypeError, ValueError):
            return False

    def plan_recovery(self, transaction_id: str) -> dict[str, Any]:
        state = self._recovery_state(transaction_id)
        if not state.get("ok"):
            return state
        inputs = {"operation": "recover-orchestration-retirement", "transaction_id": transaction_id, "action": state["action"], "index_sha256": state["index_sha256"], "live_sha256": state["live_sha256"], "remaining_admissions": state["remaining_admissions"], "history_sha256": state["history_sha256"]}
        plan_id = _hash(canonical_bytes(inputs))[:24]
        plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    def apply_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        if not self._valid_recovery_plan(plan):
            return _failure("RETIREMENT_RECOVERY_PLAN_INVALID")
        current = self.plan_recovery(plan["input"]["transaction_id"])
        if not current.get("ok") or current.get("plan") != plan:
            return _failure("RETIREMENT_RECOVERY_PLAN_STALE")
        try:
            lock = acquire_transaction_lock(self.transactions.runtime / "apply.lock", f"orchestration-retirement-recovery:{plan['plan_id']}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            current = self.plan_recovery(plan["input"]["transaction_id"])
            if not current.get("ok") or current.get("plan") != plan:
                return _failure("RETIREMENT_RECOVERY_PLAN_STALE")
            state = self._recovery_state(plan["input"]["transaction_id"])
            directory, index = state["directory"], state["index"]
            if state["action"] == "discard-staging":
                shutil.rmtree(directory / "history", ignore_errors=True)
                generation = index["lease_generation"]
                if generation is not None:
                    pending = self.transactions._target(generation["pending_target"])
                    evidence = self.transactions._target(generation["evidence_directory"])
                    if pending is None or evidence is None:
                        return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
                    pending.unlink(missing_ok=True)
                    if not generation["evidence_directory_existed"] and evidence.exists():
                        try:
                            evidence.rmdir()
                        except OSError:
                            return _failure("RETIREMENT_RECOVERY_VERIFY_FAILED")
            else:
                live = self.transactions._target(index["original_target"])
                parts = Path(index["history_target"]).parts
                admissions = self.transactions._target(f"admissions/{parts[1]}/{parts[2]}")
                if live is None or admissions is None:
                    return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
                generation = index["lease_generation"]
                if generation is not None:
                    anchor = self.transactions._target(generation["anchor_target"])
                    head = self.transactions._target(generation["head_target"])
                    pending = self.transactions._target(generation["pending_target"])
                    if anchor is None or head is None or pending is None:
                        return _failure("RETIREMENT_RECOVERY_PATH_UNSAFE")
                    _atomic(anchor, document_bytes(generation["anchor"]))
                    _atomic(head, document_bytes(generation["head"]))
                    pending.unlink(missing_ok=True)
                if live.exists():
                    live.unlink()
                if admissions.exists():
                    shutil.rmtree(admissions)
            receipt = {"schema_version": 1, "transaction_id": plan["input"]["transaction_id"], "recovery_plan_id": plan["plan_id"], "recovery_plan_sha256": plan["content_sha256"], "status": "restored" if state["action"] == "discard-staging" else "finalized", "action": state["action"], "history_target": index["history_target"], "history_sha256": state["history_sha256"]}
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(directory / "retirement-recovery-receipt.json", _json_bytes(receipt))
            return {"ok": True, "receipt": receipt}
        finally:
            release_transaction_lock(lock)

    @staticmethod
    def _valid_recovery_plan(plan: Any) -> bool:
        if not isinstance(plan, dict) or set(plan) != PLAN_FIELDS or plan.get("schema_version") != 1 or plan.get("status") != "pending-approval" or not isinstance(plan.get("input"), dict):
            return False
        inputs = plan["input"]
        if set(inputs) != {"operation", "transaction_id", "action", "index_sha256", "live_sha256", "remaining_admissions", "history_sha256"} or inputs.get("operation") != "recover-orchestration-retirement" or inputs.get("action") not in {"discard-staging", "finish-removal"}:
            return False
        try:
            return plan["content_sha256"] == content_hash(plan) and plan["plan_id"] == _hash(canonical_bytes(inputs))[:24]
        except (KeyError, TypeError, ValueError):
            return False

    def _lease_head(self, task_id: str, state: tuple[bytes | None, str | None], authority: dict[str, Any]) -> dict[str, Any] | None:
        raw, digest = state
        if raw is None or digest is None:
            return None
        try:
            head = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(head, dict):
            return None
        retirement_id = head.get("retirement_id")
        anchor_path = self.transactions._target(f"history/indexes/lease-generation-evidence/{task_id}/{retirement_id}.json")
        anchor_state = self.transactions._current(anchor_path) if anchor_path is not None else None
        if anchor_state is None or anchor_state[0] is None:
            return None
        try:
            anchor = json.loads(anchor_state[0].decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        if not isinstance(anchor, dict):
            return None
        history = discover_durable_history(self.transactions.storage, "lease", anchor.get("record_id"), authority)
        anchor_fields = {"schema_version", "project_id", "task_id", "record_id", "retirement_id", "retirement_sha256", "head_sha256", "content_sha256"}
        if (
            not history.get("ok")
            or set(anchor) != anchor_fields
            or anchor.get("schema_version") != 1
            or anchor.get("content_sha256") != content_hash(anchor)
            or anchor.get("project_id") != authority["project_id"]
            or anchor.get("task_id") != task_id
            or anchor.get("retirement_id") != retirement_id
            or anchor.get("retirement_sha256") != head.get("retirement_sha256")
            or anchor.get("head_sha256") != digest
            or validate_lease_generation_head(head, retirement=history["retirement"], record=history["record"], authority=authority)
        ):
            return None
        return head

    @staticmethod
    def _lease_pending(raw: bytes | None, record_id: str) -> dict[str, Any] | None:
        if raw is None:
            return None
        try:
            pending = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None
        fields = {"schema_version", "transaction_id", "plan_id", "record_id", "head_after_sha256", "content_sha256"}
        if (
            not isinstance(pending, dict)
            or set(pending) != fields
            or pending.get("schema_version") != 1
            or TXID.fullmatch(str(pending.get("transaction_id"))) is None
            or TXID.fullmatch(str(pending.get("plan_id"))) is None
            or pending.get("record_id") != record_id
            or re.fullmatch(r"[0-9a-f]{64}", str(pending.get("head_after_sha256"))) is None
            or pending.get("content_sha256") != content_hash(pending)
        ):
            return None
        return pending

    def _durable_lease_history_state(self, history: dict[str, Any]) -> dict[str, Any]:
        record, receipt, authority = history["record"], history["retirement"], history["authority"]
        task_id, record_id = record["task_id"], record["lease_id"]
        pending_target = f"history/indexes/lease-generation-evidence/{task_id}/pending.json"
        anchor_target = f"history/indexes/lease-generation-evidence/{task_id}/{receipt['retirement_id']}.json"
        head_target = f"history/indexes/lease-generation/{task_id}.json"
        pending_path, anchor_path, head_path = (self.transactions._target(value) for value in (pending_target, anchor_target, head_target))
        if pending_path is None or anchor_path is None or head_path is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        pending_state, anchor_state, head_state = (self.transactions._current(value) for value in (pending_path, anchor_path, head_path))
        if pending_state is None or anchor_state is None or head_state is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        pending = self._lease_pending(pending_state[0], record_id) if pending_state[0] is not None else None
        if pending_state[0] is not None and pending is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")

        prior_head = self._lease_head(task_id, head_state, authority) if head_state[0] is not None else None
        if head_state[0] is not None and prior_head is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        prior_generation = prior_head["maximum_generation"] if prior_head is not None else 0
        if prior_head is not None and prior_generation > record["generation"]:
            if pending is not None or anchor_state[0] is None:
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            try:
                anchor = json.loads(anchor_state[0].decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError):
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            anchor_fields = {"schema_version", "project_id", "task_id", "record_id", "retirement_id", "retirement_sha256", "head_sha256", "content_sha256"}
            if (
                not isinstance(anchor, dict)
                or set(anchor) != anchor_fields
                or anchor.get("schema_version") != 1
                or anchor.get("content_sha256") != content_hash(anchor)
                or document_bytes(anchor) != anchor_state[0]
                or anchor.get("project_id") != authority["project_id"]
                or anchor.get("task_id") != task_id
                or anchor.get("record_id") != record_id
                or anchor.get("retirement_id") != receipt["retirement_id"]
                or anchor.get("retirement_sha256") != history["retirement_sha256"]
                or re.fullmatch(r"[0-9a-f]{64}", str(anchor.get("head_sha256"))) is None
            ):
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            return {
                "ok": True,
                "phase": "finish-older-history",
                "task_id": task_id,
                "pending_target": pending_target,
                "pending_before_sha256": None,
                "anchor_target": anchor_target,
                "anchor_before_sha256": anchor_state[1],
                "anchor": anchor,
                "anchor_after_sha256": anchor_state[1],
                "head_target": head_target,
                "head_before_sha256": head_state[1],
                "head": prior_head,
                "head_after_sha256": head_state[1],
            }
        if prior_head is None and record["generation"] != 1:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        if prior_generation >= record["generation"]:
            head = prior_head
        else:
            head = {
                "schema_version": 1,
                **authority,
                "task_id": task_id,
                "maximum_generation": record["generation"],
                "retirement_id": receipt["retirement_id"],
                "retirement_sha256": history["retirement_sha256"],
                "previous_head_sha256": head_state[1],
                "updated_at": receipt["retired_at"],
                "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
            }
            head["content_sha256"] = content_hash(head)
            if validate_lease_generation_head(head, retirement=receipt, record=record, authority=authority):
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        head_after_sha256 = _hash(document_bytes(head))
        anchor = {
            "schema_version": 1,
            "project_id": authority["project_id"],
            "task_id": task_id,
            "record_id": record_id,
            "retirement_id": receipt["retirement_id"],
            "retirement_sha256": head["retirement_sha256"],
            "head_sha256": head_after_sha256,
        }
        anchor["content_sha256"] = content_hash(anchor)
        anchor_sha256 = _hash(document_bytes(anchor))
        if anchor_state[0] is not None and anchor_state != (document_bytes(anchor), anchor_sha256):
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        if pending is not None and pending["head_after_sha256"] != head_after_sha256:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        if head_state[1] != head_after_sha256 and pending is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        if head_state[1] == head_after_sha256 and anchor_state[1] != anchor_sha256:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        return {
            "ok": True,
            "phase": "finish-history",
            "task_id": task_id,
            "pending_target": pending_target,
            "pending_before_sha256": pending_state[1],
            "anchor_target": anchor_target,
            "anchor_before_sha256": anchor_state[1],
            "anchor": anchor,
            "anchor_after_sha256": anchor_sha256,
            "head_target": head_target,
            "head_before_sha256": head_state[1],
            "head": head,
            "head_after_sha256": head_after_sha256,
        }

    def _durable_lease_without_history(self, record_id: Any, authority: dict[str, Any]) -> dict[str, Any]:
        exact, error = self.transactions._exact_record("lease", "lease_id", record_id)
        if exact is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT" if error is not None else "DURABLE_HISTORY_NOT_FOUND")
        original_target, record = exact
        if record.get("status") not in {"expired", "revoked"} or not self.transactions.lease_dependents(record).get("ok"):
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        certificates, certificate_error = self.transactions._certificates("lease", record_id)
        admitted = self.transactions._admission("lease", original_target, record, authority)
        if certificate_error is not None or not certificates or not admitted.get("ok"):
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        task_id = record["task_id"]
        pending_target = f"history/indexes/lease-generation-evidence/{task_id}/pending.json"
        head_target = f"history/indexes/lease-generation/{task_id}.json"
        pending_path, head_path = self.transactions._target(pending_target), self.transactions._target(head_target)
        if pending_path is None or head_path is None:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        pending_state, head_state = self.transactions._current(pending_path), self.transactions._current(head_path)
        if pending_state is None or pending_state[0] is None or head_state is None:
            return _failure("DURABLE_HISTORY_NOT_FOUND")
        pending = self._lease_pending(pending_state[0], record_id)
        prior_head = self._lease_head(task_id, head_state, authority) if head_state[0] is not None else None
        if pending is None or head_state[0] is not None and prior_head is None or prior_head is None and record["generation"] != 1:
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        if prior_head is None:
            try:
                evidence_entries = list(islice(pending_path.parent.iterdir(), 2))
            except OSError:
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            if evidence_entries != [pending_path]:
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        prior_generation = prior_head["maximum_generation"] if prior_head is not None else 0
        inventory, inventory_error = self.transactions._record_inventory("lease", "lease_id")
        if inventory_error is not None or prior_generation >= record["generation"] or any(item.get("task_id") == task_id and item.get("generation", 0) > record["generation"] for _, item in inventory):
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        live = self.transactions._target(original_target)
        if live is None or self.transactions._current(live) != (document_bytes(record), _hash(document_bytes(record))):
            return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
        remaining = []
        for certificate in sorted(certificates, key=lambda item: item["admission_sequence"]):
            relative = admission_certificate_path(certificate)
            if relative is None:
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            target = self.transactions._target(relative)
            current = self.transactions._current(target) if target is not None else None
            if current is None or current[0] is None:
                return _failure("DURABLE_LEASE_GENERATION_CONFLICT")
            remaining.append({"path": relative, "sha256": current[1]})
        return {
            "ok": True,
            "record": record,
            "original_target": original_target,
            "record_sha256": _hash(document_bytes(record)),
            "remaining_admissions": remaining,
            "generation": {
                "ok": True,
                "phase": "discard-pending",
                "task_id": task_id,
                "pending_target": pending_target,
                "pending_before_sha256": pending_state[1],
                "anchor_target": None,
                "anchor_before_sha256": None,
                "anchor": None,
                "anchor_after_sha256": None,
                "head_target": head_target,
                "head_before_sha256": head_state[1],
                "head": None,
                "head_after_sha256": pending["head_after_sha256"],
            },
        }

    def _durable_recovery_state(self, kind: Any, record_id: Any) -> dict[str, Any]:
        if kind == "graph":
            return _failure("DURABLE_RETIREMENT_KIND_DEFERRED")
        if kind not in {"lease", "attempt", "validation"}:
            return _failure("DURABLE_RETIREMENT_TARGET_INVALID")
        authority = self.transactions._authority()
        if authority is None:
            return _failure("DURABLE_RETIREMENT_AUTHORITY_UNAVAILABLE")
        history = discover_durable_history(self.transactions.storage, kind, record_id, authority)
        if not history.get("ok"):
            if kind == "lease" and "DURABLE_HISTORY_NOT_FOUND" in history.get("reason_codes", []):
                pending = self._durable_lease_without_history(record_id, authority)
                if not pending.get("ok"):
                    return pending
                guards = {
                    "operation": "recover-durable-orchestration-retirement",
                    "record_kind": kind,
                    "record_id": record_id,
                    "action": "discard-lease-pending",
                    "original_target": pending["original_target"],
                    "record_sha256": pending["record_sha256"],
                    "live_sha256": pending["record_sha256"],
                    "admissions_present": True,
                    "remaining_admissions": pending["remaining_admissions"],
                    "history_retirement_sha256": None,
                    "bundle_guard_sha256": None,
                    "authority": {field: authority[field] for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")},
                    "lease_generation": pending["generation"],
                }
                return {"ok": True, "guards": guards}
            return history
        generation = self._durable_lease_history_state(history) if kind == "lease" else None
        if generation is not None and not generation.get("ok"):
            return generation
        live = self.transactions._target(history["original_target"])
        admissions = self.transactions._target(f"admissions/{kind}/{record_id}")
        if live is None or admissions is None:
            return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
        live_state = self.transactions._current(live)
        if live_state is None or live_state[1] not in {None, history["record_sha256"]}:
            return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")

        admissions_present = admissions.exists()
        remaining: list[dict[str, str]] = []
        if admissions_present:
            if admissions.is_symlink() or not admissions.is_dir():
                return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
            try:
                paths = list(islice(admissions.iterdir(), ADMISSION_PHYSICAL_LIMIT + 1))
            except OSError:
                return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
            if len(paths) > ADMISSION_PHYSICAL_LIMIT:
                return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
            expected = {Path(item["path"]).name: item for item in history["admission_files"]}
            for path in sorted(paths):
                try:
                    if path.is_symlink() or not path.is_file() or path.name not in expected:
                        return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
                    digest = _hash(path.read_bytes())
                except OSError:
                    return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
                if digest != expected[path.name]["sha256"]:
                    return _failure("DURABLE_RETIREMENT_STATE_CONFLICT")
                remaining.append({"path": path.relative_to(self.transactions.storage).as_posix(), "sha256": digest})

        generation_terminal = generation is None or generation["head_before_sha256"] == generation["head_after_sha256"] and generation["anchor_before_sha256"] == generation["anchor_after_sha256"] and generation["pending_before_sha256"] is None
        if live_state[1] is None and not admissions_present and generation_terminal:
            return {
                "ok": True,
                "terminal": {
                    "status": "finalized",
                    "record_kind": kind,
                    "record_id": record_id,
                    "history_target": history["history_target"],
                    "bundle_guard_sha256": history["bundle_guard_sha256"],
                },
            }
        guards = {
            "operation": "recover-durable-orchestration-retirement",
            "record_kind": kind,
            "record_id": record_id,
            "action": "finish-lease-retirement" if kind == "lease" else "finish-removal",
            "original_target": history["original_target"],
            "record_sha256": history["record_sha256"],
            "live_sha256": live_state[1],
            "admissions_present": admissions_present,
            "remaining_admissions": remaining,
            "history_retirement_sha256": history["retirement_sha256"],
            "bundle_guard_sha256": history["bundle_guard_sha256"],
            "authority": history["authority"],
            "lease_generation": generation,
        }
        return {"ok": True, "guards": guards, "history": history}

    def plan_durable_recovery(self, kind: Any, record_id: Any) -> dict[str, Any]:
        """Plan exact ordinary cleanup using HISTORY after all runtime was lost."""
        state = self._durable_recovery_state(kind, record_id)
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

    @staticmethod
    def _valid_durable_recovery_plan(plan: Any) -> bool:
        if not isinstance(plan, dict) or set(plan) != PLAN_FIELDS or plan.get("schema_version") != 1 or plan.get("status") != "pending-approval":
            return False
        inputs = plan.get("input")
        fields = {
            "operation",
            "record_kind",
            "record_id",
            "action",
            "original_target",
            "record_sha256",
            "live_sha256",
            "admissions_present",
            "remaining_admissions",
            "history_retirement_sha256",
            "bundle_guard_sha256",
            "authority",
            "lease_generation",
        }
        if not isinstance(inputs, dict) or set(inputs) != fields or inputs.get("operation") != "recover-durable-orchestration-retirement":
            return False
        kind, action = inputs.get("record_kind"), inputs.get("action")
        if (kind, action) not in {
            ("attempt", "finish-removal"),
            ("validation", "finish-removal"),
            ("lease", "finish-lease-retirement"),
            ("lease", "discard-lease-pending"),
        } or type(inputs.get("admissions_present")) is not bool:
            return False
        if inputs.get("live_sha256") not in {None, inputs.get("record_sha256")}:
            return False
        if set(inputs.get("authority", {})) != {"project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256"}:
            return False
        generation = inputs.get("lease_generation")
        if kind == "lease":
            generation_fields = {
                "ok",
                "phase",
                "task_id",
                "pending_target",
                "pending_before_sha256",
                "anchor_target",
                "anchor_before_sha256",
                "anchor",
                "anchor_after_sha256",
                "head_target",
                "head_before_sha256",
                "head",
                "head_after_sha256",
            }
            if not isinstance(generation, dict) or set(generation) != generation_fields:
                return False
            if action == "finish-lease-retirement" and generation.get("phase") not in {"finish-history", "finish-older-history"}:
                return False
            if action == "discard-lease-pending" and (
                generation.get("phase") != "discard-pending"
                or any(generation.get(field) is not None for field in ("anchor_target", "anchor_before_sha256", "anchor", "anchor_after_sha256", "head"))
            ):
                return False
        elif generation is not None:
            return False
        if action == "discard-lease-pending":
            if inputs.get("history_retirement_sha256") is not None or inputs.get("bundle_guard_sha256") is not None:
                return False
        elif not all(isinstance(inputs.get(field), str) and re.fullmatch(r"[0-9a-f]{64}", inputs[field]) for field in ("history_retirement_sha256", "bundle_guard_sha256")):
            return False
        remaining = inputs.get("remaining_admissions")
        if not isinstance(remaining, list) or len(remaining) > ADMISSION_PHYSICAL_LIMIT or any(not isinstance(item, dict) or set(item) != {"path", "sha256"} for item in remaining):
            return False
        try:
            return plan["content_sha256"] == content_hash(plan) and plan["plan_id"] == _hash(canonical_bytes(inputs))[:24]
        except (KeyError, TypeError, ValueError):
            return False

    def apply_durable_recovery(self, plan: Any, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        if not self._valid_durable_recovery_plan(plan):
            return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_INVALID")
        inputs = plan["input"]
        current = self.plan_durable_recovery(inputs["record_kind"], inputs["record_id"])
        if current.get("plan") != plan:
            return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(self.transactions.runtime / "apply.lock", f"orchestration-durable-retirement-recovery:{plan['plan_id']}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            current = self.plan_durable_recovery(inputs["record_kind"], inputs["record_id"])
            if current.get("plan") != plan:
                return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")
            generation = inputs["lease_generation"]
            if inputs["action"] == "discard-lease-pending":
                pending = self.transactions._target(generation["pending_target"])
                pending_state = self.transactions._current(pending) if pending is not None else None
                if pending_state is None or pending_state[1] != generation["pending_before_sha256"]:
                    return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")
                pending.unlink()
                try:
                    evidence_entries = list(islice(pending.parent.iterdir(), 1))
                except OSError:
                    return _failure("DURABLE_RETIREMENT_RECOVERY_INTERRUPTED")
                if not evidence_entries:
                    try:
                        pending.parent.rmdir()
                    except OSError:
                        return _failure("DURABLE_RETIREMENT_RECOVERY_INTERRUPTED")
                terminal = self._durable_recovery_state(inputs["record_kind"], inputs["record_id"])
                if terminal.get("reason_codes") != ["DURABLE_HISTORY_NOT_FOUND"]:
                    return _failure("DURABLE_RETIREMENT_RECOVERY_VERIFY_FAILED")
                status = "restored"
            else:
                if inputs["action"] == "finish-lease-retirement":
                    anchor = self.transactions._target(generation["anchor_target"])
                    head = self.transactions._target(generation["head_target"])
                    pending = self.transactions._target(generation["pending_target"])
                    if anchor is None or head is None or pending is None:
                        return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")
                    if generation["anchor_before_sha256"] is None:
                        _atomic(anchor, document_bytes(generation["anchor"]))
                    if generation["head_before_sha256"] != generation["head_after_sha256"]:
                        _atomic(head, document_bytes(generation["head"]))
                    if pending.exists():
                        pending.unlink()
                live = self.transactions._target(inputs["original_target"])
                admissions = self.transactions._target(f"admissions/{inputs['record_kind']}/{inputs['record_id']}")
                if live is None or admissions is None:
                    return _failure("DURABLE_RETIREMENT_RECOVERY_PLAN_STALE")
                if live.exists():
                    live.unlink()
                if admissions.exists():
                    shutil.rmtree(admissions)
                terminal = self._durable_recovery_state(inputs["record_kind"], inputs["record_id"])
                if terminal.get("terminal", {}).get("status") != "finalized":
                    return _failure("DURABLE_RETIREMENT_RECOVERY_VERIFY_FAILED")
                status = "finalized"
            receipt = {
                "schema_version": 1,
                "transaction_id": secrets.token_hex(12),
                "recovery_plan_id": plan["plan_id"],
                "recovery_plan_sha256": plan["content_sha256"],
                "status": status,
                "record_kind": inputs["record_kind"],
                "record_id": inputs["record_id"],
                "history_retirement_sha256": inputs["history_retirement_sha256"],
                "bundle_guard_sha256": inputs["bundle_guard_sha256"],
            }
            receipt["content_sha256"] = content_hash(receipt)
            _atomic(self.transactions.runtime / "durable-retirement-recovery" / plan["plan_id"] / "receipt.json", _json_bytes(receipt))
            result = {"ok": True, "receipt": receipt, "terminal": terminal.get("terminal", {"status": status})}
            if generation is not None and generation.get("phase") == "finish-older-history":
                result["reason_codes"] = ["DURABLE_LEASE_OLDER_RETIREMENT_FINALIZED"]
            return result
        except OSError:
            return _failure("DURABLE_RETIREMENT_RECOVERY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)
