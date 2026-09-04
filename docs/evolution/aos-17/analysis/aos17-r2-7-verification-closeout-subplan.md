# AOS17-R2.7 — Verification và closeout subplan

Parent: [R2.7 closeout plan](aos17-r2-7-singular-identity-recovery-closeout-plan.md).

Dependency: R1 durable handoff. Nodes execute `V1 → V2 → C1 → H1`.

## V1 — focused O1–O18 runtime verification

Create a bounded driver that executes and hashes the underlying focused drivers with
hard timeout `120s`, heartbeat `≤15s`, process-tree kill, one attempt, retry `0`:

1. O1 four-kind singular missing ID strict-preflight rejection.
2. O2 four-kind explicit null rejection.
3. O3 wrong-kind-only rejection.
4. O4 invalid type/empty/malformed rejection and canonical positive.
5. O5 raw plan rejects before runtime creation.
6. O6 manual hash-consistent plan rejects in `_validate`.
7. O7 raw no-admission apply rejects with zero residue.
8. O8 explicit admission, including matching `None`, rejects before runtime/lock.
9. O9 public service plan/apply remains fail closed.
10. O10 direct-plural missing/null reason precedence remains identity mismatch.
11. O11 matching malformed plural remains state-target noncanonical.
12. O12 generic nested non-state JSON remains legal and authority-neutral.
13. O13 tolerant path-only historical interpretation remains unchanged.
14. O14 malformed singular recovery fails closed and preserves exact bytes.
15. O15 canonical recovery positive remains intact.
16. O16 rejected mutation cannot create certificate lineage/currentness.
17. O17 exact-256/F05 composition remains closed.
18. O18 F01A/F01B/F03/F06/F02 and Root A remain closed.

Persist machine evidence only after all oracles pass on the exact content checkpoint.
Do not turn correlated Codex execution into an independence claim.

## V2 — integrated regression floor

Execute the new focused driver, R2.6 and R2.5 focused drivers, full relevant
orchestration suite, recovery shards, exact-256/F05, certificate capacity/Root A,
behavioral, portability, package/update/application-state and current manifest/core
checks. Shard any aggregate over ten minutes. Evidence records exact HEAD, command,
driver/case totals, duration, timeout/retry/hosted counts and stdout SHA-256.

Acceptance: zero observed critical failure in the declared local envelope, no changed
semantic outside R2.7 and no stale/generated drift. This is not hosted or independent
proof and does not accept AOS-17.

## C1 — cumulative adversarial correlated self-review

Resolve `.agents/workflows/reviewer.md`; review normative AOS-17 history plus all
R2.x remediation through exact V2 checkpoint. Falsify missing/null ID via every raw
boundary, direct-plural reason ordering, generic JSON ownership, tolerant classifier,
all recovery A–D candidates, residue/currentness/certificate creation, F05 exact-256,
Root A and closed roots. Disclose `correlated-codex-self-review` and return only
`PASS`, `PASS_AFTER_REMEDIATION` or `REMEDIATION_REQUIRED`.

`REMEDIATION_REQUIRED`, `NEW_ROOT`, scope/authority widening or an unbounded finding
blocks H1 and triggers Team Lead return.

## H1 — terminal alignment

After C1 pass, update only current status, roadmap, phase charter, parent plan and
terminal handoff to:

`AOS-17 R2.7 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.7 AUDIT`.

Then perform canonical Context alignment/handoff/refresh and verify Lifecycle
`BOUND`, Genesis confirmed, Context `FRESH`, active task count `0`, clean Git, hosted
dispatch `0`, automatic retry `0`, Codex push `0` and AOS-18 unopened. Do not claim
R2.7/AOS-17 accepted, complete, Local-Verified Baseline, verified release or
independent verification.
