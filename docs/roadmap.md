# Universal Agent OS master roadmap

Last reviewed: 2026-07-20

## Mission

Build a project-agnostic operating system that lets fresh or concurrent agents
recover why a project exists, what is true now, what work is active, and how to
continue safely without old conversation. Increase operational autonomy for
reasoning, challenge, planning, delegation, verification, and handoff without
weakening owner sovereignty, project isolation, provenance, or rollback.

## North Star acceptance

A fresh agent on a clean clone, different machine, or different supported client
must be able to do all of the following from repository evidence alone:

1. Verify project identity and Agent OS integrity.
2. Recover the project problem, primary users, inputs, transformations, outputs,
   desired outcomes, success criteria, non-goals, and invariants.
3. Recover current state, active work, durable decisions, unresolved risks, and
   evidence without using old conversation.
4. Detect stale, conflicting, contaminated, corrupt, or wrong-project context.
5. Challenge assumptions, compare alternatives, create an evidence-backed plan,
   and decide whether subagents or independent validation are warranted.
6. Execute only within the active autonomy and risk envelope, with bounded retry,
   transactional writes, rollback, and explicit escalation conditions.
7. Produce a durable handoff so the next agent can continue without the owner
   reconstructing the history manually.

"Complete recovery" means recovering every record classified as critical by the
versioned project contract. It does not mean retaining raw conversation, private
chain-of-thought, or every transient implementation detail.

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

## Program governance

This roadmap is the single canonical roadmap authority. A chat message, NotebookLM
artifact, task note, or generated Project Memory projection cannot replace it.
`docs/context/current-status.md` owns current verified state; this file owns phase
order, objectives, and exit gates.

Only one major phase may be active at a time. Each phase moves through:

```text
investigate -> design -> implement -> verify -> release -> handoff
```

New questions and ideas are classified before they can affect execution:

```text
new idea or observation
        |
        +-- invalidates mission, safety, or a phase dependency
        |       -> controlled roadmap review
        |
        +-- blocks the active phase
        |       -> investigate inside the active phase
        |
        +-- belongs to a later phase
                -> record as a later-phase input; do not change active work
```

An active phase may be interrupted only by a constitutional contradiction, a safety
or integrity blocker, or evidence that its dependency order is impossible. Runtime
completion requires current code, tests, Git, and claim-specific evidence; a document
or NotebookLM artifact alone cannot close an implementation phase.

### Durable work invariant

Material planning and coordination must survive the conversation that produced it.
The canonical procedure is defined by
[`docs/work-governance-contract.md`](work-governance-contract.md). Roadmaps, phase
charters, evidence-backed plans, challenge outcomes, decisions, active tasks,
verification, and handoffs must be persisted under their designated authority when
they affect later work or another agent. Chat remains intake; raw conversation,
scratchpads, and private chain-of-thought are never project records.

There is one authority per kind of fact. Human-readable documents and
machine-readable records link to each other instead of becoming competing copies.
Agents must update or supersede the current artifact rather than creating a parallel
roadmap, task tracker, or decision history.

## Active program sequence

### AOS-13 — Architectural Archaeology and Re-baseline

Status: **Active investigation; roadmap approved, research artifacts not yet
completed.**

Purpose: reconstruct the strongest available account of the legacy Agent OS, compare
it with V9.1/AOS-12.3, detect regressions and mission drift, and establish the
constitutional baseline for all later work before changing runtime architecture.

Work:

- Partition evidence into legacy conceptual history, tracked V7/V8 snapshots, the V9
  transition, current canonical source/runtime, and user-confirmed future intent.
- Reconstruct removed or compressed capabilities such as Mission Before Build,
  Constitution First, intent discovery, specification, context engineering, and
  planning without treating contaminated project copies as canonical authority.
- Classify every material claim as `VERIFIED`, `INFERRED`, `UNKNOWN`, or `REJECTED`.
- Produce a legacy architecture reconstruction, current architecture assessment,
  capability regression register, comparison matrix, mission-drift assessment, and
  proposed future constitution under one reviewed `docs/evolution/**` structure.
- Establish the repository-local durable-work contract and maintain an AOS-13 phase
  dossier that links objectives, workstreams, evidence, challenges, decisions, active
  tasks, and exit gates without duplicating their canonical authorities.
- Create one owned NotebookLM notebook dedicated to architecture evolution. Maintain
  a source manifest with era, path or commit, hash, authority, source ID, and date.
