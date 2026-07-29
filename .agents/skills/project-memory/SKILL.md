---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis là verified release baseline gần nhất. AOS15-W1–W5 và CR-F01–CR-F10 đã checkpoint/handoff; W5 final Continuity seal nằm tại e9c386b với transaction continuity-tx-9f8da7710427d9eb42e65569. AOS15-W6 đã mở planning/control plane bằng task aos15-w6-p0a-bounded-opening-plan; chưa claim production/test implementation. Capacity Gate bắt buộc STOP_AND_SPLIT khi task vượt behavior, 500 LOC, 12 source path, 20 case/driver hoặc verification budget. W6 dùng bốn sub-plan; exact next action là P0b enforcement projection rồi P0c bounded harness trước sáu behavior gate. Current manifest là working-baseline, không phải verified release; actual Genesis vẫn state-aware missing.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w6-p0b-capacity-enforcement` — Enforce the mandatory task Capacity Gate across Agent OS boot, planning and review projections (owner: `codex-maintainer`, base: `e27fb876ea2c`)
