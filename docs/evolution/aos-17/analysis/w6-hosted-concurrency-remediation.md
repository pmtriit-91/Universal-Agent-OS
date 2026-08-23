# AOS-17 W6 — Remediation hosted Linux concurrency trước release

Ngày lập: 2026-08-23
Task lập kế hoạch: `aos17-w6-p3-t1d-hosted-failure-remediation-plan`
Predecessor: `handoff-1719068ac0b308906e057e1d`
Trạng thái: **T1e2b VERIFIED, chờ handoff; T1f và terminal BLOCKED**

## Failure contract và quyết định

Fresh source freeze `1ae40ae` pass local `67/67 + 83/83`. Hosted run #121 dùng
đúng head/range/workflow, attempt một và zero rerun: macOS/Windows pass toàn bộ,
Ubuntu fail duy nhất `aos17-orchestration-adversarial-concurrency` tại `66/67`.
Compact summary chỉ bind case và diagnostic hash, không chỉ ra subcase hoặc nguyên
nhân. Vì vậy run đã consumed và release dừng; passing partial tuple không được dùng
làm completion evidence.

Review source cho thấy concurrency fixture duy nhất là C15: hai thread cùng apply
một plan và phải tạo đúng một winner, một loser với `TRANSACTION_LOCK_BUSY` hoặc
`STALE_TARGET`, đồng thời C20 phải giữ target hợp lệ. Shared kernel lock hiện tạo
file mới và ghi metadata trước khi lấy kernel lock. Đây là giả thuyết có độ tin cậy
trung bình về một create/open initialization race trên Linux, chưa phải root-cause
claim. Alternatives đáng tin là contender nhận reason code không nằm trong oracle,
critical section quá ngắn làm lộ state transition khác, hoặc failure thuộc runner.

Quyết định là tách diagnosis read-only/durable khỏi source mutation. Chỉ khi T1e1
chứng minh root cause và exact remediation surface thì T1e2 mới được claim. Không
nới oracle để chấp nhận state lỗi, không tăng retry, không đổi timeout để che race,
không tải full hosted log trước khi bounded local falsification không đủ.

## Dependency graph hữu hạn

`T1c failure handoff → T1d plan handoff → T1e1 diagnosis handoff → T1e2 STOP_AND_SPLIT → T1e2b cardinality verification handoff → T1f fresh release handoff → W6-P3-T2 terminal`

### T1d — Lập bounded remediation plan

Exact scope:

- `docs/evolution/aos-17/analysis/phase-decomposition-plan.md`
- `docs/evolution/aos-17/analysis/w6-hosted-concurrency-remediation.md`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Capacity envelope: tối đa `240` dòng documentation growth, `8192` byte machine-data
growth, zero source/test line, zero manifest mutation và zero hosted dispatch.

Acceptance: bind đủ dependency, exact scope, capacity, acceptance, verification,
Final Review và handoff riêng; giữ Linux root cause là `UNKNOWN` cho đến T1e1.

### T1e1 — Bounded diagnosis, không source mutation

Exact scope:

