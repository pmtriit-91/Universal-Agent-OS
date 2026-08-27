# AOS17-R2.2 A0 — Certificate-capacity contract v1

Trạng thái: **FROZEN FOR IMPLEMENTATION**

Authority: `TL-AOS17-R2.2-FULL-GOAL-FINAL-2026-08-27`

Parent: `aos17-r2-2-capacity-closeout-plan.md`

Tài liệu này đóng băng contract kỹ thuật cho Root A trước khi sửa source. Nó không
chứng minh implementation, không thay thế schema/test/runtime evidence và không mở
AOS-18.

## Boundary và invariant

Đơn vị capacity là durable admission certificate trên **một canonical record**.
Root A không quản lý số distinct record của một kind; đó là Root B.

- `progress_limit = 4096`.
- `physical_limit = 4097`.
- Slot `4097` là đúng một terminalization reserve.
- Ordinary progress không được dùng reserve.
- Lineage hợp lệ có đúng `1..4097` certificate; `4098` luôn invalid.
- Lineage R2.1 hợp lệ tại `4096` giữ nguyên và vẫn được terminalize bằng `4097`.
- Exact same-byte canonical reapply chỉ là no-op sau khi mọi guard hiện hành đạt.

Canonical constants thuộc admission/contracts layer. Admission schema và verifier
phải cùng đọc một semantic limit; parity test phải bắt drift. Capacity class là
private runtime disposition, không phải trường caller được quyền gửi và cũng không
được dùng để giảm authority/currentness requirement.

## Ba operation class nội bộ

Classifier chạy dưới orchestration lock, sau stale/authority/admission guards và dựa
trên `kind`, admitted canonical before-record, canonical operation cùng after-record.
Không có nhánh lấy class từ CLI, MCP, adapter, plan document hoặc request payload.

| Class | Ý nghĩa | Certificate successor |
| --- | --- | --- |
| `progress` | Tạo record mới hoặc làm record hiện hành tiếp tục tiến triển | Chỉ khi current count `< 4096` |
| `terminalization` | Một legal transition đóng record hiện hành | Khi current count `< 4097`; count `4096` được dùng reserve |
| `unchanged` | Exact target bytes bằng admitted canonical bytes | Không tạo certificate hoặc transaction membership mới |

Class khác, transition không chứng minh được hoặc before-record không admitted phải
fail closed bằng `ADMISSION_OPERATION_CLASS_REQUIRED` hay reason code guard cụ thể
đã có; không được mặc định thành progress hoặc terminalization.

## Canonical operation matrix

| Kind | Progress | Terminalization | Unchanged / unsupported |
| --- | --- | --- | --- |
| `graph` | First admission và changed canonical graph generation | Không có legal terminal transition hiện hành | Exact bytes là no-op; graph changed ở count `4096` bị chặn |
| `lease` | `issue`, `reclaim`, `heartbeat`, `renew` trên legal active lineage | `active -> expired` hoặc `active -> revoked` | Exact bytes là no-op; `released` chưa có public transition/currentness nên không được invent |
| `attempt` | `create`, `retry`, và non-terminal transition `pending/running/blocked` | Non-terminal `-> succeeded/failed/cancelled`, gồm `timeout` và `cancel` | Exact bytes là no-op; retry tạo record mới chứ không nối thêm lineage terminal |
| `validation` | First immutable construction (`pass/fail/escalate`) trên record mới | Không có legal mutation sau construction | Exact duplicate là no-op; same-ID changed record là conflict, không phải terminalization |

`attempt -> succeeded` là `terminalization` duy nhất trên trục certificate capacity,
nhưng vẫn là progress-bearing trên trục Context-currentness. Hai classifier có owner,
evidence và mục đích khác nhau; không được đồng nhất chúng.

## Preflight truth table

| Current count | `progress` | `terminalization` | `unchanged` |
| --- | --- | --- | --- |
| `0..4095` | successor hợp lệ | successor hợp lệ khi transition domain hợp lệ | Chỉ áp dụng khi đã có admitted before-record |
| `4096` | reject trước journal/write | certificate `4097` hợp lệ | no-op |
| `4097` | reject trước journal/write | reject; không có `4098` | no-op |
| malformed / `>4097` | fail closed | fail closed | fail closed |

Preflight xảy ra trước transaction directory, backup index, target replacement hoặc
certificate write. Admission lineage hiện hành vẫn phải được verify trước khi kết
luận capacity.

## Same-byte no-op contract

Với generic `apply_state` và mọi canonical commit seam đi qua cùng guard:

1. Validate write confirmation, plan integrity và expiry.
2. Validate HEAD, state hash, before hash/stale target và safe path.
3. Re-run các guard dưới orchestration lock.
4. Validate project/task authority, current Context authority theo policy hiện hành,
   record schema/hash và durable admitted lineage.
5. So sánh exact document bytes.

Nếu bytes bằng nhau, trả `{ok: true, reason_codes:
["ORCHESTRATION_STATE_UNCHANGED"]}` theo deterministic disposition. Không rewrite
target, không tạo admission certificate, không tạo transaction directory/receipt và
không làm mới membership. Duplicate validation vẫn phải qua lineage/authority guard
tương ứng trước khi trả unchanged.

No-op không cho phép bypass authority, plan/HEAD/state guard, admission validation,
stale-target check hoặc Context currentness vốn áp dụng cho operation đó.

## Reason-code contract

- `ADMISSION_PROGRESS_CAPACITY_EXHAUSTED`: progress yêu cầu successor khi count đã
  `>=4096`. State và runtime journal phải bất biến; next action hữu hạn là legal
  terminalization nếu còn cần, sau đó explicit retry/fresh record.
