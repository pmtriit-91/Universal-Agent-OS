"""Application-owned durable non-authoritative graph bootstrap precommit."""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path
from typing import Any

from multi_agent_orchestration.contracts import (
    ADMISSION_PHYSICAL_LIMIT,
    admission_certificate_path,
    canonical_bytes,
    content_hash,
    document_bytes,
    validate_admission_certificate,
    validate_record,
)
from multi_agent_orchestration.transactions import (
    MAX_BYTES,
    OrchestrationTransactions,
    _atomic,
    _hash,
)

PLAN_FIELDS = {"schema_version", "plan_id", "status", "input", "content_sha256"}
INPUT_FIELDS = {
    "operation",
    "candidate",
    "candidate_sha256",
    "retired_graph_id",
    "original_target",
    "record_sha256",
    "record_content_sha256",
    "admission_files",
    "authority",
    "retired_at",
    "expires_at",
}
PRECOMMIT_NAMES = {"plan.json", "record.json", "candidate.json", "admissions"}


def _failure(code: str) -> dict[str, Any]:
    return {"ok": False, "reason_codes": [code]}


def valid_bootstrap_plan(plan: Any) -> bool:
    try:
        inputs = plan["input"]
        return bool(
            isinstance(plan, dict)
            and set(plan) == PLAN_FIELDS
            and plan["schema_version"] == 1
            and plan["status"] == "pending-approval"
            and isinstance(inputs, dict)
            and set(inputs) == INPUT_FIELDS
            and inputs["operation"] == "bootstrap-canonical-graph"
            and plan["content_sha256"] == content_hash(plan)
            and plan["plan_id"] == _hash(canonical_bytes(inputs))[:24]
        )
    except (KeyError, TypeError, ValueError):
        return False


