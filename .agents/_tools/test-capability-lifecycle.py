#!/usr/bin/env python3
"""Disposable-repository acceptance tests for the AOS-10 lifecycle engine."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from agent_os_capability_lifecycle import (
    CAPABILITY_DECISIONS,
    DESCRIPTORS,
    VENDOR_LOCK,
    sha256_bytes,
)
from capability_lifecycle.test_support import (
    FULL_COMMIT,
    assembly,
    candidate,
    fixture,
    git,
    reason,
)

SECOND_COMMIT = "89abcdef0123456789abcdef0123456789abcdef"


def vendor_candidate() -> tuple[dict, str, str]:
    skill = "---\nname: vendor-widget\ndescription: Review vendor widget contracts with bounded instructions.\n---\n\n# Vendor Widget\n"
    license_text = "MIT License\n\nPermission is hereby granted for fixture use.\n"
    files = [
        {
            "path": "LICENSE",
            "type": "file",
            "bytes": len(license_text.encode()),
            "sha256": sha256_bytes(license_text.encode()),
        },
        {
            "path": "SKILL.md",
            "type": "file",
            "bytes": len(skill.encode()),
            "sha256": sha256_bytes(skill.encode()),
        },
    ]
    snapshot = sha256_bytes(json.dumps(files, sort_keys=True, separators=(",", ":")).encode())
    value, _ = candidate("vendor-widget")
    value["source"].update(
        {
            "repository": "https://example.invalid/vendor-widget",
            "snapshot_sha256": snapshot,
        }
    )
    value["inventory"] = {
        "file_count": 2,
        "total_bytes": len(skill.encode()) + len(license_text.encode()),
        "files": files,
    }
    value["recommendation"] = "vendor-pin"
    return value, skill, license_text


def vendor_assembly(candidate_value: dict, skill: str, license_text: str) -> dict:
    return {
        "schema_version": 1,
        "candidate_id": candidate_value["id"],
        "capability_id": "vendor-widget",
        "integration_mode": "vendor-pin",
        "files": [
            {
                "source_path": "LICENSE",
                "target": "vendor/vendor-widget/LICENSE",
                "content": license_text,
            },
            {
                "source_path": "SKILL.md",
                "target": "vendor/vendor-widget/SKILL.md",
                "content": skill,
            },
        ],
        "descriptor": {
            "version": "1.0.0",
            "summary": "Review vendor widget contracts with a pinned instruction-only workflow.",
            "when_to_use": ["A task explicitly requests a vendor widget contract review."],
            "not_for": ["Unrelated feature implementation or general architecture work."],
            "risk": {"level": "low", "notes": "Pinned instruction-only content."},
            "permissions": {
                "filesystem": "read-only",
                "shell": "none",
                "git": "none",
                "network": "none",
                "secrets": "none",
                "external_state": "none",
            },
            "dependencies": [],
            "conflicts": [],
            "token_profile": {"metadata_budget": "tiny", "activation_budget": "small"},
        },
        "route": {
            "path": "vendor/vendor-widget",
            "group": "engineering",
            "role": "primary",
            "high_triggers": ["vendor widget review"],
        },
        "routing": {
            "positive": ["Perform a vendor widget review for this contract."],
            "negative": ["Write a bedtime story about a fox."],
        },
        "rationale": "Vendor the small MIT instruction set byte-for-byte because provenance, license, safety, and shadow routing all pass.",
        "excluded_upstream_components": ["scripts", "hooks"],
    }


def main() -> None:
    results: list[dict] = []
    with tempfile.TemporaryDirectory(prefix="agent-os-capability-lifecycle-") as temporary:
        base = Path(temporary)

        project, agent, service = fixture(base, "unsafe-candidate")
        candidate_value, content = candidate()
        candidate_value["gate_results"][0]["status"] = "block"
        candidate_value["gate_results"][0]["reason_codes"] = ["FULL_COMMIT_REQUIRED"]
        blocked = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append(
            {
                "id": "blocking-gate-cannot-activate",
                "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED"),
            }
        )

        project, agent, service = fixture(base, "snapshot-tamper")
        candidate_value, content = candidate()
        candidate_value["source"]["snapshot_sha256"] = "0" * 64
        blocked = service.plan_integration(candidate_value, assembly(candidate_value, content))
        results.append(
            {
                "id": "snapshot-tamper-blocked",
                "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED"),
            }
        )

        project, agent, service = fixture(base, "path-traversal")
        candidate_value, content = candidate()
        traversal = assembly(candidate_value, content)
        traversal["files"][0]["target"] = "skills/widget-helper/../../project/skill-config.json"
        blocked = service.plan_integration(candidate_value, traversal)
        results.append(
            {
                "id": "path-traversal-blocked",
                "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED"),
            }
        )

        project, agent, service = fixture(base, "vendor-pin")
        vendor_value, vendor_skill, vendor_license = vendor_candidate()
        vendor_plan = service.plan_integration(vendor_value, vendor_assembly(vendor_value, vendor_skill, vendor_license))
        vendor_apply = service.apply(vendor_plan.get("plan", {}).get("plan_id", ""), True)
        vendor_lock = json.loads((agent / VENDOR_LOCK).read_text())
        package = next(item for item in vendor_lock["packages"] if item["id"] == "vendor-widget")
        results.append(
            {
                "id": "vendor-pin-is-byte-exact-and-locked",
                "passed": bool(vendor_plan.get("ok") and vendor_apply.get("ok") and (agent / "vendor/vendor-widget/SKILL.md").read_text() == vendor_skill and package["commit"] == FULL_COMMIT and package["files"]["vendor/vendor-widget/SKILL.md"] == sha256_bytes(vendor_skill.encode())),
            }
        )

        project, agent, service = fixture(base, "vendor-byte-drift")
        vendor_value, vendor_skill, vendor_license = vendor_candidate()
        drifted = vendor_assembly(vendor_value, vendor_skill + "tampered\n", vendor_license)
        blocked = service.plan_integration(vendor_value, drifted)
        results.append(
            {
                "id": "vendor-byte-drift-blocked",
                "passed": reason(blocked, "INTEGRATION_VALIDATION_FAILED"),
            }
        )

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
        results.append(
            {
                "id": "competing-framework-is-principles-only",
                "passed": bool(principle_plan.get("ok") and principle_apply.get("ok") and local_bytes == local_content and local_bytes != upstream_content and not (agent / "vendor/competing-framework").exists()),
            }
        )

        project, agent, service = fixture(base, "usage")
        usage = service.record_usage(
            "standard_feature",
            "secret raw task prompt",
            "high",
            ["trigger:feature", "token=secret-evidence-marker"],
            "failed",
        )
        for _ in range(2):
            service.record_usage(
                "standard_feature",
                "another task",
                "high",
                ["trigger:feature"],
                "declined",
            )
        review = service.usage_review()
        raw_log = service.telemetry.read_text()
        summary = next(item for item in review["summary"] if item["capability_id"] == "standard_feature")
        results.append(
            {
                "id": "usage-is-redacted-and-reviewable",
                "passed": bool(usage.get("ok") and "secret raw task prompt" not in raw_log and "trigger:feature" not in raw_log and "token=secret-evidence-marker" not in raw_log and usage["raw_prompt_stored"] is False and usage["raw_evidence_stored"] is False and usage["receipt"].get("schema_version") == 2 and "evidence" not in usage["receipt"] and len(usage["receipt"].get("evidence_hashes", [])) == 2 and summary["review_recommended"] is True),
            }
        )

        project, agent, service = fixture(base, "state-change")
        planned = service.plan_state_change("standard_feature", "deprecated")
        applied = service.apply(planned.get("plan", {}).get("plan_id", ""), True)
        descriptor = json.loads((agent / DESCRIPTORS).read_text())["capabilities"][0]
        results.append(
            {
                "id": "deprecation-preserves-card-and-excludes-auto-state",
                "passed": bool(planned.get("ok") and applied.get("ok") and descriptor["id"] == "standard_feature" and descriptor["lifecycle_state"] == "deprecated"),
            }
        )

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
        results.append(
            {
                "id": "passing-update-supersedes-old-decision",
                "passed": bool(applied_v1.get("ok") and comparison.get("eligible_for_plan") is True and comparison.get("old_pin_remains_active_until_apply") is True and plan_v2.get("ok") and applied_v2.get("ok") and descriptor["version"] == "2.0.0" and decisions[-1]["supersedes"] == decisions[-2]["id"]),
            }
        )

    passed = sum(1 for item in results if item.get("passed"))
    output = {
        "ok": passed == len(results),
        "passed": passed,
        "total": len(results),
        "results": results,
    }
    print(json.dumps(output, ensure_ascii=False, indent=2))
    raise SystemExit(0 if output["ok"] else 2)


if __name__ == "__main__":
    main()
