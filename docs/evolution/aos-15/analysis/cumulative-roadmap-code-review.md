# Tổng review code và integrity từ đầu roadmap đến AOS15-W6/P3c

Trạng thái: **PASS_AFTER_REMEDIATION — P3C ACCEPTED, AOS-15
RELEASED/HANDED_OFF**

Audit ID: `roadmap-cumulative-review-aos15-w2`

P3c audit ID: `roadmap-cumulative-review-aos15-w6-p3c`

Base được review: `f944abe76465444dfec63b9ebb9dd3073609ca27`

Rerun hợp nhất: working tree trên base
`5f44fd4545970043d485b24764081d87df50338b`

## Kết luận dành cho chủ sở hữu

Lộ trình không cần viết lại và các checkpoint release lịch sử không phải “pass giả”.
Mười bốn snapshot đại diện từ AOS-5 đến AOS-14 đều replay được bằng chính verifier
của snapshot; 16 manifest `verified-release` lịch sử đều trỏ tới source commit có
thật, nằm ngay trước manifest commit và khớp `created_from_repository_head`.

Lượt audit đầu tìm thấy bốn blocker nền và bốn material finding mà focused test khi
đó chưa chặn. Ba nhóm quan trọng nhất là:

1. một số handoff tự xác minh được receipt nhưng không còn khôi phục được exact
   evidence mà receipt đã hash;
2. release provenance, Context Memory và telemetry có đường đi cho phép claim mạnh
   hơn điều runtime thật sự chứng minh;
3. Genesis fresh-clone fail trên Windows vì hash đang phụ thuộc line ending của
   checkout.

CR-F01–CR-F08 đã được remediate, Final Review và durable checkpoint/handoff. Rerun
hợp nhất sau remediation tiếp tục phát hiện hai material finding mới: validator/list
handoff chưa cùng trust boundary (`CR-F09`) và diagnostic redactor chưa che secret
có namespace prefix (`CR-F10`). Cả hai đã được sửa cùng negative fixture; Core
217/217 và aggregate 42/42 PASS trên working manifest
`aos15-cumulative-security-remediation-working`.

Kết quả cuối không phủ định W1/W2 design. Cumulative gate hiện trả
`PASS_AFTER_REMEDIATION` cục bộ, không còn blocker/material finding trong phạm vi đã
review. Verdict cùng CR-F09/CR-F10 đã được content checkpoint tại `0b825ce` và
durable handoff tại `eec3a21`. `AOS15-W3` hiện đủ điều kiện để mở nhưng chưa được
claim hoặc triển khai trong checkpoint này. AOS-14 vẫn là verified release gần nhất;
working manifest không tạo verified-release claim mới.

Phản biện tiếp theo của chủ sở hữu được chấp nhận: policy chỉ nằm trong `docs` chưa đủ
để điều phối agent. Gate hiện đã có enforcement projection release-owned trong boot,
runtime invariant, routing và reviewer workflow; skill maintenance chỉ thêm guard,
không trở thành authority thứ hai.

Evidence máy đọc được:
[`cumulative-roadmap-review-verification.json`](../evidence/cumulative-roadmap-review-verification.json).

## P3c final cumulative review — 2026-08-14

### Verdict

**PASS_AFTER_REMEDIATION.** Review từ durable checkpoint đã chấp nhận
`eec3a21b2d73ef5c952c3035c58503395bb30ed4` đến exact review head
`c02633810e3725376eea38b66444d6057f16de41`: `1.111` commit, `947` path,
`102.300` dòng thêm và `7.224` dòng xóa. Không còn blocker hoặc material finding
chưa có owner trong phạm vi AOS-15. Phase đủ điều kiện tạo verified release riêng;
verdict này chưa tự nhận manifest release đã được publish.

Kết quả `PASS_AFTER_REMEDIATION` bảo toàn lịch sử CR-F01–CR-F10 và toàn bộ W6
remediation; nó không đổi các failure run thành pass. Runs #107–#115 tiếp tục là
failure evidence bất biến. Run #116 là exact hosted acceptance duy nhất thỏa gate.

### Bằng chứng hiện tại

- Core/release tree `438/438`, lifecycle `BOUND`; manifest hiện tại là
  `working-baseline`, chưa phải verified release AOS-15.
- Aggregate release profile trên review head đạt `64/64`, source return code `0`,
  zero failure và zero automatic retry. Direct offline portability đạt `83/83`,
  source return code `0` và zero failure.
- Phase-review `6/6`, documentation `6/6`, portable paths `12/12`, release
  provenance `10/10`, publication `4/4`, workflow/committed-whitespace `12/12` và
  release package purity `1/1` đều pass.
- Context Memory `FRESH`, đúng một active task P3c, `363` receipt và `2.367`
  evidence reference; `2.344` recoverable, đúng `23` legacy reference không thể
  phục hồi đã disclosure, không rewrite. `raw_conversation_stored=false`.
- Run #116 (`31716954881`) bind head `5792782`, range base `72d5eab` và workflow
  digest `306350f2…`; Ubuntu/macOS/Windows cùng đạt `62/62 + 83/83`, release profile,
  redacted, source return code `0`, attempt `1`, zero rerun.
- Từ head #116 đến review head không đổi production Continuity hoặc hosted workflow.
  Delta release-owned duy nhất là Runtime Kernel/debugging contract và một focused
  eval `hosted-failure-discipline`; fixture đạt `7/7` và nằm trong aggregate hiện tại.

### Disclosure không chặn release

1. Actual Genesis của canonical workspace vẫn state-aware `missing`, đúng phase
   boundary; AOS-15 không tự tạo constitution thay owner.