- Use NotebookLM Studio for a Vietnamese report, structured comparison table, mind
  map, and slide deck. Treat every Studio artifact as advisory synthesis and reconcile
  it against Git/source evidence.

Exit gate:

- Every critical historical/current claim has evidence or an explicit uncertainty
  label.
- Preserved, improved, removed, regressed, and intentionally rejected capabilities
  are distinguishable.
- The assessment answers whether the current system departed from its original
  mission and which losses must be restored.
- A fresh agent can locate the active phase dossier and distinguish planned,
  challenged, decided, active, verified, deferred, and superseded work without old
  conversation.
- A reviewed target constitution and dependency order exist before AOS-14 design.

### AOS-14 — Project Genesis and Constitution

Purpose: restore a native, machine-readable project-definition lifecycle instead of
depending on optional vendor skills or narrative memory.

The project-owned Genesis contract must represent:

- identity, problem, primary users, and why-now evidence;
- project inputs, core transformations, outputs, and desired user outcomes;
- success measures, acceptance evidence, and explicit failure conditions;
- scope, non-goals, invariants, constraints, assumptions, and unknowns;
- authority for each fact plus controlled evolution and supersession.

The agent should derive evidence-backed fields from the repository and ask the owner
only for high-impact product truth that cannot be inferred safely. Core owns the
schema, validation, lifecycle, templates, and projections; each consumer owns its
actual constitution.

Exit gate:

- Missing, draft, confirmed, stale, conflicting, and contaminated constitution states
  are detected deterministically.
- A fresh agent recovers the confirmed Genesis contract and flags implementation or
  roadmap work that contradicts it.
- No project-specific Genesis data enters the universal release payload.

### AOS-15 — Long-Horizon Context Continuity

Purpose: preserve the right project knowledge across agents, machines, schema
generations, and long periods of inactivity.

Work:

- Make Genesis concepts first-class context records and define the critical-record
  recovery contract.
- Make phase, plan, challenge, decision, task-graph, verification, and handoff
  references first-class durable-work records with explicit authority and
  supersession semantics.
- Add schema evolution, migration, durable references, retention, archival, repair,
  offline export/restore, corruption detection, and dangling-reference diagnosis.
- Preserve source authority and supersession through summarize-and-archive
  compaction; never silently delete mission, decisions, active work, or handoffs.
- Add clean-clone recovery, partial-loss reconstruction, and simulated multi-year
  migration fixtures.

Exit gate:

- Fresh recovery returns every critical record defined by the current contract.
- Old schemas migrate without silent semantic loss.
- Wrong-project, stale, corrupt, contradictory, and incomplete memory cannot become
  authority.

### AOS-16 — Governed Autonomous Reasoning

Purpose: let agents choose better development paths without silently redefining the
owner's mission or exceeding the approved risk envelope.

Work:

- Goal hierarchy, objective functions, constraints, assumptions, confidence, and
  uncertainty.
- Generator-critic comparison, alternative ranking, durable plan/challenge/decision
  receipts, stop rules, retry budgets, and escalation policy. Receipts preserve
  evidence and rationale sufficient for review, never private chain-of-thought.
- Explicit separation between owner-controlled constitution and autonomous
  operational reasoning.

Exit gate:

- Major decisions expose alternatives, evidence, uncertainty, and rejection reasons.
- The agent can challenge a proposed implementation while preserving owner intent.
- Low-confidence or irreversible decisions escalate instead of being guessed.

### AOS-17 — Multi-Agent Orchestration

Purpose: automate task decomposition, delegation, coordination, validation, and
handoff across concurrent agents.

Work:

- Dependency-aware task graphs and bounded task sizing.
- Role and subagent selection based on task need, not fixed ritual.
- Scope leases, base commits, overlap detection, budgets, timeout, retry,
  cancellation, and crash recovery.
- Durable task-graph state, independent validators, evidence merging, conflict
  handling, and durable handoffs.

Exit gate:

- Agents do not duplicate or overwrite overlapping work silently.
- Delegated claims are independently verified before completion.
- Loss of one agent does not lose the active task, evidence, risks, or next action.

### AOS-18 — Self-Evaluation and Controlled Learning

Purpose: learn from outcomes without unsafe autonomous Core self-modification.

Work:

- Redacted outcome telemetry and decision-quality review.
- Failure taxonomy, repeated-failure detection, routing and plan quality evaluation,
  unused/misleading memory diagnosis, and evidence-backed improvement proposals.
