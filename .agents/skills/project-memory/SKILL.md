---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis là verified release baseline gần nhất. AOS15-W1/W2 và CR-F01–CR-F08 đã checkpoint/handoff; CR-F08 nằm tại content c4b8790 và handoff 75753e3. Cumulative Phase Review đã trả PASS_AFTER_REMEDIATION sau CR-F09/CR-F10, content checkpoint tại 0b825ce và durable receipt handoff-383cd6bb5f6b67b65eaefffc ghi nhận hoàn tất. AOS15-W3 là workstream kế tiếp đủ điều kiện nhưng vẫn chưa mở trong checkpoint này. Current manifest là working-baseline, không phải verified release. Hosted CI observation thuộc chủ sở hữu.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w4-continuity-transactions` — Implement AOS-15 continuity migration, continuation/rebase, backup, rollback and repair transactions (owner: `codex-maintainer`, base: `4870f74619aa`)
