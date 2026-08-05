---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis là verified release baseline gần nhất. AOS15-W1–W5 đã checkpoint/handoff; W5 Continuity seal ở e9c386b. W6 control plane P0a/P0b đã handoff. P0c vượt ceiling 12 path nên tách thành P0c1 và P0c2; P0c1 shared supervisor đã handoff tại dbb1c21. P0c2 content checkpoint 869a1d7 tạo đúng sáu physical shard/sáu deferred case, 0 executable và 0 pass; selector một hoặc sáu shard đều fail closed W6_CASE_DEFERRED với timeout, process-tree kill và zero retry. Final Review đã bind worker shard_id cùng exact case metadata. Actual scope là 11 non-generated path/427 test-source line; Ruff/Pyright sạch, documentation và phase-review 6/6, working manifest 259/259, lifecycle/Adapter BOUND. P1a vẫn blocked đến durable handoff P0c2. Current manifest là working-baseline; actual Genesis vẫn state-aware missing.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w6-br5-nav1a-root-cardinality-primitive` — Implement fail-closed direct-root cardinality primitive (owner: `Agent OS Codex`, base: `bd924aa7e5e1`)
- `aos15-w6-br5-nav1a1-topology-consumer-parity` — Align existing topology consumer with the NAV1a domain entry (owner: `Agent OS Codex`, base: `bd924aa7e5e1`)
- `aos15-w6-br5-nav1a2-same-owner-continuation-recovery` — Permit sequential continuation of stale sibling tasks owned by one agent (owner: `Agent OS Codex`, base: `98d9fb66311c`)