2. Continuity doctor hậu handoff vẫn có topology `complete` nhưng authority
   `unavailable` vì working baseline và current authorities đã tiến sau canonical
   continuity snapshot. Runtime trả `CONTINUITY_SOURCE_DRIFT` và không load state
   stale làm authority.
   Clean-clone, partial-loss, multi-generation và terminal source-identical controls
   đã pass; report không nói quá current drift thành authority `available`.
3. `23` historical handoff reference mất exact byte là limitation đã được CR-F01
   checkpoint; validator tiếp tục disclosure đúng số lượng và mọi receipt v2 mới
   vẫn Git-durable. Đây không phải finding mới và không được dựng provenance giả.
4. Public publication vẫn bị chặn độc lập bởi `PROJECT_LICENSE_MISSING` cùng các
   owner/security gate liên quan; verified engineering release không tự bật public.

### Kết luận gate

Mọi workstream W1–W6, current source, provenance, durability, privacy/redaction,
schema/runtime parity, recovery, portability và hosted claim bắt buộc đã được review.
Không cần rewrite hoặc remediation source mới trong P3c. Verdict, verified manifest,
current authority và durable handoff đều đã hoàn tất; AOS-16 chỉ còn cần task claim
riêng theo governance.

Release checkpoint đã hoàn tất đúng thứ tự: verdict/content
`2ce2084bc59d7acef9acc8ad59e6e3a81ac0e3c9`, sau đó verified manifest
`38a2679e4d0cae9377aff3e8a5209a01a33d0f1f`, release ID
`aos15-v9.1.0-canonical`. Manifest có provenance `verified-release`, bind `438/438`
entry vào exact content commit và configured source locator. P3c đã terminal handoff
qua receipt `handoff-37f6c7033294fc0a38972d41`, commit `877382b`; Context Memory
refresh `3826859` trả `FRESH`, `0` active task, `0` error/conflict. Bản vá chống tái
sử dụng terminal task ID hậu release nằm ở working baseline `a9648a7` và receipt
`handoff-ea734252ecf3a27b0dda40f7`; nó không thay đổi checkpoint verified bất biến.

## Phạm vi và phương pháp

Audit kiểm tra:

- lịch sử Git và 16 phiên bản manifest `verified-release`;
- 14 release checkpoint đại diện bằng `git archive`, verifier Core và aggregate eval
  thuộc đúng snapshot đó;
- source hiện tại, schema/runtime parity, transaction, privacy, CI và portability;
- 23 handoff receipt, 152 evidence reference, reachable Git history và toàn bộ Git
  object database;
- current local suite và hosted CI matrix tại commit base;
- các probe đối kháng riêng cho provenance, corruption, transcript leakage,
  whitespace và Windows line ending.

Constitution First xác nhận mission hiện hành vẫn đúng: clean clone/máy khác phải
khôi phục đúng authority mà không cần chat cũ. Architecture Challenge kết luận không
cần rewrite; cần gia cố đúng trust boundary và thêm regression fixture.

## Bằng chứng lịch sử

| Checkpoint | Core | Aggregate | Replay |
| --- | ---: | ---: | --- |
| AOS-0..5 `64a2c60` | 120/120 | 14/14 | PASS |
| AOS-6 `b192623` | 124/124 | 16/16 | PASS |
| AOS-7 `3c5cd6e` | 134/134 | 17/17 | PASS |
| AOS-8 `8552e3c` | 143/143 | 18/18 | PASS |
| AOS-9 `7fe423d` | 155/155 | 20/20 | PASS |
| AOS-10 `f1d169c` | 163/163 | 21/21 | PASS |
| AOS-11 `cb9975d` | 178/178 | 22/22 | PASS |
| AOS-12 `ddb55a4` | 191/191 | 26/26 | PASS |
| AOS-12.1 `51b2b93` | 192/192 | 26/26 | PASS |
| AOS-12.2 `25ae133` | 192/192 | 26/26 | PASS |
| AOS-12.3 `5eb148c` | 195/195 | 27/27 | PASS |
| AOS-13.1 `38ce7a6` | 196/196 | 29/29 | PASS |
| AOS-13.2 `133705f` | 199/199 | 30/30 | PASS |
| AOS-14 `5d9389f` | 209/209 | 33/33 | PASS |

Đây là replay local từ exact Git snapshot trên host audit hiện tại. Nó chứng minh
checkpoint tự nhất quán; nó không thay hosted multi-OS evidence.

## Finding

