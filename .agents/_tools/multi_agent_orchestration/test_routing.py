#!/usr/bin/env python3
"""Focused canonical orchestration routing and workflow-boundary checks."""

from __future__ import annotations

from argparse import Namespace
import json
from pathlib import Path
import sys

TOOLS = Path(__file__).resolve().parents[1]
AGENT_ROOT = TOOLS.parent
if str(TOOLS) not in sys.path:
    sys.path.insert(0, str(TOOLS))

from agent_os_capabilities import validate_catalog
from agent_os_resolver import resolve

ROUTER = "_tools/agent_os_resolver.py"
SERVICE = "_tools/multi_agent_orchestration/service.py"


def routed(prompt: str) -> dict:
    return resolve(Namespace(prompt=prompt, files=[], errors=""))


def main() -> int:
    cases: list[tuple[str, bool]] = []
    capability = json.loads((AGENT_ROOT / "routing/capability-registry.json").read_text())
    workflow = json.loads((AGENT_ROOT / "routing/workflow-registry.json").read_text())
    cap_policy = capability["global_rules"]["orchestration_routing"]
    flow_policy = workflow["default_selection_policy"]["orchestration_routing"]
    cases.append(("C01-registry-policy-sync", cap_policy == flow_policy))
    cases.append(("C02-one-canonical-router", cap_policy["router"] == ROUTER and json.dumps(capability).count(ROUTER) == 1 and json.dumps(workflow).count(ROUTER) == 1))
    cases.append(("C03-one-canonical-service", cap_policy["service"] == SERVICE))
    cases.append(("C04-no-automatic-spawn", cap_policy["automatic_spawn"] is False and cap_policy["host_adapter"] == "witness-required"))

    plan = routed("create an orchestration plan for a finite task graph and worker lease")
    review = routed("perform an orchestration review of validation disposition")
    cases.append(("C05-orchestration-capability", plan["capability"]["id"] == "agent_os_maintenance" and plan["capability"]["confidence"] in {"medium", "high"}))
    cases.append(("C06-planner-workflow", plan["workflow"]["id"] == "planner" and plan["workflow"]["path"] == "workflows/planner.md"))
    cases.append(("C07-reviewer-workflow", review["workflow"]["id"] == "reviewer" and review["workflow"]["path"] == "workflows/reviewer.md"))
    cases.append(("C08-deterministic-routing", plan == routed("create an orchestration plan for a finite task graph and worker lease")))
    cases.append(("C09-no-capability-gap", plan["capability_gap"]["detected"] is False and review["capability_gap"]["detected"] is False))

    planner = (AGENT_ROOT / "workflows/planner.md").read_text(encoding="utf-8")
    reviewer = (AGENT_ROOT / "workflows/reviewer.md").read_text(encoding="utf-8")
    cases.append(("C10-workflows-bind-service", all(SERVICE in source for source in (planner, reviewer))))
    cases.append(("C11-planner-preserves-authority", "không cấp authority" in planner and "explicit confirmation ngoài payload" in planner and "không automatic spawn" in planner))
    cases.append(("C12-reviewer-preserves-aos16-boundary", "AOS-16 decision boundary" in reviewer and "`correlated`, không phải independent" in reviewer))
    cases.append(("C13-unsupported-host-fails-closed", "witnessed host contract" in planner and "thiếu witnessed host" in reviewer and "fail closed" in reviewer))
    cases.append(("C14-capability-catalog-valid", validate_catalog().get("ok") is True))

    manifest = json.loads((AGENT_ROOT / "_manifest/base-release-manifest.json").read_text())
    entries = {entry["path"] for entry in manifest["entries"]}
    cases.append(("C15-release-scope-present", all(path in entries for path in ("routing/capability-registry.json", "routing/workflow-registry.json", "workflows/planner.md", "workflows/reviewer.md", "_tools/multi_agent_orchestration/test_routing.py"))))
    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
