# AOS-17 W6 — Remediation Windows restore timeout trước release

Ngày lập: 2026-08-23
Task lập kế hoạch: `aos17-w6-p3-t1g-windows-restore-timeout-remediation-plan`
Predecessor: `handoff-380555ec45d1ed0551b4becd`
Trạng thái: **PLAN ACTIVE; diagnosis, source mutation, release và terminal BLOCKED**

## Failure contract và challenge

Fresh source freeze `c00eac1` pass local accepted tuple `67/67 + 83/83`. Hosted run
#122 dùng đúng head `c00eac1`, range base `0637f53`, workflow digest `306350f…`,
attempt một và zero retry. Linux/macOS pass `67/67 + 83/83`; Windows behavioral
pass `67/67`, nhưng portability chỉ `76/83`. Compact summary bind shard
`restore-rollback-and-diff-bounds`, scenario `restore-diff-output-bound`, timeout
`120s` và aggregate effects `SHARD_TIMEOUT`, registry mismatch, parity failure.
Whitespace Windows bị skip sau upstream failure. Run đã consumed và không được
rerun.

Failure này không tự chứng minh runtime defect. Những alternative đáng tin phải được
falsify riêng:

1. Shard đúng nhưng declared `120s` envelope thấp hơn witnessed Windows cost của
   binary/large diff fixture.
2. Process supervision hoặc child cleanup làm timeout dù assertion logic đã xong.
3. Fixture/service có Windows-specific I/O hoặc path behavior gây defect thật.
4. Aggregate machine load làm một run chậm bất thường; một sample không đủ để tự
   hợp thức hóa tăng timeout.

Quyết định là diagnosis read-only trước mutation. Không đổi `120 → 180`, không sửa
restore logic, không thêm retry và không dispatch hosted tuple trong T1g/T1h1. Chỉ
khi T1h1 chứng minh classification cùng exact source/test surface thì successor mới
được claim.

## Dependency graph hữu hạn

`T1f failure handoff → T1g plan handoff → T1h1 diagnosis handoff → conditional T1h2 remediation hoặc no-mutation checkpoint → T1i fresh release handoff → W6-P3-T2 terminal`

Nếu T1h1 kết luận `UNKNOWN`, hoặc root cause nằm ngoài provisional T1h2 scope, T1h2
không được claim; phải `STOP_AND_SPLIT` thành task exact-scope mới.

### T1g — Docs-only finite remediation plan

Exact scope:

- `docs/evolution/aos-17/analysis/phase-decomposition-plan.md`
- `docs/evolution/aos-17/analysis/w6-windows-restore-timeout-remediation.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Bind exact run/job/artifact/source/range/workflow tuple và consumed-run rule.
2. Challenge timeout observation bằng các alternative ở trên.
3. Khóa dependency, exact scope, capacity, acceptance, verification, Final Review
   và handoff riêng cho từng successor.
4. Giữ manifest working baseline, zero source/test mutation và zero hosted dispatch.

Capacity envelope: tối đa `260` dòng documentation growth, `8192` byte machine-data
growth, zero source/test line, zero manifest mutation, zero hosted dispatch và zero
automatic retry.

Acceptance: graph hữu hạn, diagnosis-first, không suy timeout thành defect, không
nới envelope trước evidence; docs/governance/Core/doctors/diff pass; Final Review
zero unowned material finding; durable handoff riêng.

### T1h1 — Bounded Windows restore-timeout diagnosis

Exact scope:

- `docs/evolution/aos-17/evidence/windows-restore-timeout-diagnosis.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Pin hashes của aggregate runner, restore shard, restore service owners, compact
   artifact và run #122 metadata.
2. Lấy tối đa một targeted Windows log excerpt cho đúng portability step nếu compact
   summary không disclose timing boundary; không ingest full log.
3. Chạy isolated scenario và full shard trên current source với runtime-only timing
   instrumentation, tối đa `20` invocation mỗi loại, watchdog `180s`, dừng ở failure
   đầu, zero automatic retry.
4. Phân biệt child assertion completion, process cleanup/supervision và total shard
   duration; đối chiếu Linux/macOS/Windows compact timing và source cost path.
