---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-12.3 là baseline đã release; AOS-13 đã checkpoint tại cb780a5. AOS-13.1 NotebookLM Research Runtime đang active và chưa release. W1-W4 đã hoàn tất: host CLI/skills 0.9.0, universal MCP-first direct-research skill, Studio exploration, provenance pin, routing, decision/lifecycle receipts và behavioral eval. Sau khi restart Codex, live MCP 0.9.0, auth configured, 40-tool surface và safe notebook-list read đã được xác minh; upstream Codex skill là first-class install target. Skill-creator quick validator PASS với PyYAML trong isolated uv environment. Release manifest cố ý chưa refresh trước content commit nên Core mismatch là expected, không phải runtime PASS. Next action: content commit, verified manifest commit, aggregate release eval và final handoff; chỉ sau đó mới mở AOS-14 Project Genesis investigation/design. NotebookLM vẫn optional research-only, không phải boot/project/completion authority. LiveTube chỉ là historical consumer evidence.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.

## Active tasks

- `aos13-1-notebooklm-universalization` — Universalize the NotebookLM MCP research runtime and release skill (owner: `next-agent`, base: `cb780a552c07`)
