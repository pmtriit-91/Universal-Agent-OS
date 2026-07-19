---
name: project-memory
description: Canonical source-workspace memory for Universal Agent OS maintainers. Load only after doctor reports BOUND.
---

# Universal Agent OS Source Memory

Project ID: `universal-agent-os`

## Current mission

Maintain the project-agnostic Agent OS release, capability lifecycle, Control Center,
and universal Context Memory framework in this repository. Consumer project facts and
actual project memory never belong to the release.

## Durable decisions

- `.agents/**` is the distributable tree; root docs and fixtures support source
  maintenance.
- Project Adapter, Project Memory, and project-local skills are application-owned and
  must survive Core updates byte-for-byte.
- Agent research and evaluation may be automatic, but activating a capability or
  granting sensitive permissions requires approval.
- GitHub and NotebookLM are optional discovery inputs, not boot or release authority.
- Context Memory framework is release-owned; actual memory remains project-owned.

## Canonical entrypoints

1. `docs/context/current-status.md`
2. `docs/roadmap.md`
3. `docs/release-policy.md`
4. `.agents/_manifest/base-release-manifest.json`

Repository evidence and current Git state override this projection.
