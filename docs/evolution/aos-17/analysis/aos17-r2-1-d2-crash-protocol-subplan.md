# AOS17-R2.1 D2 — Subplan crash-consistent durable admission

Trạng thái: **AUTHORIZED MECHANICAL CAPACITY SPLIT — IMPLEMENTATION NOT STARTED**

Parent authority:
`TL-AOS17-R2.1-FULL-GOAL-POST-DELIBERATION-2026-08-25`, SHA-256
`22b7f36f932444cfefb02a5ffb8b6fe9d560287dca5c029196fc40cb9b60439b`.

Dependency: D1 handoff
`handoff-77384140f559a1cada3dba9f`, content SHA-256
`97230c3644eaf732aa1d317e59bc1755981199b84875dc930d07cba1e2e5945a`.

## Kết luận Capacity Gate

D2 giữ đúng một semantic concern: làm canonical orchestration record và durable
membership hội tụ crash-safely. Tuy nhiên inventory hiện hành tách ra hai ownership
checkpoint review độc lập:

1. commit protocol trong `transactions.py` cùng service admission plumbing;
2. interrupted recovery và legacy/runtime-loss disposition trong `recovery.py` cùng
   service recovery plumbing.

`transactions.py` hiện 616 dòng, `recovery.py` 220 dòng; các focused roots tương ứng
đã 103 và 120 dòng. Gộp commit, recovery, legacy, focused fault injection và manifest
vào một task sẽ vi phạm Capacity Gate về nhiều behavior boundary và checkpoint. D2
do đó trả `STOP_AND_SPLIT`, không tăng budget và không đổi semantic authority.

Graph cơ học:

```text
D1 handoff → D2a durable commit protocol → D2b recovery/legacy convergence → T1
```

## Crash protocol được chọn

Ordering tối thiểu cho D2a:

```text
runtime journal + exact prior backup
→ atomic record replacement
→ immutable durable admission certificate
→ verify exact record/certificate pair
→ runtime terminal diagnostic receipt
```

Ordering này thay candidate “certificate trước record” của packet bằng phương án đơn
giản hơn nhưng vẫn phù hợp authority: trong cửa sổ record mới chưa có certificate,
record fail closed và không được xem là admitted. Orchestration lock ngăn service
operation khác quan sát state trung gian. Khi certificate đã durable, mất runtime
receipt không xóa membership.

Certificate không phải task-currentness proof. D2 chỉ truyền project/binding/Genesis
identity và exact Context authority hash mà service đã revalidate; T1 mới sở hữu việc
giữ snapshot current đến linearization point.

## Ma trận trạng thái bắt buộc

| Trạng thái quan sát | Disposition |
| --- | --- |
| Before record, không after certificate | `noop`; prior pair tiếp tục là membership hiện hành |
| After record, thiếu after certificate | Record không admitted; rollback về exact before hoặc delete nếu create |
| After record + valid matching after certificate, thiếu runtime receipt | Pair đã admitted; finalize diagnostic receipt, không rollback membership |
| Before record + after certificate | Trạng thái không thuộc normal ordering; fail closed và chỉ recovery khi lineage/backup chứng minh unambiguous |
| Record/certificate hash hoặc lineage mismatch | `RECOVERY_STATE_CONFLICT`; không auto-promote, không đoán |
| Runtime transaction tree bị xóa sau completed pair | Durable pair vẫn admitted; runtime có thể rehydrate diagnostic state nếu cần nhưng không phải membership truth |
| Legacy record chỉ có R2 runtime receipt | Không auto-promote; fail closed trừ khi trustworthy committed evidence chứng minh exact prior canonical admission |

Source workspace hiện không có live hay legacy application record dưới
`.agents/project/orchestration/**`; vì vậy D2 không có data migration. Test fixtures
R2 là compatibility evidence, không phải project data được phép tự promote.

## D2a — Durable record + certificate commit

Outcome: mọi canonical write do service thực hiện tạo exact immutable certificate và
membership inventory không còn phụ thuộc runtime terminal receipt.

Exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/transactions.py`
2. `.agents/_tools/multi_agent_orchestration/service.py`
3. `.agents/_tools/multi_agent_orchestration/test_durable_admission_commit.py`
4. `.agents/_manifest/base-release-manifest.json` — generated after purity audit

Capacity envelope: `paths=4`, non-generated positive source/test growth `≤460/500`,
focused executable cases `≤16/20`, direct `_tools` cardinality `40→40`, command ceiling
`120s`, concurrency `1`, zero automatic retry. Focused run và mỗi broader shard phải
có process exit hữu hạn; tổng verification dự kiến dưới 10 phút.

Acceptance:

- exact certificate path/content/lineage được journal-bind với target record;
- create và update đều tạo một membership outcome duy nhất;
- missing/tampered/wrong-project/wrong-record certificate fail closed;
- xóa runtime receipt sau completed commit không làm record mất admission;
- record replacement trước certificate không được semantic consumer chấp nhận;
- synchronous failure rollback exact bytes; dormant/ambiguous state không được tự
  promote;
- existing graph provenance, lease/attempt/validation lineage và generic plan/apply
  guards không yếu đi.

Verification tối thiểu: focused D2a driver, D1 contract, transaction, authority
persistence, service transaction, admission lineage, schema contracts, Ruff,
py_compile, Core, Lifecycle và full orchestration family trước Final Review.

Checkpoint: content commit, canonical Context continuation, Final Review và durable
handoff riêng. D2b chưa được claim trước accepted D2a handoff.

### D2a Capacity recheck — stale R2 expectation

Sau khi focused D2a đạt `12/12`, broader verification xác nhận toàn bộ các shard đã
chọn đều xanh ngoại trừ đúng case
`test_authority_persistence.py::C09-missing-admission-receipt-fails-closed`. Case này
không chứng minh regression: nó mã hóa R2 runtime receipt làm membership truth và vì
vậy mâu thuẫn trực tiếp với acceptance D2a “runtime receipt loss không làm record mất
admission”. Giữ case cũ sẽ buộc implementation vi phạm durable authority đã được D1
chấp nhận.

Capacity Gate do đó trả `STOP_AND_SPLIT` lần hai, cơ học và không đổi semantics:

```text
D2a1 durable commit implementation
→ D2a2 stale persistence expectation alignment
→ D2b recovery/legacy convergence
```

D2a1 giữ nguyên exact scope và envelope bốn path ở trên. Verification D2a1 phải công
khai C09 là expected stale assertion, không được claim full family green và chưa được
claim toàn D2a accepted.

D2a2 có exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/test_authority_persistence.py`
2. `.agents/_manifest/base-release-manifest.json` — regenerated sau purity audit

Outcome duy nhất: thay expectation receipt-loss bằng evidence durable-certificate
membership; không sửa production source. Capacity envelope: `paths=2`, positive test
growth `≤60/80`, focused cases giữ `9≤20`, direct `_tools` cardinality `40→40`, command
ceiling `120s`, concurrency `1`, zero automatic retry. Acceptance yêu cầu test xóa
runtime receipt/tree nhưng exact valid record/certificate pair vẫn được admitted; xóa
hoặc tamper durable certificate vẫn fail closed. D2a Final Review và handoff chỉ diễn
ra sau D2a2 khi authority persistence cùng full orchestration family đều xanh.

## D2b — Interrupted recovery và legacy/runtime-loss convergence

Outcome: mọi declared interrupted state có deterministic recovery decision; runtime
loss không xóa completed durable membership và legacy receipt-only state không được
auto-promote.

Exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/recovery.py`
2. `.agents/_tools/multi_agent_orchestration/service.py`
3. `.agents/_tools/multi_agent_orchestration/test_durable_admission_recovery.py`
4. `.agents/_manifest/base-release-manifest.json` — generated after purity audit

Capacity envelope: `paths=4`, non-generated positive source/test growth `≤440/500`,
focused executable cases `≤16/20`, direct `_tools` cardinality `40→40`, command ceiling
`120s`, concurrency `1`, zero automatic retry. Nếu actual growth hoặc crash cases vượt
ngưỡng, D2b phải split tiếp trước mutation ngoài current exact bytes.

Acceptance:

- crash after record/before certificate rollback hoặc delete deterministic;
- crash after valid pair/before diagnostic receipt finalize without membership loss;
- prior-record/create, rollback interruption, dormant certificate, tamper và ambiguity
  đều có fail-closed disposition;
- runtime receipt/tree loss sau completed pair vẫn re-admit từ application-owned
  certificate;
- legacy runtime-receipt-only state không được promote trong repository hiện hành;
- recovery receipt phân biệt byte outcome với semantic admission outcome;
- recovery dùng shared lock/atomic primitives, không tạo generic transaction domain.

Verification tối thiểu: focused D2b driver, D2a focused driver, recovery, portability
recovery, authority persistence, service, adversarial, Core, Lifecycle và full
orchestration family trước Final Review.

Checkpoint: content commit, canonical Context continuation, Final Review và durable
handoff riêng. T1 chỉ được claim sau D2b handoff xác nhận toàn D2 acceptance.

## Boundary và Final Review của decomposition

Không tạo crypto/PKI, malicious direct-filesystem defense, database/domain mới,
generic/distributed transaction, host adapter, hosted dispatch, migration của dữ liệu
không tồn tại, T1 currentness implementation hoặc phase-completion claim.

Decomposition PASS khi exact scopes không chồng lấn đồng thời, mỗi child có outcome,
acceptance, verification và handoff riêng, D2 semantic exit không bị hạ thấp, và
parent graph vẫn giữ `D2 → T1` sau khi hai checkpoint cơ học hoàn tất.
