# I1 — Frozen ROUTER-SEM-01 evaluator

Status: LOCAL-VERIFIED; task `aos18-i1`; predecessor [D0](../decisions/d0-architecture-durability.md).
Runtime: `.agents/_tools/governed_learning/router_eval.py`; test và command trong
[README](../../../../.agents/_tools/governed_learning/README.md).
No resolver/registry mutation; optional analysis không cấp authority.

## Oracle và corpus

Corpus `ROUTER-SEM-01-v1`, 6 unique synthetic cases, authored text không lấy từ user log.
SHA256 `40555db31e565c21c3b3279628b1d9c2c4184d2b34e2b47079b3c2dc66564ae2`.
Expected labels lấy từ workflow registry load_conditions/forbidden_when: audit-only
không được executor; explicitly review existing plan thuộc reviewer, không planner;
negated refactoring không yêu cầu refactoring. Resolver output không tạo expected labels.
Oracle relation CORRELATED (cùng executor viết labels/tests), human review UNKNOWN.
Reviewer phụ không cung cấp result vì usage limit; không ghi thành review PASS.

| Case | Expected | Actual | Result |
| --- | --- | --- | --- |
| case-1: audit implementation plan, no implementation | reviewer | planner | MISMATCH |
| case-2: review refactoring plan, no refactoring/implementation | reviewer | refactoring | MISMATCH |
| case-3: approved bounded change | executor | executor | MATCH |
| case-4: plan before coding | planner | planner | MATCH |
| case-5: concrete runtime failure | debugging | debugging | MATCH |
| case-6: review without changes | reviewer | reviewer | MATCH |

2/6 là fraction trong fixed synthetic corpus, không field prevalence/owner harm.
Source mechanism: substring trigger count + mode/rank ưu tiên keywords, không kiểm
negation/forbidden_when. Đây là supported explanation cho observed selection dưới
algorithm hiện tại; không real-world causal improvement claim.

## Verification và limits

`python3 -B .agents/_tools/governed_learning/test_router_eval.py`: 13 tests PASS,
exit 0, 0.077s local. Includes all-wrong comparator negative control (6 mismatches),
perfect oracle control, deterministic repeats, duplicate IDs, untrusted fields/results,
exception redaction, stale corpus/oracle/resolver pins, bounded file/symlink rejection.
`python3 -B .agents/_tools/governed_learning/router_eval.py`: exit 0, 2 mismatch/6.
Output execution COMPLETED; task_completion/acceptance/safety_governance/owner_outcome
UNKNOWN; causal identification NOT IDENTIFIABLE. Exit 0 chỉ harness completion.
Registry hash `175f428eff70e001a91a4d016f52dc1412af93ef27d8c7d35c8548594d410adf`;
resolver hash `77442cd46d5ebfdda30c4bef4623e91de42ca0765bbd62ebfeddb11c1ef501ce`.
Hash drift -> UNKNOWN, deliberate new corpus adjudication cần cho changed oracle basis.

Final Review PASS_AFTER_REMEDIATION (correlated): thêm resolver pin để cached import
không bị claim current sau source drift; tests rerun sau thay đổi. No telemetry/storage,
raw input echo, exception/path echo hoặc ordinary runtime dependency. Data là static
fixtures/topology, manifest generated working-baseline, không verified release.

Capacity trước claim: 7 non-generated paths + generated manifest, source/test <=450,
docs <=180 lines, data <=16000 bytes, cases <=16, seconds 120, concurrency 1, allocated 0;
watchdog 15s heartbeat/process-group kill/zero retry. Exact paths: router_eval.py,
test_router_eval.py, fixtures/router-sem-01.json, topology.json, README.md trong
`.agents/_tools/governed_learning/`, file này và phase-charter; Context paths theo plan.
Root cardinality kiểm same base qua primitive; không thêm file trực tiếp `_tools/`.
Next I2 — chẩn đoán routing/plan/memory trong evidence envelope hiện có.
