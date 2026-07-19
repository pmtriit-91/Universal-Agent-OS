# Universal Agent OS source status

Updated: 2026-07-19

## Current phase

AOS-12.2 is implemented, locally verified, and released through its two-commit
checkpoint. It hardens Windows vendor-byte preservation and gives slower integration
evals explicit bounded timeouts. The cross-project suite binds unrelated Node
monorepo, Python service, and documentation-site fixtures; each reaches lifecycle
`BOUND` and Context Memory `FRESH`. Context Memory remains project-bound,
evidence-indexed, tiered hot/warm/cold, and independently diagnosed as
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
The signed-in GitHub repository surface was observed as `Private` on 2026-07-19.
A new Codex sol-light session then recovered the correct identity, lifecycle,
release, Context Memory state, and clean Git state without prior conversation
context or workspace mutation. Its redacted evidence summary and hash-verifiable
handoff receipt satisfy the final private-beta admission gate.

The AOS-12.2 release follows the required two-commit checkpoint. Its generated
`verified-release` manifest points to content commit
`c7fde6647e8adfd16f79cc04a27b4fb367440eda`; manifest commit
`25ae1334cddf40bf05226af6e05eebe2e7b1cd13` contains no change to those
release-owned source bytes.

## Boundaries

- Application project source is outside this repository and outside current scope.
- The local AOS-12.2 gate is complete: aggregate evals 26/26, three consumer fixtures,
  V8/V9 migrations, portable paths, reproducible packages, and release purity pass.
- [Hosted CI run #6](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29681543791)
  passed Ubuntu, macOS, and Windows on the manifest commit; repository visibility was
  independently observed as `Private` in the signed-in GitHub UI.
- Research connectors remain optional and cannot prove release completion.
- Operational candidate state and connector receipts are runtime-owned. Release JSON
  stores active routing/provenance/lifecycle authority, not transient discovery state.
- `project-local` candidates remain application-owned and cannot enter a universal
  release transaction.

## Admission status

The private beta is admitted. The witnessed recovery evidence is stored in
`docs/evidence/fresh-codex-recovery-2026-07-19.md`; application-owned receipt
`handoff-92a32d1a7d35e2fc15eb42bc` preserves its verified outcomes, remaining
risks, next action, and evidence hash. Non-Codex client shims remain client-dependent
until separately witnessed. Public publication remains disabled and requires a
separate security and licensing decision.
