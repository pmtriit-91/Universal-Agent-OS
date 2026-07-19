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
- AOS-6 local engineering bound this independent source workspace and added
  reproducible packaging, transactional update/rollback, protected-scope
  preservation, fixtures, and CI. The designated GitHub remote now exists and
  `main` tracks `origin/main`; private visibility was confirmed from the signed-in
  GitHub host surface.
- AOS-7 added machine-readable capability contracts and explainable Router V2
  projections for CLI and read-only MCP.
- AOS-8 added a zero-execution candidate lab, optional connector boundaries, hard
  supply-chain gates, overlap/shadow evaluation, state validation, and immutable
  research decision receipts.
- AOS-9 added a localhost-only Control Center, shared CLI/MCP/UI read domain, and
  two-phase settings approval with stale-plan protection and automatic rollback.
- AOS-10 local engineering added one-approval capability integration, update
  comparison, project overrides, usage review, state transitions, compensating
  rollback, crash recovery, and an internally consistent working-baseline manifest.
  Upstream code remains static data throughout research and integration. Its
  verified manifest points to the separate AOS-10 content commit.
- AOS-11 added project-bound hot/warm/cold memory, freshness and
  contamination diagnosis, evidence refresh, transactional proposals, active-task
  scope coordination, handoff receipts, no-delete compaction, a generated projection,
  and CLI/read-only MCP/Control Center surfaces. Its verified manifest points to the
  separate AOS-11 content commit.
- AOS-12 added three unrelated consumer fixtures, a governed client-bridge registry,
  transactional V8/V9-baseline migrations, portable path enforcement, reproducible
  packaging, and a Linux/macOS/Windows CI matrix. AOS-12.2 preserves exact vendor
  bytes across Windows checkout and uses bounded per-case integration timeouts. Local
  acceptance is 26/26, hosted run #6 passed all three operating systems, and GitHub
  visibility was observed as `Private`.
- Private-beta admission was completed by a witnessed fresh Codex sol-light recovery.
  The session recovered the correct project, release, lifecycle, Context Memory, and
  Git state without prior conversation context or mutation. Redacted evidence and
  handoff receipt `handoff-92a32d1a7d35e2fc15eb42bc` preserve the acceptance
  result without storing the transcript.
- AOS-12.3 hardens private-beta operation with immutable CI action pins, a security
  disclosure policy, governed third-party notices, and a local read-only publication
  audit. Local acceptance is 27/27 and hosted run #9 passed Ubuntu, macOS, and
  Windows. It deliberately does not choose a project license or authorize
  publication.
- Private-host operation was reverified after AOS-12.3: hosted runs #10 and #11
  passed all three operating systems, with #11 exercising the hardened selected
  Actions allowlist and full-SHA rule. Fork workflows are disabled; workflow tokens
  are read-only; and Dependency graph plus Dependabot alerting are enabled. Optional
  Claude and Gemini recovery attempts remain unverified because external account
  prerequisites blocked completion, not because a bridge failure was observed.

## Active sequence

1. **Private-beta operation**
   Use the admitted private release, retain evidence from real consumers, and keep
   non-Codex bridges labeled client-dependent until separately witnessed. Run the
   publication audit as a diagnostic when release inputs change. Private host
   hardening is complete; non-Codex acceptance is optional follow-up evidence.
2. **Public publication — inactive**
   Keep publication disabled until the owner selects a project license, verifies host
   visibility/security settings, completes any remaining client/security review, and
   explicitly approves the public release.

## Fixed defaults

- Local web Control Center, not an IDE-specific extension.
- Event-driven and manual discovery; no hidden background daemon.
- Agent research and evaluation are automatic; release activation requires approval.
- GitHub and NotebookLM are optional research connectors, never boot authorities.
- No automatic install, commit, push, publish, or execution of upstream scripts.
- `project-local` candidates remain consumer-owned and are never activated into the
  canonical distributable portfolio.
