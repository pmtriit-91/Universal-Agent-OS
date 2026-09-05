# Bootstrap — V9.1.0

Use the smallest authority sufficient for the current lifetime. The normative
task/currentness rules live in the repository work-governance contract; this file is
their release-owned boot projection.

## SESSION — stable orientation

On first repository access in a session, or after an evidence-based invalidation:

1. invoke the read-only lifecycle doctor and read `runtime-kernel.md`;
2. apply `UNBOUND`, `BOUND`, or `DEGRADED` permissions before project context;
3. when `BOUND`, inspect Project Genesis source and bounded projection health; load
   constitutional claims only from a `confirmed` source whose evidence, receipt,
   revision, and projection hash are current;
4. when a project Context Memory manifest exists and project context is needed, run
   its read-only doctor and load hot context only when it is `FRESH`.

Genesis and Context Memory remain independent lifecycles. Never use missing, draft,
stale, conflicting, contaminated, or projection-mismatched data as authority.
Orientation may be reused within the live session while its backing evidence remains
current. A new chat message alone does not require full boot replay. Do not persist a
session-valid flag, global boot cache, TTL, or preflight state.

## REQUEST — intent and risk

For every request, classify enough intent and risk to distinguish explanatory or
read-only inspection from durable or mutating work. This classification is an early
routing decision, not task or permission authority. Read-only work may stop after
sufficient orientation, source inspection, and request classification.

## TASK — activation and admission

Durable or mutating work uses the existing canonical task ledger, owner, exact scope,
base/currentness, acceptance, and handoff contracts. Before implementation mutation,
apply the repository Capacity Gate with a bounded envelope for outcome, writable
scope, source/test size, cases, runtime/watchdog, checkpoint, and handoff. A crossed
threshold returns `STOP_AND_SPLIT`.

Keep workflow-local orientation, including the Advanced Agent Loop `Orient` step; it
examines task-specific source and constraints and is not replaced by session
orientation. Resolve at most one internal workflow and one primary capability when
needed, then inspect current source and direct dependencies.

Before opening or decomposing a dependent major phase, preparing a phase release, or
performing final phase handoff, inspect work-governance and verified hot context. If
the Cumulative Phase Review Gate is due, missing, or `REMEDIATION_REQUIRED`, select
the reviewer workflow and block transition until `PASS` or
`PASS_AFTER_REMEDIATION`.

A successor session or agent continues the same canonical task when a clean committed
checkpoint and current task authority permit it. It must not create a duplicate task
because session or account identity changed. Dirty, uncommitted, ambiguous,
contradictory, unexpectedly diverged, or unprovable inherited state fails closed with
`STOP_AND_REPORT`.

## MUTATION — currentness at the use boundary

Immediately before each protected mutation batch or transaction, revalidate only the
applicable volatile facts on which that mutation relies:

- the canonical task still permits continuation and its owner, exact scope, writable
  scope, Capacity envelope, and acceptance still cover the batch;
- task base/currentness satisfies existing task-ledger continuation semantics;
- relevant HEAD, source target, and user worktree changes have not invalidated the
  batch assumptions;
- required intent, permission, confirmation, and transaction gates remain valid;
- Lifecycle, Genesis, or Context Memory health when the mutation depends on that
  authority.

HEAD equality is freshness evidence, not a lock, and the original session HEAD is not
a universal task-base invariant. Repeat the barrier after pause/resume, sequential
session or agent continuation, known external publication or source mutation, task
continuation/rebind, active-task authority change, lifecycle/Genesis/Context change,
or entry into another protected mutation boundary whose assumptions may be stale.
This is not a full boot before each edit.

FAST mutation still requires applicable task admission, currentness, permission, and
safety gates. Execute only authorized work, validate in proportion to risk, and
report evidence. Do not scan all workflows or vendor skills.

Read-only forensic inspection remains available when explicitly authorized, but
untrusted project context cannot become authority. If the lifecycle engine or root
bridge is unavailable, report the discovery failure and stay in safe read-only mode.