- `ADMISSION_TERMINAL_RESERVE_EXHAUSTED`: terminalization yêu cầu successor khi count
  đã `>=4097`. Không ghi `4098`; exact duplicate phải được tách thành unchanged trước.
- `ADMISSION_OPERATION_CLASS_REQUIRED`: runtime không chứng minh được class từ
  canonical before/operation/after; fail closed.
- `ORCHESTRATION_STATE_UNCHANGED`: toàn bộ guard đạt và exact bytes không đổi; zero
  membership-bearing write.

Existing integrity/path/authority/stale reason codes giữ nguyên precedence khi guard
tương ứng chưa đạt; capacity reason không được che lỗi integrity hoặc stale state.

## Chứng minh một reserve slot là đủ

Source hiện hành chỉ có legal terminal mutation một bước cho mutable record:

- lease active đóng trực tiếp thành `expired` hoặc `revoked`;
- attempt non-terminal đóng trực tiếp thành `succeeded`, `failed` hoặc `cancelled`;
- validation immutable sau construction;
- graph không có terminal transition.

Vì vậy một certificate successor đủ để đóng legal mutable lineage. Pending attempt tại
`4096` có thể cancel; blocked attempt có thể fail/cancel; cả hai không được hứa success
trên cùng attempt và sau terminalization mới được explicit retry thành fresh record.
Running attempt tại `4096` có thể succeed/fail/cancel bằng `4097`. Nếu A2/A3 runtime
evidence phát hiện legal path cần hai successor trên cùng record, đó là
`STOP_AND_REPORT`, không tăng reserve âm thầm.

Crash trước hoặc sau write không được tiêu reserve vĩnh viễn: rollback phải khôi phục
exact record/certificate set `4096`, rồi một terminalization mới có thể tái dùng slot
`4097`. Recovery chỉ finalize certificate đã journaled hoặc rollback; không tự phát
hành certificate `4098`.

## Finite implementation subplan

### A1 — constants, schema, verifier

Exact non-generated scope:

- `.agents/_tools/multi_agent_orchestration/contracts.py`
- `.agents/core/contracts/orchestration-admission.schema.json`
- `.agents/_tools/multi_agent_orchestration/test_durable_admission_contract.py`

Generated scope: `.agents/_manifest/base-release-manifest.json` ở manifest-only
commit. Envelope: một contract concern, tối đa 500 positive source/test lines, bốn
path kể cả manifest và tối đa 12 focused case. Acceptance: constants có canonical
owner; verifier/build chấp nhận `1..4097`; `4098` reject; schema parity; không có
caller operation-class input.

### A2 — under-lock enforcement và no-op

Exact non-generated scope:

- `.agents/_tools/multi_agent_orchestration/transactions.py`
- `.agents/_tools/multi_agent_orchestration/service.py`
- `.agents/_tools/multi_agent_orchestration/test_certificate_capacity_transactions.py`

Generated scope: `.agents/_manifest/base-release-manifest.json`. Envelope: một
transaction concern, tối đa 500 positive source/test lines, bốn path và tối đa 20
focused case. Acceptance: internal classifier; preflight trước journal/write; progress
blocked tại `4096`; terminalization dùng đúng `4097`; unknown fail closed; same-byte
no-op giữ guard và zero membership write. Nếu vượt envelope, split cơ học
`A2a enforcement` rồi `A2b no-op` nhưng không đổi contract.

### A3 — recovery, compatibility và four-kind proof

Exact non-generated scope:

- `.agents/_tools/multi_agent_orchestration/recovery.py`
- `.agents/_tools/multi_agent_orchestration/test_durable_admission_recovery.py`
- `.agents/_tools/multi_agent_orchestration/test_certificate_capacity_compatibility.py`
- `.agents/_tools/multi_agent_orchestration/test_release_boundary.py`

Generated scope: `.agents/_manifest/base-release-manifest.json`. Envelope: một
recovery/compatibility concern, tối đa 500 positive source/test lines, năm path và tối
đa 20 focused case. Acceptance: legacy `4095/4096`, rollback/reuse, recovery/runtime
loss, package/update preservation và same-byte all four kinds. Nếu release test owner
khác source inventory ở A3 checkpoint, `STOP_AND_SPLIT` scope thay vì ghi chéo owner.

Mỗi node phải chạy capacity replay, focused test, applicable aggregate shard,
`git diff --check`, Final Review, content/manifest commit tách biệt khi applicable,
durable Context handoff và canonical refresh trước node kế tiếp. Hosted dispatch giữ
đúng `0`.

## Adversarial challenge disposition

- Không mission drift: contract phục vụ continuity và governed safety, không đổi
  capacity lấy throughput.
- Không circular acceptance: prose freeze chỉ là input; A1–A3 phải có red/green
  behavioral evidence và exact state/certificate assertions.
- Outcome đo được: boundary `4095/4096/4097/4098`, transaction-directory count, exact
  bytes và certificate lineage đều có oracle cụ thể.
- Scope không quá rộng: không checkpoint/rotation, generic capacity framework, DB,
  PKI, automatic GC hoặc Root B retention.
- Invariant enforce được tại single orchestration lock và contracts owner; adapter
  không tự chọn class.
- Không suy diễn product truth: Genesis giữ invariants; exact technical direction đến
  từ Team Lead frozen packet và được challenge bằng source/runtime hiện hành.

Kết luận A0: không có fresh evidence đổi root/ownership; một reserve slot đủ cho mọi
legal terminalization hiện hành. A1 được phép bắt đầu sau A0 Final Review/handoff.
