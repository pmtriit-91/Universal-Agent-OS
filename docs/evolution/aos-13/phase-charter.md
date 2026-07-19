# AOS-13 Phase Charter

- Phase: AOS-13 — Architectural Archaeology and Re-baseline
- State: active investigation
- Roadmap authority: [`docs/roadmap.md`](../../roadmap.md)
- Work-governance authority: [`docs/work-governance-contract.md`](../../work-governance-contract.md)
- Task authority: [`.agents/project/context/active-tasks.json`](../../../.agents/project/context/active-tasks.json)
- Base commit: `354aa1ea61ed18ca65933629d9ecfd20c8751083`

## Problem

The current system has strong verified engineering foundations, but its relationship
to the original Agent OS mission has not been reconstructed rigorously. Continuing
runtime expansion before that comparison risks preserving regressions, rebuilding
discarded ideas blindly, or creating disconnected structures in response to isolated
chat observations.

## Objective

Build an evidence-classified account of legacy, transitional, current, and intended
future architecture; identify preserved strengths, regressions, rejected concepts,
and mission drift; then produce a reviewed target constitution and dependency order
for AOS-14 onward.

## Inputs and authority

- Git history and tracked legacy snapshots: primary historical evidence.
- Current canonical source, tests, manifests, and runtime behavior: primary current
  evidence.
- User-confirmed intent: authority for desired outcomes and owner-controlled values.
- Contaminated project copies: forensic evidence only.
- NotebookLM and Studio artifacts: advisory synthesis only.

Every material claim is labeled `VERIFIED`, `INFERRED`, `UNKNOWN`, or `REJECTED` and
links to its evidence.

## Workstreams

| ID | Workstream | State | Durable output |
| --- | --- | --- | --- |
| AOS13-W0 | Work-governance foundation | Implemented for canonical workspace; universalization pending | Work Governance Contract and this phase charter |
| AOS13-W1 | Evidence inventory and era partition | Planned | Source manifest with provenance and authority |
| AOS13-W2 | Legacy architecture reconstruction | Planned | Evidence-classified legacy report |
| AOS13-W3 | Current architecture assessment | Planned | Current-system report and capability map |
| AOS13-W4 | Regression and mission-drift comparison | Planned | Comparison matrix and regression register |
| AOS13-W5 | NotebookLM independent synthesis | Planned | Owned notebook manifest and reconciled Studio artifacts |
| AOS13-W6 | Target constitution and dependency review | Planned | Proposed constitution, challenge record, and reviewed phase order |

Detailed task ownership and scope belong only in the active-task ledger. This table
is a phase-level navigation index, not a second task tracker.

## Challenge findings

- **Blocker resolved:** chat-only roadmap and phase planning would not survive a fresh
  session. The canonical roadmap, work-governance contract, phase charter, and active
  task now provide physical authorities.
- **Material risk:** legacy evidence may be contaminated by consumer-project facts.
  Mitigation: explicit era and authority classification before synthesis.
- **Material risk:** NotebookLM can produce coherent but unsupported narratives.
  Mitigation: reconcile every material claim against Git or source evidence.
- **Material risk:** documentation growth can create parallel authorities.
  Mitigation: one authority per concern, linked projections, and phase-scoped files
  created only when evidence exists.
- **Follow-up:** universal schemas and automation belong to AOS-15 through AOS-17;
  they must not be implemented prematurely during AOS-13 investigation.

## Non-goals

- No Agent OS runtime redesign or feature implementation during archaeological
  investigation.
- No restoration of a legacy capability solely because it existed before.
- No raw chat, prompts, private chain-of-thought, or unverified NotebookLM claims as
  project authority.
- No broad skill assembly before AOS-22.

## Exit gates

- Critical historical and current claims have evidence or explicit uncertainty.
- Preserved, improved, removed, regressed, and rejected capabilities are distinct.
- The mission-drift assessment and target constitution are reviewed.
- Later phase dependencies are justified by evidence.
- A fresh agent can recover the phase purpose, current workstreams, risks, evidence,
  unresolved work, and next action without old conversation.

## Next action

Create the evidence inventory and source manifest for AOS13-W1 before asking
NotebookLM to synthesize the architecture history.
