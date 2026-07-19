# Universal Agent OS master roadmap

Last reviewed: 2026-07-19

## Mission

Make agent coordination, skill discovery, safe capability assembly, and project
context recovery understandable and increasingly automatic without weakening human
control, project isolation, provenance, or rollback.

## Completed baseline

- AOS-0 through AOS-5 established audit evidence, split ownership, V9 Core,
  governed vendors, binding integrity, a verified canonical source, and read-only
  update planning.

## Active sequence

1. **AOS-6 — Canonical Source Workspace and Safe Update**
   Bind this repository, add CI and implement transactional apply/rollback fixtures.
2. **AOS-7 — Capability Contract and Router V2**
   Add machine-readable capability descriptors and explainable routing.
3. **AOS-8 — Skill Research and Assembly Lab**
   Add candidate discovery, hard supply-chain gates, shadow evals, and decisions.
4. **AOS-9 — Agent OS Control Center**
   Add a local-first Settings UI with read-only views and approval transactions.
5. **AOS-10 — Autonomous Capability Lifecycle**
   Automate approved integration, updates, deprecation, and rollback.
6. **AOS-11 — Universal Context Memory**
   Add hot/warm/cold context, freshness, contamination defense, and multi-agent
   handoff while keeping actual memory project-owned.
7. **AOS-12 — Cross-project and Cross-client Release**
   Validate migrations, clients, platforms, packaging, and private-beta releases.

## Fixed defaults

- Local web Control Center, not an IDE-specific extension.
- Event-driven and manual discovery; no hidden background daemon.
- Agent research and evaluation are automatic; release activation requires approval.
- GitHub and NotebookLM are optional research connectors, never boot authorities.
- No automatic install, commit, push, publish, or execution of upstream scripts.
