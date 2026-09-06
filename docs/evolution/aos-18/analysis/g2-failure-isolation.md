# G2 — Privacy, recovery và learning-failure isolation

Status LOCAL-VERIFIED; task `aos18-g2`; predecessor [G1](g1-proposal-integration.md).
Decision [D0](../decisions/d0-architecture-durability.md): không analytical state để migrate.
Failure ở optional command không là boot authority. Static code vẫn thuộc manifest integrity;
xóa release-owned code khác với absence of analytical state và không được miễn integrity.

## Fault evidence

`test_fault_inputs.py`: 8/8 PASS, exit 0, 1.847s. Missing/corrupt/stale analytical input
→ UNKNOWN, canary không echo; evaluator không đổi project/routing/package bytes; live
committed hot-memory diagnosis giữ usage UNKNOWN; unsafe subject, parent symlink và
Git assume-unchanged không bypass actual object comparison.

`test_isolation.py --case <case>` dùng sitecustomize import guard được probe trước và
inherit xuống subprocess. Không đổi ordinary implementation hoặc tự giả lập verdict:

| Shard | Existing predicate | Result |
| --- | --- | --- |
| boot | lifecycle doctor | BOUND, 2.841s |
| task | task-ledger-v2-transition | 14/14 PASS, 0.246s |
| authority | orchestration authority | 15/15 PASS, 2.553s |
| recovery | interrupted/orphan recovery | 17/17 PASS, 0.237s |
| release-rollback | explicit rollback + failed-apply rollback | 2/2 PASS, 45.911s |
| topology | ordinary runtime AST imports | 111 modules, zero inbound learning import, 0.500s |

Mỗi selected shard hữu hạn (<=20 underlying cases), independent process/watchdog;
không một monolithic driver che tổng case. Một executor owner; các isolated verification
shards có thể overlap wall time. Parent watchdog 120s/process-group kill/15s heartbeat,
zero automatic retry. Đây là local fixture proof; không hosted/cross-platform assurance.

No universal Observation Record, no raw collection/network, no analytical storage/index,
no direct learning-to-policy, no mutation authority grants. Existing task continuation,
recovery và release rollback giữ nguyên implementation; test chạy trong temporary
fixtures, không rollback repository hiện tại. Learning failure không bị nhầm thành ordinary
failure. Source hash staleness chỉ hạ analytical claim, không sửa Context authority.

Final Review technical predicates PASS; process deviation corrected at V1 (correlated). Không independent
review verdict vì reviewer không hoàn tất; Team Lead final acceptance vẫn pending.
Exact scope: test_isolation.py, test_fault_inputs.py, topology.json, README.md trong package,
file này và charter; generated manifest/Context riêng. Source/test <=450, docs <=180,
data <=12000, selected driver cases <=20, seconds 120, executor concurrency 1, allocated 0;
root-cardinality replay cùng base. Next V1 cumulative local review.

## V1 correction — concurrency envelope

Initial G2 verification overlapped six isolated processes despite declared concurrency 1.
Điều này không compliant; không dùng initial run làm capacity proof. V1 closeout tách
verification thành sequential shards, giữ nguyên bytes/source, mỗi shard chỉ chạy sau
exit trước. Sáu isolation shards đều PASS, release rollback 46.979s, zero timeout/retry.
Evidence canonical: [local-verification.json](../evidence/local-verification.json).
Original test results retained as technical observations; không xóa process deviation.
