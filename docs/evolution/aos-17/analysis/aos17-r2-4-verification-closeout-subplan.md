# AOS17-R2.4 — Verification và closeout subplan

Parent: [R2.4 closeout plan](aos17-r2-4-root-b-closeout-plan.md).

Dependency: R1 durable handoff. Nodes execute `V1 → C1 → H1`.

## V1 — fresh integrated verification

Outcome: machine-readable evidence chứng minh O1–O12 trên exact content checkpoint;
không claim phase acceptance.

Required oracle set:

1. bootstrap precommit crash matrix ở năm stage, runtime deletion, same/changed authority;
2. R2.3 legacy ambiguous HISTORY fail closed, zero authority election;
3. repair terminal-history recovery sau canonical drift;
4. gen1/gen2 lease full chain với head2 preserved;
5. public graph identity alias zero-write reject;
6. persisted plural parity graph/lease/attempt/validation;
7. counts 255/256/257/258, exact-256 không durable 257;
8. repair first decrement và terminal replay no-op;
9. crash after LIVE removal rồi retry không false decrement;
10. Root A 4097 surviving recovery, no #4098;
11. full orchestration, behavioral, portability và package/update preservation;
12. adapter parity chỉ cho existing exposed surfaces.

Forecast scope: one focused R2.4 integration driver, machine evidence JSON, optional
bounded summary driver, generated manifest. Nếu >20 cases hoặc >500 source/test lines,
`STOP_AND_SPLIT` thành independent shards trước mutation. Commands dùng declared
`120s` default hoặc existing versioned driver ceiling, heartbeat ≤15s, process-tree
kill, attempt một, retry `0`, hosted dispatch `0`.

## C1 — fresh cumulative adversarial review

Outcome: correlated Codex review cố falsify precommit non-authority/recovery,
terminal irreversibility, drift cleanup, head2 preservation, plural identity,
exact-256 escape, replay truth, Root A 4097/no4098, unchanged F02 và NEW_ROOT absence.

Scope forecast: existing cumulative Markdown/JSON authorities plus generated manifest;
source/test `0`. Verdict chỉ `PASS`, `PASS_AFTER_REMEDIATION` hoặc
`REMEDIATION_REQUIRED`. Correlation phải disclosed; không gọi self-review là Red/Blue
independent review.

## H1 — terminal authority alignment

Outcome: align current status, roadmap projection khi cần, phase charter, evidence
registry, terminal handoff và Context Memory đến exact maximum status:

`AOS-17 R2.4 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.4 AUDIT`.

H1 không được claim AOS17 COMPLETE, Team Lead acceptance, accepted Local-Verified
Baseline, verified release, hosted proof hoặc AOS18 authority. Final state yêu cầu
Lifecycle `BOUND`, Genesis confirmed, Core exact, Context `FRESH`, active task count
`0`, no push và hosted dispatch `0`.
