"""Bounded explicit compatibility repair for legacy graph state."""

from __future__ import annotations

import json
import os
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
    LIVE_RECORD_LIMIT,
    admission_certificate_path,
    admitted_certificate,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_record,
    validate_record_identifier,
    validate_retirement_receipt,
)
from multi_agent_orchestration.graph_precommit import (
    PLAN_FIELDS,
    GraphBootstrapPrecommit,
    valid_bootstrap_plan,
)
from multi_agent_orchestration.transactions import (
    OrchestrationTransactions,
    _atomic,
    _hash,
    _json_bytes,
    _timestamp,
)

REPAIR_INPUT_FIELDS = {"operation", "record_id", "original_target", "record_sha256", "record_content_sha256", "admission_files", "canonical_sha256", "authority", "retired_at", "expires_at"}


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


class GraphRepairTransactions:
    """Publish one current candidate while archiving one caller-selected legacy graph."""

    def __init__(self, transactions: OrchestrationTransactions) -> None:
        self.transactions = transactions
        self.precommit = GraphBootstrapPrecommit(transactions)

    def recovery_state(self, plan: Any = None) -> dict[str, Any]:
        state, error = self.precommit.load()
        if error is not None:
            return _failure(error)
        if state is None:
            return {"ok": True, "pending": False}
        if valid_bootstrap_plan(plan) and plan != state["plan"]:
            return _failure("GRAPH_MAINTENANCE_RECOVERY_REQUIRED")
        return {"ok": True, "pending": True, "plan": state["plan"], "candidate": state["candidate"]}

    def mutation_guard(self) -> dict[str, Any]:
        state = self.recovery_state()
        return _failure("GRAPH_MAINTENANCE_RECOVERY_REQUIRED") if state.get("pending") else state

    def _over_capacity_without_canonical(self) -> dict[str, Any]:
        """Classify the bounded direct graph inventory without traversing children."""
        canonical = self.transactions._target("graph.json")
        directory = self.transactions._target("graphs")
        if canonical is None or directory is None:
            return _failure("GRAPH_NONCANONICAL_STATE_CONFLICT")
        if canonical.is_symlink() or canonical.exists() and not canonical.is_file():
            return _failure("GRAPH_NONCANONICAL_STATE_CONFLICT")
        singular_present = canonical.is_file()
        if directory.is_symlink() or directory.exists() and not directory.is_dir():
            return _failure("GRAPH_NONCANONICAL_STATE_CONFLICT")
        if not directory.exists():
            return {
                "ok": True,
                "state": (
                    "canonical-singular-present"
                    if singular_present
                    else "below-direct-canonical-capacity"
                ),
                "direct_count": None if singular_present else 0,
            }
        count = 0
        try:
            for path in directory.iterdir():
                if (
                    path.is_symlink()
                    or not path.is_file()
                    or path.suffix != ".json"
                    or validate_record_identifier("graph", path.stem)
                ):
                    return _failure("GRAPH_NONCANONICAL_STATE_CONFLICT")
                count += 1
        except OSError:
            return _failure("GRAPH_NONCANONICAL_STATE_CONFLICT")
        return {
            "ok": True,
            "state": (
                "canonical-singular-present"
                if singular_present
                else "at-or-over-direct-capacity-without-singular"
                if count >= LIVE_RECORD_LIMIT
                else "below-direct-canonical-capacity"
            ),
            "direct_count": None if singular_present else count,
        }

    def _bootstrap_requirement(self) -> dict[str, Any]:
        """Normalize the historical boolean test seam to the explicit detector result."""
        result = self._over_capacity_without_canonical()
        if type(result) is bool:
            return {
                "ok": True,
                "state": (
                    "at-or-over-direct-capacity-without-singular"
                    if result
                    else "below-direct-canonical-capacity"
                ),
                "direct_count": None,
            }
        return result

    def _snapshot(self, candidate: Any, record_id: Any) -> dict[str, Any]:
        if validate_record("graph", candidate) or not isinstance(record_id, str) or not record_id.startswith("graph-"):
            return _failure("GRAPH_BOOTSTRAP_INPUT_INVALID")
        requirement = self._bootstrap_requirement()
        if not requirement.get("ok"):
            return requirement
        if requirement.get("state") != "at-or-over-direct-capacity-without-singular":
            return _failure("GRAPH_LEGACY_BOOTSTRAP_NOT_REQUIRED")
        recovery = self.recovery_state()
        if not recovery.get("ok") or recovery.get("pending"):
            return _failure(recovery.get("reason_codes", ["GRAPH_MAINTENANCE_RECOVERY_REQUIRED"])[0])
        selected_history = self.transactions._target(f"history/graph/{record_id}")
        if selected_history is None or selected_history.exists() or selected_history.is_symlink():
            return _failure("GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS")
        existing, existing_error = self.transactions._exact_record("graph", "graph_id", candidate["graph_id"], required=False)
        candidate_history = self.transactions._target(f"history/graph/{candidate['graph_id']}")
        candidate_certificates, candidate_certificate_error = self.transactions._certificates("graph", candidate["graph_id"])
        if existing is not None or existing_error is not None or candidate_history is None or candidate_history.exists() or candidate_certificates or candidate_certificate_error is not None:
            return _failure("GRAPH_BOOTSTRAP_CANDIDATE_CONFLICT")
        exact, error = self.transactions._exact_record("graph", "graph_id", record_id)
        if exact is None:
            return _failure(error or "GRAPH_BOOTSTRAP_TARGET_INVALID")
        target, record = exact
        authority = self.transactions._authority()
        if target != f"graphs/{record_id}.json" or record["project_id"] != candidate["project_id"] or record_id == candidate["graph_id"] or authority is None:
            return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
        certificates, certificate_error = self.transactions._certificates("graph", record_id)
        admitted = admitted_certificate(certificates, target, record, authority) if certificate_error is None else _failure(certificate_error)
        current = self.transactions._current(self.transactions.storage / target)
        if not admitted.get("ok") or current is None or current[0] is None:
            return _failure("GRAPH_BOOTSTRAP_ADMISSION_INVALID")
        files, certificate_bytes = [], []
        for certificate in certificates:
            relative = admission_certificate_path(certificate)
            raw = self.transactions._current(self.transactions._target(relative)) if relative is not None else None
            if raw is None or raw[0] is None:
                return _failure("GRAPH_BOOTSTRAP_ADMISSION_INVALID")
            files.append({"path": relative, "sha256": raw[1]})
            certificate_bytes.append(raw[0])
        return {
            "ok": True,
            "record": record,
            "record_bytes": current[0],
            "certificates": certificates,
            "certificate_bytes": certificate_bytes,
            "guards": {
                "candidate": candidate,
                "candidate_sha256": _hash(document_bytes(candidate)),
                "retired_graph_id": record_id,
                "original_target": target,
                "record_sha256": current[1],
                "record_content_sha256": record["content_sha256"],
                "admission_files": files,
                "authority": {field: authority[field] for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")},
            },
        }

    def plan(self, candidate: Any, record_id: Any, expiry_seconds: int = 900) -> dict[str, Any]:
        if type(expiry_seconds) is not int or not 1 <= expiry_seconds <= 3600:
            return _failure("GRAPH_BOOTSTRAP_EXPIRY_INVALID")
        snapshot = self._snapshot(candidate, record_id)
        if not snapshot.get("ok"):
            return snapshot
        retired_at = self.transactions.now().isoformat().replace("+00:00", "Z")
        expires_at = (self.transactions.now() + timedelta(seconds=expiry_seconds)).isoformat().replace("+00:00", "Z")
        inputs = {"operation": "bootstrap-canonical-graph", **snapshot["guards"], "retired_at": retired_at, "expires_at": expires_at}
        plan_id = _hash(canonical_bytes(inputs))[:24]
        plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    @staticmethod
    def valid_plan(plan: Any) -> bool:
        return valid_bootstrap_plan(plan)

    def candidate(self, plan: Any) -> dict[str, Any] | None:
        recovery = self.recovery_state(plan)
        if recovery.get("pending"):
            return recovery["candidate"]
        return plan["input"]["candidate"] if self.valid_plan(plan) else None

    def _receipt(self, plan: dict[str, Any], record: dict[str, Any], certificates: list[dict[str, Any]]) -> dict[str, Any]:
        inputs, latest = plan["input"], certificates[-1]
        receipt = {
            "schema_version": 1,
            **inputs["authority"],
            "live_limit": LIVE_RECORD_LIMIT,
            "record_kind": "graph",
            "record_id": inputs["retired_graph_id"],
            "original_target": inputs["original_target"],
            "record_sha256": inputs["record_sha256"],
            "record_content_sha256": inputs["record_content_sha256"],
            "admission_count": len(certificates),
            "latest_certificate_id": latest["certificate_id"],
            "latest_certificate_path": admission_certificate_path(latest),
            "latest_certificate_sha256": _hash(document_bytes(latest)),
            "lineage_sha256": _hash(canonical_bytes([item["content_sha256"] for item in certificates])),
            "eligibility": "graph-superseded",
            "closure_proof": {"kind": "admitted-successor", "reference": "graph.json", "sha256": inputs["candidate_sha256"]},
            "transaction_id": plan["plan_id"],
            "plan_id": plan["plan_id"],
            "retired_at": inputs["retired_at"],
            "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False},
        }
        seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
        receipt["retirement_id"] = f"retirement-{_hash(canonical_bytes(seed))[:24]}"
        receipt["content_sha256"] = content_hash(receipt)
        if validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=inputs["authority"]):
            raise ValueError("invalid retirement receipt")
        return receipt

    def _history(self, plan: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        inputs = plan["input"]
        directory = self.transactions._target(f"history/graph/{inputs['retired_graph_id']}")
        if directory is None or directory.is_symlink() or not directory.is_dir():
            return None, "GRAPH_BOOTSTRAP_HISTORY_INVALID"
        try:
            record_raw = (directory / "record.json").read_bytes()
            receipt_raw = (directory / "retirement.json").read_bytes()
            record = json.loads(record_raw)
            receipt = json.loads(receipt_raw)
            archive = directory / "admissions"
            certificates = [json.loads(path.read_bytes()) for path in sorted(archive.iterdir()) if path.is_file() and not path.is_symlink()]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None, "GRAPH_BOOTSTRAP_HISTORY_INVALID"
        names = {path.name for path in archive.iterdir()} if archive.is_dir() and not archive.is_symlink() else set()
        expected = {Path(item["path"]).name for item in inputs["admission_files"]}
        valid = (
            _hash(record_raw) == inputs["record_sha256"]
            and _hash(receipt_raw) == _hash(document_bytes(self._receipt(plan, record, certificates)))
            and names == expected
            and not validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=inputs["authority"])
            and receipt["closure_proof"]["sha256"] == inputs["candidate_sha256"]
        )
        return ({"record": record, "certificates": certificates, "receipt": receipt}, None) if valid else (None, "GRAPH_BOOTSTRAP_HISTORY_INVALID")

    def _publish_history(self, plan: dict[str, Any], state: dict[str, Any]) -> dict[str, Any]:
        inputs = plan["input"]
        target = self.transactions._target(f"history/graph/{inputs['retired_graph_id']}")
        if target is None or target.exists() or target.is_symlink():
            return _failure("GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS")
        staging = self.transactions.runtime / "transactions" / plan["plan_id"] / "terminal-history"
        try:
            if staging.exists():
                shutil.rmtree(staging)
            receipt = self._receipt(plan, state["record"], state["certificates"])
            _atomic(staging / "record.json", state["record_bytes"])
            for certificate, raw in zip(state["certificates"], state["certificate_bytes"]):
                _atomic(staging / "admissions" / Path(admission_certificate_path(certificate)).name, raw)
            _atomic(staging / "retirement.json", document_bytes(receipt))
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, target)
        except (OSError, ValueError):
            return _failure("GRAPH_BOOTSTRAP_HISTORY_PUBLISH_FAILED")
        history, error = self._history(plan)
        return {"ok": True, "history": history} if history is not None else _failure(error or "GRAPH_BOOTSTRAP_HISTORY_INVALID")

    def _old_residue(self, state: dict[str, Any], *, remove: bool) -> dict[str, Any]:
        plan, inputs = state["plan"], state["plan"]["input"]
        live = self.transactions._target(inputs["original_target"])
        admissions = self.transactions._target(f"admissions/graph/{inputs['retired_graph_id']}")
        current = self.transactions._current(live) if live is not None else None
        if live is None or admissions is None or current is None or current[1] not in {None, inputs["record_sha256"]}:
            return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
        if admissions.exists():
            if admissions.is_symlink() or not admissions.is_dir():
                return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
            paths = sorted(admissions.iterdir())
            try:
                actual = [{"path": f"admissions/graph/{inputs['retired_graph_id']}/{path.name}", "sha256": _hash(path.read_bytes())} for path in paths if path.is_file() and not path.is_symlink()]
            except OSError:
                return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
            if len(actual) != len(paths) or actual != inputs["admission_files"]:
                return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
        if remove:
            live.unlink(missing_ok=True)
            if admissions.exists():
                shutil.rmtree(admissions)
        return {"ok": True, "plan_id": plan["plan_id"]}

    def _abort_precommit(self, state: dict[str, Any], authority: dict[str, Any]) -> dict[str, Any]:
        plan, inputs = state["plan"], state["plan"]["input"]
        canonical = self.transactions._target("graph.json")
        current = self.transactions._current(canonical) if canonical is not None else None
        admitted = self.transactions._admission("graph", "graph.json", state["candidate"], authority)
        if admitted.get("ok"):
            return {"ok": True, "closure_durable": True}
        candidate_admissions = self.transactions._target(f"admissions/graph/{state['candidate']['graph_id']}")
        if canonical is None or current is None or current[1] not in {None, inputs["candidate_sha256"]} or candidate_admissions is None or candidate_admissions.exists():
            return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
        canonical.unlink(missing_ok=True)
        old = self._old_residue(state, remove=False)
        if not old.get("ok"):
            return old
        live = self.transactions._target(inputs["original_target"])
        admissions = self.transactions._target(f"admissions/graph/{inputs['retired_graph_id']}")
        if live is None or admissions is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        if not live.exists():
            _atomic(live, state["record_bytes"])
        if not admissions.exists():
            staging = self.transactions.runtime / "transactions" / plan["plan_id"] / "restore-admissions"
            if staging.exists():
                shutil.rmtree(staging)
            for certificate, raw in zip(state["certificates"], state["certificate_bytes"]):
                _atomic(staging / Path(admission_certificate_path(certificate)).name, raw)
            admissions.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, admissions)
        cleared = self.precommit.clear(plan["plan_id"])
        return {"ok": True, "reason_codes": ["GRAPH_BOOTSTRAP_PRECOMMIT_ABORTED"]} if cleared.get("ok") else cleared

    def apply(self, plan: Any, confirm: bool, context_authority_sha256: str | None, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        recovery = self.recovery_state(plan)
        if not recovery.get("ok"):
            return recovery
        if recovery.get("pending"):
            plan = recovery["plan"]
        if not self.valid_plan(plan):
            return _failure("GRAPH_BOOTSTRAP_PLAN_INVALID")
        inputs = plan["input"]
        expires = _timestamp(inputs["expires_at"])
        if not recovery.get("pending") and (expires is None or self.transactions.now() > expires):
            return _failure("GRAPH_BOOTSTRAP_PLAN_EXPIRED")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(self.transactions.runtime / "apply.lock", f"graph-bootstrap:{plan['plan_id']}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            authority = self.transactions._authority()
            if authority is None or any(inputs["authority"].get(field) != authority.get(field) for field in inputs["authority"]):
                return _failure("GRAPH_BOOTSTRAP_AUTHORITY_STALE")
            directory = self.transactions.runtime / "transactions" / plan["plan_id"]
            history_path = self.transactions._target(f"history/graph/{inputs['retired_graph_id']}")
            history_exists = history_path is not None and history_path.is_dir() and not history_path.is_symlink()
            state, precommit_error = self.precommit.load(expected_plan=plan)
            if state is None and precommit_error is None:
                if history_exists:
                    return _failure("GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS")
                if not isinstance(context_authority_sha256, str):
                    return _failure("GRAPH_BOOTSTRAP_AUTHORITY_STALE")
                snapshot = self._snapshot(inputs["candidate"], inputs["retired_graph_id"])
                expected = {key: value for key, value in inputs.items() if key not in {"operation", "retired_at", "expires_at"}}
                if not snapshot.get("ok") or snapshot.get("guards") != expected:
                    return _failure("GRAPH_BOOTSTRAP_PLAN_STALE")
                published = self.precommit.publish(plan, snapshot)
                if not published.get("ok"):
                    return published
                state, precommit_error = self.precommit.load(expected_plan=plan)
                if test_fail_stage == "after-precommit" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected graph bootstrap interruption")
            if state is None:
                return _failure(precommit_error or "GRAPH_MAINTENANCE_PRECOMMIT_INVALID")
            if history_exists:
                history, history_error = self._history(plan)
                if history is None:
                    return _failure(history_error or "GRAPH_BOOTSTRAP_HISTORY_INVALID")
            else:
                if not isinstance(context_authority_sha256, str):
                    aborted = self._abort_precommit(state, authority)
                    if not aborted.get("closure_durable"):
                        return aborted
                residue = self._old_residue(state, remove=True)
                if not residue.get("ok"):
                    return residue
                if test_fail_stage == "after-old-live-removal" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected graph bootstrap interruption")
                canonical = self.transactions._target("graph.json")
                current = self.transactions._current(canonical) if canonical is not None else None
                candidate_bytes = state["candidate_bytes"]
                if current is None or current[1] not in {None, inputs["candidate_sha256"]}:
                    return _failure("GRAPH_BOOTSTRAP_STATE_CONFLICT")
                admitted = self.transactions._admission("graph", "graph.json", inputs["candidate"], authority)
                if not admitted.get("ok"):
                    if not isinstance(context_authority_sha256, str):
                        return _failure("GRAPH_BOOTSTRAP_AUTHORITY_STALE")
                    prepared = self.transactions._prepare_certificate("replace-orchestration-json", "graph", "graph.json", inputs["candidate"], None, plan["plan_id"], plan["plan_id"], context_authority_sha256)
                    if not prepared.get("ok"):
                        return prepared
                    if current[0] is None:
                        _atomic(canonical, candidate_bytes)
                    if test_fail_stage in {"after-candidate-write", "after-canonical-publish"} and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                        raise OSError("injected graph bootstrap interruption")
                    certificate_target = self.transactions._target(prepared["path"])
                    if certificate_target is None:
                        return _failure("TRANSACTION_PATH_UNSAFE")
                    self.transactions._commit_certificate(prepared, certificate_target, inputs["candidate"], authority)
                if test_fail_stage == "after-candidate-admission" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected graph bootstrap interruption")
                if not self.transactions._admission("graph", "graph.json", inputs["candidate"], authority).get("ok"):
                    return _failure("GRAPH_BOOTSTRAP_VERIFY_FAILED")
                published = self._publish_history(plan, state)
                if not published.get("ok"):
                    return published
                history = published["history"]
                if test_fail_stage in {"after-terminal-history", "after-history-publish"} and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected graph bootstrap interruption")
            residue = self._old_residue(state, remove=True)
            if not residue.get("ok"):
                return residue
            cleared = self.precommit.clear(plan["plan_id"])
            if not cleared.get("ok"):
                return cleared
            runtime_receipt = {"schema_version": 1, "transaction_id": plan["plan_id"], "plan_id": plan["plan_id"], "status": "applied", "history_target": f"history/graph/{inputs['retired_graph_id']}", "candidate_sha256": inputs["candidate_sha256"]}
            runtime_receipt["content_sha256"] = content_hash(runtime_receipt)
            _atomic(directory / "graph-bootstrap-transaction-receipt.json", _json_bytes(runtime_receipt))
            return {"ok": True, "reason_codes": ["GRAPH_LEGACY_BOOTSTRAP_APPLIED"], "receipt": runtime_receipt, "retirement": history["receipt"]}
        except (OSError, ValueError):
            return _failure("GRAPH_BOOTSTRAP_APPLY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)

    def _canonical(self) -> dict[str, Any]:
        path = self.transactions._target("graph.json")
        current = self.transactions._current(path) if path is not None else None
        if current is None or current[0] is None:
            return _failure("GRAPH_REPAIR_BOOTSTRAP_REQUIRED")
        try:
            record = json.loads(current[0])
        except (UnicodeDecodeError, json.JSONDecodeError):
            return _failure("GRAPH_REPAIR_CANONICAL_INVALID")
        exact, error = self.transactions._exact_record("graph", "graph_id", record.get("graph_id"), expected=record)
        if validate_record("graph", record) or exact is None or exact[0] != "graph.json":
            return _failure(error or "GRAPH_REPAIR_CANONICAL_INVALID")
        return {"ok": True, "record": record, "sha256": current[1]}

    def _repair_required(self) -> dict[str, Any]:
        canonical = self._canonical()
        if not canonical.get("ok"):
            missing = canonical.get("reason_codes") == ["GRAPH_REPAIR_BOOTSTRAP_REQUIRED"]
            if not missing:
                return canonical
            requirement = self._bootstrap_requirement()
            if not requirement.get("ok"):
                return requirement
            return (
                canonical
                if requirement.get("state")
                == "at-or-over-direct-capacity-without-singular"
                else _failure("GRAPH_LEGACY_REPAIR_COMPLETE")
            )
        directory = self.transactions._target("graphs")
        if directory is None or directory.is_symlink() or not directory.is_dir():
            return _failure("GRAPH_LEGACY_REPAIR_COMPLETE") if directory is not None and not directory.exists() else _failure("GRAPH_REPAIR_STATE_CONFLICT")
        count = 0
        for path in islice(directory.iterdir(), LIVE_RECORD_LIMIT):
            if path.is_symlink() or not path.is_file() or path.suffix != ".json":
                return _failure("GRAPH_REPAIR_STATE_CONFLICT")
            count += 1
        return {**canonical, "plural_count_floor": count} if count == LIVE_RECORD_LIMIT else _failure("GRAPH_LEGACY_REPAIR_COMPLETE")

    def _repair_snapshot(self, record_id: Any) -> dict[str, Any]:
        required = self._repair_required()
        if not required.get("ok"):
            return required
        exact, error = self.transactions._exact_record("graph", "graph_id", record_id)
        if exact is None:
            return _failure(error or "GRAPH_REPAIR_TARGET_INVALID")
        target, record = exact
        authority = self.transactions._authority()
        history = self.transactions._target(f"history/graph/{record_id}")
        if target != f"graphs/{record_id}.json" or record.get("project_id") != required["record"].get("project_id") or authority is None or history is None or history.exists() or history.is_symlink():
            return _failure("GRAPH_REPAIR_STATE_CONFLICT")
        certificates, certificate_error = self.transactions._certificates("graph", record_id)
        admitted = admitted_certificate(certificates, target, record, authority) if certificate_error is None else _failure(certificate_error)
        current = self.transactions._current(self.transactions.storage / target)
        if not admitted.get("ok") or current is None or current[0] is None:
            return _failure("GRAPH_REPAIR_ADMISSION_INVALID")
        files, certificate_bytes = [], []
        for certificate in certificates:
            relative = admission_certificate_path(certificate)
            raw = self.transactions._current(self.transactions._target(relative))
            if raw is None or raw[0] is None:
                return _failure("GRAPH_REPAIR_ADMISSION_INVALID")
            files.append({"path": relative, "sha256": raw[1]})
            certificate_bytes.append(raw[0])
        return {"ok": True, "record": record, "record_bytes": current[0], "certificates": certificates, "certificate_bytes": certificate_bytes,
                "guards": {"record_id": record_id, "original_target": target, "record_sha256": current[1],
                           "record_content_sha256": record["content_sha256"], "admission_files": files,
                           "canonical_sha256": required["sha256"],
                           "authority": {field: authority[field] for field in ("project_id", "binding_sha256", "genesis_revision", "genesis_source_sha256")}}}

    def plan_repair(self, record_id: Any, expiry_seconds: int = 900) -> dict[str, Any]:
        if type(expiry_seconds) is not int or not 1 <= expiry_seconds <= 3600:
            return _failure("GRAPH_REPAIR_EXPIRY_INVALID")
        snapshot = self._repair_snapshot(record_id)
        if not snapshot.get("ok"):
            return snapshot
        retired_at = self.transactions.now().isoformat().replace("+00:00", "Z")
        expires_at = (self.transactions.now() + timedelta(seconds=expiry_seconds)).isoformat().replace("+00:00", "Z")
        inputs = {"operation": "archive-legacy-graph", **snapshot["guards"], "retired_at": retired_at, "expires_at": expires_at}
        plan_id = _hash(canonical_bytes(inputs))[:24]
        plan = {"schema_version": 1, "plan_id": plan_id, "status": "pending-approval", "input": inputs}
        plan["content_sha256"] = content_hash(plan)
        return {"ok": True, "plan": plan}

    @staticmethod
    def valid_repair_plan(plan: Any) -> bool:
        try:
            inputs = plan["input"]
            return bool(isinstance(plan, dict) and set(plan) == PLAN_FIELDS and plan["schema_version"] == 1 and plan["status"] == "pending-approval" and isinstance(inputs, dict) and set(inputs) == REPAIR_INPUT_FIELDS and inputs["operation"] == "archive-legacy-graph" and plan["content_sha256"] == content_hash(plan) and plan["plan_id"] == _hash(canonical_bytes(inputs))[:24])
        except (KeyError, TypeError, ValueError):
            return False

    def _repair_receipt(self, plan: dict[str, Any], record: dict[str, Any], certificates: list[dict[str, Any]]) -> dict[str, Any]:
        inputs, latest = plan["input"], certificates[-1]
        receipt = {"schema_version": 1, **inputs["authority"], "live_limit": LIVE_RECORD_LIMIT, "record_kind": "graph",
                   "record_id": inputs["record_id"], "original_target": inputs["original_target"], "record_sha256": inputs["record_sha256"],
                   "record_content_sha256": inputs["record_content_sha256"], "admission_count": len(certificates),
                   "latest_certificate_id": latest["certificate_id"], "latest_certificate_path": admission_certificate_path(latest),
                   "latest_certificate_sha256": _hash(document_bytes(latest)),
                   "lineage_sha256": _hash(canonical_bytes([item["content_sha256"] for item in certificates])),
                   "eligibility": "graph-superseded", "closure_proof": {"kind": "admitted-successor", "reference": "graph.json", "sha256": inputs["canonical_sha256"]},
                   "transaction_id": plan["plan_id"], "plan_id": plan["plan_id"], "retired_at": inputs["retired_at"],
                   "privacy": {"contains_raw_conversation": False, "contains_private_chain_of_thought": False, "contains_credentials": False, "contains_unredacted_private_data": False}}
        seed = {key: value for key, value in receipt.items() if key not in {"retirement_id", "content_sha256"}}
        receipt["retirement_id"] = f"retirement-{_hash(canonical_bytes(seed))[:24]}"
        receipt["content_sha256"] = content_hash(receipt)
        if validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=inputs["authority"]):
            raise ValueError("invalid repair retirement receipt")
        return receipt

    def _repair_history(self, plan: dict[str, Any]) -> tuple[dict[str, Any] | None, str | None]:
        inputs = plan["input"]
        directory = self.transactions._target(f"history/graph/{inputs['record_id']}")
        if directory is None or directory.is_symlink() or not directory.is_dir():
            return None, "GRAPH_REPAIR_HISTORY_INVALID"
        archive = directory / "admissions"
        try:
            record_raw, receipt_raw = (directory / "record.json").read_bytes(), (directory / "retirement.json").read_bytes()
            record, receipt = json.loads(record_raw), json.loads(receipt_raw)
            paths = sorted(archive.iterdir())
            certificate_raw = [path.read_bytes() for path in paths if path.is_file() and not path.is_symlink()]
            certificates = [json.loads(raw) for raw in certificate_raw]
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            return None, "GRAPH_REPAIR_HISTORY_INVALID"
        names = {path.name for path in archive.iterdir()} if archive.is_dir() and not archive.is_symlink() else set()
        expected = {Path(item["path"]).name for item in inputs["admission_files"]}
        actual_files = [{"path": f"admissions/graph/{inputs['record_id']}/{path.name}", "sha256": _hash(raw)} for path, raw in zip(paths, certificate_raw)]
        valid = (_hash(record_raw) == inputs["record_sha256"] and names == expected and actual_files == inputs["admission_files"] and certificates
                 and _hash(receipt_raw) == _hash(document_bytes(self._repair_receipt(plan, record, certificates)))
                 and not validate_retirement_receipt(receipt, record=record, certificates=certificates, authority=inputs["authority"]))
        return ({"record": record, "certificates": certificates, "receipt": receipt}, None) if valid else (None, "GRAPH_REPAIR_HISTORY_INVALID")

    def repair_terminal_state(self, plan: Any) -> dict[str, Any]:
        if not self.valid_repair_plan(plan):
            return _failure("GRAPH_REPAIR_PLAN_INVALID")
        path = self.transactions._target(f"history/graph/{plan['input']['record_id']}")
        if path is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        if not path.exists() and not path.is_symlink():
            return {"ok": True, "committed": False}
        history, error = self._repair_history(plan)
        return {"ok": True, "committed": True, "history": history} if history is not None else _failure(error or "GRAPH_REPAIR_HISTORY_INVALID")

    def apply_repair(self, plan: Any, confirm: bool, *, test_fail_stage: str | None = None) -> dict[str, Any]:
        if not confirm:
            return _failure("WRITE_CONFIRMATION_REQUIRED")
        if not self.valid_repair_plan(plan):
            return _failure("GRAPH_REPAIR_PLAN_INVALID")
        inputs = plan["input"]
        history_path = self.transactions._target(f"history/graph/{inputs['record_id']}")
        history_exists = history_path is not None and history_path.is_dir() and not history_path.is_symlink()
        expires = _timestamp(inputs["expires_at"])
        if not history_exists and (expires is None or self.transactions.now() > expires):
            return _failure("GRAPH_REPAIR_PLAN_EXPIRED")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            lock = acquire_transaction_lock(self.transactions.runtime / "apply.lock", f"graph-repair:{plan['plan_id']}")
        except TransactionLockError as error:
            return _failure(error.reason_code)
        try:
            authority = self.transactions._authority()
            if authority is None or any(inputs["authority"].get(field) != authority.get(field) for field in inputs["authority"]):
                return _failure("GRAPH_REPAIR_AUTHORITY_STALE")
            directory = self.transactions.runtime / "transactions" / plan["plan_id"]
            history_path = self.transactions._target(f"history/graph/{inputs['record_id']}")
            history_exists = history_path is not None and history_path.is_dir() and not history_path.is_symlink()
            if not history_exists:
                canonical = self._canonical()
                if not canonical.get("ok") or canonical.get("sha256") != inputs["canonical_sha256"]:
                    return _failure("GRAPH_REPAIR_AUTHORITY_STALE")
                snapshot = self._repair_snapshot(inputs["record_id"])
                expected = {key: value for key, value in inputs.items() if key not in {"operation", "retired_at", "expires_at"}}
                if not snapshot.get("ok") or snapshot.get("guards") != expected:
                    return _failure("GRAPH_REPAIR_PLAN_STALE")
                receipt = self._repair_receipt(plan, snapshot["record"], snapshot["certificates"])
                staging = directory / "history"
                _atomic(staging / "record.json", snapshot["record_bytes"])
                for certificate, raw in zip(snapshot["certificates"], snapshot["certificate_bytes"]):
                    _atomic(staging / "admissions" / Path(admission_certificate_path(certificate)).name, raw)
                _atomic(staging / "retirement.json", document_bytes(receipt))
                index = {"schema_version": 1, "plan_id": plan["plan_id"], "plan_sha256": plan["content_sha256"], "history_target": f"history/graph/{inputs['record_id']}", "record_sha256": inputs["record_sha256"], "canonical_sha256": inputs["canonical_sha256"]}
                index["content_sha256"] = content_hash(index)
                _atomic(directory / "graph-repair-index.json", _json_bytes(index))
                history_path.parent.mkdir(parents=True, exist_ok=True)
                os.replace(staging, history_path)
                if test_fail_stage == "after-history-publish" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                    raise OSError("injected graph repair interruption")
            history, history_error = self._repair_history(plan)
            if history is None:
                return _failure(history_error or "GRAPH_REPAIR_HISTORY_INVALID")
            live = self.transactions._target(inputs["original_target"])
            admissions = self.transactions._target(f"admissions/graph/{inputs['record_id']}")
            state = self.transactions._current(live) if live is not None else None
            if live is None or admissions is None or state is None or state[1] not in {None, inputs["record_sha256"]}:
                return _failure("GRAPH_REPAIR_STATE_CONFLICT")
            live_present = state[1] is not None
            admissions_present = admissions.exists()
            if admissions_present:
                if admissions.is_symlink() or not admissions.is_dir():
                    return _failure("GRAPH_REPAIR_STATE_CONFLICT")
                paths = sorted(admissions.iterdir())
                try:
                    actual = [{"path": f"admissions/graph/{inputs['record_id']}/{path.name}", "sha256": _hash(path.read_bytes())} for path in paths if path.is_file() and not path.is_symlink()]
                except OSError:
                    return _failure("GRAPH_REPAIR_STATE_CONFLICT")
                if len(actual) != len(paths) or actual != inputs["admission_files"]:
                    return _failure("GRAPH_REPAIR_STATE_CONFLICT")
            if not live_present and not admissions_present:
                return {
                    "ok": True,
                    "reason_codes": ["GRAPH_REPAIR_ALREADY_APPLIED"],
                    "disposition": "unchanged",
                    "live_count_delta": 0,
                    "retirement": history["receipt"],
                }
            live.unlink(missing_ok=True)
            if test_fail_stage == "after-live-removal" and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise OSError("injected graph repair interruption")
            if admissions.exists():
                shutil.rmtree(admissions)
            if live.exists() or admissions.exists():
                return _failure("GRAPH_REPAIR_VERIFY_FAILED")
            runtime_receipt = {"schema_version": 1, "transaction_id": plan["plan_id"], "plan_id": plan["plan_id"], "status": "applied", "history_target": f"history/graph/{inputs['record_id']}", "live_count_delta": -1 if live_present else 0}
            runtime_receipt["content_sha256"] = content_hash(runtime_receipt)
            _atomic(directory / "graph-repair-transaction-receipt.json", _json_bytes(runtime_receipt))
            return {"ok": True, "reason_codes": ["GRAPH_LEGACY_REPAIR_APPLIED"], "receipt": runtime_receipt, "retirement": history["receipt"]}
        except (OSError, ValueError):
            return _failure("GRAPH_REPAIR_APPLY_INTERRUPTED")
        finally:
            release_transaction_lock(lock)
