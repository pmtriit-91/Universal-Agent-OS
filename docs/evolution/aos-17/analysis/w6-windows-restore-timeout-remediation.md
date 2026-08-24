# AOS-17 W6 — Remediation Windows restore timeout trước release

Ngày lập: 2026-08-23
Task lập kế hoạch gốc: `aos17-w6-p3-t1g-windows-restore-timeout-remediation-plan`
Task hiện hành: `aos17-w6-p3-t1h1b-post-diagnosis-successor-plan`
Predecessor hiện hành: `handoff-590a7777d406ebd815cc7785`
Trạng thái: **T1h1 DIAGNOSED; T1h1b SUCCESSOR GRAPH ACTIVE; source mutation,
release và terminal BLOCKED**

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

`T1f failure handoff → T1g plan handoff → T1h1 diagnosis handoff → T1h1b graph correction handoff → T1h1c charter-trigger sync handoff → T1j consumed evidence handoff → T1m owner-directed governance amendment → W6-P2-T1k current cumulative re-review → T1n Local-Verified Baseline package → W6-P3-T2 terminal`

T1h1 đã kết luận cause `UNKNOWN`, pressure `STRONG_ENVELOPE_PRESSURE` và mutation
disposition `NO_MUTATION_JUSTIFIED`. Vì vậy T1h2 không claimable từ evidence hiện
tại. T1j là no-mutation evidence branch, không phải ngầm xác nhận absence of defect.
Nếu tuple T1j lại fail và chứng minh exact cause hoặc cần source path, T1j phải
`STOP_AND_SPLIT` thành remediation task exact-scope mới; sau mutation phải tạo fresh
evidence tuple khác và cumulative re-review khác, không nhảy thẳng sang T1l.

Tài liệu này là coordination index cho successor route, không phải một claim sở hữu
toàn bộ chuỗi hơn ba dependency level. Hai child subplan hữu hạn là:

- `aos17-w6-p3-sp4-pre-evidence-authority-and-tuple`: T1h1c → T1j; mở sau T1h1b
  handoff, đóng bằng successful T1j handoff hoặc `STOP_AND_SPLIT`.
- `aos17-w6-closeout-sp6-local-baseline-terminal`: T1m → W6-P2-T1k → T1n → T2;
  mở sau successful T1j handoff, giữ current gate, release và terminal làm ba task
  có claim/Final Review/handoff riêng.

Mọi Context Memory claim/continue/handoff/refresh dùng canonical plan/apply. Trước
mỗi apply, plan phải resolve và liệt kê exact subset của generated paths:
`active-tasks.json`, `context-manifest.json`, `task-ledger/index.json`, một generated
ledger segment, một generated handoff receipt, `hot.json`, `warm.json`, generated
`project-memory/SKILL.md`, cùng runtime plan/lock/transaction/receipt dưới
`.agents/_runtime/context-memory/**`. Các path này là application-owned transaction
side effects, không mở rộng non-generated task scope; path/ID ngoài plan phải dừng.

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
`NO_MUTATION_JUSTIFIED` chỉ mở T1h1b để lập nhánh no-mutation; `UNKNOWN` không cấp
quyền source/timeout mutation. Mọi remediation về sau phải có replacement exact-scope
task trước mutation và phải làm stale mọi evidence tuple đã chạy trước mutation.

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

### T1h1b — Post-diagnosis successor graph correction

Exact scope:

- `docs/evolution/aos-17/analysis/phase-decomposition-plan.md`
- `docs/evolution/aos-17/analysis/w6-windows-restore-timeout-remediation.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Task này chỉ sửa operational graph. Purpose, scope, dependency order cấp phase và
exit gate AOS-17 giữ nguyên; cumulative review `c66b3a5` vẫn là accepted historical
gate nhưng không còn current release authority sau atomic-lock remediation và hai
hosted failure chain.

Capacity envelope: tối đa `300` dòng documentation growth, `12288` byte machine-data
growth, zero source/test line, zero manifest mutation, zero hosted dispatch và zero
automatic retry.

Subtasks hữu hạn: bind predecessor/classification; supersede T1i và giữ T1h2
unclaimable; khai báo T1h1c/T1j/W6-P2-T1k/T1l; chạy verification/Final Review rồi content
checkpoint và handoff riêng. Verification budget tối đa `10m`, từng command có
watchdog `120s`, heartbeat `5s`, process-tree kill và zero automatic retry.

Acceptance: T1i legacy bị supersede; hai bounded child subplan và
T1h1c/T1j/T1k/T1l có dependency, exact scope,
capacity, acceptance, verification, stale guard, Final Review và handoff riêng;
T1h2 giữ `not-claimable`; docs/governance/Core/doctors/diff pass; Final Review zero
blocker và zero unowned finding. Material charter drift `AOS17-REL-F6` phải bind
owner T1h1c, target W6-P3 pre-evidence và acceptance dưới đây.

### T1h1c — Charter current-gate-trigger synchronization

Exact scope:

- `docs/evolution/aos-17/phase-charter.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Dependency là T1h1b durable handoff và Context Memory `FRESH`. Task chỉ đồng bộ
authority projection: giữ gate `c66b3a5` là historical accepted evidence nhưng đánh
dấu stale cho release; chỉ rõ T1j là evidence-only predecessor và W6-P2-T1k là next
cumulative trigger trước T1l. Đồng thời reconcile charter supervision wording với
versioned registry hiện hành: default `120s`, existing explicit `300s` behavioral/
`180s` portability ceiling, không đổi restore shard `120s`. Purpose, phase scope và
exit gate không đổi.