| ID | Mức | Finding | Bằng chứng trực tiếp |
| --- | --- | --- | --- |
| CR-F01 | Blocker | Durable reference chưa bắt buộc exact byte tồn tại trong Git commit đã khai. Handoff có 23/152 reference thuộc 8/23 receipt không còn reachable từ current file hoặc reachable Git history; chỉ 5 còn trong dangling blob và 18 không còn trong object database. `plan-refresh` cũng có thể gắn hash của file chưa commit vào `git_commit=HEAD` rồi doctor vẫn trả `FRESH`. | Audit toàn bộ receipt/Git object; probe refresh ngay trên audit working tree; danh sách receipt trong evidence JSON |
| CR-F02 | Blocker | `build-manifest` gắn `verified-release` chỉ vì có locator và chuỗi 40 hex; không kiểm commit tồn tại, bằng HEAD, remote hay clean release tree. | Probe dirty tree + commit giả vẫn trả `ok:true` và `verified-release` |
| CR-F03 | Blocker | Usage telemetry HMAC `task` nhưng lưu `evidence` nguyên văn rồi khai `raw_prompt_stored:false`. | Raw marker xuất hiện trong JSONL sau `record_usage` |
| CR-F04 | Blocker | Genesis evidence hash phụ thuộc checkout bytes. `core.autocrlf=true` làm fresh clone thành `stale`; hosted Windows fail đúng aggregate case này. Follow-up trên run `29996713326` còn lộ hai portability defect tích lũy: fixture legacy CR-F01 lấy hash working-tree CRLF thay vì Git blob và CR-F03 dùng POSIX mode `0600` như acceptance tuyệt đối trên Windows. | Local reproduction fail riêng `fresh-session-recovery`; hosted runs `29986491640` và `29996713326`; focused reproduction của ba aggregate case |
| CR-F05 | Material | Context Memory doctor không fail closed có cấu trúc khi nested manifest sai type. | `repository: "corrupt"` gây `AttributeError`, exit 1, không có JSON |
| CR-F06 | Material | Validator task ledger không đạt parity với schema và privacy policy: thiếu status enum, type/time/evidence validation và forbidden-payload scan. | Status lạ + transcript marker không sinh reason code tương ứng |
| CR-F07 | Material | CI `git diff --check` là no-op với committed diff trên clean checkout. | Fixture committed trailing whitespace: lệnh CI exit 0; `git diff-tree --check --root -r HEAD` exit 2 |
| CR-F08 | Material | Aggregate eval nuốt stdout/stderr của command con khi report failure, làm hosted log không chỉ ra subcase. | `run_json` capture output nhưng `evaluate` không đưa output lỗi vào result |
| CR-F09 | Material | Handoff receipt tự rehash có thể được validator/list chấp nhận dù sai project, sai schema/shape hoặc chứa payload bị cấm. | Probe foreign-project, malformed v2 và transcript marker vẫn được list trước remediation |
| CR-F10 | Material | Bounded diagnostic redactor bỏ lọt sensitive key có namespace prefix. | Probe `OPENAI_API_KEY`, `GITHUB_TOKEN`, `AWS_SECRET_ACCESS_KEY` và `client_secret` |

Không sửa receipt bất biến để che CR-F01. Exact byte đã mất phải được ghi nhận là
historical limitation; chỉ reference còn reachable mới được claim recoverable.

## Verification tại base audit

Tại base `f944abe` trên host audit:

- Core 210/210, aggregate 35/35, Cumulative Phase Review fixture 6/6 và
  Context Memory 24/24;
- Genesis transaction 7/7 và adversarial 52/52;
- routing, Python compile, JSON parse đều PASS;
- không có symlink hoặc executable file ngoài policy.

Context Memory doctor trả `FRESH` theo validator hiện hành, nhưng verdict audit không
dùng trạng thái đó để claim Git-durable: refresh hiện kiểm current working-tree bytes
và ancestor HEAD, chưa chứng minh commit được khai thật sự chứa exact bytes.

Hosted run
[`29986491640`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29986491640)
PASS Ubuntu và macOS, FAIL Windows ở
`project-genesis-transactions-projection-and-recovery`. Khi tái chạy focused fixture
với `core.autocrlf=true`, chỉ `fresh-session-recovery` fail và doctor báo drift ở
Binding, README cùng confirmation receipt. Vì vậy đây là portability defect có thể
tái hiện, không phải trạng thái “đang chạy” chưa kết thúc.

Follow-up sau checkpoint CR-F01 và CR-F03 xác nhận hai failure Windows mới không phải
hai implementation bug độc lập của Context Memory:

- `legacy-handoff-reachable-history-recovers` tạo receipt v1 từ working-tree bytes
  CRLF trong khi runtime đúng contract chỉ tìm exact Git blob LF; fixture đã tự tạo
  provenance không thể tồn tại trong reachable history;
- telemetry vẫn tạo HMAC đúng, nhưng acceptance
  `stat.S_IMODE(path.stat().st_mode) == 0o600` giả định permission model POSIX.
  Windows không chứng minh confidentiality bằng mode bit đó, nên contract cần cơ chế
  bảo vệ khóa native thay vì bỏ test.

## Repair gate đề xuất trước W3

| Thứ tự | Scope repair | Acceptance gate |
| ---: | --- | --- |
| 1 | Context/handoff durable evidence | Refresh và receipt mới phải bind exact source hash với existing Git commit; doctor phát hiện uncommitted/dangling/unreachable; lịch sử mất byte được disclosure, không giả phục hồi |
| 2 | Provenance và privacy | Verified release chỉ sinh từ clean exact HEAD/remote/commit có thật; telemetry không lưu raw prompt/evidence và claim redaction phải đúng byte |
| 3 | Context Memory fail-closed | Runtime đạt parity schema cho manifest/task/handoff, scan forbidden payload và mọi corruption trả JSON reason code |
| 4 | Cross-platform integrity | Genesis dùng Git-canonical bytes cho tracked clean evidence; legacy Context Memory fixture chỉ claim hash thực sự có trong Git; telemetry dùng `0600` được kiểm chứng trên POSIX và current-user DPAPI trên Windows; ba focused case cùng hosted Windows phải PASS |
| 5 | CI assurance/diagnostics | Whitespace kiểm committed range; failed command hiển thị bounded stdout/stderr; full local + hosted matrix sạch |

Repair phải theo Final Review Gate và checkpoint riêng. Sau khi năm gate trên PASS,
AOS15-W3 mới được mở trên clean HEAD. W3 vẫn giữ scope read-only continuity
schema/registry/profile/doctor; repair không được âm thầm kéo W4 write migration hoặc
AOS-17 orchestration vào sớm.

## Tiến độ remediation

### Scope 1 — CR-F01: Git-durable Context Memory và handoff

Trạng thái: **CHECKPOINTED** bằng content commit
`1e4939fd6b5677cdc1a74e25a89e20b3a0e6454d` và durable handoff commit
`273180a288ba0957a32dc57934bdc73c1029424b`.

