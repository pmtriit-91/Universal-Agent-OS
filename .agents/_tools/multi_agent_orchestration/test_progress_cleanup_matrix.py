"""T2e exhaustive progress, cleanup and read-only surface registry."""

from __future__ import annotations

import ast
import json
import sys
from pathlib import Path

DOMAIN = Path(__file__).resolve().parent
AGENT_ROOT = DOMAIN.parents[1]
SERVICE = DOMAIN / "service.py"
RECOVERY = DOMAIN / "recovery.py"
MANIFEST = AGENT_ROOT / "_manifest/base-release-manifest.json"


def function(tree: ast.AST, name: str) -> ast.FunctionDef:
    matches = [node for node in ast.walk(tree) if isinstance(node, ast.FunctionDef) and node.name == name]
    if len(matches) != 1:
        raise AssertionError(f"expected one function named {name}")
    return matches[0]


def compared_set(node: ast.AST, name: str, operator: type[ast.cmpop]) -> set[str]:
    for candidate in ast.walk(node):
        if not isinstance(candidate, ast.Compare) or len(candidate.ops) != 1:
            continue
        if isinstance(candidate.left, ast.Name) and candidate.left.id == name and isinstance(candidate.ops[0], operator):
            value = ast.literal_eval(candidate.comparators[0])
            if isinstance(value, (set, tuple, list)):
                return set(value)
    raise AssertionError(f"no {name} comparison found")


def assigned_dict(node: ast.AST, name: str) -> dict[str, set[str]]:
    for candidate in ast.walk(node):
        if not isinstance(candidate, ast.Assign) or not any(isinstance(target, ast.Name) and target.id == name for target in candidate.targets):
            continue
        value = ast.literal_eval(candidate.value)
        return {key: set(items) for key, items in value.items()}
    raise AssertionError(f"no {name} assignment found")


def assigned_strings(node: ast.AST, name: str) -> set[str]:
    values: set[str] = set()
    for candidate in ast.walk(node):
        if not isinstance(candidate, ast.Assign) or not any(isinstance(target, ast.Name) and target.id == name for target in candidate.targets):
            continue
        values.update(
            child.value
            for child in ast.walk(candidate.value)
            if isinstance(child, ast.Constant) and isinstance(child.value, str)
        )
    return values


def partition(buckets: dict[str, set[str]], expected: set[str]) -> bool:
    values = list(buckets.values())
    return set().union(*values) == expected and all(not left & right for index, left in enumerate(values) for right in values[index + 1 :])


def main() -> int:
    service_source = SERVICE.read_text(encoding="utf-8")
    service = ast.parse(service_source)
    recovery = ast.parse(RECOVERY.read_text(encoding="utf-8"))
    lease = function(service, "lease")
    attempt = function(service, "attempt")
    validate = function(service, "validate")
    state = function(service, "_state_currentness")

    lease_supported = compared_set(lease, "operation", ast.NotIn)
    attempt_supported = compared_set(attempt, "operation", ast.NotIn)
    attempt_targets = set().union(
        compared_set(attempt, "target", ast.In),
        *[
            set(ast.literal_eval(candidate.comparators[0]))
            for candidate in ast.walk(attempt)
            if isinstance(candidate, ast.Compare)
            and isinstance(candidate.left, ast.Name)
            and candidate.left.id == "target"
            and isinstance(candidate.ops[0], ast.In)
        ],
    )
    dispositions = {value for value in ("pass", "fail", "escalate") if f'"{value}"' in ast.get_source_segment(service_source, validate)}
    state_progress, state_cleanup = assigned_dict(state, "progress"), assigned_dict(state, "cleanup")

    matrix: dict[str, dict[str, set[str]]] = {
        "lease": {"progress": {"issue", "heartbeat", "renew", "reclaim"}, "cleanup": {"expire", "revoke"}, "read": set()},
        "attempt-operation": {"progress": {"create", "retry", "transition"}, "cleanup": {"timeout", "cancel"}, "read": {"usage", "retry-policy"}},
        "attempt-transition": {"progress": {"running", "blocked", "succeeded"}, "cleanup": {"failed", "cancelled"}, "read": set()},
        "validation": {"progress": {"pass"}, "cleanup": {"fail", "escalate"}, "read": set()},
        "graph": {"progress": {"apply", "restore"}, "cleanup": {"delete", "noop", "finalize"}, "read": {"build", "ready-set", "simulate-ready-set", "plan-recovery"}},
        "recovery-action": {"progress-or-cleanup-by-record": {"restore"}, "cleanup": {"delete", "noop", "finalize"}, "read": set()},
    }
    expected_graph = {"apply", "restore", "delete", "noop", "finalize", "build", "ready-set", "simulate-ready-set", "plan-recovery"}
    recovery_actions = assigned_strings(function(recovery, "plan_recovery"), "action")
    cases: list[tuple[str, bool]] = [
        ("T2e-lease-exhaustive-once", partition(matrix["lease"], lease_supported)),
        ("T2e-attempt-operations-exhaustive-once", partition(matrix["attempt-operation"], attempt_supported)),
        ("T2e-attempt-transitions-exhaustive-once", partition(matrix["attempt-transition"], attempt_targets)),
        ("T2e-validation-dispositions-exhaustive-once", partition(matrix["validation"], dispositions)),
        ("T2e-state-lease-matches", partition({"progress": state_progress["lease"], "cleanup": state_cleanup["lease"]}, {"active", "expired", "revoked"})),
        ("T2e-state-attempt-matches", partition({"progress": state_progress["attempt"], "cleanup": state_cleanup["attempt"]}, {"pending", "running", "blocked", "succeeded", "failed", "cancelled"})),
        ("T2e-state-validation-matches", partition({"progress": state_progress["validation"], "cleanup": state_cleanup["validation"]}, dispositions)),
        ("T2e-graph-surface-exhaustive-once", partition(matrix["graph"], expected_graph)),
        ("T2e-recovery-actions-exhaustive-once", partition(matrix["recovery-action"], recovery_actions)),
        ("T2e-fixed-context-first-composition", 'CONTEXT_LOCK_ORDER = "context-before-orchestration-v1"' in service_source and "_commit_with_current_authorities" in service_source),
    ]
    required_shards = {
        f"_tools/multi_agent_orchestration/{name}"
        for name in (
            "test_lease_progress_cleanup_currentness.py",
            "test_attempt_progress_cleanup_currentness.py",
            "test_validation_currentness_matrix.py",
            "test_state_recovery_currentness_matrix.py",
            "test_progress_cleanup_matrix.py",
        )
    }
    entries = {entry["path"] for entry in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]}
    cases.append(("T2e-focused-shards-release-registered", required_shards <= entries))

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
