---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis đã hoàn tất local release aos14-v9.1.0-canonical tại content 15858b59c7b9715224aa89e177ac6c3efb93cc9d và manifest 5d9389fe118609bb87b75991ba5cdef758846962; Core 209/209, lifecycle BOUND và aggregate 33/33 PASS. AOS-15 Context Continuity đã mở W1 tại base 1a2c6181398b302df55a5d9dcd4141dea56dc364. Inventory xác minh Context Memory v1 có 4 hot, 2 warm, 0 cold record, 19 handed-off task, 20 handoff receipt và 24 current-generation fixtures. Gap còn lại là versioned critical-set completeness, durable reference graph, multi-generation migration, continuation/rebase, retention/export/restore và partial-loss recovery. W1 chọn shared reference envelope nhỏ cùng type-specific authority; không copy Genesis, roadmap hoặc handoff thành memory truth và không tạo universal event journal. Constitution/challenge cho phép tiếp tục thiết kế W2 sau checkpoint W1; chưa được sửa runtime/schema.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w1-context-continuity-contract` — Inventory and challenge the AOS-15 Context Continuity contract (owner: `codex-maintainer`, base: `1a2c6181398b`)