Runtime hiện lấy SHA-256 từ Git blob của commit được khai, bắt buộc commit tồn tại và
reachable từ current HEAD, đồng thời từ chối evidence untracked, staged hoặc có
working-tree delta. Context Memory refresh không còn được phép lấy bytes chưa commit
rồi gắn nhãn `git_commit=HEAD`. Doctor phân biệt missing commit, unreachable commit,
path không có trong commit, Git-blob hash mismatch, current evidence stale và
uncommitted evidence bằng reason code riêng.

Handoff receipt mới dùng schema v2 và mỗi evidence reference bắt buộc có bộ ba
`path` + `sha256` + `git_commit`. Receipt v1 lịch sử được giữ nguyên byte. Doctor chỉ
claim recoverable khi tìm thấy exact hash trong reachable Git history; nếu không tìm
thấy, nó phát cảnh báo `HISTORICAL_HANDOFF_EVIDENCE_UNRECOVERABLE` thay vì sửa receipt
hoặc dựng lại provenance giả.

Sau checkpoint, doctor trả `FRESH` với 26 receipt: 25 receipt v1 bất biến và một
receipt v2 Git-durable. Tổng 178 evidence reference gồm 155 reference recoverable và
đúng 23 reference lịch sử unrecoverable. Con số 23 giữ nguyên finding gốc thay vì
che mất exact byte đã thất lạc. Focused Context Memory fixture PASS 32/32, gồm cả:

- chặn uncommitted/untracked evidence và refresh chưa commit;
- phát hiện missing, unreachable và Git-blob hash mismatch;
- chứng minh receipt v1 có thể tìm exact bytes ở commit reachable không trùng
  `base_commit`;
- làm `DEGRADED` khi receipt v2 khai commit evidence không tồn tại.

Scope này đã qua Final Review, working-baseline, content checkpoint và durable
handoff. Local verification tại checkpoint PASS Core 212/212 và aggregate 38/38 với
manifest `aos15-cr-f01-git-durable-evidence-working`; chưa có verified release mới.
Tại thời điểm scope 1, CR-F02–CR-F08 chưa tự đóng; verdict cumulative tổng thể khi đó
vẫn là `REMEDIATION_REQUIRED` và W3 vẫn bị chặn.

Final Review riêng cho scope 1 đã rà soát trust boundary, schema/runtime parity,
transaction refresh, immutable receipt, checkout cleanliness và negative path. Lượt
review đầu phát hiện một material finding: legacy resolver chỉ kiểm `base_commit`,
nên đã đếm sai 108 reference không khôi phục được. Implementation được sửa để tìm
exact hash trên reachable history của chính path; hai regression case khóa cả nhánh
recoverable và unrecoverable. Sau remediation không còn blocker/material finding mới
trong scope CR-F01. Verdict scope là `PASS_AFTER_REMEDIATION`; đây không phải verdict
cho CR-F02–CR-F08 hoặc cumulative gate tổng.

### Scope 2 — CR-F02: verified-release provenance

Trạng thái: **CHECKPOINTED** bằng content commit
`87611bcbb2764b59ab0f0b71c29c69290dec50dd` và durable handoff commit
`815427924da52c69a8d7d4c469c6ff7fc8b60c29`.

Builder không còn suy ra `verified-release` chỉ từ hai chuỗi không rỗng. Cặp
`source_locator`/`source_commit` phải đầy đủ; commit phải là Git commit có thật và
trùng exact `HEAD`; locator phải trùng một fetch hoặc push URL đang được Git cấu
hình. Sau đó runtime đọc exact tree/blob trực tiếp bằng `git ls-tree` và
`git cat-file --batch`, không checkout và không đi qua export transform của
`.gitattributes`, rồi so sánh path, type, SHA-256 cùng symlink target của toàn bộ
release-owned tree với working tree. Manifest self được loại theo ownership policy
để tránh self-reference; project, runtime và client-local scope không bị biến thành
release provenance.

Mọi failure xảy ra trước atomic replace nên giữ nguyên manifest hiện hành.
`working-baseline` vẫn được phép phản ánh release tree đang phát triển, nhưng luôn có
`source_commit=null` và không thể được update planner tin như release. Ở phía
consumer, `verified-release` chỉ có `trusted_for_apply=true` khi
`created_from_repository_head == source_commit`; schema cũng khóa shape, full commit
và working-baseline nullability tương ứng.

Focused adversarial fixture PASS 10/10, gồm commit giả, commit tổ tiên, locator không
cấu hình, thiếu một nửa provenance, tracked/untracked release drift, export
attribute bypass, atomic non-mutation, working-baseline dirty tree và consumer
forgery. Evidence:
[`cr-f02-release-provenance-verification.json`](../evidence/cr-f02-release-provenance-verification.json).

Trust boundary này cố ý là offline local proof. Nó không chạy network và không claim
commit đã được push hoặc remote đang reachable; publication/hosted evidence vẫn là
gate riêng. Mô hình release hai commit giữ nguyên: content commit được kiểm là exact
HEAD khi tạo manifest, sau đó manifest commit mới ghi manifest đó.

Final Review lượt đầu phát hiện implementation dùng `git archive`, nên
`.gitattributes` với `export-ignore` hoặc `export-subst` có thể thay đổi tập/byte được
đem so sánh. Runtime đã được sửa sang Git tree/blob plumbing trực tiếp và fixture
khóa cả hai attribute trên một verified build hợp lệ. Review cũng loại configured
remote value khỏi failure payload để diagnostics không làm lộ credential có thể nằm
trong Git config. Không còn blocker/material finding mới trong scope sau remediation;
verdict CR-F02 là `PASS_AFTER_REMEDIATION`. Tại checkpoint, Core PASS 213/213,
focused provenance PASS 10/10, aggregate PASS 39/39, lifecycle `BOUND` và Context
Memory `FRESH`. Đây vẫn là working baseline, không phải verified release mới.

### Scope 3 — CR-F03: activation telemetry privacy

