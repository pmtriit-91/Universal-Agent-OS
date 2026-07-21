---
name: project-memory
description: Generated Context Memory projection for universal-agent-os. Load only after Agent OS and Context Memory doctors permit it.
---

# Project Memory Projection

Project ID: `universal-agent-os`

This is a compact projection, not the memory database. Current Git and
canonical project evidence override stale or conflicting memory.

## Hot context

- **Phase triển khai hiện tại**: AOS-13.1 NotebookLM Research Runtime đã hoàn thành và release local. Content commit 9626f00b9faceb3eefcf91d2be0b6a5305ca4a79; manifest commit 38ce7a6aba6f5ade48512cda38d65d511777cd97; release ID aos13.1-v9.1.0-canonical. Core 196/196, lifecycle và Adapter BOUND, routing sync PASS, aggregate eval 29/29 PASS. Live Codex MCP sau restart báo 0.9.0, auth configured, 40-tool surface và safe notebook-list read thành công; dedicated upstream Codex skill 0.9.0 đã được nhận diện. PyYAML chỉ dùng trong isolated uv validation, không thành project dependency. Hosted CI cho AOS-13.1 chưa được claim. Phase kế tiếp là investigation/design AOS-14 Project Genesis; runtime AOS-14 chưa được implement. NotebookLM vẫn optional research-only, không phải boot/project/runtime/completion authority. LiveTube chỉ là historical consumer evidence.
- **NotebookLM direct research operating model**: Use the release-owned NotebookLM skill as the universal consumer behavior projection. Prefer live MCP over CLI and query existing notebooks with the smallest relevant source scope; preserve conversation continuity and use Studio artifacts as exploration surfaces. If an exact Studio UI action is unavailable through MCP, use an authorized browser or a disclosed semantic query fallback instead of bulk-downloading the corpus. External mutations require matching user intent; deletion requires explicit confirmation. Persist only filtered findings and minimal provenance, verify technical claims locally, and never treat NotebookLM as boot, project, runtime, or completion authority.
- **Universal Agent OS source identity**: This repository is the canonical, project-agnostic Universal Agent OS source workspace; consumer project facts never belong to its release payload.
- **Release and ownership guardrails**: Core release manifests exclude Project Adapter, actual Project Memory, project-local skills, and runtime state. Verified releases use separate content and manifest commits.

## Warm context

- **Universal Context Memory ownership**: The distributable release owns Context Memory contracts, engine, policy, and templates; each consumer owns its actual records, task ledger, handoffs, archives, and generated Project Memory projection.

## Active tasks

- `aos13-2-notebooklm-behavioral-hardening` — Harden NotebookLM host-skill precedence and behavioral acceptance (owner: `codex-maintainer`, base: `3443afd66325`)
