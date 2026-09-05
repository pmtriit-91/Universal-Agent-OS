# S1 — Epistemic Contract

Status: VERIFIED contract; owner Codex; predecessor [S0](s0-authority-reuse-map.md).
Authority: [full-goal plan](execution-plan.md), frozen roots trong [charter](../phase-charter.md).
Task `aos18-s1`; contract cho evaluator dự kiến, chưa runtime implementation.

## Subject và evidence envelope

Subject là `(kind, canonical ID, evidence hash/version)`; kind gồm task, attempt,
validation, mutation, handoff, incident, phase, eval_case. Không dùng task title, prompt,
account hoặc session làm identity. Một task có nhiều attempts/evaluations; không merge
chúng thành một episode. Evidence absent/corrupt/stale/unsupported trả bounded reason
và UNKNOWN; hash match chỉ chứng minh integrity, không semantic validity.

Năm chiều outcome độc lập: execution, task_completion, acceptance, safety_governance,
owner_outcome. Mỗi chiều có known fact, UNKNOWN hoặc NOT_APPLICABLE có lý do.
Ví dụ handoff hợp lệ chứng minh handoff recorded, không chứng minh task accepted;
oracle mismatch trong synthetic case chứng minh selection khác expected label, không
chứng minh owner harm. Không tổng hợp chúng thành generic success score.

## Claim lattice và falsification

| Claim | Evidence tối thiểu / rejection |
| --- | --- |
| OBSERVATION | Exact source/corpus identity + declared operation; source failure không thành negative outcome |
| REPEATED_OBSERVATION | Nhiều observation IDs phân biệt; duplicate ID không tăng count |
| RECURRING_PATTERN | Same phenomenon với comparable subject/config/version/denominator unit; disclose confounder; không hardcode N |
| RECURRENCE_RATE_OR_PREVALENCE | Numerator và explicit complete exposure denominator cùng envelope; missing exposure → UNKNOWN |
| HYPOTHESIS | Observation hỗ trợ, alternative explanation, counterexample và discriminating experiment |
| CAUSAL_IDENTIFICATION | Intervention/design đủ loại competing explanation; otherwise NOT IDENTIFIABLE |

Synthetic corpus rate chỉ là fraction trong corpus hữu hạn, không field prevalence.
Hai prompt paraphrase không là hai independent real-world failures. Aggregate phải
separate comparator/config versions, dedup IDs, declare unit/corpus selection bias.
Không reconstruct historical prompt từ title, handoff hoặc memory.

Oracle expectation phải freeze trước đo resolver result và lấy từ documented intent.
Phải có positive controls, conflicting/negated intent và negative-control evaluator:
comparator cố tình sai phải bị test bắt. Resolver không được tự sinh expected label.
Mismatch là finding, không tự mở task hoặc sửa routing policy. Baseline mismatch có
thể tồn tại trong successful harness run; không đổi expected label để làm suite xanh.

Giữ riêng oracle_result, producer_evaluator_relation, ancestry_correlation,
human_review, causal_confidence. Correlated self-review phải khai rõ. Không có witnessed
independence envelope thì UNKNOWN/CORRELATION_NOT_ESTABLISHED; deterministic không
đồng nghĩa independent. Expected labels do cùng executor viết vẫn là correlated,
dù oracle không lấy từ algorithm output. Reviewer unavailable không là PASS.

## Operational semantics

Fail closed chỉ learning claim: malformed input → diagnostic UNKNOWN và bounded code,
không raw exception/path/secret output, không fallback fabricated result. Không mutate
canonical sources; evidence version drift invalidates dependent result. Freshness
không dựa TTL. Proposal giữ uncertainty qua governed plan/challenge/decision hiện hữu.

S1 acceptance examples reviewed: duplicate IDs, missing denominator, stale evidence,
contradictory outcome dimensions, correlated oracle, negated intent, source missing.
Mọi case đều có defined UNKNOWN/reject behavior; runtime proof thuộc I1/I2/G2.

Capacity: exact paths file này và `docs/evolution/aos-18/phase-charter.md`; docs <=180
lines, source/test/data 0; primitive paths 2, cases 0, seconds 120, concurrency 1,
allocated 0. Generated Context transaction paths theo execution plan, exact inventory
trước apply. Final Review PASS (correlated self-review), frozen architecture unchanged.
Next S2; chưa physical analytical schema hoặc engine.
