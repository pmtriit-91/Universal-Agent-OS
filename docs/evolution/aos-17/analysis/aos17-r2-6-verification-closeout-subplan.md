# AOS17-R2.6 — Verification và closeout subplan

Parent: [R2.6 closeout plan](aos17-r2-6-canonical-identifier-closeout-plan.md).

Dependency: S1 durable handoff. Nodes execute `V1 → V2 → C2 → H1`.

## V1 — focused O1–O16 runtime verification

1. O1: shared contract reject malformed direct-plural ID cho cả bốn kind.
2. O2: matching malformed filename stem/document ID vẫn reject.
3. O3: normal plan reject trước mọi runtime state.
4. O4: manually constructed/hash-consistent malformed plan bị `_validate`/apply chặn.
5. O5: apply có admission reject với zero fresh-runtime residue.
6. O6: apply không admission reject, không runtime/target/receipt.
7. O7: canonical direct plural positive của bốn kind vẫn legal.
8. O8: canonical singular với valid bound identity vẫn legal.
9. O9: filename/document mismatch giữ đúng distinct reason.
10. O10: generic nested non-state JSON legal và không nhận state authority.
11. O11: historical malformed recovery fail closed, preserve bytes.
12. O12: graph detector báo explicit conflict cho malformed direct child và vẫn
    direct-only.
13. O13: clean exact-256 giữ count-neutral.
14. O14: same-ID certificate-lineage regression vẫn bị ngăn.
15. O15: F05 old causal composition không tái xuất hiện.
16. O16: Root A và toàn closed-root floor không regression.

Table-driven subcases được dùng để phủ equivalence class mà không tạo test explosion.
V1 tạo focused machine evidence trên exact content checkpoint; tối đa `20` executable
oracle, `500` source/test line, hard timeout theo shard `120s`, retry `0`.

## V2 — integrated local regression

Run new R2.6 identifier/transaction tests, current R2.5 focused verification, full
orchestration suite phù hợp shared contract, certificate-capacity/Root A, exact-256
bootstrap, recovery shards, behavioral, portability và package/update/application-
state checks cần thiết. Aggregate trên mười phút phải shard. Evidence chỉ claim zero
observed critical failure trong declared local envelope; hosted dispatch `0`.

## C2 — fresh cumulative adversarial self-review

Resolve reviewer workflow và chủ động falsify schema-derived authority drift,
four-kind inference, plan-only/service-only/certificate-only enforcement,
apply-without-admission mutation, runtime residue, global tolerant-classifier change,
generic JSON ownership creep, recovery blessing, F05 composition, closed-root/Root-A
regression và `NEW_ROOT` absence. Reviewer relation là `correlated-self-review`,
không claim independent proof. Verdict chỉ `PASS`, `PASS_AFTER_REMEDIATION` hoặc
`REMEDIATION_REQUIRED`.

## H1 — terminal evidence và authority alignment

Chỉ khi C2 pass, align verification evidence, cumulative review, phase charter,
roadmap, current status, terminal handoff và Context projection đến ceiling:

`AOS-17 R2.6 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.6 AUDIT`.

Handoff có thể ghi `TL-GOV-01` là separate bounded prerequisite trước AOS-18 để không
mất requirement, nhưng không implement hay rewrite historical artifacts. Final state
cần Lifecycle `BOUND`, Genesis confirmed, Core exact, Context `FRESH`, active task
count `0`, push `0`, hosted dispatch `0`, automatic retry `0`. Không claim AOS-17
accepted/complete, accepted Local-Verified Baseline, verified release hoặc AOS-18
opened.
