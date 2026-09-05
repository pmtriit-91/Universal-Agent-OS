# I2a — Plan diagnosis

Status LOCAL-VERIFIED; task `aos18-i2a`, predecessor [I1](i1-router-evaluator.md).
I2 được tách trước mutation: I2a plan → I2b memory → I2c comparable recurrence.
[Execution plan](execution-plan.md) giữ node order; không mở rộng architecture.

Runtime `inputs.py` đọc explicit bounded regular file, reject symlink/path escape,
match caller SHA256, committed HEAD Git object và project identity. Git diff chỉ là
check bổ sung; hash-object chống false clean do assume-unchanged. Không raw path/exception
trong output. Binding identity comparison không thay confirmed Genesis/Context doctor.
`plan_diagnosis.py` reuse existing governed plan schema/hash validator; phát hiện duplicate
step, dependency chưa có predecessor, missing evidence refs, declared uncertainty.
Valid schema không chứng minh evidence truth, task acceptance hoặc plan utility.

Verification: `python3 -B .agents/_tools/governed_learning/test_plan_diagnosis.py`,
8 tests PASS: real temporary committed Git fixture và dirty/hash/symlink rejection,
malformed/private input, forward dependency, duplicate và missing evidence counterexamples.
No mutation authority từ findings, causal identification NOT IDENTIFIABLE, owner outcome
UNKNOWN. Existing valid fixture chỉ structural contract, không chất lượng plan ngoài field.

Final Review PASS_AFTER_REMEDIATION (correlated self-review): Git object comparison bổ sung
để clean flag không thành evidence; rerun targeted tests. Không sửa governed plan service.
Exact scope: inputs.py, plan_diagnosis.py, test_plan_diagnosis.py, topology.json, README.md
trong `.agents/_tools/governed_learning/`, file này và charter. Source/test <=450,
docs <=180, data <=12000, cases <=16, seconds 120, concurrency 1, allocated 0;
generated manifest và Context riêng. Primitive root cardinality cùng base, no root file.
Next I2b memory; runtime failures chỉ analytical UNKNOWN, không ordinary continuity gate.