Capacity envelope: tối đa `100` dòng documentation growth, `4096` byte machine-data
growth, zero source/test line, zero manifest mutation, zero hosted dispatch và zero
automatic retry. Subtasks hữu hạn: update charter trigger; sync evidence/roadmap/
status; replay contradiction/governance checks; Final Review, checkpoint và handoff.
Verification budget tối đa `10m`, từng command watchdog `120s`, heartbeat `5s`,
process-tree kill và zero retry.

Acceptance: charter, roadmap, phase plan, release evidence và current status thống
nhất rằng `c66b3a5` không còn current release authority và không còn mâu thuẫn
timeout supervision; T1j chỉ claimable sau T1h1c handoff; docs/phase-review/Core/
doctors/diff pass; Final Review zero blocker/material/unowned finding và handoff
riêng.

### T1j — Fresh cross-platform evidence, không tạo release

Exact scope:

- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Dependency là T1h1c durable handoff và Context Memory `FRESH`. Pin một source freeze
có `HEAD == origin/main`, previous verified range base, workflow digest, eval
registry digest và working-manifest digest. Trên đúng freeze đó, chạy fresh local
accepted tuple `67/67 + 83/83`, release-policy pre-dispatch gates và đúng một hosted
Ubuntu/macOS/Windows tuple `67/67 + 83/83`. Attempt một, zero automatic retry; run
#122 và mọi partial pass cũ không được tái dùng.

Capacity envelope: tối đa `180` dòng documentation growth, `16384` byte machine
evidence, zero source/test growth, zero manifest mutation, đúng một hosted dispatch
và zero automatic retry.

Subtasks hữu hạn: pin tuple; chạy hai local invocation độc lập; chạy pre-dispatch
gates; dispatch đúng một hosted matrix; hash-bind evidence rồi Final Review,
checkpoint và handoff. Local behavioral case và portability shard dùng canonical
per-case/per-shard watchdog tối đa `300s`/`180s`, heartbeat `5s`, process-tree kill;
hosted jobs là ba shard độc lập với workflow ceiling `20m/20m/45m`, zero retry.

Acceptance: local và cả ba hosted job pass trên exact freeze; artifact/summary hash,
run/job ID và timing envelope được bind. Đây chỉ là evidence checkpoint, không tạo
verified manifest hoặc release claim. Bất kỳ failure nào consume tuple và trả
`STOP_AND_SPLIT`; không rerun, không sửa source trong task này và không mở T1k.

### T1m — Owner-directed Local-Verified Baseline governance amendment

Exact scope là decision `AOS17-W6-D2`, phase decomposition, plan này, release
evidence, charter, roadmap và current status. Dependency là Owner Directive ngày
2026-08-24, T1j durable `STOP_AND_SPLIT` handoff và Context Memory `FRESH`.

Capacity envelope: tối đa `300` documentation line, `16384` machine-data byte, zero
source/test/workflow/manifest mutation, zero hosted dispatch và zero retry. Acceptance:
classification không giả hosted/cross-platform proof; T1j1/T1l immediate edge được
supersede; T1k→T1n→T2 và AOS-19 defer có exact owner/target/acceptance; docs/Core/
doctors/diff pass; Final Review và handoff riêng.

### T1k — Current cumulative phase re-review

Exact scope:

- `docs/evolution/aos-17/analysis/cumulative-phase-review.md`
- `docs/evolution/aos-17/evidence/cumulative-phase-review.json`
- `docs/evolution/aos-17/phase-charter.md`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Dependency là T1m durable handoff và Context Memory `FRESH`. Resolve
canonical reviewer rồi review đầy đủ từ accepted gate `c66b3a5` qua mọi commit,
source/test mutation, failure/remediation receipt, exact T1j tuple và Owner Directive.
Reviewer phải kiểm hosted gap có đủ owner `project owner`, target `AOS-19` và finite
acceptance theo `AOS17-W6-D2`. Nếu finding
chỉ là projection lag trong exact scope, remediate và re-review; finding cần path
khác phải `STOP_AND_SPLIT` trước mutation.

Capacity envelope: tối đa `360` dòng documentation growth, `32768` byte machine
evidence, zero source/test/manifest mutation, zero hosted dispatch và zero automatic
retry.

Subtasks hữu hạn: inventory commit/receipt span; resolve reviewer; challenge mọi
workstream và T1j proof; own/remediate finding trong scope; replay gates rồi Final
Review, checkpoint và handoff. Local verification chia thành invocation độc lập,
tổng budget `10m`; từng command dự kiến dưới `120s`, hoặc phải dùng watchdog,
heartbeat `5s`, process-tree kill và zero retry.