Trạng thái: **CHECKPOINTED** bằng content commit
`850af15d639f54c453cecdc32744b1b6b3f46c91` và durable handoff commit
`ae5ebd141a8fa0f64c2903bafa67ed50a8476187`.

Architecture Challenge trả `PROCEED_WITH_GATES`: telemetry vẫn được giữ để đo số lần
chọn và tỷ lệ fail/decline, nhưng task và evidence chỉ được persist dưới HMAC cục bộ
có domain separation; receipt, runtime validator và bề mặt đọc phải dùng cùng một
contract; dữ liệu v1 có khả năng chứa raw evidence bị cô lập và disclosure chứ không
tự động xóa dữ liệu runtime thuộc consumer.

Activation receipt schema v2 thay `evidence` bằng tối đa tám
`evidence_hashes`, dùng `hmac-sha256-v2` khác domain với `task_hash`, đồng thời khai
rõ cả `raw_prompt_stored=false` và `raw_evidence_stored=false`. Input task/evidence
được giới hạn byte và reject trước write; HMAC key phải đúng 32 byte, được hạ
permission về `0600`, và receipt được append bằng một OS write sau khi exact runtime
validator xác nhận schema/hash. Review/history chỉ đọc bounded JSONL tail, chỉ nhận
receipt v2 tự hash hợp lệ và không còn project field `evidence`.

Receipt v1, receipt bị sửa hoặc record sai schema không được dùng cho thống kê hay
trả ra client. `usage_review` đếm riêng
`privacy_unsafe_records_ignored` để owner biết local runtime cũ cần xử lý; source
release không tự ý rewrite/delete telemetry application-local. Điều này chặn read
exposure và future raw write nhưng không claim đã xóa byte v1 từng tồn tại ở một
consumer cũ.

Focused privacy fixture tại checkpoint PASS 9/9, khóa raw marker absence, keyed/domain-separated
HMAC, giới hạn input, corrupt key, malformed Unicode, schema/hash tamper, receipt v1
isolation và hash-only read projection.

Final Review phát hiện bốn material gap trong lượt đầu: malformed Unicode có thể
raise, non-string hash container có thể làm validator raise, existing key chưa được
hạ permission và reader nạp toàn bộ JSONL. Cả bốn đã được remediate và thêm
regression coverage. Không còn blocker/material finding trong scope; verdict CR-F03
gốc là `PASS_AFTER_REMEDIATION`. Portability gap của key protection trên Windows
được phát hiện sau checkpoint và được quản lý trong scope 4, không sửa ngược receipt
CR-F03. Evidence:
[`cr-f03-telemetry-privacy-verification.json`](../evidence/cr-f03-telemetry-privacy-verification.json).

### Scope 4 — CR-F04: cross-platform integrity

Trạng thái: **PASS_AFTER_REMEDIATION** trên base
`ae5ebd141a8fa0f64c2903bafa67ed50a8476187`, verified head
`f8294b9bbe223eb9787005ea4f263954aa9de6af`. Task authority:
`aos15-repair-cr-f04-cross-platform-integrity`.

Genesis doctor và transaction guard giờ dùng byte canonical từ Git `HEAD` khi path
được tracked và Git-clean; path untracked, staged hoặc đang trong transaction vẫn
được hash từ byte thực. Vì vậy checkout LF và CRLF có cùng evidence identity mà
tampering vẫn làm path rời trạng thái clean và bị phát hiện. Confirmation receipt,
Project Binding, Genesis source và projection source hash cùng dùng một semantic,
không còn mỗi bề mặt tự chọn cách hash.

Fixture fresh clone chủ động clone với `core.autocrlf=true`, giữ cấu hình đó trong
clone, chứng minh working tree thật sự có CRLF rồi yêu cầu Genesis doctor `confirmed`
và projection hợp lệ. Focused Genesis transaction PASS 7/7; adversarial Genesis
PASS 52/52 và validator PASS 9/9 cục bộ.

Context Memory runtime không bị nới: evidence mới vẫn bind exact reachable Git blob.
Regression fixture v1 được sửa để receipt giữ SHA-256 của blob đã commit trong khi
working tree cố ý là CRLF. Focused Context Memory PASS 32/32, khóa cả điều kiện CRLF
và exact-history recovery.

Telemetry key dùng hai protection profile có cùng failure boundary:

- POSIX: key raw 32 byte chỉ hợp lệ sau khi mode thực tế bằng `0600`;
- Windows: key at-rest được bảo vệ bằng DPAPI current-user với entropy
  domain-specific; raw key 32 byte cũ được nâng cấp tại chỗ sang DPAPI. Symlink,
  corrupt key, DPAPI failure hoặc permission enforcement failure đều fail closed
  trước khi append telemetry.

Focused telemetry privacy hiện PASS 10/10 và capability lifecycle PASS 23/23 cục bộ.
Full working-baseline PASS Core 215/215, aggregate 41/41, routing, compile và
whitespace diagnostics. Final Review không còn blocker/material local; Microsoft
DPAPI contract xác nhận default current-user/same-machine scope, optional entropy
phải giống khi decrypt, integrity được kiểm bằng MAC và output phải `LocalFree`.
Implementation tuân thủ các boundary đó, không dùng machine-wide flag.

Hosted
[`run #41`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30016001782)
tại commit `f8294b9` PASS cả Ubuntu, macOS và Windows; Windows job hoàn tất trong
3m27s và toàn workflow trong 3m39s. External gate của CR-F04 đã đóng và verdict scope
là `PASS_AFTER_REMEDIATION`. Tại checkpoint CR-F04, cumulative verdict tổng vẫn
`REMEDIATION_REQUIRED`; W3 tiếp tục bị chặn bởi CR-F06–CR-F08. Evidence:
[`cr-f04-cross-platform-verification.json`](../evidence/cr-f04-cross-platform-verification.json).

