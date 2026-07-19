#!/usr/bin/env python3
"""
Agent OS Resolver — Agent OS V9.1.0

Resolves internal workflows and capabilities from a task prompt using the
authoritative routing registries. This is a deterministic helper for wrappers,
evals, and IDE integrations; it is not a replacement for agent judgment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW_REGISTRY = ROOT / "routing" / "workflow-registry.json"
CAPABILITY_REGISTRY = ROOT / "routing" / "capability-registry.json"
MODE_RANK = {"FAST": 1, "STANDARD": 2, "DEEP": 3}


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def normalize_text(parts: list[str]) -> str:
    return " ".join(part for part in parts if part).lower()


def prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode("utf-8")).hexdigest()


def score_triggers(text: str, triggers: list[str]) -> tuple[int, list[str]]:
    matched = []
    for trigger in triggers:
        if trigger and trigger.lower() in text:
            matched.append(trigger)
    if not matched:
        return 0, []
    score = min(100, 55 + (len(matched) * 15))
    return score, matched


def select_best(candidates: list[dict], fallback: dict) -> dict:
    ranked = sorted(
        candidates,
        key=lambda item: (
            item.get("score", 0),
            MODE_RANK.get(item.get("mode", "STANDARD"), 2),
            item.get("id", ""),
        ),
        reverse=True,
    )
    if ranked and ranked[0].get("score", 0) > 0:
        return ranked[0]
    return fallback


def resolve_workflow(text: str, registry: dict) -> dict:
    candidates = []
    for workflow_id, workflow in (registry.get("workflows") or {}).items():
        score, matched = score_triggers(text, workflow.get("triggers", []))
        candidates.append({
            "id": workflow_id,
            "type": "workflow",
            "path": workflow.get("path", ""),
            "mode": workflow.get("mode", "STANDARD"),
            "score": score,
            "matched_triggers": matched,
        })

    fallback_id = "planner"
    if any(word in text for word in ["implement", "execute", "apply changes"]):
        fallback_id = "executor"
    if any(word in text for word in ["review", "audit"]):
        fallback_id = "reviewer"
    if any(word in text for word in ["bug", "error", "debug", "regression"]):
        fallback_id = "debugging"

    fallback_entry = (registry.get("workflows") or {}).get(fallback_id, {})
    fallback = {
        "id": fallback_id,
        "type": "workflow",
        "path": fallback_entry.get("path", ""),
        "mode": fallback_entry.get("mode", "STANDARD"),
        "score": 40,
        "matched_triggers": [],
        "fallback": True,
    }
    return select_best(candidates, fallback)


def resolve_capability(text: str, registry: dict) -> dict:
    candidates = []
    for cap_id, cap in (registry.get("capabilities") or {}).items():
        score, matched = score_triggers(text, cap.get("triggers", []))
        candidates.append({
            "id": cap_id,
            "type": "capability",
            "path": "",
            "load": cap.get("load", []),
            "mode": cap.get("mode", "STANDARD"),
            "score": score,
            "matched_triggers": matched,
        })

    for skill_id, skill in (registry.get("vendor_skills") or {}).items():
        if skill.get("role") == "disabled":
            continue
        score, matched = score_triggers(text, skill.get("high_triggers", []))
        candidates.append({
            "id": skill_id,
            "type": "vendor_skill",
            "path": skill.get("path", ""),
            "group": skill.get("group", ""),
            "role": skill.get("role", ""),
            "mode": "STANDARD",
            "score": score,
            "matched_triggers": matched,
        })

    fallback = {
        "id": "standard_feature",
        "type": "capability",
        "path": "",
        "load": (registry.get("capabilities") or {}).get("standard_feature", {}).get("load", []),
        "mode": "STANDARD",
        "score": 35,
        "matched_triggers": [],
        "fallback": True,
    }
    return select_best(candidates, fallback)


def dominant_mode(workflow: dict, capability: dict) -> str:
    workflow_mode = workflow.get("mode", "STANDARD")
    capability_mode = capability.get("mode", "STANDARD")
    return max([workflow_mode, capability_mode], key=lambda mode: MODE_RANK.get(mode, 2))


def resolve(args) -> dict:
    workflow_registry = load_json(WORKFLOW_REGISTRY, {})
    capability_registry = load_json(CAPABILITY_REGISTRY, {})
    text = normalize_text([args.prompt, " ".join(args.files or []), args.errors or ""])

    workflow = resolve_workflow(text, workflow_registry)
    capability = resolve_capability(text, capability_registry)

    warnings = []
    if workflow.get("fallback"):
        warnings.append("workflow_resolved_by_fallback")
    if capability.get("fallback"):
        warnings.append("capability_resolved_by_fallback")

    return {
        "ok": True,
        "version": capability_registry.get("version", "unknown"),
        "prompt_sha256": prompt_hash(args.prompt),
        "mode": dominant_mode(workflow, capability),
        "workflow": workflow,
        "capability": capability,
        "warnings": warnings,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve Agent OS workflow and capability routing")
    sub = parser.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("resolve")
    r.add_argument("--prompt", required=True)
    r.add_argument("--files", nargs="*", default=[])
    r.add_argument("--errors", default="")

    args = parser.parse_args()
    try:
        if args.cmd == "resolve":
            result = resolve(args)
        else:
            result = {"ok": False, "error": {"code": "INVALID_ARGUMENT", "message": "Unknown command.", "details": {}}}
    except Exception as exc:
        result = {"ok": False, "error": {"code": exc.__class__.__name__, "message": str(exc), "details": {}}}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit(2)

    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result.get("ok") else 2)


if __name__ == "__main__":
    main()
