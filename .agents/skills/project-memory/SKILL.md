---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis là verified release baseline gần nhất. AOS15-W1–W4 và CR-F01–CR-F10 đã checkpoint/handoff; W4 content tại 551e6e8, durable handoff handoff-b2d23e2ee8d15b230c1297b7 và continuity refresh transaction continuity-tx-018f5d6637727e99cf4f6872 đã hoàn tất. Continuity topology complete, toàn bộ 6 required reference available; actual Project Genesis vẫn missing có chủ đích. AOS15-W5 Final Review trả PASS_AFTER_REMEDIATION và focused verification đạt 175/175; 6 gate Windows path collision, dependency order, stale-lock, clean-clone, multi-generation và partial-loss được defer rõ sang W6. W5 chưa content checkpoint hoặc durable handoff; AOS15-W6 chưa mở. Current manifest là working-baseline, không phải verified release. Hosted CI observation thuộc chủ sở hữu.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w5-r5b-closeout` — Close AOS-15 W5 on the replacement source freeze and create its checkpoint and handoff (owner: `codex-maintainer`, base: `13fe73d2105e`)