### Scope 5 — CR-F05: Context Memory manifest fail-closed

Trạng thái: **HOSTED VERIFIED, CHỜ DURABLE CHECKPOINT/HANDOFF** trên base
`4cda7d0`. Task authority:
`aos15-repair-cr-f05-context-manifest-fail-closed`.

Root cause không nằm ở JSON parser mà ở thứ tự validation: runtime gọi `.get()` trên
`repository` trước khi chứng minh đó là object; các nhánh tương tự còn tồn tại ở
`budgets`, `sources`, `canonical_keys` và phép dựng tập tier. Vì vậy corruption có
thể thoát khỏi doctor dưới dạng `AttributeError` hoặc `TypeError`, làm CLI không thể
trả state/reason code có cấu trúc.

Runtime giờ validation shape trước semantic:

- repository và `remote_aliases` sai shape trả
  `CONTEXT_MANIFEST_REPOSITORY_INVALID`; contamination chỉ được so sau khi shape hợp
  lệ;
- `sources` không phải array trả `CONTEXT_MANIFEST_SOURCES_INVALID`; source field
  sai type, hash hoặc list shape trả `CONTEXT_SOURCE_FIELDS_INVALID`;
- tier completeness chỉ nhận tier string đã validation, nên object không hashable
  không thể đi vào set;
- budget object phải đủ key, integer không phải boolean và nằm trong schema range
  trước khi được dùng; shape sai trả `CONTEXT_MANIFEST_BUDGETS_INVALID`;
- doctor tính `source_count` an toàn khi `sources` không phải list.

Focused fixture bổ sung một corruption matrix gồm top-level scalar, repository
scalar, alias null, sources scalar, canonical key null, tier object và budgets
scalar. Context Memory
PASS 33/33; Core PASS 215/215, aggregate PASS 41/41, routing PASS và doctor của
workspace vẫn `FRESH` trên working manifest
`aos15-cr-f05-context-manifest-fail-closed-working`.

Final Review tìm thêm hai material path. `source.tier={}` đã bị source guard từ chối
nhưng vẫn đi vào tier-set completeness và có thể raise vì object không hashable.
Ngoài ra, `validate_manifest()` từ chối top-level scalar nhưng `doctor()` vẫn gọi
`.get()` trên chính scalar khi dựng response. Runtime và fixture đã sửa cả hai;
không còn blocker/material finding cục bộ trong scope. Hosted
[`run #44`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30059654882)
tại commit `fb10e874af4e491c398926a770bdb7ab1e70914b` PASS đủ Ubuntu, macOS và
Windows trong 3m47s. Verdict scope là `PASS_AFTER_REMEDIATION`; durable
checkpoint/handoff còn lại không thay đổi việc CR-F06–CR-F08 và cumulative verdict
tổng chưa đóng.
Evidence:
[`cr-f05-context-manifest-fail-closed-verification.json`](../evidence/cr-f05-context-manifest-fail-closed-verification.json).

### Scope 6 — CR-F06: active-task ledger schema và privacy parity

Trạng thái: **LOCAL PASS_AFTER_REMEDIATION, CHỜ DURABLE CHECKPOINT/HANDOFF** trên
base `75980ab`. Task authority: `aos15-repair-cr-f06-task-ledger-parity`.

Root cause là schema và runtime đã tiến hóa tách rời. JSON Schema bắt buộc status
enum, bounded string/list, full commit, `date-time` và evidence array, nhưng
`validate_tasks()` trước đó chỉ kiểm exact field, ID, scope/path và commit. Status
lạ vẫn được load như record không active; title/owner/time/evidence sai type không
sinh diagnostic, còn transcript marker trong task ledger không đi qua privacy
scanner. Writer cũng coercion một số field sang string và có thể raise khi evidence
không phải list.

Runtime giờ fail closed theo ba lớp:

- ledger envelope xác minh exact field set, integer schema version, project ID bound,
  tasks array và quét forbidden payload toàn ledger;
- từng task xác minh ID, title, owner, scope cardinality/item type/path safety, full
  commit, status enum, timezone-aware timestamp, evidence cardinality/item type và
  privacy marker bằng reason code riêng;
- transaction claim dùng cùng type/size/privacy boundary trước khi tạo task, không
  coercion input sai thành record có vẻ hợp lệ.

Focused fixture thêm corruption matrix cho tasks/task shape, status, title, owner,
scope, commit, timestamp, evidence và transcript marker; writer matrix khóa scalar,
oversize và forbidden proposal. Context Memory PASS 35/35. Core PASS 215/215,
aggregate PASS 41/41 và doctor workspace vẫn `FRESH` trên working manifest
`aos15-cr-f06-task-ledger-parity-working`.

Final Review lượt đầu phát hiện validator mới chỉ quét từng task và chưa chứng minh
writer áp dụng cùng contract. Ledger-wide privacy scan cùng writer-side regression
đã được bổ sung; không còn blocker/material finding trong scope. Hosted CI observation
cho checkpoint thông thường được giao cho chủ sở hữu theo operating decision ngày
2026-07-24 và không làm agent dừng remediation queue. Verdict scope là
`PASS_AFTER_REMEDIATION` cục bộ; CR-F07–CR-F08 và cumulative verdict tổng vẫn mở.
Evidence:
[`cr-f06-task-ledger-parity-verification.json`](../evidence/cr-f06-task-ledger-parity-verification.json).

### Scope 7 — CR-F07: committed whitespace assurance

Trạng thái: **CHECKPOINTED** bằng content commit `4b1e05ee4c5a50273246e6e6a7a13c29990b6aad`
và durable handoff commit `bf9d4ddfb16047b54573f610277e78b3fe6bea3d`.
Task authority: `aos15-repair-cr-f07-committed-whitespace`.

