# AOS17-R2.5 — Verification và closeout subplan

Parent: [R2.5 closeout plan](aos17-r2-5-canonical-target-closeout-plan.md).

Dependency: B1 durable handoff. Nodes execute `V1 → V2 → C2 → H1`.

## V1 — focused runtime verification

Outcome: machine evidence chứng minh O1–O16 trên exact content checkpoint.

Oracle set:

1. nested plural target rejects zero-write;
2. deep plural target rejects zero-write;
3. shadow singular rejects zero-write;
4. singular-under-plural rejects zero-write;
5. repeated distinct attempts leave no target/certificate/runtime residue;
6. manually constructed plan rejects before mutation;
7. same-ID canonical target remains admissible after rejected attempts;
8. fresh service has no artifact/currentness from rejected attempts;
9. nested child + exact256 returns explicit conflict and preserves bytes;
10. clean exact256 count-neutral bootstrap remains functional;
11. shadow control has no currentness/capacity regression;
12. graph/lease/attempt/validation negative parity;
13. canonical singular supersession remains legal;
14. canonical direct plural exact targets remain legal;
15. generic non-state nested transaction remains legal;
16. historical noncanonical recovery fails closed, preserves bytes and creates no
    new certificate/currentness.

Forecast: one focused integration driver, machine evidence JSON, optional bounded
summary and generated manifest. Nếu vượt `20` cases hoặc `500` source/test line thì
split mechanical shard trước mutation.

## V2 — integrated local verification

Run focused R2.5, full orchestration, F01A/F01B/F03/F06, F02, Root A, behavioral,
portability, package/update/application-state, lifecycle/Core/Genesis và docs
governance. Aggregate trên mười phút chia shard; attempt một, automatic retry `0`,
hosted dispatch `0`. Evidence chỉ claim local declared envelope.

## C2 — fresh cumulative adversarial review

Resolve reviewer workflow và falsify service-only, plan-only, apply-time,
certificate-lineage recreation, exact256 unexpected-child misclassification, global
classifier tightening, recovery auto-finalization, generic nested regression,
closed-root regression và `NEW_ROOT` absence. Reviewer relation là correlated Codex
self-review, không phải independent Team Lead acceptance.

Verdict chỉ `PASS`, `PASS_AFTER_REMEDIATION` hoặc `REMEDIATION_REQUIRED`.

## H1 — terminal alignment

Chỉ khi C2 pass, align verification evidence, cumulative review, phase charter,
roadmap, current status, terminal handoff và Context projection đến ceiling:

`AOS-17 R2.5 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.5 AUDIT`.

Không claim AOS17 COMPLETE, Team Lead acceptance, accepted Local-Verified Baseline,
verified release, hosted proof hoặc AOS18 authority. Final state cần Lifecycle
`BOUND`, Genesis confirmed, Core exact, Context `FRESH`, active task count `0`, no
push, hosted dispatch `0` và automatic retry `0`.
