# Durable Work Governance Contract

Status: active repository policy

## Purpose

Make material work recoverable, reviewable, and scientifically traceable across
sessions and agents. A conversation can introduce an idea, but it cannot be the only
place where an accepted plan, challenge outcome, phase boundary, task assignment,
decision, verification result, or handoff exists.

This contract governs the canonical Universal Agent OS source workspace now. AOS-15
through AOS-17 will generalize its record schemas, lifecycle automation, fixtures,
and projections for consumer repositories.

## Safety and privacy boundary

Persist conclusions and the minimum rationale needed to review them. Do not persist:

- raw conversations or raw prompts by default;
- private chain-of-thought, hidden scratchpads, or unfiltered model deliberation;
- secrets, credentials, unnecessary personal data, or unredacted external content;
- speculative statements presented as verified facts.

Durable reasoning evidence consists of claims, sources, assumptions, alternatives,
challenge findings, constraints, uncertainty, decisions, and acceptance results.

## Authority map

| Concern | Canonical authority | Rule |
| --- | --- | --- |
| Mission and project definition | Project Genesis contract after AOS-14 | Owner-confirmed constitutional truth; never inferred silently |
| Phase order, purpose, and exit gates | `docs/roadmap.md` | Exactly one master roadmap |
| Current verified state | `docs/context/current-status.md` | Evidence-backed status, not future intent |
| Active phase working model | `docs/evolution/<phase-id>/phase-charter.md` | Links to authorities; does not copy their full contents |
| Active task ownership and scope | `.agents/project/context/active-tasks.json` | Machine-readable coordination authority |
| Durable decisions and challenges | Phase dossier during AOS-13; governed receipts after AOS-16 | Record alternatives, evidence, outcome, and supersession |
| Verification evidence | Git, tests, source evidence, and `docs/evidence/**` where a durable report is needed | Claims identify exact evidence; documents alone do not prove runtime behavior |
| Handoffs | `.agents/project/context/handoffs/**` | Hash-verifiable outcome, risks, next action, and evidence |
| Recovery projection | Context Memory and generated Project Memory skill | Projection only; cannot override its sources |
| Research synthesis | NotebookLM or external research artifact | Advisory only; reconcile against canonical evidence |

When a human-readable artifact and a machine-readable record describe the same work,
one is designated authority and the other stores an ID or link. They must not evolve
as independent copies.

## Required lifecycle

```text
intake
  -> classify against mission and roadmap
  -> persist or update the phase charter and evidence-backed plan
  -> challenge assumptions, risks, dependencies, and alternatives
  -> decide, defer, reject, or request owner truth
  -> claim bounded tasks with owner, scope, base commit, and acceptance gates
  -> execute and attach evidence
  -> verify claims independently where risk warrants
  -> update current state
  -> hand off or close
  -> supersede or archive without silent deletion
```

If writes are not authorized, the agent may analyze in chat but must label the result
ephemeral and must not claim that the project can recover it later.

## Persistence trigger

Create or update a durable artifact when work does any of the following:

- changes mission, scope, roadmap order, phase status, architecture, public contract,
  data model, security boundary, permission, or acceptance criteria;
- spans another session or agent;
- creates, decomposes, delegates, blocks, cancels, or completes a material task;
- selects among meaningful alternatives or rejects a credible option;
- records an unresolved risk, assumption, unknown, failure, or follow-up that can
  affect later work;
- claims an implementation, migration, release, or recovery result.

Do not create a durable artifact for transient narration, routine command output that
does not support a claim, or a reversible micro-choice with no downstream effect.

## Minimum durable record

A material artifact records only the fields relevant to its type, selected from:

- stable ID, title, type, lifecycle state, owner, and timestamps;
- project and phase binding, scope, base commit, dependencies, and affected authority;
- problem, objective, inputs, expected outputs, outcome, non-goals, and invariants;
- evidence references with claim status such as `VERIFIED`, `INFERRED`, `UNKNOWN`,
  or `REJECTED`;
- assumptions, constraints, risks, confidence, alternatives, challenge findings, and
  rejection reasons;
- acceptance gates, verification results, unresolved items, and next action;
- predecessor, supersedes, or replacement references.

The record should be compact enough for a fresh agent to load just in time. Evidence
is linked, not copied wholesale.

## Phase dossier

Each active major phase has one directory:

```text
docs/evolution/<phase-id>/
  phase-charter.md
  analysis/       # created only when evidence-backed analysis exists
  decisions/      # created only when a durable phase decision exists
  evidence/       # created only when evidence is not already authoritative elsewhere
  handoff.md      # created only when the phase is handed off or closed
```

`phase-charter.md` is the navigation surface for the phase. It records purpose,
boundaries, workstreams, dependencies, risks, outputs, exit gates, and links to the
task ledger and evidence. It must not become a second roadmap or task database.

## Anti-sprawl rules

1. One master roadmap, one current-status authority, one active-task ledger, and one
   phase charter per active phase.
2. Search for an existing authority before creating a file or schema.
3. Update or supersede an artifact instead of creating `copy`, `final-v2`, or an
   unlinked alternative.
4. Separate planned, approved, active, verified, released, deferred, rejected, and
   superseded states. A plan is never evidence of implementation.
5. Link to source evidence rather than duplicating large content.
6. Archive through an explicit supersession relationship; never silently erase a
   material decision, failure, risk, or handoff.
7. Keep application-owned records outside the release payload and preserve them
   during Core updates.
8. Generated summaries and UI views are projections, not new authorities.

## Challenge gate

Before activating a major plan or changing phase order, record:

- mission fit and observable user value;
- alternatives considered and why they were not selected;
- product, UX, architecture, scale, operational, cost, compliance, and black-swan
  risks that materially apply;
- assumptions and evidence gaps;
- rollback or recovery path;
- blockers, material risks, and follow-ups.

A blocker prevents activation. A material risk must have an owner or mitigation. A
follow-up is placed in the correct later phase rather than interrupting active work.

## Completion and handoff gate

Work is not complete because a chat response, plan, report, or NotebookLM artifact
says so. Completion requires claim-specific source, Git, test, runtime, or review
evidence and an updated authoritative state.

Work that another session or agent may need must end with a durable handoff containing
verified outcomes, unresolved risks, exact next action, relevant base or final commit,
and evidence references. A fresh agent must be able to continue without reconstructing
the conversation.

## Enforcement roadmap

- AOS-13 applies this contract to the canonical source workspace and validates the
  phase-dossier pattern through architectural archaeology.
- AOS-14 makes mission and project definition a machine-readable constitutional
  authority.
- AOS-15 adds portable durable-work schemas, migrations, freshness, recovery, and
  retention.
- AOS-16 generates and validates evidence-backed plan, challenge, and decision
  receipts.
- AOS-17 automates task graphs, delegation, leases, validation, and handoff.
- AOS-20 exposes the same authorities through Control Center without creating a
  parallel UI database.

The contract is fully operational for the universal release only when clean-clone and
multi-agent fixtures prove that all critical work records can be recovered without
old conversation and without loading raw chain-of-thought.