Root cause là CI chạy `git diff --check` sau checkout sạch. Lệnh này chỉ so working
tree với index, nên không kiểm byte đã nằm trong commit. Chỉ thay bằng kiểm `HEAD`
cũng chưa đủ: một push nhiều commit có thể đặt defect ở commit trước và clean tip
không chạm file đó; pull request cần đối chiếu với base của nhánh.

Checker mới có boundary hữu hạn:

- pull request dùng base SHA, push dùng event `before`, rồi chạy
  `git diff --check <base>..<HEAD>` trên full-history checkout;
- base phải là full 40-hex commit và object phải tồn tại; sai hoặc thiếu object fail
  closed thay vì âm thầm fallback;
- event không có base hợp lệ như first push dùng
  `git diff-tree --check --root -m -r HEAD`, bao phủ root và merge commit;
- working-tree và staged diff vẫn được kiểm riêng; diagnostic mỗi process bị giới hạn
  byte và mọi Git subprocess có timeout.

Fixture tạo repository thật và chứng minh năm case: clean checkout làm lệnh cũ no-op,
fallback phát hiện committed whitespace ở HEAD, HEAD-only không thay push range,
base-to-tip phát hiện defect nằm sau clean follow-up commit và repaired final range
PASS. Focused result 5/5. Working manifest
`aos15-cr-f07-committed-whitespace-working` PASS Core 217/217 và aggregate 42/42.

Final Review phát hiện fallback `diff-tree` cần explicit merge-parent mode; `-m` đã
được bổ sung và fixture chạy lại sạch. Không còn blocker/material finding trong
scope. Hosted CI observation thông thường được giao cho chủ sở hữu và không làm agent
dừng remediation queue. Verdict scope là `PASS_AFTER_REMEDIATION` cục bộ; CR-F08 và
cumulative verdict tổng vẫn mở. Evidence:
[`cr-f07-committed-whitespace-verification.json`](../evidence/cr-f07-committed-whitespace-verification.json).

### Scope 8 — CR-F08: bounded child diagnostics

Trạng thái: **CHECKPOINTED** bằng content commit
`c4b87907e470ea62bfbba9bd827a6f343d4d0fae` và durable handoff commit
`75753e325b075cd102cf15926d593fc6c06e7142`. Task authority:
`aos15-repair-cr-f08-bounded-child-diagnostics`.

Hai commit trước `3350e54` và `0ae4314` đã đưa diagnostic của command con vào
aggregate result, chỉ giữ child fail, giới hạn text 2.000 ký tự và tối đa 20 failure.
Vì vậy root finding “chỉ thấy return code” đã có implementation nền. Final Review
không viết lại cơ chế này mà rà trust boundary của chính implementation đó.

Review phát hiện sáu material gap: output bị cắt tail trước khi redaction; JSON key
có quote và authorization bearer chưa được che kín; `TimeoutExpired` có thể trả
bytes khiến partial output Windows bị bỏ; parsed JSON lạ sinh `child_result` rỗng;
field `passed` sai type có thể đưa payload thô vào report; fixture chưa chạy
`evaluate()` end-to-end hoặc khóa timeout/failure limit.

Runtime hiện decode partial bytes bằng UTF-8 replacement, redaction toàn chuỗi trước
khi lấy bounded tail, che sensitive assignment và bearer token, chỉ project scalar
an toàn cùng failed child đã whitelist, fallback về stdout đã lọc khi JSON không có
shape nhận biết và không gắn diagnostics cho command pass. Mọi count/text đều có
hard limit; raw stdout/stderr không được phát lại.

Focused fixture PASS 7/7, gồm structured failed-only projection, JSON/bearer
redaction, long-secret ordering, unknown-JSON fallback, 20-child limit,
`evaluate()` attachment và timeout partial bytes. Python compile PASS, working
manifest `aos15-cr-f08-bounded-child-diagnostics-working` PASS Core 217/217 và
aggregate 42/42. Không còn blocker/material finding trong scope; verdict CR-F08 là
`PASS_AFTER_REMEDIATION` cục bộ.

Hosted CI observation thuộc chủ sở hữu theo operating decision ngày 2026-07-24;
integration timeout vẫn được giữ tối thiểu 120 giây và agent không poll workflow.
Toàn bộ CR-F01–CR-F08 đã checkpoint/handoff nhưng W3 không tự mở: Cumulative Phase
Review Gate phải được rerun trên source hợp nhất trước khi chuyển phase. Evidence:
[`cr-f08-bounded-child-diagnostics-verification.json`](../evidence/cr-f08-bounded-child-diagnostics-verification.json).

### Scope 9 — CR-F09: handoff schema/runtime/list parity

Trạng thái: **CHECKPOINTED** bằng content commit `0b825ce` và durable handoff
`eec3a21`. Task authority:
`aos15-cumulative-review-after-remediation`.

Rerun đối kháng xác nhận self-hash chỉ chứng minh receipt không bị đổi sau khi tạo;
nó không chứng minh receipt thuộc đúng project, đúng schema hoặc an toàn để trả qua
list surface. Validator cũ có thể chấp nhận rồi hiển thị receipt foreign-project,
v2 sai shape hoặc chứa raw transcript marker nếu attacker tính lại `receipt_sha256`.

Runtime hiện fail closed trước khi receipt được đưa vào tập listable: exact field set,
schema version, ID/filename, project binding, task/owner/timestamp, reachable base
commit, outcome/risk/next-action bounds, evidence v1/v2 và forbidden payload đều
được kiểm. `list_handoffs()` chỉ project receipt đã qua cùng validator. Receipt v1
lịch sử vẫn bất biến và được list cùng warning durability; 23 exact evidence
reference đã mất không được biến thành recoverable claim.

