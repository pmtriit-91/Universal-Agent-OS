# G1 — Proposal into existing governed decision path

Status LOCAL-VERIFIED; task `aos18-g1`; predecessor [I2c](i2c-recurrence-diagnosis.md).
`proposal.propose` lấy existing request/policy, recompute frozen evidence, verify corpus
blob ở current HEAD và declared ancestor commit; gọi GovernedReasoningService.normalize_plan.
Không plan/apply receipt, không decision, task, policy mutation hoặc learning approval.
Caller vẫn cung cấp intent, approval, transaction gates; service kiểm binding/Genesis.

## Reviewable improvement input

Finding ROUTER-SEM-01: 2 synthetic audit-scope mismatches. Hypothesis keyword scoring bỏ
negated intent; alternative oracle interpretation hoặc giữ resolver và dựa agent judgment.
Proposal: review held-out negation/positive controls trước bounded behavioral change.
Không tự chọn giải pháp/risk ceiling; alternatives thuộc caller request và còn candidate.
Field harm/prevalence/causal improvement UNKNOWN; no approved routing fix trong G1.
Owner tiếp nhận proposal: project owner/Team Lead qua existing governed decision path;
gate trước bất kỳ routing mutation là evidence-bound challenge/decision và task riêng.
Không defer implementation của evaluator; chỉ behavioral routing change chưa được quyết định.

`python3 -B .agents/_tools/governed_learning/test_proposal.py`: 7 tests PASS, exit 0,
23.586s local; plan hợp existing schema, no-persist spies, stale intent, approval required,
transaction gate, mismatched evidence và private payload. Existing challenge path chứng minh
CORRELATED_CRITIC_CANNOT_CLEAR; correlated finding chỉ normalize qua escalate, không proceed.

Regression xử lý: lần đầu test giả định correlated proceed sai và fail; sửa expectation
theo canonical service, không nới gate. Review thêm source-commit blob equality để tránh
misbound provenance. Clean rerun PASS. Oracle reviewer phụ không có completed verdict do
usage limit, không dùng để claim independence. Final Review PASS_AFTER_REMEDIATION,
correlated executor source review + runtime gate counterexamples.

Capacity: proposal.py, test_proposal.py, topology.json, README.md trong package, file này
và charter; generated manifest/Context riêng; source/test <=450, docs <=180, data <=12000,
cases <=16, seconds 120, concurrency 1, allocated 0. Root-cardinality same-base, watchdog
15s heartbeat/120s kill/zero retry. Next G2.