5. Kết luận `PROVEN_ENVELOPE_UNDERSPECIFIED`, `PROVEN_RUNTIME_DEFECT`,
   `NO_MUTATION_JUSTIFIED` hoặc `UNKNOWN`; ghi counterevidence và alternative còn
   sống. `NO_MUTATION_JUSTIFIED` chỉ nói current evidence không cấp quyền mutation,
   không claim đã chứng minh không có defect.

Capacity envelope: tối đa `40` runtime-only diagnostic invocation, một targeted log
excerpt, `16384` byte durable machine evidence, zero canonical source/test/manifest
mutation, zero hosted dispatch và zero automatic retry.

Acceptance: classification có evidence, exact smallest remediation surface và hash;
không dùng local/macOS/Linux pass để suy Windows completion. Chỉ
`PROVEN_ENVELOPE_UNDERSPECIFIED` trong provisional scope dưới đây mới mở T1h2.
`NO_MUTATION_JUSTIFIED` có thể handoff thẳng sang T1i no-mutation replacement tuple;
`PROVEN_RUNTIME_DEFECT` hoặc `UNKNOWN` phải tạo replacement exact-scope task trước
mutation hoặc hosted dispatch.

### T1h2 — Conditional TDD restore-shard remediation

Provisional exact scope, chỉ hợp lệ cho `PROVEN_ENVELOPE_UNDERSPECIFIED`:

- `.agents/_tools/test-continuity-portability.py`
- `.agents/_tools/continuity_portability/test_restore_rollback_and_diff_bounds.py`
- `.agents/_tools/continuity_portability/test_compact_summary_integration.py`
- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/windows-restore-timeout-diagnosis.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

TDD RED phải chứng minh current timeout registry không biểu diễn witnessed Windows
completion envelope trong khi assertion oracle vẫn đúng. GREEN chỉ được thay exact
shard/module timeout contract và dependent cardinality; global default, maximum
ceiling, restore assertion logic, retry policy và unrelated shard giữ nguyên. Nếu
T1h1 chứng minh runtime defect hoặc cần path ngoài bảy path trên, dừng trước mutation
và lập replacement task.

Capacity envelope: tối đa `40` non-generated source/test line, `8` focused case,
`20` repeated invocation, watchdog tối đa existing `180s`, một generated working
manifest, zero hosted dispatch và zero automatic retry.

Acceptance: RED/GREEN evidence; focused contract, restore shard, compact-summary,
full portability `83/83`, Core `510/510`, lifecycle/static/governance pass; không
thay assertion semantics; Final Review zero blocker/material/unowned finding và
durable handoff riêng.

### T1i — Fresh verified-release replacement

Exact scope:

- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Sau diagnosis/remediation hoặc no-mutation checkpoint handoff và Context Memory
`FRESH`, pin source freeze mới;
chạy fresh local `67/67 + 83/83`, mọi release-policy gate và đúng một hosted
Ubuntu/macOS/Windows tuple mới. Không tái dùng partial pass từ run #122. Chỉ khi cả
ba job pass mới tạo content commit, rồi generated verified manifest commit riêng và
replay provenance/package/doctors.

Capacity envelope: tối đa `220` dòng documentation growth, `16384` byte machine
evidence, một generated manifest path, zero source/test growth, một hosted dispatch
và zero automatic retry.

Acceptance: local/hosted tuple pass trên exact source; manifest
`aos17-v9.1.0-canonical` bind content commit và verified payload; no field maturity,
absolute-safety hoặc AOS-18 claim.

## Final Review và handoff

Mỗi node có correlated self-review, content checkpoint và durable Context Memory
handoff riêng; không gọi cùng model/session là independent. T1h2 bị block đến T1h1
handoff `PROVEN_ENVELOPE_UNDERSPECIFIED`; T1i bị block đến T1h2 hoặc explicit
`NO_MUTATION_JUSTIFIED` handoff. Nếu T1i fail, run bị consume và phải split lại,
không dispatch lặp đến khi pass. Terminal bị block đến verified release handoff;
AOS-18 không được mở trong graph.