Focused Context Memory fixture PASS 39/39. Live repository có 35/35 receipt hợp lệ,
10 receipt v2 Git-durable, 249 evidence reference, 226 recoverable và đúng 23 legacy
unrecoverable warning. Không còn blocker/material finding trong scope. Evidence:
[`cr-f09-handoff-runtime-parity-verification.json`](../evidence/cr-f09-handoff-runtime-parity-verification.json).

### Scope 10 — CR-F10: diagnostic secret redaction

Trạng thái: **CHECKPOINTED** bằng content commit `0b825ce` và durable handoff
`eec3a21`. Task authority:
`aos15-cumulative-review-after-remediation`.

Review lại F08 bằng secret corpus thực tế phát hiện regex left-boundary không match
key có namespace prefix. Vì vậy diagnostic tuy đã bounded vẫn có thể phát lại
`OPENAI_API_KEY`, `GITHUB_TOKEN` hoặc `AWS_SECRET_ACCESS_KEY`.

Redactor hiện nhận sensitive suffix sau namespace, giới hạn value match theo
non-greedy boundary, che authorization bearer/basic và vẫn chạy trước bounded tail.
Negative fixture khóa cả secret case lẫn false-positive như `tokenizer`,
`authorization_code`, `client_secretary` và `refresh_tokenizer`. Focused diagnostic
fixture PASS 15/15, Python compile PASS; integrated aggregate vẫn PASS 42/42. Không
còn blocker/material finding trong scope. Evidence:
[`cr-f10-diagnostic-secret-redaction-verification.json`](../evidence/cr-f10-diagnostic-secret-redaction-verification.json).

## Rerun hợp nhất sau remediation

Rerun sử dụng chính source hợp nhất trên base `5f44fd4`, không suy kết quả từ
self-report của từng scope:

- Core 217/217 và aggregate behavioral eval 42/42 PASS;
- Context Memory adversarial 39/39 và diagnostic redaction 15/15 PASS;
- 16/16 historical verified release giữ provenance/source-tree hợp lệ;
- 80/80 evidence reference của 10 receipt v2 khớp exact Git blob; 23 reference v1
  không còn exact byte tiếp tục được disclosure;
- lifecycle `BOUND`; working manifest
  `aos15-cumulative-security-remediation-working` có provenance
  `working-baseline`;
- Architecture Challenge trả `ACCEPTED_WITH_GATES`: W3 chỉ read-only, tách topology
  khỏi authority readiness, source hash lấy từ reachable Git blob và không kéo
  operation W4/W5 vào sớm.

Agent không poll hosted CI theo operating decision; integration timeout vẫn tối
thiểu 120 giây. Bằng chứng multi-OS đã có của các checkpoint trước được giữ nguyên,
nhưng working tree này không claim hosted verification hoặc verified release mới.

Verdict rerun: **PASS_AFTER_REMEDIATION** với 0 blocker và 0 material finding còn mở
trong scope. Content commit `0b825ce` và handoff commit `eec3a21` đã đóng
durable-work gate; W3 hiện `READY` nhưng chưa được claim hoặc triển khai.

## Enforcement follow-up cho Cumulative Phase Review Gate

Normative authority vẫn là
[`docs/work-governance-contract.md`](../../../work-governance-contract.md). Cơ chế
thực thi không sao chép policy:

- `.agents/AGENTS.md` và `.agents/core/bootstrap.md` phát hiện major-phase
  transition/release/final handoff, chọn reviewer và chặn khi gate missing hoặc
  `REMEDIATION_REQUIRED`;
- `.agents/core/runtime-kernel.md` khóa invariant phase transition;
- `.agents/routing/workflow-registry.json` route cumulative review sang
  `.agents/workflows/reviewer.md`;
- `.agents/skills/agent-os-maintenance/SKILL.md` thêm guard riêng khi Agent OS đóng
  phase, nhưng tự khai không phải gate authority;
- root `AGENTS.md` bind cơ chế universal đó vào source workspace hiện tại;
- `.agents/_tools/test-phase-review-contract.py` khóa đồng bộ sáu projection và
  resolver behavior.

Focused fixture 6/6 PASS. Working-baseline thực tế đạt Core 210/210 và aggregate
35/35; manifest hiện tại được rebuild thành
`aos15-cumulative-review-enforcement-working` với provenance `working-baseline`.
Không có verified release mới được claim; AOS-14 vẫn là verified release gần nhất.
Đây là remediation cho process-enforcement gap, không đóng bốn blocker runtime
CR-F01–CR-F04.

Ranh giới hiện tại: enforcement đã ở boot/routing/workflow và được fixture kiểm tra,
nhưng chưa có machine-readable phase state detector hoặc scheduler reason code.
AOS-15 phải làm gate result thành typed continuity reference có thể recovery;
AOS-17 mới sở hữu orchestration phase-transition tự động hoàn toàn. Trước thời điểm
đó, boot/reviewer projection vẫn bắt buộc chặn transition, nhưng không được claim đây
là hard runtime state machine.

## Verdict kiến trúc

- Mission và dependency sequence AOS-14 → AOS-15 → AOS-16 không bị đảo ngược.
- W1/W2 giữ verdict design `Verified`; cumulative assurance của repository trên
  checkpoint hiện tại là `PASS_AFTER_REMEDIATION`.
- Không claim current release mới, không sửa immutable historical receipt và không
  triển khai W3 trong audit này.
- CR-F09/CR-F10 chứng minh aggregate PASS không thay thế adversarial review; hai gap
  đã được khóa bằng negative fixture và integrated rerun sạch.
- Cumulative Phase Review Gate phải tự chạy sau mỗi major phase và trước khi phase kế
  tiếp mở; đây là trách nhiệm vận hành của Agent OS, không phải việc chủ sở hữu phải
  nhớ nhắc thủ công.
