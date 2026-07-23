# Tổng review code và integrity từ đầu roadmap đến AOS15-W2

Trạng thái: **REMEDIATION_REQUIRED**

Audit ID: `roadmap-cumulative-review-aos15-w2`

Base được review: `f944abe76465444dfec63b9ebb9dd3073609ca27`

## Kết luận dành cho chủ sở hữu

Lộ trình không cần viết lại và các checkpoint release lịch sử không phải “pass giả”.
Mười bốn snapshot đại diện từ AOS-5 đến AOS-14 đều replay được bằng chính verifier
của snapshot; 16 manifest `verified-release` lịch sử đều trỏ tới source commit có
thật, nằm ngay trước manifest commit và khớp `created_from_repository_head`.

Tuy nhiên, trạng thái hiện tại **chưa đủ điều kiện mở AOS15-W3**. Audit tìm thấy bốn
blocker nền và bốn material finding mà focused test hiện tại chưa chặn. Ba nhóm quan
trọng nhất là:

1. một số handoff tự xác minh được receipt nhưng không còn khôi phục được exact
   evidence mà receipt đã hash;
2. release provenance, Context Memory và telemetry có đường đi cho phép claim mạnh
   hơn điều runtime thật sự chứng minh;
3. Genesis fresh-clone fail trên Windows vì hash đang phụ thuộc line ending của
   checkout.

Kết quả này không phủ định W1/W2 design. Nó bổ sung một repair gate trước W3 để W3
không xây continuity doctor trên nền durability/provenance còn hở.

Phản biện tiếp theo của chủ sở hữu được chấp nhận: policy chỉ nằm trong `docs` chưa đủ
để điều phối agent. Gate hiện đã có enforcement projection release-owned trong boot,
runtime invariant, routing và reviewer workflow; skill maintenance chỉ thêm guard,
không trở thành authority thứ hai.

Evidence máy đọc được:
[`cumulative-roadmap-review-verification.json`](../evidence/cumulative-roadmap-review-verification.json).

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
| CR-F04 | Blocker | Genesis evidence hash phụ thuộc checkout bytes. `core.autocrlf=true` làm fresh clone thành `stale`; hosted Windows fail đúng aggregate case này. | Local reproduction fail riêng `fresh-session-recovery`; hosted run `29986491640` |
| CR-F05 | Material | Context Memory doctor không fail closed có cấu trúc khi nested manifest sai type. | `repository: "corrupt"` gây `AttributeError`, exit 1, không có JSON |
| CR-F06 | Material | Validator task ledger không đạt parity với schema và privacy policy: thiếu status enum, type/time/evidence validation và forbidden-payload scan. | Status lạ + transcript marker không sinh reason code tương ứng |
| CR-F07 | Material | CI `git diff --check` là no-op với committed diff trên clean checkout. | Fixture committed trailing whitespace: lệnh CI exit 0; `git diff-tree --check --root -r HEAD` exit 2 |
| CR-F08 | Material | Aggregate eval nuốt stdout/stderr của command con khi report failure, làm hosted log không chỉ ra subcase. | `run_json` capture output nhưng `evaluate` không đưa output lỗi vào result |

Không sửa receipt bất biến để che CR-F01. Exact byte đã mất phải được ghi nhận là
historical limitation; chỉ reference còn reachable mới được claim recoverable.

## Current verification

Trên host local hiện tại:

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

## Repair gate đề xuất trước W3

| Thứ tự | Scope repair | Acceptance gate |
| ---: | --- | --- |
| 1 | Context/handoff durable evidence | Refresh và receipt mới phải bind exact source hash với existing Git commit; doctor phát hiện uncommitted/dangling/unreachable; lịch sử mất byte được disclosure, không giả phục hồi |
| 2 | Provenance và privacy | Verified release chỉ sinh từ clean exact HEAD/remote/commit có thật; telemetry không lưu raw prompt/evidence và claim redaction phải đúng byte |
| 3 | Context Memory fail-closed | Runtime đạt parity schema cho manifest/task/handoff, scan forbidden payload và mọi corruption trả JSON reason code |
| 4 | Cross-platform Genesis | Evidence normalization hoặc Git-blob semantics rõ ràng; fresh clone pass với `autocrlf=true` và hosted Windows |
| 5 | CI assurance/diagnostics | Whitespace kiểm committed range; failed command hiển thị bounded stdout/stderr; full local + hosted matrix sạch |

Repair phải theo Final Review Gate và checkpoint riêng. Sau khi năm gate trên PASS,
AOS15-W3 mới được mở trên clean HEAD. W3 vẫn giữ scope read-only continuity
schema/registry/profile/doctor; repair không được âm thầm kéo W4 write migration hoặc
AOS-17 orchestration vào sớm.

## Tiến độ remediation

### Scope 1 — CR-F01: Git-durable Context Memory và handoff

Trạng thái: **IMPLEMENTED_LOCAL_PENDING_CHECKPOINT** tại base
`f5601c1040caa662391feca754b3dbff3f40148f`.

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

Trên source trước khi sửa tài liệu trạng thái, doctor trả `FRESH` với 25 receipt v1,
169 reference, 146 reference recoverable và đúng 23 reference lịch sử
unrecoverable. Con số 23 giữ nguyên finding gốc dù đã có thêm hai receipt hợp lệ sau
base audit. Focused Context Memory fixture hiện PASS 32/32, gồm cả:

- chặn uncommitted/untracked evidence và refresh chưa commit;
- phát hiện missing, unreachable và Git-blob hash mismatch;
- chứng minh receipt v1 có thể tìm exact bytes ở commit reachable không trùng
  `base_commit`;
- làm `DEGRADED` khi receipt v2 khai commit evidence không tồn tại.

Scope này chưa được coi là checkpoint hoặc đóng CR-F01 cho đến khi Final Review,
manifest working-baseline và content commit hoàn tất. Local verification hiện PASS
Core 212/212, aggregate 38/38 và working manifest
`aos15-cr-f01-git-durable-evidence-working`; chưa có verified release mới. CR-F02–
CR-F08 vẫn unresolved; verdict cumulative tổng thể vẫn là `REMEDIATION_REQUIRED` và
W3 vẫn bị chặn.

Final Review riêng cho scope 1 đã rà soát trust boundary, schema/runtime parity,
transaction refresh, immutable receipt, checkout cleanliness và negative path. Lượt
review đầu phát hiện một material finding: legacy resolver chỉ kiểm `base_commit`,
nên đã đếm sai 108 reference không khôi phục được. Implementation được sửa để tìm
exact hash trên reachable history của chính path; hai regression case khóa cả nhánh
recoverable và unrecoverable. Sau remediation không còn blocker/material finding mới
trong scope CR-F01. Verdict scope là `PASS_AFTER_REMEDIATION_PENDING_CHECKPOINT`;
đây không phải verdict cho CR-F02–CR-F08 hoặc cumulative gate tổng.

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
- W1/W2 giữ verdict design `Verified`; cumulative assurance của repository là
  `REMEDIATION_REQUIRED`.
- Không claim current release mới, không sửa immutable historical receipt và không
  mở W3 trong audit này.
- Cumulative Phase Review Gate phải tự chạy sau mỗi major phase và trước khi phase kế
  tiếp mở; đây là trách nhiệm vận hành của Agent OS, không phải việc chủ sở hữu phải
  nhớ nhắc thủ công.
