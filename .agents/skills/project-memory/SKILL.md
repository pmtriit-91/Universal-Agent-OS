---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis là verified release baseline gần nhất. AOS15-W1–W5 đã checkpoint/handoff; W5 Continuity seal ở e9c386b. W6 P0a bounded opening đã handoff tại e27fb87 và P0b Capacity Gate enforcement đã handoff tại 398e6f9. P0c vượt ceiling 12 path nên đã STOP_AND_SPLIT thành P0c1 shared supervisor extraction và P0c2 six-shard deferred registry. P0c1 content checkpoint 7f5dd8e giữ exact W5 parity 83/83, timeout self-test PASS, Ruff/Pyright sạch, working manifest 252/252 và lifecycle/Adapter BOUND. Final Review đã remediate conservative source/test churn từ 527 về đúng trần 500 trước acceptance cuối. P0c2 vẫn blocked đến durable handoff P0c1; chưa behavior gate nào được claim. Current manifest là working-baseline; actual Genesis vẫn state-aware missing.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w6-p0c2-six-shard-deferred-registry` — Create the bounded six-shard W6 deferred registry without implementing or passing behavior (owner: `codex-maintainer`, base: `dbb1c212a425`)
