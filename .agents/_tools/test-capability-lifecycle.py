#!/usr/bin/env python3
"""Disposable-repository acceptance tests for the AOS-10 lifecycle engine."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path

from agent_os_capability_lifecycle import (
    CAPABILITY_DECISIONS,
    CANDIDATES,
    DESCRIPTORS,
    LIFECYCLE_LEDGER,
    MANIFEST,
    REGISTRY,
    RESEARCH_DECISIONS,
    ROUTING_CORPUS,
    VENDOR_LOCK,
    CapabilityLifecycleService,
    canonical_hash,
    json_bytes,
    receipt_valid,
    sha256_bytes,
)
from agent_os_research import normalized_receipt_hash

FULL_COMMIT = "0123456789abcdef0123456789abcdef01234567"
SECOND_COMMIT = "89abcdef0123456789abcdef0123456789abcdef"
NOW = datetime(2026, 7, 19, 8, 0, tzinfo=timezone.utc)


def git(root: Path, *arguments: str) -> str:
    result = subprocess.run(["git", *arguments], cwd=root, capture_output=True, text=True, timeout=10, check=False)
    if result.returncode != 0:
        raise RuntimeError(result.stderr)
    return result.stdout.strip()


def write_json(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def decision(receipt_id: str, capability_id: str) -> dict:
    value = {
        "id": receipt_id,
        "candidate_id": None,
        "capability_ids": [capability_id],
        "decided_at": "2026-07-19T00:00:00Z",
        "decision": "native",
        "evidence": ["fixture"],
        "rationale": "Keep the deterministic fixture fallback capability.",
        "constraints": ["test fixture only"],
        "supersedes": None,
    }
    value["content_sha256"] = normalized_receipt_hash(value)
    return value


def standard_descriptor() -> dict:
    return {
        "id": "standard_feature",
        "version": "1.0.0",
        "lifecycle_state": "active",
        "summary": "Provide a deterministic fallback for ordinary fixture work.",
        "when_to_use": ["No specialized fixture capability has strong evidence."],
        "not_for": ["A specialized task with an explicit capability trigger."],
        "integration_mode": "native",
        "source": {"kind": "local", "repository": None, "commit": None, "license": None, "provenance_ref": "fixture"},
        "risk": {"level": "low", "notes": "Fixture-only fallback."},
        "permissions": {"filesystem": "task-scoped", "shell": "none", "git": "none", "network": "none", "secrets": "none", "external_state": "none"},
        "dependencies": [],
        "conflicts": [],
        "token_profile": {"metadata_budget": "tiny", "activation_budget": "small"},
        "eval": {"status": "passing", "case_ids": ["router-v2-fallback"]},
        "decision_ref": "fixture-native",
    }


def fixture(parent: Path, name: str) -> tuple[Path, Path, CapabilityLifecycleService]:
    project = parent / name
    agent = project / ".agents"
    for relative in (
        "routing", "research", "vendor", "evals", "project", "skills/project-memory",
        "skills/project-local", "core/contracts", "_manifest", "_telemetry",
    ):
        (agent / relative).mkdir(parents=True, exist_ok=True)
    write_json(agent / REGISTRY, {
        "version": "9.1.0", "capabilities": {
            "standard_feature": {"mode": "STANDARD", "triggers": ["feature"], "load": [], "checks": ["focused tests"]}
        }, "vendor_skills": {},
    })
    write_json(agent / DESCRIPTORS, {"schema_version": 1, "agent_os_version": "9.1.0", "capabilities": [standard_descriptor()]})
    write_json(agent / CAPABILITY_DECISIONS, {"schema_version": 1, "receipts": [decision("fixture-native", "standard_feature")]})
    write_json(agent / LIFECYCLE_LEDGER, {"schema_version": 1, "append_only": True, "receipts": []})
    write_json(agent / CANDIDATES, {"schema_version": 1, "authority": "research-candidates-only", "candidates": []})
    write_json(agent / RESEARCH_DECISIONS, {"schema_version": 1, "append_only": True, "receipts": []})
    write_json(agent / VENDOR_LOCK, {"schema_version": 1, "generated_at": "2026-07-19T00:00:00Z", "packages": [], "research_sources": []})
    write_json(agent / ROUTING_CORPUS, {"schema_version": 1, "cases": []})
    write_json(agent / "evals/agent-os-evals.json", {"version": "9.1.0", "cases": [{"id": "router-v2-fallback", "type": "routing"}]})
    write_json(agent / "research/research-policy.json", {
        "license": {"vendor_allowlist": ["MIT", "Apache-2.0"]},
        "execution": {"upstream_code_allowed": False},
        "activation": {"human_approval_required": True},
    })
    write_json(agent / "routing/capability-policy.json", {"schema_version": 1, "activation": {"minimum_confidence": 55}})
    write_json(agent / "core/contracts/ownership-policy.json", {
        "schema_version": 1,
        "agent_os_version": "9.1.0",
        "release_owned_roots": ["_manifest", "_telemetry", "_tools", "core", "evals", "research", "routing", "skills", "vendor"],
        "application_owned_scopes": ["project/**", "skills/project-memory/**", "skills/project-local/**"],
        "runtime_scopes": ["_runtime/**", "_telemetry/*.jsonl", "**/__pycache__/**", "**/*.pyc"],
        "manifest_self": MANIFEST,
    })
    write_json(agent / "project/skill-config.json", {
        "schema_version": 1,
        "project_id": "fixture",
        "budgets": {"max_snapshot_bytes": 1048576},
    })
    (agent / "skills/project-memory/SKILL.md").write_text("protected project memory\n", encoding="utf-8")
    (agent / "skills/project-local/local.md").write_text("protected local capability\n", encoding="utf-8")
    (project / "application.txt").write_text("protected application source\n", encoding="utf-8")
    (project / ".gitignore").write_text(".agents/_runtime/\n.agents/_telemetry/*.jsonl\n**/__pycache__/\n", encoding="utf-8")
    git(project, "init", "-q")
    git(project, "config", "user.name", "Agent OS Test")
    git(project, "config", "user.email", "agent-os@example.invalid")
    service = CapabilityLifecycleService(agent, now=lambda: NOW)
    (agent / MANIFEST).write_bytes(service.render_working_manifest({}, "2026-07-19T00:00:00Z", "fixture"))
    git(project, "add", ".")
    git(project, "commit", "-qm", "fixture baseline")
    return project, agent, service


def candidate(candidate_id: str = "widget-helper", commit: str = FULL_COMMIT, license_name: str = "MIT", skill: str | None = None) -> tuple[dict, str]:
    content = skill or "---\nname: widget-helper\ndescription: Coordinate widget-specific release assembly safely.\n---\n\n# Widget Helper\n\nUse deterministic widget assembly.\n"
    files = [{"path": "SKILL.md", "type": "file", "bytes": len(content.encode()), "sha256": sha256_bytes(content.encode())}]
    snapshot = sha256_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    value = {
        "schema_version": 1,
        "id": candidate_id,
        "state": "recommended",
        "source": {
            "connector": "local", "repository": f"https://example.invalid/{candidate_id}",
            "commit": commit, "license": license_name, "snapshot_sha256": snapshot,
        },
        "discovered_at": "2026-07-19T00:00:00Z",
        "evidence": [{"kind": "frontmatter", "name": "widget-helper", "description": "Coordinate widget-specific release assembly safely."}],
        "inventory": {"file_count": 1, "total_bytes": len(content.encode()), "files": files},
        "gate_results": [
            {"gate": gate, "status": "pass", "reason_codes": []}
            for gate in ("provenance", "license", "structure", "executable-content", "prompt-integrity", "framework-conflict", "portfolio-overlap", "shadow-routing")
        ],
        "overlap": {"conflict": False},
        "shadow_eval": {"method": "static-shadow-routing-v1", "status": "passing"},
        "recommendation": "adapt-local-skill",
        "decision_history": [
            {"state": state, "at": "2026-07-19T00:00:00Z", "actor": "research-engine"}
            for state in ("discovered", "pinned", "evaluating", "recommended")
        ],
    }
    return value, content


def assembly(candidate_value: dict, content: str, version: str = "1.0.0") -> dict:
    capability_id = "widget-helper"
    return {
        "schema_version": 1,
        "candidate_id": candidate_value["id"],
        "capability_id": capability_id,
        "integration_mode": "adapt-local-skill",
        "files": [{"target": f"skills/{capability_id}/SKILL.md", "content": content}],
        "descriptor": {
            "version": version,
            "summary": "Coordinate widget-specific release assembly with deterministic safety checks.",
            "when_to_use": ["A task explicitly asks for widget assembly or widget release coordination."],
            "not_for": ["General features that do not involve widget assembly."],
            "risk": {"level": "low", "notes": "Instruction-only local adaptation."},
            "permissions": {"filesystem": "task-scoped", "shell": "none", "git": "none", "network": "none", "secrets": "none", "external_state": "none"},
            "dependencies": [f"skills/{capability_id}/SKILL.md"],
            "conflicts": [],
            "token_profile": {"metadata_budget": "tiny", "activation_budget": "small"},
        },
        "route": {
            "mode": "STANDARD", "triggers": ["widget assembly", "widget release"],
            "load": [f"skills/{capability_id}/SKILL.md"], "checks": ["widget contract", "focused tests"],
        },
        "routing": {
            "positive": ["Coordinate this widget assembly and widget release."],
            "negative": ["Prepare vegetable soup for dinner."],
        },
        "rationale": "Adapt the small instruction workflow locally because the approved candidate passed every static and shadow gate.",
    }


def vendor_candidate() -> tuple[dict, str, str]:
    skill = "---\nname: vendor-widget\ndescription: Review vendor widget contracts with bounded instructions.\n---\n\n# Vendor Widget\n"
    license_text = "MIT License\n\nPermission is hereby granted for fixture use.\n"
    files = [
        {"path": "LICENSE", "type": "file", "bytes": len(license_text.encode()), "sha256": sha256_bytes(license_text.encode())},
        {"path": "SKILL.md", "type": "file", "bytes": len(skill.encode()), "sha256": sha256_bytes(skill.encode())},
    ]
    snapshot = sha256_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    value, _ = candidate("vendor-widget")
    value["source"].update({"repository": "https://example.invalid/vendor-widget", "snapshot_sha256": snapshot})
    value["inventory"] = {"file_count": 2, "total_bytes": len(skill.encode()) + len(license_text.encode()), "files": files}
    value["recommendation"] = "vendor-pin"
    return value, skill, license_text


def vendor_assembly(candidate_value: dict, skill: str, license_text: str) -> dict:
    return {
        "schema_version": 1,
        "candidate_id": candidate_value["id"],
        "capability_id": "vendor-widget",
        "integration_mode": "vendor-pin",
        "files": [
            {"source_path": "LICENSE", "target": "vendor/vendor-widget/LICENSE", "content": license_text},
            {"source_path": "SKILL.md", "target": "vendor/vendor-widget/SKILL.md", "content": skill},
        ],
        "descriptor": {
            "version": "1.0.0",
            "summary": "Review vendor widget contracts with a pinned instruction-only workflow.",
            "when_to_use": ["A task explicitly requests a vendor widget contract review."],
            "not_for": ["Unrelated feature implementation or general architecture work."],
            "risk": {"level": "low", "notes": "Pinned instruction-only content."},
            "permissions": {"filesystem": "read-only", "shell": "none", "git": "none", "network": "none", "secrets": "none", "external_state": "none"},
            "dependencies": [],
            "conflicts": [],
            "token_profile": {"metadata_budget": "tiny", "activation_budget": "small"},
        },
        "route": {
            "path": "vendor/vendor-widget", "group": "engineering", "role": "primary",
            "high_triggers": ["vendor widget review"],
        },
        "routing": {
            "positive": ["Perform a vendor widget review for this contract."],
            "negative": ["Write a bedtime story about a fox."],
        },
        "rationale": "Vendor the small MIT instruction set byte-for-byte because provenance, license, safety, and shadow routing all pass.",
        "excluded_upstream_components": ["scripts", "hooks"],
    }


def reason(result: dict, code: str) -> bool:
    return code in result.get("reason_codes", [])


def snapshot(agent: Path) -> dict[str, bytes]:
    return {
        "memory": (agent / "skills/project-memory/SKILL.md").read_bytes(),
        "local": (agent / "skills/project-local/local.md").read_bytes(),
        "application": (agent.parent / "application.txt").read_bytes(),
    }


def main() -> None:
    results: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="agent-os-capability-lifecycle-") as temporary:
        base = Path(temporary)

        project, agent, service = fixture(base, "success")
        candidate_value, content = candidate()
        protected_before = snapshot(agent)
        tracked_before = git(project, "status", "--porcelain")
        head_before = git(project, "rev-parse", "HEAD")
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append({"id": "plan-is-read-only", "passed": bool(planned.get("ok") and tracked_before == git(project, "status", "--porcelain") and head_before == git(project, "rev-parse", "HEAD"))})
        rejected = service.apply(planned["plan"]["plan_id"], False)
        results.append({"id": "confirmation-required", "passed": reason(rejected, "WRITE_CONFIRMATION_REQUIRED")})
        applied = service.apply(planned["plan"]["plan_id"], True)
        descriptor_document = json.loads((agent / DESCRIPTORS).read_text())
        descriptor = next(item for item in descriptor_document["capabilities"] if item["id"] == "widget-helper")
        active_candidate = next(item for item in service.runtime_candidate_records() if item["id"] == "widget-helper")
        lifecycle = json.loads((agent / LIFECYCLE_LEDGER).read_text())["receipts"][-1]
        manifest = json.loads((agent / MANIFEST).read_text())
        results.append({
            "id": "one-approval-active-working-baseline",
            "passed": bool(
                applied.get("ok") and descriptor["lifecycle_state"] == "active"
                and active_candidate["state"] == "active" and receipt_valid(lifecycle)
                and manifest["provenance"]["status"] == "working-baseline"
                and manifest["provenance"]["source_commit"] is None
                and snapshot(agent) == protected_before
                and git(project, "rev-parse", "HEAD") == head_before
                and applied["receipt"]["commit_created"] is False
                and applied["receipt"]["push_performed"] is False
            ),
        })
        replay = service.apply(planned["plan"]["plan_id"], True)
        results.append({"id": "plan-replay-rejected", "passed": reason(replay, "PLAN_NOT_PENDING")})

        rollback_plan = service.plan_rollback(applied["receipt"]["transaction_id"])
        rolled_back = service.apply(rollback_plan.get("plan", {}).get("plan_id", ""), True)
        rolled_descriptors = json.loads((agent / DESCRIPTORS).read_text())["capabilities"]
        rolled_candidate = next(item for item in service.runtime_candidate_records() if item["id"] == "widget-helper")
        retained_decisions = json.loads((agent / CAPABILITY_DECISIONS).read_text())["receipts"]
        rollback_history = json.loads((agent / LIFECYCLE_LEDGER).read_text())["receipts"]
        results.append({"id": "explicit-rollback-restores-functional-state", "passed": bool(rollback_plan.get("ok") and rolled_back.get("ok") and all(item["id"] != "widget-helper" for item in rolled_descriptors) and not (agent / "skills/widget-helper/SKILL.md").exists() and rolled_candidate["state"] == "deprecated" and any(item.get("candidate_id") == "widget-helper" for item in retained_decisions) and rollback_history[-1]["action"] == "rollback" and snapshot(agent) == protected_before)})

        project, agent, service = fixture(base, "dirty")
        candidate_value, content = candidate()
        (project / "dirty.txt").write_text("dirty\n", encoding="utf-8")
        blocked = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append({"id": "dirty-git-blocked", "passed": reason(blocked, "DIRTY_GIT")})

        project, agent, service = fixture(base, "concurrent-lock")
        candidate_value, content = candidate()
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        lock = service.acquire_lock()
        blocked = service.apply(planned["plan"]["plan_id"], True)
        service.release_lock(lock)
        results.append({"id": "concurrent-apply-lock", "passed": reason(blocked, "TRANSACTION_BUSY") and not (agent / "skills/widget-helper/SKILL.md").exists()})

        project, agent, service = fixture(base, "expired-plan")
        clock = [NOW]
        service = CapabilityLifecycleService(agent, now=lambda: clock[0])
        candidate_value, content = candidate()
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content), expiry_seconds=60)
        clock[0] += timedelta(seconds=61)
        blocked = service.apply(planned["plan"]["plan_id"], True)
        results.append({"id": "expired-plan-blocked", "passed": reason(blocked, "PLAN_EXPIRED")})

        project, agent, service = fixture(base, "stale-head")
        candidate_value, content = candidate()
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        (project / "application.txt").write_text("new committed application\n", encoding="utf-8")
        git(project, "add", "application.txt")
        git(project, "commit", "-qm", "move head")
        blocked = service.apply(planned["plan"]["plan_id"], True)
        results.append({"id": "stale-head-blocked", "passed": reason(blocked, "STALE_GIT_HEAD")})

        project, agent, service = fixture(base, "stale-policy")
        candidate_value, content = candidate()
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        policy = json.loads((agent / "routing/capability-policy.json").read_text())
        policy["activation"]["minimum_confidence"] = 60
        write_json(agent / "routing/capability-policy.json", policy)
        blocked = service.apply(planned["plan"]["plan_id"], True)
        results.append({"id": "stale-policy-blocked", "passed": reason(blocked, "STALE_POLICY_OR_EVAL_HASH")})

        project, agent, service = fixture(base, "tampered-plan")
        candidate_value, content = candidate()
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        plan_path = service.plans / f"{planned['plan']['plan_id']}.json"
        tampered = json.loads(plan_path.read_text())
        tampered["input"]["capability_id"] = "tampered"
        write_json(plan_path, tampered)
        blocked = service.apply(planned["plan"]["plan_id"], True)
        results.append({"id": "tampered-plan-blocked", "passed": reason(blocked, "PLAN_INTEGRITY_FAILED")})

        project, agent, service = fixture(base, "failure-count")
        candidate_value, content = candidate()
        count_plan = service.plan_integration(candidate_value, assembly(candidate_value, content))
        write_count = len(count_plan["plan"]["input"]["changes"])
        boundary_results = []
        last_service = None
        for boundary in range(1, write_count + 1):
            project, agent, service = fixture(base, f"injected-failure-{boundary}")
            candidate_value, content = candidate()
            before = {path: (agent / path).read_bytes() for path in (REGISTRY, DESCRIPTORS, CAPABILITY_DECISIONS, CANDIDATES, MANIFEST)}
            protected_before = snapshot(agent)
            planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
            os.environ["AGENT_OS_TEST_MODE"] = "1"
            failed = service.apply(planned["plan"]["plan_id"], True, test_fail_after_write=boundary)
            os.environ.pop("AGENT_OS_TEST_MODE", None)
            after = {path: (agent / path).read_bytes() for path in before}
            boundary_results.append(bool(reason(failed, "APPLY_FAILED_ROLLED_BACK") and before == after and protected_before == snapshot(agent) and failed["receipt"]["rollback_verified"] is True))
            last_service = service
        results.append({"id": "failure-after-every-write-rolls-back-byte-for-byte", "passed": all(boundary_results) and len(boundary_results) == write_count})
        failed_candidate = next(item for item in last_service.runtime_candidate_records() if item["id"] == "widget-helper")
        results.append({"id": "failed-candidate-survives-release-rollback-in-runtime", "passed": failed_candidate["state"] == "failed" and failed_candidate["decision_history"][-1]["state"] == "failed"})

        project, agent, service = fixture(base, "crash-recovery")
        candidate_value, content = candidate()
        before = {path: (agent / path).read_bytes() for path in (REGISTRY, DESCRIPTORS, CAPABILITY_DECISIONS, CANDIDATES, MANIFEST)}
        protected_before = snapshot(agent)
        planned = service.plan_integration(candidate_value, assembly(candidate_value, content))
        os.environ["AGENT_OS_TEST_MODE"] = "1"
        interrupted = False
        try:
            service.apply(planned["plan"]["plan_id"], True, test_crash_after_write=3)
        except KeyboardInterrupt:
            interrupted = True
        os.environ.pop("AGENT_OS_TEST_MODE", None)
        second_apply = service.apply(planned["plan"]["plan_id"], True)
        confirmation = service.recover(False)
        recovered = service.recover(True)
        after = {path: (agent / path).read_bytes() for path in before}
        results.append({"id": "interrupted-transaction-recovery", "passed": bool(interrupted and reason(second_apply, "RECOVERY_REQUIRED") and reason(confirmation, "WRITE_CONFIRMATION_REQUIRED") and recovered.get("ok") and before == after and protected_before == snapshot(agent) and service.queue()["recovery_required"] is False)})

        project, agent, service = fixture(base, "unsafe-candidate")
        candidate_value, content = candidate()
        candidate_value["gate_results"][0]["status"] = "block"
        candidate_value["gate_results"][0]["reason_codes"] = ["FULL_COMMIT_REQUIRED"]
        blocked = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append({"id": "blocking-gate-cannot-activate", "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED")})

        project, agent, service = fixture(base, "snapshot-tamper")
        candidate_value, content = candidate()
        candidate_value["source"]["snapshot_sha256"] = "0" * 64
        blocked = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append({"id": "snapshot-tamper-blocked", "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED")})

        project, agent, service = fixture(base, "path-traversal")
        candidate_value, content = candidate()
        traversal = assembly(candidate_value, content)
        traversal["files"][0]["target"] = "skills/widget-helper/../../project/skill-config.json"
        blocked = service.plan_integration(candidate_value, traversal)
        results.append({"id": "path-traversal-blocked", "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED")})

        project, agent, service = fixture(base, "vendor-pin")
        vendor_value, vendor_skill, vendor_license = vendor_candidate()
        vendor_plan = service.plan_integration(vendor_value, vendor_assembly(vendor_value, vendor_skill, vendor_license))
        vendor_apply = service.apply(vendor_plan.get("plan", {}).get("plan_id", ""), True)
        vendor_lock = json.loads((agent / VENDOR_LOCK).read_text())
        package = next(item for item in vendor_lock["packages"] if item["id"] == "vendor-widget")
        results.append({"id": "vendor-pin-is-byte-exact-and-locked", "passed": bool(vendor_plan.get("ok") and vendor_apply.get("ok") and (agent / "vendor/vendor-widget/SKILL.md").read_text() == vendor_skill and package["commit"] == FULL_COMMIT and package["files"]["vendor/vendor-widget/SKILL.md"] == sha256_bytes(vendor_skill.encode()))})

        project, agent, service = fixture(base, "vendor-byte-drift")
        vendor_value, vendor_skill, vendor_license = vendor_candidate()
        drifted = vendor_assembly(vendor_value, vendor_skill + "tampered\n", vendor_license)
        blocked = service.plan_integration(vendor_value, drifted)
        results.append({"id": "vendor-byte-drift-blocked", "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED")})

        project, agent, service = fixture(base, "principles-only")
        principles_candidate, upstream_content = candidate("competing-framework")
        principles_candidate["recommendation"] = "adapt-local-principles"
        framework_gate = next(item for item in principles_candidate["gate_results"] if item["gate"] == "framework-conflict")
        framework_gate["status"] = "block"
        framework_gate["reason_codes"] = ["COMPETING_BOOT_ROUTER_OR_MEMORY"]
        local_content = "---\nname: widget-helper\ndescription: Apply locally derived widget review principles safely.\n---\n\n# Local Principles\n\nVerify outcomes before completion.\n"
        proposal = assembly(principles_candidate, local_content)
        proposal["integration_mode"] = "adapt-local-principles"
        proposal["derived_principles"] = ["Verify observable outcomes before making a completion claim."]
        principle_plan = service.plan_integration(principles_candidate, proposal)
        principle_apply = service.apply(principle_plan.get("plan", {}).get("plan_id", ""), True)
        local_bytes = (agent / "skills/widget-helper/SKILL.md").read_text()
        results.append({"id": "competing-framework-is-principles-only", "passed": bool(principle_plan.get("ok") and principle_apply.get("ok") and local_bytes == local_content and local_bytes != upstream_content and not (agent / "vendor/competing-framework").exists())})

        project, agent, service = fixture(base, "usage")
        usage = service.record_usage(
            "standard_feature",
            "secret raw task prompt",
            "high",
            ["trigger:feature", "token=secret-evidence-marker"],
            "failed",
        )
        for _ in range(2):
            service.record_usage("standard_feature", "another task", "high", ["trigger:feature"], "declined")
        review = service.usage_review()
        raw_log = service.telemetry.read_text()
        summary = next(item for item in review["summary"] if item["capability_id"] == "standard_feature")
        results.append(
            {
                "id": "usage-is-redacted-and-reviewable",
                "passed": bool(
                    usage.get("ok")
                    and "secret raw task prompt" not in raw_log
                    and "trigger:feature" not in raw_log
                    and "token=secret-evidence-marker" not in raw_log
                    and usage["raw_prompt_stored"] is False
                    and usage["raw_evidence_stored"] is False
                    and usage["receipt"].get("schema_version") == 2
                    and "evidence" not in usage["receipt"]
                    and len(usage["receipt"].get("evidence_hashes", [])) == 2
                    and summary["review_recommended"] is True
                ),
            }
        )

        project, agent, service = fixture(base, "state-change")
        planned = service.plan_state_change("standard_feature", "deprecated")
        applied = service.apply(planned.get("plan", {}).get("plan_id", ""), True)
        descriptor = json.loads((agent / DESCRIPTORS).read_text())["capabilities"][0]
        results.append({"id": "deprecation-preserves-card-and-excludes-auto-state", "passed": bool(planned.get("ok") and applied.get("ok") and descriptor["id"] == "standard_feature" and descriptor["lifecycle_state"] == "deprecated")})

        project, agent, service = fixture(base, "update")
        candidate_v1, content_v1 = candidate("widget-helper-v1")
        plan_v1 = service.plan_integration(candidate_v1, assembly(candidate_v1, content_v1))
        applied_v1 = service.apply(plan_v1["plan"]["plan_id"], True)
        git(project, "add", ".agents")
        git(project, "commit", "-qm", "activate v1 fixture")
        content_v2 = content_v1 + "\nUse the second pinned revision.\n"
        candidate_v2, _ = candidate("widget-helper-v2", SECOND_COMMIT, skill=content_v2)
        comparison = service.compare_update("widget-helper", candidate_v2)
        proposal_v2 = assembly(candidate_v2, content_v2, version="2.0.0")
        plan_v2 = service.plan_integration(candidate_v2, proposal_v2)
        applied_v2 = service.apply(plan_v2.get("plan", {}).get("plan_id", ""), True)
        descriptors = json.loads((agent / DESCRIPTORS).read_text())["capabilities"]
        descriptor = next(item for item in descriptors if item["id"] == "widget-helper")
        decisions = json.loads((agent / CAPABILITY_DECISIONS).read_text())["receipts"]
        results.append({"id": "passing-update-supersedes-old-decision", "passed": bool(applied_v1.get("ok") and comparison.get("eligible_for_plan") is True and comparison.get("old_pin_remains_active_until_apply") is True and plan_v2.get("ok") and applied_v2.get("ok") and descriptor["version"] == "2.0.0" and decisions[-1]["supersedes"] == decisions[-2]["id"])})

    passed = sum(1 for item in results if item.get("passed"))
    output = {"ok": passed == len(results), "passed": passed, "total": len(results), "results": results}
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