class GraphBootstrapPrecommit:
    """Own the single fixed graph-maintenance precommit bundle."""

    relative = "maintenance/graph-bootstrap-precommit"

    def __init__(self, transactions: OrchestrationTransactions) -> None:
        self.transactions = transactions

    @property
    def path(self) -> Path:
        return self.transactions.storage / self.relative

    def exists(self) -> bool:
        return self.path.exists() or self.path.is_symlink()

    @staticmethod
    def _read(path: Path) -> bytes | None:
        try:
            if path.is_symlink() or not path.is_file() or path.stat().st_size > MAX_BYTES:
                return None
            return path.read_bytes()
        except OSError:
            return None

    def load(
        self, *, expected_plan: Any = None
    ) -> tuple[dict[str, Any] | None, str | None]:
        root = self.path
        if not root.exists() and not root.is_symlink():
            return None, None
        try:
            if root.is_symlink() or not root.is_dir() or {item.name for item in root.iterdir()} != PRECOMMIT_NAMES:
                raise ValueError
            archive = root / "admissions"
            paths = sorted(archive.iterdir())
            if (
                archive.is_symlink()
                or not archive.is_dir()
                or not 1 <= len(paths) <= ADMISSION_PHYSICAL_LIMIT
                or any(path.is_symlink() or not path.is_file() or path.suffix != ".json" for path in paths)
            ):
                raise ValueError
            plan_raw = self._read(root / "plan.json")
            record_raw = self._read(root / "record.json")
            candidate_raw = self._read(root / "candidate.json")
            certificate_raw = [self._read(path) for path in paths]
            if None in (plan_raw, record_raw, candidate_raw) or any(raw is None for raw in certificate_raw):
                raise ValueError
            plan = json.loads(plan_raw)
            record = json.loads(record_raw)
            candidate = json.loads(candidate_raw)
            certificates = [json.loads(raw) for raw in certificate_raw]
            if not valid_bootstrap_plan(plan) or expected_plan is not None and plan != expected_plan:
                raise ValueError
            inputs = plan["input"]
            actual_files = [
                {
                    "path": f"admissions/graph/{inputs['retired_graph_id']}/{path.name}",
                    "sha256": _hash(raw),
                }
                for path, raw in zip(paths, certificate_raw)
            ]
            if (
                plan_raw != document_bytes(plan)
                or candidate_raw != document_bytes(candidate)
                or candidate != inputs["candidate"]
                or _hash(candidate_raw) != inputs["candidate_sha256"]
                or validate_record("graph", candidate)
                or _hash(record_raw) != inputs["record_sha256"]
                or record.get("content_sha256") != inputs["record_content_sha256"]
                or record.get("graph_id") != inputs["retired_graph_id"]
                or validate_record("graph", record)
                or actual_files != inputs["admission_files"]
                or any(
                    validate_admission_certificate(certificate)
                    or admission_certificate_path(certificate) != item["path"]
                    for certificate, item in zip(certificates, actual_files)
                )
            ):
                raise ValueError
        except (OSError, UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError):
            return None, "GRAPH_MAINTENANCE_PRECOMMIT_INVALID"
        return {
            "plan": plan,
            "record": record,
            "record_bytes": record_raw,
            "candidate": candidate,
            "candidate_bytes": candidate_raw,
            "certificates": certificates,
            "certificate_bytes": certificate_raw,
        }, None

    def publish(self, plan: Any, snapshot: Any) -> dict[str, Any]:
        if not valid_bootstrap_plan(plan) or not isinstance(snapshot, dict):
            return _failure("GRAPH_MAINTENANCE_PRECOMMIT_INPUT_INVALID")
        existing, error = self.load()
        if error is not None:
            return _failure(error)
        if existing is not None:
            return (
                {"ok": True, "reason_codes": ["GRAPH_BOOTSTRAP_PRECOMMIT_UNCHANGED"]}
                if existing["plan"] == plan
                else _failure("GRAPH_MAINTENANCE_RECOVERY_REQUIRED")
            )
        inputs = plan["input"]
        record = snapshot.get("record")
        record_raw = snapshot.get("record_bytes")
        certificates = snapshot.get("certificates")
        certificate_raw = snapshot.get("certificate_bytes")
        if (
            not isinstance(record, dict)
            or not isinstance(record_raw, bytes)
            or not isinstance(certificates, list)
            or not isinstance(certificate_raw, list)
            or len(certificates) != len(certificate_raw)
            or _hash(record_raw) != inputs["record_sha256"]
            or record.get("content_sha256") != inputs["record_content_sha256"]
            or [
                {
                    "path": admission_certificate_path(certificate),
                    "sha256": _hash(raw),
                }
                for certificate, raw in zip(certificates, certificate_raw)
            ]
            != inputs["admission_files"]
        ):
            return _failure("GRAPH_MAINTENANCE_PRECOMMIT_INPUT_INVALID")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        staging = (
            self.transactions.runtime
            / "transactions"
            / plan["plan_id"]
            / "graph-bootstrap-precommit-staging"
        )
        target = self.transactions._target(self.relative)
        if target is None:
            return _failure("TRANSACTION_PATH_UNSAFE")
        try:
            if staging.exists():
                shutil.rmtree(staging)
            _atomic(staging / "plan.json", document_bytes(plan))
            _atomic(staging / "record.json", record_raw)
            _atomic(staging / "candidate.json", document_bytes(inputs["candidate"]))
            for certificate, raw in zip(certificates, certificate_raw):
                relative = admission_certificate_path(certificate)
                if relative is None:
                    raise ValueError
                _atomic(staging / "admissions" / Path(relative).name, raw)
            target.parent.mkdir(parents=True, exist_ok=True)
            os.replace(staging, target)
        except (OSError, ValueError):
            return _failure("GRAPH_BOOTSTRAP_PRECOMMIT_PUBLISH_FAILED")
        loaded, error = self.load(expected_plan=plan)
        return (
            {"ok": True, "reason_codes": ["GRAPH_BOOTSTRAP_PRECOMMIT_DURABLE"]}
            if loaded is not None and error is None
            else _failure(error or "GRAPH_MAINTENANCE_PRECOMMIT_INVALID")
        )

    def clear(self, plan_id: str) -> dict[str, Any]:
        loaded, error = self.load()
        if error is not None:
            return _failure(error)
        if loaded is None:
            return {"ok": True, "reason_codes": ["GRAPH_BOOTSTRAP_PRECOMMIT_CLEARED"]}
        if loaded["plan"]["plan_id"] != plan_id:
            return _failure("GRAPH_MAINTENANCE_RECOVERY_REQUIRED")
        if not self.transactions._runtime_ready():
            return _failure("TRANSACTION_PATH_UNSAFE")
        cleared = (
            self.transactions.runtime
            / "transactions"
            / plan_id
            / "cleared-graph-bootstrap-precommit"
        )
        try:
            cleared.parent.mkdir(parents=True, exist_ok=True)
            if cleared.exists():
                shutil.rmtree(cleared)
            os.replace(self.path, cleared)
            shutil.rmtree(cleared)
        except OSError:
            return _failure("GRAPH_BOOTSTRAP_PRECOMMIT_CLEAR_FAILED")
        return {"ok": True, "reason_codes": ["GRAPH_BOOTSTRAP_PRECOMMIT_CLEARED"]}
