# AOS17-R2.1 V1 — Kế hoạch fresh verification

Trạng thái: `STOP_AND_SPLIT` cơ học sau accepted I1 handoff
`handoff-35f81b2337ba9b9e620760d5`; chưa phải verification result.

## Inventory và Capacity decision

Current registry có `68` behavioral case; Orchestration có `33` `test_*.py` driver;
offline portability có `11` supervised shard. Hai mươi ba mandatory V1 observations đã
có executable current-source witness. Case 22 và 23 về obsolete/corrupt runtime cùng
bounded runtime ceiling chưa có direct executable witness sau khi durable membership
được chuyển sang application-owned certificate tree.

Đây là dependent finding đã nằm trong Full Goal, không phản bác root model và không cần
production mutation: admission inventory hiện không đọc runtime receipt. Capacity Gate
vì vậy tách V1 thành hai child tuần tự:

1. **V1a — runtime-hygiene negatives.** Thêm đúng hai case vào existing D2 recovery
   shard để chứng minh corrupt/oversized disposable runtime không poison membership và
   whole-tree prune/recreation không gây permanent outage.
2. **V1b — fresh aggregate và evidence.** Map đủ 25 mandatory observations vào exact
   current drivers/cases; chạy fresh local registries; ghi one evidence authority.

Mỗi child có task claim, content commit, Final Review và handoff riêng. Không thay đổi
logical graph `I1 → V1 → R1`, không tạo R2.2 và không dispatch hosted.

## V1a scope và acceptance

Exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/test_durable_admission_recovery.py`
2. file plan này
3. generated `.agents/_manifest/base-release-manifest.json`

Capacity envelope: tối đa `140` positive test/doc lines, shard tăng `16→18/20` cases,
ba paths, không production behavior. Focused command và full Orchestration driver đều
có hard timeout `120s`, concurrency `1`, zero retry.

Acceptance:

- một admitted record vẫn được nhận khi runtime transaction tree chứa trên `1024`
  obsolete/corrupt receipt directory;
- xóa toàn runtime tree là bounded retention/prune action; fresh lock/runtime recreation
  không đổi durable membership và không tạo permanent outage;
- legacy receipt-only record vẫn fail closed;
- full Orchestration, Ruff, py_compile, Core và diff checks PASS.

## V1b 25-case coverage contract

| # | Required observation | Current executable witness |
|---:|---|---|
| 1–4 | graph/lease/attempt/validation survive runtime deletion | `test_application_state_preservation.py` aggregate record-membership + omitted-runtime cases |
| 5 | fresh service/current authority recognizes admitted chain | `test_application_state_preservation.py:I1a-current-task-authority-re-evaluated`, admitted-lineage case |
| 6 | forged record rejected | `test_application_state_preservation.py:I1a-forged-nonadmitted-state-rejected` |
| 7–9 | cross-project/tampered/legacy unprovable rejected | `test_durable_admission_commit.py:D2A-11..14`; `test_durable_admission_recovery.py:D2B-11,14` |
| 10–13 | four crash convergence classes | `test_durable_admission_commit.py:D2A-08..10`; `test_durable_admission_recovery.py:D2B-01..07,12,16` |
| 14–15 | Context continue/handoff class vs lease issue | `test_context_commit_currentness.py:T1-03..10` including handoff and ledger/index drift at commit |
| 16 | attempt progress currentness | `test_attempt_progress_cleanup_currentness.py` |
| 17 | validation pass currentness | `test_validation_currentness_matrix.py` |
| 18 | confirmed state/recovery currentness | `test_state_recovery_currentness_matrix.py` |
| 19 | explicitly safe cleanup remains possible | lease/attempt/validation/state cleanup shards plus `test_progress_cleanup_matrix.py` |
| 20 | fixed lock order/no reverse deadlock | `test_context_commit_currentness.py:T1-02,10,12,13` and progress shard lock witnesses |
| 21 | empty runtime does not erase membership | `test_durable_admission_recovery.py:D2B-15` and I1a omitted-runtime case |
| 22–23 | corrupt/oversized runtime and bounded prune | V1a direct cases `D2B-17..18` |
| 24 | application-only semantic preservation | `test_application_state_preservation.py:8/8` |
| 25 | update/rollback semantic preservation | `lifecycle/test_update_transaction_integration.py:2/2` |

V1b exact writable scope:

1. `docs/evolution/aos-17/evidence/aos17-r2-1-verification.json`
2. file plan này

No source/registry/manifest mutation. Evidence ceiling `≤480` JSON/doc positive lines,
hai paths. Verification chạy tuần tự với child watchdog hiện hành: Orchestration mỗi
driver `120s`; behavioral registry dùng declared per-case ceiling tối đa `300s` và loại
duy nhất monolithic `continuity-offline-portability`; portability chạy riêng `11` shard
với ceiling tối đa `180s`. Mỗi command attempt `1`, zero automatic retry, progress theo
driver/case/shard và process-tree supervisor hiện hữu. Tổng dự kiến dưới 10 phút; nếu
vượt hoặc một tuple fail thì fail fast, không replay tuple đã dùng.

Fresh counts phải derive từ current registry/output, không copy historical count. V1b
phải chạy:

- mandatory/focused R2.1 witnesses;
- full Orchestration registry;
- adversarial and portability-recovery drivers;
- bounded behavioral eval registry excluding the monolithic portability case;
- standalone offline portability registry;
- Lifecycle + release packaging and package purity;
- Lifecycle/Core/Genesis/Context doctors after content checkpoint.

## Boundary và challenge

Whole-tree prune là runtime retention mechanism hợp lệ vì runtime được định nghĩa là
disposable diagnostics/locks/journals, không phải membership truth; giữ từng obsolete
receipt không có product value. Alternative thêm database/index/compactor bị bác vì sẽ
tạo ownership/complexity mới và packet không yêu cầu retention SLA. Nếu executable
evidence cho thấy runtime vẫn cần để nhận membership, hoặc prune làm mất canonical
state, phải `STOP_AND_REPORT` thay vì sửa acceptance.

V1 PASS chỉ là local observed evidence trong declared envelope. Nó không xác nhận
hosted platform, field maturity, verified release, AOS-17 completion hoặc AOS-18.

## V1a implementation note

Hai witness `D2B-17..18` chỉ sử dụng public orchestration service. Case đầu tạo `1025`
obsolete transaction directory với corrupt receipt rồi đọc membership từ durable
application-owned admission pair. Case sau prune toàn `_runtime/orchestration`, thực
hiện một authorized heartbeat để tái tạo lock/transaction tree, và kiểm tra record mới
vẫn admitted. Không có production behavior, retention SLA hay runtime membership
authority mới được thêm.

## V1b execution và mechanical split

Fresh focused matrix PASS `147/147`, full Orchestration PASS `473/473` qua `33`
drivers, adversarial PASS `20/20`, portability-recovery PASS `18/18`, và Lifecycle +
release packaging PASS `97/97` qua `14` independently supervised driver tuples. Package
purity PASS `1/1`.

Hai long composite đều hoàn tất assertions (`67/67` behavioral và `83/83` trên `11`
portability shards) nhưng compact-summary sink trả non-zero sau terminal output. Behavioral
invocation thiếu Markdown pair; portability invocation có đủ pair nhưng runtime parent
directory chưa tồn tại. Không replay hai consumed tuples trong V1b. Capacity Gate ghi
`STOP_AND_SPLIT` cơ học sang `aos17-r2-1-v1c-composite-artifacts`, cùng hai writable
paths, zero source/registry/manifest mutation, tối đa hai accepted commands và `40`
positive evidence/doc lines. V1c phải tạo ignored runtime parent trước execution, truyền
đủ JSON + Markdown pair, yêu cầu terminal return code `0`, summary hashes, attempt `1`
và zero automatic retry. Logical graph vẫn là `V1 → R1`; đây không phải R2.2.

V1c đã chạy đúng replacement tuple tại `f8ff9f6a8764`: behavioral terminal PASS
`67/67`, portability terminal PASS `83/83` qua `11` shards, cả hai failure count `0`,
attempt `1` trên mỗi case/shard và zero automatic retry. Bốn compact artifact đều được
parse và hash trước khi persist evidence. V1 verdict là `PASS_AFTER_REMEDIATION` trong
declared local envelope; không có hosted, multi-platform, field-maturity, verified
release, AOS-17 completion hay AOS-18 claim.
