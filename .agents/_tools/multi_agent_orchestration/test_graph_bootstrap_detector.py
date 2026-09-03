#!/usr/bin/env python3
"""B1 explicit direct-child bootstrap detector and conflict oracle."""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

TOOLS = Path(__file__).resolve().parents[1]
HERE = Path(__file__).resolve().parent
for entry in (TOOLS, HERE):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

from multi_agent_orchestration import graph_repair as graph_repair_module
from multi_agent_orchestration.contracts import LIVE_RECORD_LIMIT
from test_graph_legacy_bootstrap import T1, fixture, graph, has

CAPACITY_STATE = "at-or-over-direct-capacity-without-singular"
BELOW_STATE = "below-direct-canonical-capacity"
SINGULAR_STATE = "canonical-singular-present"


def signature(root: Path) -> list[tuple[str, str, str | None]]:
    if not root.exists():
        return []
    result = []
    for path in sorted(root.rglob("*")):
        kind = "symlink" if path.is_symlink() else "directory" if path.is_dir() else "file"
        digest = hashlib.sha256(path.read_bytes()).hexdigest() if kind == "file" else None
        result.append((str(path.relative_to(root)), kind, digest))
    return result


def seed_names(root: Path, count: int) -> None:
    root.mkdir(parents=True, exist_ok=True)
    for sequence in range(count):
        (root / f"graph-{sequence:024x}.json").write_text("{}\n", encoding="utf-8")


def detector(service) -> dict:
    result = service._graph_repair._over_capacity_without_canonical()
    return result if isinstance(result, dict) else {"state": None, "required": result}


