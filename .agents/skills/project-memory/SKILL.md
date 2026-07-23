---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-13.2 vẫn là baseline release local gần nhất. AOS-14 W1-W5 đã re-audit/remediate qua R1; W6 runtime và pre-release verification đã hoàn tất. Core hiện có unbound template, strict Genesis lifecycle, verified-binding initializer, transaction tách migration khỏi owner semantic confirmation, bounded source-hash projection, write-ahead backup/receipt, rollback và interrupted recovery. Focused lifecycle 9/9, focused W6 7/7, adversarial 52/52 executable và predicted release 209 entry aggregate 33/33 đều PASS; plan bị sửa sau review không thể giữ nguyên plan ID. Canonical manifest vẫn là AOS-13.2; bước còn lại là content checkpoint, verified manifest commit, canonical full gate và handoff. Actual confirmed Genesis của canonical workspace chưa được tạo hoặc suy ra từ quyền tiếp tục roadmap.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos14-w6-genesis-runtime-release` — Implement, verify, and prepare release of Project Genesis runtime (owner: `codex-maintainer`, base: `e31b733e7dd2`)
