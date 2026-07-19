# Universal Agent OS source status

Updated: 2026-07-20

## Current phase

The released engineering baseline remains AOS-12.3. The active program phase is now
**AOS-13 — Architectural Archaeology and Re-baseline**. Its purpose is to reconstruct
the legacy Agent OS, compare it with the current canonical architecture, identify
preserved strengths, regressions, and mission drift, and establish a reviewed target
constitution before further runtime architecture work. At this checkpoint only the
canonical roadmap, durable-work governance contract, AOS-13 phase charter, and active
scope are persisted. The historical reports, NotebookLM research notebook and Studio
artifacts, comparison scorecard, target constitution, and any AOS-14 implementation
are not yet complete.

`docs/roadmap.md` is the single roadmap authority. Questions and new ideas are mapped
to its phase structure and do not replace the active phase unless they reveal a
constitutional, safety, integrity, or dependency blocker.
`docs/work-governance-contract.md` defines where plans, challenges, decisions, tasks,
verification, and handoffs must be stored so material work does not remain trapped in
chat or split into competing trackers.

## Released baseline

AOS-12.3 is implemented, locally verified, hosted-CI verified, and released through
its two-commit checkpoint. It preserves the AOS-12 cross-project/private-beta
baseline while hardening the publication boundary with immutable workflow action
pins, non-persisted checkout credentials, a security disclosure policy, governed
third-party notices, and a dependency-free read-only publication audit. The audit
does not select a project license or authorize publication. The cross-project suite
binds unrelated Node monorepo, Python service, and documentation-site fixtures; each
reaches lifecycle `BOUND` and Context Memory `FRESH`. Context Memory remains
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
The signed-in GitHub repository surface was observed as `Private` on 2026-07-19.
A new Codex sol-light session then recovered the correct identity, lifecycle,
release, Context Memory state, and clean Git state without prior conversation
context or workspace mutation. Its redacted evidence summary and hash-verifiable
handoff receipt satisfy the final private-beta admission gate.

The private host was subsequently hardened and reverified. GitHub Actions now uses
a selected allowlist with full-SHA enforcement; fork workflows are disabled;
workflow tokens are read-only; and Dependency graph, Dependabot alerts, and malware
alerts are enabled. Hosted CI run #10 passed all three operating systems on final
checkpoint commit `04d5f1b0a513c517483e0258d80fb2cb5a0b2eaf`. After those host
rules were active, run #11 passed all three operating systems on commit
`140b42d8c0bd24882f344bdea0361cdef7b7f035`. Optional Claude Code and Gemini
CLI recovery attempts were blocked by external account credit and OAuth
prerequisites, respectively, so neither is marked verified. Antigravity also remains
evidence-required.

The AOS-12.3 release follows the required two-commit checkpoint. Its generated
`verified-release` manifest points to content commit
`c9cadc6e395fabc8f0dd215266d1d020f27f74bb`; manifest commit
`5eb148cba83343c36fbe98d8e7482167f3b43a79` contains no change to those
release-owned source bytes.

## Boundaries

- Application project source is outside this repository and outside current scope.
- The local AOS-12.3 gate is complete: aggregate evals 27/27, three consumer fixtures,
  V8/V9 migrations, portable paths, reproducible packages, release purity, and the
  publication-readiness regression suite pass.
- [Hosted CI run #9](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686308734)
  passed all three Ubuntu, macOS, and Windows jobs on manifest commit
  `5eb148cba83343c36fbe98d8e7482167f3b43a79`; repository visibility was independently
  observed as `Private` in the signed-in GitHub UI.
- [Hosted CI run #10](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686455959)
  passed the final documentation/Context Memory checkpoint on all three operating
  systems. Current host-hardening evidence is recorded in
  `docs/evidence/host-security-hardening-2026-07-19.md`.
- [Hosted CI run #11](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686877044)
  passed all three operating systems after the restricted Actions policy was active.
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
until separately witnessed. Private host security/visibility review is complete.
Public publication remains disabled and requires a separate owner license decision,
any public-boundary security review, and explicit publication approval. The current
automatic audit blocker is `PROJECT_LICENSE_MISSING`.
