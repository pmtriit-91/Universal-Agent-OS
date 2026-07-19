# Universal Agent OS source status

Updated: 2026-07-19

## Current phase

AOS-12 is implemented, locally verified, and released through its two-commit
checkpoint. The cross-project suite binds unrelated Node monorepo, Python service,
and documentation-site fixtures; each reaches lifecycle `BOUND` and Context Memory
`FRESH`. Context Memory remains project-bound, evidence-indexed, tiered hot/warm/cold,
and independently diagnosed as
`UNCONFIGURED`, `FRESH`, `STALE`, or `DEGRADED`. Actual records, active tasks,
handoffs, and the generated Project Memory projection remain application-owned. Core
contains only the reusable engine, policy, schemas, templates, clients, and evals.

Fresh-session recovery, project/remote contamination, stale evidence, same-rank
authority conflicts, NotebookLM cold-only enforcement, transaction rollback,
concurrent task plans, scope overlap, stale task base, handoff integrity, and
no-delete compaction pass disposable fixtures. CLI and Control Center provide
reviewed writes; MCP remains read-only.

The canonical workspace is bound to `universal-agent-os`. The designated `origin`
exists at `pmtriit-91/Universal-Agent-OS`, and local `main` tracks `origin/main`.
Private visibility is not derivable from Git remote configuration and remains a
host-side setting to verify separately.

The AOS-12 release follows the required two-commit checkpoint. Its generated
`verified-release` manifest points to content commit
`0868dab82ea7d8de42c905727ce8b6ebe42a7d1d`; the manifest/status commit contains no
change to those release-owned source bytes.

## Boundaries

- Application project source is outside this repository and outside current scope.
- The local AOS-12 gate is complete: aggregate evals 26/26, three consumer fixtures,
  V8/V9 migrations, portable paths, reproducible packages, and release purity pass.
- Hosted three-OS CI status and GitHub repository visibility are host-side evidence
  still awaiting observation; local success does not silently promote them to PASS.
- Research connectors remain optional and cannot prove release completion.
- Operational candidate state and connector receipts are runtime-owned. Release JSON
  stores active routing/provenance/lifecycle authority, not transient discovery state.
- `project-local` candidates remain application-owned and cannot enter a universal
  release transaction.

## Next gate

Observe the manifest commit's Ubuntu/macOS/Windows CI matrix, confirm GitHub
visibility is `PRIVATE`, witness a Codex private-beta consumer recovery, and attach
those host-side receipts before calling the private beta fully admitted. Public
publication remains a separate security and licensing decision.
