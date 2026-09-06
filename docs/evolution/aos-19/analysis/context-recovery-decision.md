# AOS19 R0 — Context interrupted apply reconciliation

Owner Codex; [reproduced F0](context-crash-findings.md), frozen Root02 in [charter](../phase-charter.md).
Decision: reuse existing pending plan before/after image and same kernel lock; bounded
`_runtime/context-memory/active-transaction.json` records plan hash and predetermined receipt
identity before first target write. This is transaction recovery metadata, not analytical
state/cache or second canonical store. Existing application-owned authority unchanged.

Alternative infer interruption from matching before/after bytes rejected: competing writes
or ABA lack ownership proof. Always rollback rejected: receipt may prove lost-response
completion. Always finalize rejected: mixed targets may not satisfy health/operation contract.
No expiry bypass for fresh execution: recovery has separate explicit confirm/current HEAD/
core/project guards; expired operation can be restored, not newly executed without authority.

Apply refuses new writes when journal exists. Recovery holds same kernel lock, checks bounded
journal/plan hashes, validates original operation on pinned before-image, exact HEAD/project/
Core binding, writable safe paths and current bytes belonging to before/after set. Any unknown
bytes/receipt/authority fail closed; no force repair. Legacy no-journal interruption is not
silently adopted. Pending without receipt rolls back exact before-image; valid receipt with
all after bytes finalizes original plan without duplicating effect/receipt. Already applied
plan must have valid receipt. Failed-plan/receipt contradiction fails closed.

Recovery interruption leaves marker, so next explicit recovery verifies partial restoration
and completes safely. Marker clears only after terminal plan write; new apply cannot race
between journal detection and target mutation. Acknowledgement remains return ok after
receipt and terminal-plan writes; lost response can be reconciled from journal/receipt.
After complete applied/no journal, normal duplicate apply rejects PLAN_NOT_PENDING.

Support: same-host cooperative writers, process death, local filesystem rename/lock semantics;
no power-loss/network-FS/external exactly-once. Unknown uncooperative mutation stops repair.
Runtime directory removal loses local journal and therefore recovery proof; committed A2
state remains Git portable, ephemeral unfinished operation not magically clone-durable.

Task `aos19-r0-context-recovery`: exact recovery.py/test_recovery.py/facade/topology/doc/charter,
source-test<=490 lines, docs<=200,data<=6000,cases<=18,120s/command,concurrency1.
Facade changes additive bounded delegation/CLI/marker guards only, no large-file restructure.
Generated manifest and Context transaction paths separate. Review correctness/security
critical: source/plan/receipt/HEAD tamper, live lock, partial state, crash during recovery,
ack preservation and repeat recovery tested. Correlated review, no independent proof.
Rollback implementation via reviewed revert after resolving active transaction markers;
never remove active journal merely to bypass guard. Required final primitive capacity replay.

Final Review **PASS**, correlated source/security review. Actual test_recovery16/16 PASS:
first/all-target rollback, receipt finalize, ack preserved/replay rejection, recovery crash
and replay, no confirm/foreign plan/BUSY/new apply blocked, byte/HEAD/journal/receipt tamper.
Existing transaction-lock6/6 and task-ledger-v2-transition14/14 PASS; governance2/2 PASS.
No root direct-file growth40→40; primitive capacity PASS. Remaining compound/load/hosted
and unsupported failure classes are not resolved by these unit/process fixtures.