def main() -> int:
    cases: list[tuple[str, bool]] = []

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _authorities, _binding = fixture(agent)
        result = detector(service)
        cases.append(("B1D-01-absent-plural-is-below", result.get("state") == BELOW_STATE))

        graphs = agent / "project/orchestration/graphs"
        seed_names(graphs, 0)
        result = detector(service)
        cases.append(("B1D-02-empty-plural-is-below", result.get("state") == BELOW_STATE and result.get("direct_count") == 0))

        seed_names(graphs, LIVE_RECORD_LIMIT - 1)
        result = detector(service)
        cases.append(("B1D-03-255-direct-is-below", result.get("state") == BELOW_STATE and result.get("direct_count") == LIVE_RECORD_LIMIT - 1))

        (graphs / f"graph-{LIVE_RECORD_LIMIT - 1:024x}.json").write_text("{}\n", encoding="utf-8")
        result = detector(service)
        cases.append(("B1D-04-256-direct-requires-bootstrap", result.get("state") == CAPACITY_STATE and result.get("direct_count") == LIVE_RECORD_LIMIT))

        (graphs / f"graph-{LIVE_RECORD_LIMIT:024x}.json").write_text("{}\n", encoding="utf-8")
        result = detector(service)
        cases.append(("B1D-05-257-historical-remains-required", result.get("state") == CAPACITY_STATE and result.get("direct_count") == LIVE_RECORD_LIMIT + 1))

        canonical = agent / "project/orchestration/graph.json"
        canonical.write_text("{}\n", encoding="utf-8")
        result = detector(service)
        cases.append(("B1D-06-singular-presence-is-explicit", result.get("state") == SINGULAR_STATE))
        (graphs / "nested").mkdir()
        result = detector(service)
        cases.append(("B1D-07-singular-does-not-hide-direct-conflict", has(result, "GRAPH_NONCANONICAL_STATE_CONFLICT")))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, authorities, binding = fixture(agent)
        graphs = agent / "project/orchestration/graphs"
        seed_names(graphs, LIVE_RECORD_LIMIT)
        nested = graphs / "nested"
        nested.mkdir()
        deep = nested / "graph-aaaaaaaaaaaaaaaaaaaaaaaa.json"
        deep.write_text("opaque\n", encoding="utf-8")
        before = signature(agent)
        first = detector(service)
        cases.append(("B1D-08-directory-is-explicit-conflict", has(first, "GRAPH_NONCANONICAL_STATE_CONFLICT")))
        cases.append(("B1D-09-nested-plus-256-is-not-not-required", not has(first, "GRAPH_LEGACY_BOOTSTRAP_NOT_REQUIRED")))
        cases.append(("B1D-10-detector-is-read-only", signature(agent) == before))
        cases.append(("B1D-11-no-recursive-traversal-or-cleanup", deep.read_text(encoding="utf-8") == "opaque\n"))

        candidate = graph(service, authorities, binding, LIVE_RECORD_LIMIT + 1, T1)
        plan_before = signature(agent)
        planned = service.plan_graph_bootstrap(candidate, "graph-000000000000000000000000")
        cases.append(("B1D-12-service-surfaces-explicit-conflict", has(planned, "GRAPH_NONCANONICAL_STATE_CONFLICT")))
        cases.append(("B1D-13-service-conflict-plan-is-read-only", signature(agent) == plan_before))
        repeated = service.plan_graph_bootstrap(candidate, "graph-000000000000000000000000")
        cases.append(("B1D-14-repeated-conflict-is-stable", repeated == planned and signature(agent) == plan_before))
        cases.append(("B1D-15-conflict-creates-no-canonical", not (agent / "project/orchestration/graph.json").exists()))
        cases.append(("B1D-16-conflict-creates-no-runtime", not (agent / "_runtime/orchestration").exists()))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _authorities, _binding = fixture(agent)
        graphs = agent / "project/orchestration/graphs"
        seed_names(graphs, 1)
        validator = getattr(graph_repair_module, "validate_record_identifier", None)
        if validator is not None:
            graph_repair_module.validate_record_identifier = lambda _kind, _record_id: [
                "ORCHESTRATION_RECORD_IDENTIFIER_INVALID"
            ]
        try:
            result = detector(service)
            cases.append(
                (
                    "B1D-17-shared-identifier-authority-controls-detector",
                    validator is not None
                    and has(result, "GRAPH_NONCANONICAL_STATE_CONFLICT"),
                )
            )
        finally:
            if validator is not None:
                graph_repair_module.validate_record_identifier = validator

    malformed = (
        "bad",
        "lease-" + "1" * 24,
        "graph-" + "1" * 23,
        "graph-" + "1" * 25,
        "graph-" + "g" * 24,
        "graph-" + "A" * 24,
    )
    malformed_results = []
    for record_id in malformed:
        with TemporaryDirectory() as temporary:
            agent = Path(temporary) / ".agents"
            service, _authorities, _binding = fixture(agent)
            graphs = agent / "project/orchestration/graphs"
            graphs.mkdir(parents=True)
            (graphs / f"{record_id}.json").write_text("{}\n", encoding="utf-8")
            malformed_results.append(has(detector(service), "GRAPH_NONCANONICAL_STATE_CONFLICT"))
    cases.append(("B1D-18-malformed-direct-id-equivalence-classes-conflict", all(malformed_results)))

    with TemporaryDirectory() as temporary:
        agent = Path(temporary) / ".agents"
        service, _authorities, _binding = fixture(agent)
        graphs = agent / "project/orchestration/graphs"
        seed_names(graphs, LIVE_RECORD_LIMIT)
        (graphs / "bad.json").write_text("opaque\n", encoding="utf-8")
        before = signature(agent)
        result = detector(service)
        cases.append(
            (
                "B1D-19-exact-256-plus-malformed-is-explicit-read-only-conflict",
                has(result, "GRAPH_NONCANONICAL_STATE_CONFLICT")
                and not has(result, "GRAPH_LEGACY_BOOTSTRAP_NOT_REQUIRED")
                and signature(agent) == before,
            )
        )

    failed = [name for name, passed in cases if not passed]
    print(json.dumps({"ok": not failed, "passed": len(cases) - len(failed), "total": len(cases), "failed": failed}, indent=2))
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())