Acceptance: reviewer verdict `PASS` hoặc `PASS_AFTER_REMEDIATION`, zero blocker và
zero unowned material finding; material defer chỉ khi có explicit owner, target
phase và acceptance. Correlation disclosure, applicable Core/release evidence,
Final Review và durable handoff phải được bind. Gate này không tự tạo release.

### T1l — Stale-guarded two-commit verified release — deferred to AOS-19

Exact scope:

- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

T1l không còn current-claimable trong AOS-17 closeout. Contract dưới đây được bảo
toàn làm acceptance follow-up AOS-19, earliest hosted dispatch `2026-09-01` local và
chỉ sau owner xác nhận quota/runner allocation restored. T1l không
dispatch hosted run mới nếu và chỉ nếu T1j tuple còn current: release-owned
source/test/runtime/workflow/package/update/config digests, eval registry, working
manifest và T1j source freeze phải giữ nguyên. Diff từ T1j freeze chỉ được chứa
declared governance/evidence projections của T1j/T1k và Context Memory. Bất kỳ thay
đổi release-owned nào làm tuple stale và bắt buộc `STOP_AND_SPLIT` về fresh evidence,
không reuse proof im lặng.

Khi guards khớp, replay local Core, docs/governance, committed-whitespace,
provenance, package/update, cross-project/application-data preservation và doctors.
Sau đó tạo content commit chỉ cho release evidence/roadmap/status, rồi generated
manifest commit riêng có `source_commit` đúng content commit; replay provenance,
package/update và doctors trên manifest commit.

Capacity envelope: tối đa `220` dòng documentation growth, `16384` byte machine
evidence, đúng một generated manifest path, zero source/test growth, zero hosted
dispatch và zero automatic retry.

Subtasks hữu hạn: verify stale guards; replay local gates; tạo content commit; sinh
manifest bind đúng content commit; replay post-manifest gates rồi Final Review và
handoff. Local verification chia thành invocation độc lập, tổng budget `10m`; từng
command dự kiến dưới `120s`, hoặc phải dùng watchdog, heartbeat `5s`, process-tree
kill và zero retry.

Acceptance khi follow-up được mở hợp lệ: fresh local/hosted tuple và stale guards pass; manifest
`aos17-v9.1.0-canonical` bind content commit và verified payload; no field maturity,
absolute-safety hoặc AOS-18 claim.

### T1n — Local-Verified Baseline package checkpoint

Exact scope:

- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Dependency là accepted T1k current-gate handoff và Context Memory `FRESH`. Replay
local Core, docs/governance, committed-whitespace, provenance against the existing
working baseline, reproducible package/update, cross-project và application-data
preservation. Không build verified manifest, không dispatch hosted và không mutate
source/test/workflow.

Capacity: tối đa `180` documentation line, `16384` machine-data byte, zero
source/test/manifest mutation, zero hosted dispatch/retry; verification budget `10m`,
watchdog `120s`, heartbeat `5s`, process-tree kill. Acceptance: local gates sạch,
hash-bind package/check results, `classification=LOCAL_VERIFIED_BASELINE`,
`verified_release=false`; Final Review, content checkpoint và handoff riêng.

### W6-P3-T2 — Terminal phase handoff

Exact scope:

- `docs/evolution/aos-17/handoff.md`
- `docs/evolution/aos-17/phase-charter.md`
- `docs/roadmap.md`
- `docs/context/current-status.md`
- generated Context transaction paths theo global contract ở trên

Dependency là accepted T1k và T1n durable handoff cùng Context Memory `FRESH`. Subtasks hữu
hạn: reconcile release/phase evidence; chạy terminal Final Review; cập nhật bốn
authority docs; tạo durable terminal handoff; refresh Context Memory và xác minh Git
clean/pushed. Không mở, claim hoặc decompose AOS-18.

Capacity envelope: tối đa `120` dòng documentation growth, `8192` byte machine-data
growth, zero source/test line, zero manifest mutation, zero hosted dispatch và zero
retry. Verification budget tối đa `10m`, từng command watchdog `120s`, heartbeat
`5s`, process-tree kill.

Acceptance: Local-Verified Baseline tồn tại với `verified_release=false` và hosted
gap deferred đúng contract; terminal Final Review zero blocker/unowned material;
Lifecycle `BOUND`, Genesis confirmed, Context Memory `FRESH`; zero active task, Git
clean/pushed và AOS-18 vẫn unopened. Content checkpoint và terminal handoff là hai
boundary riêng.

## Final Review và handoff

Mỗi node có correlated self-review, content checkpoint và durable Context Memory
handoff riêng; không gọi cùng model/session là independent. T1h2 không claimable từ
current `UNKNOWN`; T1h1c/T1j/T1k/T1l tuần tự và không gộp authority. Nếu T1j fail, run bị
consume và không được dispatch lại trước quota reset cùng fresh owner confirmation.
T1k gate thiếu hoặc `REMEDIATION_REQUIRED` block T1n/T2. Terminal bị block đến T1k
và T1n handoff; AOS-18 không được mở trong graph.