- `docs/evolution/aos-17/evidence/hosted-concurrency-diagnosis.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Pin predecessor, source bytes và hashes của shared lock, orchestration
   transaction, adversarial fixture, registry, workflow và Linux compact summary.
2. Chạy fixture adversarial tuần tự rồi stress bounded tối đa `500` invocation,
   từng invocation watchdog `120s`, stop tại failure đầu, zero automatic retry.
3. Dùng temporary copy/instrumented harness chỉ trong runtime để phân loại C15/C20,
   winner/loser reason code và lock metadata order; không sửa canonical source.
4. Nếu local không tái hiện hoặc diagnostic còn mơ hồ, lấy đúng targeted log excerpt
   của Ubuntu job một lần; không full-log ingestion.
5. Kết luận `PROVEN`, `INFERRED` hoặc `UNKNOWN`; chỉ `PROVEN` cùng exact source/test
   surface mới mở T1e2. Nếu chưa proven, `STOP_AND_SPLIT` tiếp, không đoán fix.

Capacity envelope: tối đa `500` invocations, một targeted hosted-log retrieval nếu
cần, `16384` byte evidence, zero source/test/manifest mutation, zero hosted dispatch.

Acceptance: root cause, counterevidence, alternatives, exact failure code/subcase,
reproduction count và smallest remediation surface có hashes; diagnosis Final Review
không có unowned material finding.

### T1e2 — TDD shared-lock remediation

Exact scope:

- `.agents/_tools/agent_os_transaction_lock.py`
- `.agents/_tools/continuity_portability/test_stale_lock_primitive.py`
- `.agents/_tools/multi_agent_orchestration/test_adversarial.py`
- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/hosted-concurrency-diagnosis.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

T1e2 chỉ claim khi T1e1 chứng minh root cause nằm trong exact scope trên; nếu không,
phải thay thế plan trước mutation. TDD RED phải tái hiện failure contract mà không
nới C15/C20. GREEN áp dụng smallest shared-lock fix, rồi chạy primitive, transaction
consumer, orchestration adversarial stress, full orchestration owner suites, Core,
portable paths, static checks và governance checks.

Capacity envelope: tối đa `160` non-generated source/test lines, `16` focused cases,
`500` stress invocation, watchdog `120s` mỗi process, zero automatic retry, một
generated working-manifest path, zero hosted dispatch.

Acceptance: deterministic single-winner/single-loser với target hợp lệ; legacy/
corrupt lock vẫn fail closed; live owner không bị steal; crash recovery giữ nguyên;
focused và owner regressions pass; Core `BOUND`; Final Review zero blocker/material/
unowned finding.

### T1e2b — Bounded wrapper-cardinality verification

Exact scope:

- `.agents/_tools/continuity_portability/test_stale_lock.py`
- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/analysis/w6-hosted-concurrency-remediation.md`
- `docs/evolution/aos-17/evidence/hosted-concurrency-diagnosis.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/context/current-status.md`

Thay đổi duy nhất trong source/test của task là expected primitive cardinality
`10 → 11` tại wrapper. Shared-lock source và primitive regression giữ read-only theo
hash đã handoff từ T1e2; không nới C15/C20, không thêm retry hoặc timeout.

Capacity envelope: `1/20` changed source/test line, zero new case, một generated
working manifest, tối đa `80` dòng documentation growth, zero hosted dispatch và
zero automatic retry.

Acceptance: wrapper aggregate `4/4`; portable aggregate `83/83` trên `11/11` shard;
shared-lock source/primitive hashes không đổi; Core `510/510`, lifecycle `BOUND`,
static và governance checks pass; Final Review zero blocker/material/unowned finding
và durable handoff riêng trước khi claim T1f.

### T1f — Fresh verified release replacement

Exact scope:

- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/release-verification.json`
- `docs/roadmap.md`
- `docs/context/current-status.md`

Sau T1e2b handoff và Context Memory `FRESH`, pin source freeze mới; chạy fresh local
`67/67 + 83/83`, toàn bộ release-policy gates và đúng một hosted Ubuntu/macOS/
Windows tuple mới, zero rerun. Chỉ khi cả ba job pass mới tạo content commit rồi
generated canonical manifest commit riêng và replay provenance/package/doctors.

Capacity envelope: tối đa `220` dòng documentation growth, `16384` byte machine
evidence, một generated manifest path, zero source/test growth, một hosted dispatch,
zero automatic retry.

Acceptance: local và hosted tuple pass trên exact source; manifest
`aos17-v9.1.0-canonical` bind content commit và verified release payload; không claim
field maturity, absolute safety hoặc AOS-18.

## Final Review và handoff

Mỗi task có Final Review correlated self-review, content checkpoint và durable
Context Memory handoff riêng. Cùng model/session không được gọi là independent.
T1e2 blocked nếu T1e1 chưa `PROVEN`; T1f blocked đến T1e2b handoff; terminal blocked
đến verified release handoff. AOS-18 không được mở trong graph này.
