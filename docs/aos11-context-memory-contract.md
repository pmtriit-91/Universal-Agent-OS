# AOS-11 Universal Context Memory contract

Reviewed: 2026-07-19

## Mission and measurable outcome

The primary user is a person coordinating fresh or concurrent coding agents across
unrelated repositories. Success means a fresh agent can recover the correct project,
current state, active task, guardrails, and evidence without old conversation, while
wrong-project or stale memory is visibly blocked from authority.

Removing this capability would preserve repeated manual repository archaeology and
make multi-agent scope collisions likely. No existing Agent OS capability provides
project-bound freshness, task coordination, handoffs, and compaction together.

## Ownership

| Layer | Owner | Contents |
| --- | --- | --- |
| Release | Agent OS | Engine, policy, JSON schemas, template, CLI/MCP/UI adapters, evals |
| Application | Consumer project | Context manifest, hot/warm/cold stores, active tasks, handoffs, archives, Project Memory projection |
| Runtime | Local session | Plans, receipts, locks and temporary proposal inputs |

Release updates must preserve all application-owned memory bytes. NotebookLM and
other connectors remain optional cold research inputs.

## Derived states

- `UNCONFIGURED`: valid project binding exists but no context manifest.
- `FRESH`: identity, remote association, source hashes, evidence, task ledger, and
  authority graph validate at current Git HEAD.
- `STALE`: content or task base moved; records may be inspected but are explicitly
  non-authoritative.
- `DEGRADED`: contamination, invalid schema/evidence, authority conflict, or active
  task overlap blocks memory use.

Agent OS lifecycle state and Context Memory state are independent. `BOUND` plus
`FRESH` is required before the generated Project Memory projection has authority.

## Context model

- Hot: identity, current state, critical guardrails, and important known issues.
- Warm: decisions, architecture, conventions, and known issues loaded just in time.
- Cold: research and history loaded explicitly. NotebookLM is restricted here with
  `research-only` authority.

Each record stores a compact summary and current evidence hashes. It never stores raw
conversation, raw prompts, scratchpads, or chain-of-thought. The context manifest
indexes canonical project-owned stores; the generated skill is only a bounded
hot/warm projection.

## Coordination and mutation

Active tasks include ID, owner, normalized path scope, base commit, status, and
evidence. Overlapping active scopes are rejected before mutation. A changed Git HEAD
marks the task base stale and blocks handoff until reconciled.

Handoffs are immutable, hash-verifiable receipts containing verified outcomes,
unresolved risks, next action, and evidence. They do not contain transcripts.

Every mutation uses two phases:

1. Plan binds project ID, Git HEAD, Core manifest hash, target before/after bytes,
   expiry, and exact diff.
2. Explicit apply revalidates all guards, acquires a local lock, writes atomically,
   diagnoses the result, and restores prior bytes after failure.

The engine never stages, commits, pushes, deploys, or writes outside
`project/context/**` and `skills/project-memory/SKILL.md`.

Compaction only accepts active cold research/history records. It creates an
evidence-backed summary, marks originals archived, and deletes nothing. Identity,
current state, guardrails, decisions, tasks, and handoffs cannot be compacted.

## Architecture challenge outcomes

Resolved blockers:

- Cross-project contamination: project ID and remote association are checked at the
  manifest, store, record, and task boundaries.
- Stale memory winning source: stale diagnosis removes authority explicitly.
- Duplicate truth: manifest points to canonical stores; the skill is generated.
- Privacy/context bloat: transcripts/reasoning are rejected and tier budgets bound
  boot projection size.
- Concurrent agents: overlapping scope and stale task base are detected before
  writes.
- Partial mutation: exact-byte rollback and transaction locks are tested.

Material follow-ups for AOS-12 are Windows path behavior, three unrelated consumer
fixtures, large cold-store performance, and migration fixtures from legacy freeform
memory.
