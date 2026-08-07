#!/usr/bin/env python3
"""Transactional capability assembly, activation, update, and rollback.

The lifecycle never executes candidate code. An agent prepares a bounded assembly
document, the operator reviews an exact multi-file diff, and one explicit apply
confirmation atomically updates the release authorities plus an internally
consistent working-baseline manifest. Verified-release provenance still requires
the separate content and generated-manifest commits defined by release policy.
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
from typing import Any

from agent_os_capabilities import INTEGRATION_MODES, tokens, trigger_matches_text
from agent_os_research import FULL_COMMIT, normalized_receipt_hash, validate_candidate
from capability_lifecycle.platform_privacy import (
    PLAN_ID,
    SAFE_ID,
    SHA256,
    TELEMETRY_KEY_DPAPI_ENTROPY,
    USAGE_CONFIDENCE,
    USAGE_MAX_EVIDENCE_ITEMS,
    USAGE_MAX_STORED_RECEIPT_BYTES,
    USAGE_OUTCOMES,
    USAGE_RECEIPT_FIELDS,
    recent_jsonl_lines,
    usage_receipt_errors,
    windows_dpapi,
)
from capability_lifecycle.shared import (
    CANDIDATES,
    CAPABILITY_DECISIONS,
    CONTROL_DOCUMENTS,
    DEFAULT_ROOT,  # noqa: F401 - public facade re-export
    DESCRIPTORS,
    LIFECYCLE_LEDGER,
    MANIFEST,
    REGISTRY,
    RESEARCH_DECISIONS,
    ROUTING_CORPUS,
    VENDOR_LOCK,
    CapabilityLifecycleBase,
    atomic_bytes,
    atomic_json,
    canonical_hash,
    decoded,
    encoded,
    iso_time,
    json_bytes,
    load_json,
    parse_time,
    receipt_hash,
    receipt_valid,
    safe_relative,
    sha256_bytes,
    utc_now,  # noqa: F401 - public facade re-export
)
from capability_lifecycle.candidate_validation import (
    ALLOWED_MODES,
    ALLOWED_STATES,
    PERMISSION_FIELDS,
    SCRIPT_SUFFIXES,
    CandidateValidationMixin,
)
from capability_lifecycle.integration_builder import IntegrationBuilderMixin
from capability_lifecycle.manifest_builder import ManifestBuilderMixin
from capability_lifecycle.telemetry import (
    TELEMETRY_KEY_BYTES,
    TELEMETRY_KEY_DPAPI_PREFIX,
    USAGE_MAX_EVIDENCE_BYTES,
    USAGE_MAX_TASK_BYTES,
    TelemetryMixin,
)

class CapabilityLifecycleService(IntegrationBuilderMixin, ManifestBuilderMixin, CandidateValidationMixin, TelemetryMixin, CapabilityLifecycleBase):

    def diff_for(self, before: bytes | None, after: bytes | None, relative: str) -> str:
        before_text = (before or b"").decode("utf-8", errors="replace").splitlines(keepends=True)
        after_text = (after or b"").decode("utf-8", errors="replace").splitlines(keepends=True)
        return "".join(difflib.unified_diff(before_text, after_text, fromfile=f"a/.agents/{relative}", tofile=f"b/.agents/{relative}"))

    def create_plan(self, desired: dict[str, bytes | None], metadata: dict[str, Any], expiry_seconds: int = 900, allow_dirty: bool = False) -> dict[str, Any]:
        head, dirty = self.clean_head()
        if not head:
            return {"ok": False, "reason_codes": ["GIT_HEAD_UNAVAILABLE"]}
        if dirty and not allow_dirty:
            return {"ok": False, "reason_codes": ["DIRTY_GIT"], "dirty": dirty}
        if not 60 <= expiry_seconds <= 3600:
            return {"ok": False, "reason_codes": ["PLAN_EXPIRY_INVALID"]}
        now = self.now()
        changes: list[dict[str, Any]] = []
        exact_diff = ""
        for relative in sorted(desired):
            before = self.read_bytes(relative)
            after = desired[relative]
            if before == after:
                continue
            changes.append(
                {
                    "path": relative,
                    "before_sha256": sha256_bytes(before) if before is not None else None,
                    "after_sha256": sha256_bytes(after) if after is not None else None,
                    "before_base64": encoded(before),
                    "after_base64": encoded(after),
                }
            )
            exact_diff += self.diff_for(before, after, relative)
        if not changes:
            return {"ok": False, "reason_codes": ["NO_CHANGES"]}
        plan_input = {
            **metadata,
            "git_head": head,
            "protected_digest": self.protected_digest(),
            "created_at": iso_time(now),
            "expires_at": iso_time(now + timedelta(seconds=expiry_seconds)),
            "changes": changes,
            "allow_dirty": allow_dirty,
        }
        plan_id = canonical_hash(plan_input)[:24]
        plan = {
            "schema_version": 1,
            "plan_id": plan_id,
            "status": "pending-approval",
            "risk": "release-owned-capability-lifecycle",
            "requires": ["human-approval", "exact-diff-review", "separate-content-commit", "separate-manifest-commit"],
            "input": plan_input,
            "exact_diff": exact_diff,
            "manifest_refresh_required": True,
            "commit_preview": {"enabled": False, "commit_created": False, "push_performed": False},
        }
        atomic_json(self.plans / f"{plan_id}.json", plan)
        return {"ok": True, "plan": plan}

    def plan_integration(self, candidate: Any, assembly: Any, expiry_seconds: int | None = None) -> dict[str, Any]:
        created_at = iso_time(self.now())
        desired, metadata, errors = self.build_integration(candidate, assembly, created_at)
        if errors:
            return {"ok": False, "reason_codes": ["INTEGRATION_VALIDATION_FAILED"], "errors": errors}
        lifetime = expiry_seconds if expiry_seconds is not None else 900
        try:
            return self.create_plan(desired, metadata, lifetime)
        except (OSError, ValueError) as exc:
            return {"ok": False, "reason_codes": ["INTEGRATION_PATH_OR_IO_REJECTED"], "error": str(exc)}

    def compare_update(self, capability_id: str, candidate: Any) -> dict[str, Any]:
        descriptors = self.document(DESCRIPTORS, {}).get("capabilities", [])
        current = next((item for item in descriptors if item.get("id") == capability_id), None)
        if not isinstance(current, dict):
            return {"ok": False, "reason_codes": ["CAPABILITY_NOT_FOUND"]}
        errors = self.validate_candidate_for_activation(candidate)
        source = candidate.get("source", {}) if isinstance(candidate, dict) else {}
        current_source = current.get("source", {})
        same_pin = bool(source.get("commit") and source.get("commit") == current_source.get("commit"))
        return {
            "ok": not errors,
            "capability_id": capability_id,
            "current": {
                "version": current.get("version"),
                "commit": current_source.get("commit"),
                "license": current_source.get("license"),
                "decision_ref": current.get("decision_ref"),
            },
            "candidate": {
                "id": candidate.get("id") if isinstance(candidate, dict) else None,
                "commit": source.get("commit"),
                "license": source.get("license"),
                "snapshot_sha256": source.get("snapshot_sha256"),
                "recommendation": candidate.get("recommendation") if isinstance(candidate, dict) else None,
            },
            "same_pin": same_pin,
            "eligible_for_plan": not errors and not same_pin,
            "old_pin_remains_active_until_apply": True,
            "errors": errors,
        }

    def plan_state_change(self, capability_id: str, state: str, replacement: str | None = None, expiry_seconds: int = 900) -> dict[str, Any]:
        if not SAFE_ID.fullmatch(capability_id) or state not in ALLOWED_STATES - {"active"}:
            return {"ok": False, "reason_codes": ["STATE_CHANGE_INVALID"]}
        documents = self.base_documents()
        descriptors = documents[DESCRIPTORS].get("capabilities", [])
        target = next((item for item in descriptors if item.get("id") == capability_id), None)
        if not isinstance(target, dict):
            return {"ok": False, "reason_codes": ["CAPABILITY_NOT_FOUND"]}
        if replacement and replacement not in {item.get("id") for item in descriptors}:
            return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_NOT_FOUND"]}
        if replacement == capability_id:
            return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_SELF_REFERENCE"]}
        if replacement:
            replacement_descriptor = next(item for item in descriptors if item.get("id") == replacement)
            if replacement_descriptor.get("lifecycle_state") != "active":
                return {"ok": False, "reason_codes": ["REPLACEMENT_CAPABILITY_NOT_ACTIVE"]}
        target["lifecycle_state"] = state
        now = iso_time(self.now())
        receipt = {
            "schema_version": 1,
            "id": f"lifecycle-{canonical_hash({'capability': capability_id, 'state': state, 'at': now})[:24]}",
            "candidate_id": None,
            "capability_id": capability_id,
            "action": "state-change",
            "state": state,
            "integration_mode": target.get("integration_mode"),
            "at": now,
            "decision_ref": target.get("decision_ref"),
            "source_snapshot_sha256": None,
            "eval_case_ids": target.get("eval", {}).get("case_ids", []),
            "replacement": replacement,
            "manifest_refresh_required": True,
            "commit_created": False,
            "push_performed": False,
        }
        receipt["content_sha256"] = receipt_hash(receipt)
        documents[LIFECYCLE_LEDGER].setdefault("receipts", []).append(receipt)
        errors = self.validate_snapshot(documents, {})
        if errors:
            return {"ok": False, "reason_codes": ["STATE_CHANGE_VALIDATION_FAILED"], "errors": errors}
        desired: dict[str, bytes | None] = {
            DESCRIPTORS: json_bytes(documents[DESCRIPTORS]),
            LIFECYCLE_LEDGER: json_bytes(documents[LIFECYCLE_LEDGER]),
        }
        desired[MANIFEST] = self.render_working_manifest(desired, now, receipt["id"])
        runtime_candidates = [
            item for item in self.runtime_candidate_records()
            if item.get("target_capability_id") == capability_id and item.get("state") == "active"
        ]
        runtime_candidate = deepcopy(runtime_candidates[-1]) if runtime_candidates else None
        if isinstance(runtime_candidate, dict) and state in {"deprecated", "quarantined"}:
            runtime_candidate["state"] = state
            runtime_candidate.setdefault("decision_history", []).append(
                {"state": state, "at": now, "actor": "capability-lifecycle"}
            )
        elif state in {"manual-only", "disabled"}:
            runtime_candidate = None
        return self.create_plan(
            desired,
            {"operation": "capability-state-change", "capability_id": capability_id, "state": state, "replacement": replacement, "runtime_candidate": runtime_candidate},
            expiry_seconds,
        )

    def acquire_lock(self) -> int | None:
        self.runtime.mkdir(parents=True, exist_ok=True)
        try:
            return os.open(self.runtime / "apply.lock", os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            return None

    def release_lock(self, descriptor: int) -> None:
        os.close(descriptor)
        try:
            (self.runtime / "apply.lock").unlink()
        except FileNotFoundError:
            pass

    def restore_changes(self, changes: list[dict[str, Any]], use_before: bool) -> bool:
        success = True
        ordered = list(reversed(changes)) if use_before else sorted(changes, key=lambda item: item.get("path") == MANIFEST)
        for item in ordered:
            path = self.path(item["path"])
            content = decoded(item["before_base64"] if use_before else item["after_base64"])
            try:
                if content is None:
                    if path.exists() or path.is_symlink():
                        path.unlink()
                else:
                    atomic_bytes(path, content)
            except OSError:
                success = False
        return success

    def write_after_changes(self, changes: list[dict[str, Any]], fail_after: int = 0, crash_after: int = 0) -> None:
        ordered = sorted(changes, key=lambda item: item.get("path") == MANIFEST)
        for index, item in enumerate(ordered, start=1):
            path = self.path(item["path"])
            content = decoded(item.get("after_base64"))
            if content is None:
                if path.exists() or path.is_symlink():
                    path.unlink()
            else:
                atomic_bytes(path, content)
            if fail_after == index and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise RuntimeError(f"injected failure after write {index}")
            if crash_after == index and os.environ.get("AGENT_OS_TEST_MODE") == "1":
                raise KeyboardInterrupt(f"injected interruption after write {index}")

    def verify_changes(self, changes: list[dict[str, Any]], after: bool) -> bool:
        field = "after_sha256" if after else "before_sha256"
        for item in changes:
            content = self.read_bytes(item["path"])
            actual = sha256_bytes(content) if content is not None else None
            if actual != item.get(field):
                return False
        return True

    def apply(self, plan_id: str, confirm: bool, test_fail_after_write: bool = False, expected_operations: set[str] | None = None, test_crash_after_write: int = 0) -> dict[str, Any]:
        if not confirm:
            return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
        if not PLAN_ID.fullmatch(plan_id or ""):
            return {"ok": False, "reason_codes": ["PLAN_ID_INVALID"]}
        lock = self.acquire_lock()
        if lock is None:
            return {"ok": False, "reason_codes": ["TRANSACTION_BUSY"]}
        try:
            if self.journal.is_file():
                return {"ok": False, "reason_codes": ["RECOVERY_REQUIRED"]}
            plan_path = self.plans / f"{plan_id}.json"
            plan = load_json(plan_path, None)
            if not isinstance(plan, dict) or plan.get("plan_id") != plan_id:
                return {"ok": False, "reason_codes": ["PLAN_NOT_FOUND"]}
            if plan.get("status") != "pending-approval":
                return {"ok": False, "reason_codes": ["PLAN_NOT_PENDING"]}
            inputs = plan.get("input") if isinstance(plan.get("input"), dict) else {}
            if canonical_hash(inputs)[:24] != plan_id:
                return {"ok": False, "reason_codes": ["PLAN_INTEGRITY_FAILED"]}
            if expected_operations is not None and inputs.get("operation") not in expected_operations:
                return {"ok": False, "reason_codes": ["PLAN_OPERATION_MISMATCH"], "operation": inputs.get("operation")}
            if self.now() > parse_time(str(inputs.get("expires_at"))):
                return {"ok": False, "reason_codes": ["PLAN_EXPIRED"]}
            if self.git("rev-parse", "HEAD") != inputs.get("git_head"):
                return {"ok": False, "reason_codes": ["STALE_GIT_HEAD"]}
            if self.protected_digest() != inputs.get("protected_digest"):
                return {"ok": False, "reason_codes": ["PROTECTED_SCOPE_CHANGED"]}
            for relative, expected in (inputs.get("guard_hashes") or {}).items():
                if sha256_bytes(self.read_bytes(str(relative)) or b"") != expected:
                    return {"ok": False, "reason_codes": ["STALE_POLICY_OR_EVAL_HASH"], "path": relative}
            changes = inputs.get("changes") if isinstance(inputs.get("changes"), list) else []
            if not changes or not self.verify_changes(changes, after=False):
                return {"ok": False, "reason_codes": ["STALE_TARGET_HASH"]}
            expected_diff = "".join(
                self.diff_for(decoded(item.get("before_base64")), decoded(item.get("after_base64")), item["path"])
                for item in changes
            )
            if plan.get("exact_diff") != expected_diff:
                return {"ok": False, "reason_codes": ["PLAN_DISPLAY_DIFF_INVALID"]}
            transaction_id = canonical_hash({"plan": plan_id, "at": iso_time(self.now()), "nonce": os.urandom(16).hex()})[:24]
            receipt = {
                "schema_version": 1,
                "transaction_id": transaction_id,
                "plan_id": plan_id,
                "operation": inputs.get("operation"),
                "status": "applying",
                "git_head": inputs.get("git_head"),
                "protected_digest": inputs.get("protected_digest"),
                "changes": changes,
                "applied_at": iso_time(self.now()),
                "manifest_refresh_required": True,
                "commit_created": False,
                "push_performed": False,
                "candidate_id": inputs.get("candidate_id"),
                "capability_id": inputs.get("capability_id"),
                "runtime_candidate": inputs.get("runtime_candidate"),
            }
            journal = {
                "schema_version": 1,
                "plan_id": plan_id,
                "transaction_id": transaction_id,
                "git_head": inputs.get("git_head"),
                "protected_digest": inputs.get("protected_digest"),
                "changes": changes,
                "started_at": iso_time(self.now()),
            }
            journal["content_sha256"] = receipt_hash(journal)
            atomic_json(self.journal, journal)
            try:
                failure_boundary = int(test_fail_after_write) if test_fail_after_write else 0
                self.write_after_changes(changes, failure_boundary, test_crash_after_write)
                if (
                    not self.verify_changes(changes, after=True)
                    or self.protected_digest() != inputs.get("protected_digest")
                    or not self.verify_working_manifest()
                ):
                    raise RuntimeError("post-apply byte verification failed")
                runtime_candidate = inputs.get("runtime_candidate")
                runtime_decision = inputs.get("runtime_decision")
                if isinstance(runtime_candidate, dict):
                    self.persist_runtime_candidate(runtime_candidate)
                if isinstance(runtime_decision, dict):
                    self.persist_runtime_decision(runtime_decision)
                receipt["status"] = "applied"
                receipt["verification"] = "passed"
                receipt["content_sha256"] = receipt_hash(receipt)
                plan["status"] = "applied"
                plan["transaction_id"] = transaction_id
                atomic_json(self.receipts / f"{transaction_id}.json", receipt)
                atomic_json(plan_path, plan)
                self.journal.unlink(missing_ok=True)
                return {"ok": True, "receipt": receipt}
            except Exception as exc:
                restored = self.restore_changes(changes, use_before=True)
                runtime_candidate = deepcopy(inputs.get("runtime_candidate"))
                if isinstance(runtime_candidate, dict):
                    original_history = [
                        item for item in runtime_candidate.get("decision_history", [])
                        if item.get("state") not in {"active"}
                    ]
                    if not original_history or original_history[-1].get("state") != "integrating":
                        original_history.append({"state": "integrating", "at": iso_time(self.now()), "actor": "capability-lifecycle"})
                    original_history.append({"state": "failed", "at": iso_time(self.now()), "actor": "capability-lifecycle"})
                    runtime_candidate["decision_history"] = original_history
                    runtime_candidate["state"] = "failed"
                    try:
                        self.persist_runtime_candidate(runtime_candidate)
                    except OSError:
                        pass
                receipt["status"] = "rolled-back"
                receipt["verification"] = "failed"
                receipt["error"] = str(exc)
                receipt["rollback_verified"] = restored and self.verify_changes(changes, after=False) and self.protected_digest() == inputs.get("protected_digest")
                receipt["content_sha256"] = receipt_hash(receipt)
                plan["status"] = "failed"
                plan["transaction_id"] = transaction_id
                atomic_json(self.receipts / f"{transaction_id}.json", receipt)
                atomic_json(plan_path, plan)
                if receipt["rollback_verified"]:
                    self.journal.unlink(missing_ok=True)
                return {"ok": False, "reason_codes": ["APPLY_FAILED_ROLLED_BACK"], "receipt": receipt}
        finally:
            self.release_lock(lock)

    def recover(self, confirm: bool) -> dict[str, Any]:
        if not confirm:
            return {"ok": False, "reason_codes": ["WRITE_CONFIRMATION_REQUIRED"]}
        lock = self.acquire_lock()
        if lock is None:
            return {"ok": False, "reason_codes": ["TRANSACTION_BUSY"]}
        try:
            journal = load_json(self.journal, None)
            if not isinstance(journal, dict):
                return {"ok": False, "reason_codes": ["RECOVERY_JOURNAL_NOT_FOUND"]}
            if not receipt_valid(journal):
                return {"ok": False, "reason_codes": ["RECOVERY_JOURNAL_INVALID"]}
            changes = journal.get("changes") if isinstance(journal.get("changes"), list) else []
            restored = self.restore_changes(changes, use_before=True)
            verified = (
                restored
                and self.verify_changes(changes, after=False)
                and self.protected_digest() == journal.get("protected_digest")
            )
            receipt = {
                "schema_version": 1,
                "transaction_id": canonical_hash({"recovery_of": journal.get("transaction_id"), "at": iso_time(self.now())})[:24],
                "operation": "capability-crash-recovery",
                "status": "recovered" if verified else "recovery-failed",
                "recovery_of": journal.get("transaction_id"),
                "plan_id": journal.get("plan_id"),
                "recovered_at": iso_time(self.now()),
                "rollback_verified": verified,
                "commit_created": False,
                "push_performed": False,
            }
            receipt["content_sha256"] = receipt_hash(receipt)
            atomic_json(self.receipts / f"{receipt['transaction_id']}.json", receipt)
            if verified:
                self.journal.unlink(missing_ok=True)
            return {"ok": verified, "receipt": receipt, **({} if verified else {"reason_codes": ["RECOVERY_FAILED"]})}
        finally:
            self.release_lock(lock)

    def plan_rollback(self, transaction_id: str, expiry_seconds: int = 900) -> dict[str, Any]:
        receipt = load_json(self.receipts / f"{transaction_id}.json", None)
        if not isinstance(receipt, dict) or receipt.get("transaction_id") != transaction_id or receipt.get("status") != "applied" or not receipt_valid(receipt):
            return {"ok": False, "reason_codes": ["TRANSACTION_NOT_ROLLBACK_ELIGIBLE"]}
        changes = receipt.get("changes") if isinstance(receipt.get("changes"), list) else []
        if not self.verify_changes(changes, after=True):
            return {"ok": False, "reason_codes": ["ROLLBACK_TARGET_DIVERGED"]}
        desired = {
            item["path"]: decoded(item.get("before_base64"))
            for item in changes
            if item.get("path") not in {MANIFEST, CAPABILITY_DECISIONS, LIFECYCLE_LEDGER, ROUTING_CORPUS}
        }
        current_decisions = self.document(CAPABILITY_DECISIONS, {"schema_version": 1, "receipts": []})
        current_lifecycle = self.document(LIFECYCLE_LEDGER, {"schema_version": 1, "append_only": True, "receipts": []})
        current_corpus = self.document(ROUTING_CORPUS, {"schema_version": 1, "cases": []})
        runtime_candidate = deepcopy(receipt.get("runtime_candidate"))
        if isinstance(runtime_candidate, dict):
            runtime_candidate["state"] = "deprecated"
            runtime_candidate.setdefault("decision_history", []).append(
                {"state": "deprecated", "at": iso_time(self.now()), "actor": "capability-rollback"}
            )
        rollback_at = iso_time(self.now())
        previous_descriptor_bytes = desired.get(DESCRIPTORS)
        previous_descriptor_document = json.loads(previous_descriptor_bytes) if isinstance(previous_descriptor_bytes, bytes) else {"capabilities": []}
        previous_descriptor = next(
            (item for item in previous_descriptor_document.get("capabilities", []) if item.get("id") == receipt.get("capability_id")),
            {},
        )
        rollback_receipt = {
            "schema_version": 1,
            "id": f"lifecycle-{canonical_hash({'rollback_of': transaction_id, 'at': rollback_at})[:24]}",
            "candidate_id": receipt.get("candidate_id"),
            "capability_id": receipt.get("capability_id"),
            "action": "rollback",
            "state": previous_descriptor.get("lifecycle_state", "deprecated"),
            "integration_mode": previous_descriptor.get("integration_mode") or "native",
            "at": rollback_at,
            "decision_ref": previous_descriptor.get("decision_ref"),
            "source_snapshot_sha256": runtime_candidate.get("source", {}).get("snapshot_sha256") if isinstance(runtime_candidate, dict) else None,
            "eval_case_ids": previous_descriptor.get("eval", {}).get("case_ids", []),
            "rollback_of": transaction_id,
            "manifest_refresh_required": True,
            "commit_created": False,
            "push_performed": False,
        }
        rollback_receipt["content_sha256"] = receipt_hash(rollback_receipt)
        current_lifecycle.setdefault("receipts", []).append(rollback_receipt)
        desired[CAPABILITY_DECISIONS] = json_bytes(current_decisions)
        desired[LIFECYCLE_LEDGER] = json_bytes(current_lifecycle)
        desired[ROUTING_CORPUS] = json_bytes(current_corpus)
        desired[MANIFEST] = self.render_working_manifest(desired, rollback_at, f"rollback-{transaction_id}")
        return self.create_plan(
            desired,
            {
                "operation": "capability-rollback",
                "rollback_of": transaction_id,
                "candidate_id": receipt.get("candidate_id"),
                "capability_id": receipt.get("capability_id"),
                "runtime_candidate": runtime_candidate,
            },
            expiry_seconds,
            allow_dirty=True,
        )

def main() -> None:
    parser = argparse.ArgumentParser(description="Agent OS capability lifecycle transaction engine")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("plan-integration")
    plan.add_argument("--candidate", required=True)
    plan.add_argument("--assembly", required=True)
    apply = sub.add_parser("apply")
    apply.add_argument("--plan", required=True)
    apply.add_argument("--confirm", action="store_true")
    compare = sub.add_parser("compare-update")
    compare.add_argument("--capability", required=True)
    compare.add_argument("--candidate", required=True)
    rollback = sub.add_parser("plan-rollback")
    rollback.add_argument("--transaction", required=True)
    rollback.add_argument("--expiry-seconds", type=int, default=900)
    state = sub.add_parser("plan-state")
    state.add_argument("--capability", required=True)
    state.add_argument("--state", required=True)
    state.add_argument("--replacement")
    usage = sub.add_parser("record-usage")
    usage.add_argument("--capability", required=True)
    usage.add_argument("--task", required=True)
    usage.add_argument("--confidence", required=True)
    usage.add_argument("--evidence", action="append", default=[])
    usage.add_argument("--outcome", required=True)
    sub.add_parser("usage-review")
    sub.add_parser("queue")
    recover = sub.add_parser("recover")
    recover.add_argument("--confirm", action="store_true")
    args = parser.parse_args()
    service = CapabilityLifecycleService()
    try:
        if args.command == "plan-integration":
            result = service.plan_integration(load_json(Path(args.candidate).expanduser().resolve(), None), load_json(Path(args.assembly).expanduser().resolve(), None))
        elif args.command == "apply":
            result = service.apply(args.plan, args.confirm)
        elif args.command == "compare-update":
            result = service.compare_update(args.capability, load_json(Path(args.candidate).expanduser().resolve(), None))
        elif args.command == "plan-rollback":
            result = service.plan_rollback(args.transaction, args.expiry_seconds)
        elif args.command == "plan-state":
            result = service.plan_state_change(args.capability, args.state, args.replacement)
        elif args.command == "record-usage":
            result = service.record_usage(args.capability, args.task, args.confidence, args.evidence, args.outcome)
        elif args.command == "usage-review":
            result = service.usage_review()
        elif args.command == "queue":
            result = service.queue()
        elif args.command == "recover":
            result = service.recover(args.confirm)
        else:
            result = {"ok": False, "reason_codes": ["COMMAND_NOT_IMPLEMENTED"]}
    except Exception as exc:
        result = {"ok": False, "error": {"code": exc.__class__.__name__, "message": str(exc)}}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