- Shadow evals and regression additions before a proposed behavioral change can
  enter a release transaction.

Exit gate:

- The OS can explain what failed, why, whether the failure is recurrent, and what
  evidence supports an improvement.
- Learning creates reviewable proposals and evals, not silent policy mutation.

### AOS-19 — Scale, Resilience, and Portability

Purpose: prove that the architecture survives realistic growth and failure.

Work:

- Large repositories, thousands of context records, concurrent agents, constrained
  token budgets, and bounded latency.
- Partial corruption, stale plans, interrupted writes, connector outages, missing
  tools, old schema generations, and unsupported-client degradation.
- macOS, Linux, Windows, reproducible packaging, and offline core operation.

Exit gate:

- Performance budgets and failure-recovery targets pass defined load and fault
  suites.
- Optional GitHub, NotebookLM, MCP, UI, or client connectors cannot break core boot,
  recovery, or active routing.

### AOS-20 — Control Center and Personalization

Purpose: make mission, memory, automation, decisions, permissions, task graphs, and
recovery understandable and adjustable without exposing raw internal files.

Work:

- Project Genesis and mission-health surfaces.
- Current phase, task graph, agent/subagent state, decision explanations, memory
  freshness, conflicts, recovery, and rollback.
- User-owned automation levels, approval/risk budgets, preferences, and accessible
  failure explanations.

Exit gate:

- UI, CLI, and read-only MCP present the same domain state.
- Personalization cannot bypass Core hard safety or project ownership.
- A non-maintainer can understand why the OS acted and how to recover safely.

### AOS-21 — Real-World Maturity Proof

Purpose: replace synthetic confidence with field evidence.

Work:

- At least three unrelated real projects in addition to disposable fixtures.
- Fresh recovery on multiple sessions, machines or accounts, and supported clients
  when external prerequisites permit.
- Real multi-agent coordination, legacy migration, fault injection, long-horizon
  replay, and owner usability review.

Exit gate:

- Evidence-backed score is at least 9.2/10 overall.
- No critical dimension is below 9.0; Project Genesis, Context Continuity, and Safety
  are each at least 9.5.
- No unresolved P0 blocker remains, and real-consumer evidence supports the score.

### AOS-22 — Skill Intelligence and Assembly

Status: **Deferred until AOS-14 through AOS-21 fundamentals pass.**

Resume broad skill discovery and assembly only after the OS can determine its actual
capability gaps from a stable mission, long-lived context, reliable routing,
orchestration outcomes, and self-evaluation evidence. Existing supply-chain and
approval gates remain active while this phase is deferred.

## Maturity scorecard

Near-maximum maturity is judged by evidence in eleven dimensions; feature count and
document volume do not increase the score by themselves.

| Dimension | Required proof |
| --- | --- |
| Project Genesis | Mission, inputs, outputs, outcomes, success, and non-goals have a validated contract |
| Context continuity | Clean-clone recovery, migration, contamination, and partial-loss tests |
| Work governance | Roadmap, phase, plan, challenge, decision, task, verification, and handoff authorities remain linked and recoverable |
| Decision intelligence | Alternatives, evidence, confidence, and escalation are observable |
| Multi-agent orchestration | Decomposition, leases, independent validation, and handoff work under concurrency |
| Safety and ownership | Permission boundaries, transaction rollback, and project isolation hold |
| Reliability | Failure injection and recovery targets pass |
| Scale and efficiency | Large-context/task workloads remain within budgets |
| Explainability and UX | Owner can understand state, decisions, and recovery without internal archaeology |
| Portability | Multiple projects, operating systems, and supported clients are evidenced |
| Evolvability | Schema/release upgrades preserve constitutional meaning and application-owned data |

## Deferred and parallel tracks

- **Private-beta operation:** continue gathering real-consumer evidence without
  changing this active phase order.
- **Public publication:** remain inactive until the owner selects a project license,
  the public-boundary review passes, and publication is explicitly approved.
- **Application product work:** LiveTube and other consumer feature development stay
  outside the canonical Agent OS program unless used as an explicitly bounded field
  fixture.

## Fixed defaults

- Local web Control Center, not an IDE-specific extension.
- Event-driven and manual discovery; no hidden background daemon.
- Agent research and evaluation are automatic; release activation requires approval.
- GitHub and NotebookLM are optional research connectors, never boot authorities.
- No automatic install, commit, push, publish, or execution of upstream scripts.
- `project-local` candidates remain consumer-owned and are never activated into the
  canonical distributable portfolio.
