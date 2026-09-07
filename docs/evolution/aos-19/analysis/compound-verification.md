# AOS19 V0 — Compound load × fault evidence

Owner Codex; task `aos19-v0-compound`; frozen cross-root boundary [E0](acceptance-envelope.md).
Machine records: [compound-verification.json](../evidence/compound-verification.json).
These are local same-host cooperative observations, not Team Lead acceptance.

## Cases and oracles

Eligible IDs are declared before dispatch. Useful progress means canonical effect exactly
once, receipt identity unique, `within_deadline=true`, and successor doctor FRESH.
Failed/starved work remains denominator. Context recovery uses existing transaction
journal/lock; no test-only global mutex, no automatic retry for unknown effects.

| Case | Compound condition | Result |
| --- | --- | --- |
| C1 | Medium growth tuple 200/8/32/2000 + first-write crash | PASS: rollback, protected records preserved, interrupted request resumed exactly once |
| C2 | 16 concurrent submissions + recovery process crash during rollback | PASS: denominator17 (16 concurrent + interrupted request), all effects once, 10.6585s |
| C3 | 16 concurrent submissions + receipt-finalization crash before response/replay | PASS: receipt finalized before dispatch, 16 replay attempts reject PLAN_NOT_PENDING, no duplicate, 9.6682s |
| C4 | History4095 + corruption + verified Git source repair + continuation | PASS: corruption hash mismatch, no deletion, 4096 records after explicit repair, continuation/handoff |

C1 uses medium growth setup and one interrupted eligible request; recovery returns
`rolled-back`, then explicit submit completes it. C2 starts a real recovery child,
waits for its signal, observes child exit74, explicitly recovers, starts the 16 concurrent children before the recovery child completes, then explicitly
recovers and resumes the interrupted request; the denominator is 17 including the interrupted request. C3 crashes after receipt creation;
recovery returns `finalized`; concurrent replay attempts are explicit and all reject
duplicate plan. C4 alters one declared segment, gets
`TASK_LEDGER_V2_SEGMENT_HASH_OR_SIZE_MISMATCH`, restores exact bytes from an acknowledged
Git HEAD path, then claims/handoffs a continuation; all prior segment hashes remain equal.

## Limits and review

All four shards use watchdog120s, heartbeat10s, zero automatic retry and process-tree
supervision. C2/C3 have concurrent denominator16; C2 total eligible denominator17.
The evidence records every outcome, retry count, recovery outcome and effect inventory;
no heartbeat/rejection counts as progress. Resource/public-operation budgets are covered
by [measurement contract](harness-measurement-contract.md), history/capacity by
[boundary findings](capacity-history-findings.md), and contention backoff by
[submission decision](bounded-submission-decision.md).

The source was changed after the initial C2/C3 probes to add protected-record byte
identity and exact source-hash checks; final C1/C2/C3 runs were rerun on that code.
The current C4 record was produced before the final compound source edit and must be
rerun after checkpoint if its source hash does not match. No claim is promoted from
stale output. Hosted/cross-platform/package/release evidence remains separate.

Final Review is correlated. C1–C4 PASS, W-real PASS, package/update checks, and the local
portability aggregate are the AOS19 local verification candidate; Team Lead cumulative review
and acceptance remain required. Hosted/cross-platform/release claims remain outside this candidate. No runtime resolver/router,
AOS18 D0, NotebookLM implementation or AOS20 opening is included.
