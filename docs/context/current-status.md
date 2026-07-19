# Universal Agent OS source status

Updated: 2026-07-19

## Current phase

AOS-11 is implemented, verified, and released through its two-commit checkpoint.
Context Memory is
project-bound, evidence-indexed, tiered hot/warm/cold, and independently diagnosed as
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

The AOS-11 release follows the required two-commit checkpoint. Its generated
`verified-release` manifest points to content commit
`754a5915efccaaa2b35f87b4fbbc4ddcbde72af2`; the manifest/status commit contains no
change to those release-owned source bytes.

## Boundaries

- Application project source is outside this repository and outside current scope.
- The AOS-11 gate is complete. AOS-12 cross-project and cross-client validation is
  active.
- Research connectors remain optional and cannot prove release completion.
- Operational candidate state and connector receipts are runtime-owned. Release JSON
  stores active routing/provenance/lifecycle authority, not transient discovery state.
- `project-local` candidates remain application-owned and cannot enter a universal
  release transaction.

## Next gate

Validate migrations, three unrelated consumer fixtures, thin client bridges,
cross-platform path behavior, reproducible packages, and private-beta release
evidence without importing consumer memory into the canonical release.
