---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-14 Project Genesis đã hoàn tất local release aos14-v9.1.0-canonical; Core 209/209, lifecycle BOUND và aggregate 33/33 PASS. AOS15-W1 Context Continuity checkpoint tại f0ee4d8a355ee1a28445f9fcc190ef1c6354f7ac và handoff tại b459fb93b14b73fe4102976c32a137ab483194fb. W2 đã thiết kế application-owned project/context/continuity.json, release-owned memory/continuity record registry/recovery profile và durable reference envelope không chứa payload. Catalog bind registry/profile ID, version và SHA-256; explicit profile_role, requirement, lifecycle, identity/cardinality và application extension boundary fail closed. Topology completeness tách khỏi authority readiness; Context Memory/Genesis v1 giữ nguyên byte. Final Review Gate trả PASS_AFTER_REMEDIATION và khóa 29 adversarial case; W2 còn checkpoint trước W3 schema/registry/profile và read-only continuity doctor. Write migration, continuation/rebase, retention và export/restore vẫn thuộc W4/W5.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.
- **NotebookLM unified artifact read contract**: AOS-NLM-DEBT-001 is deferred technical debt: NotebookLM MCP 0.9.0 lacks one versioned read contract that returns exact Studio artifact content, generation prompt, source/citation mapping, content hash, retrieval method, and limitations in one agent call. Do not patch host site-packages or use bulk download as a workaround. Keep AOS-14 through AOS-18 on the current roadmap; reassess implementation in AOS-19 and require fresh-session field proof in AOS-21 before resolving the debt.

## Active tasks

- `aos15-w2-critical-set-reference-design` — Design the AOS-15 critical set and durable reference contracts (owner: `codex-maintainer`, base: `b459fb93b14b`)
