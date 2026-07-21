---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-13.2 NotebookLM behavioral and host-skill hardening đã hoàn thành và release local. Content commit 78f2b3d081bc36afc94205e2a7aeb88f423c448b; manifest commit 133705f1ecd3747aa5f60dcf2b7c9d837a3c516f; release ID aos13.2-v9.1.0-canonical. Core 199/199, lifecycle và Adapter BOUND, behavioral fixture 7/7, fixture cộng live trace 8/8 và aggregate eval 30/30 PASS. Local registered notebooklm_research thắng global nlm-skill về workflow/safety khi Agent OS BOUND; host skill chỉ là reference. Live MCP 0.9.0 acceptance dùng notebook hiện hữu, source scope, cùng conversation và Studio semantic follow-up mà không download hoặc mutation. Hosted CI AOS-13.2 chưa được claim. Phase kế tiếp là investigation/design AOS-14 Project Genesis; runtime AOS-14 chưa được implement. NotebookLM vẫn optional research-only và LiveTube vẫn ngoài scope.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.
