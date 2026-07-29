# AOS15-W5 — Final Review Gate

Trạng thái: **SUPERSEDED — R5b Final Review PASS_AFTER_REMEDIATION**

Original task authority: `aos15-w5-retention-portability` (`cancelled`).

Original remediation task authority: `aos15-w5-review-remediation` (`cancelled`).

Latest completed rescue task: `aos15-w5-r4b-static-convergence`.

Active closeout task: `aos15-w5-r5b-closeout`.

Current closeout review:
[`w5-r5b-closeout-review.md`](w5-r5b-closeout-review.md).

Current closeout verification:
[`aos15-w5-r5b-closeout-verification.json`](../evidence/aos15-w5-r5b-closeout-verification.json).

Rescue plan:
[`w5-rescue-plan.md`](w5-rescue-plan.md).

Decision:
[`../decisions/w5-rescue-strategy.md`](../decisions/w5-rescue-strategy.md).

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`.

Design authority:
[`w5-retention-portability-design.md`](w5-retention-portability-design.md).

Verification:
[`aos15-w5-retention-portability-verification.json`](../evidence/aos15-w5-retention-portability-verification.json).

Artifact này giữ nguyên phân tích và historical finding của snapshot trước rescue.
Current verdict, exact source freeze, replacement manifest và checkpoint boundary
thuộc R5b review/evidence ở trên; các số liệu historical bên dưới không còn là
completion authority.

## Kết luận

W5 đã triển khai retention inspection, archive explicit no-delete, deterministic
offline export và transactional restore trên continuity authority của W3/W4. Archive
giữ original và exact Git provenance; export external chỉ là
`external-unverified`; restore thành công giữ durable backup ở trạng thái
`rollback_ready`, còn `rollback_verified` chỉ được khai sau failure recovery thật.

Context Memory compaction trong snapshot đã review không còn dựa vào self-hash và path
allowlist đơn thuần. Apply tái dựng semantic transition, manifest và Project Memory
projection; doctor phát hiện projection mất hoặc khác canonical, còn `memory refresh`
chỉ mở transaction `repair-projection` khi projection là lỗi duy nhất.

Kết luận trên chỉ bind snapshot verification cũ. Current engine, test và CLI đã drift
khỏi working manifest; 14 path vẫn untracked và independent verdict vẫn `PENDING`.
Do đó không còn claim current rằng blocker/material đã được đóng. Rescue inventory
phải tái lập exact source boundary trước bất kỳ production mutation nào.

W6 chưa mở. Windows reserved/case-fold/Unicode collision, dependency-ordered
restore, stale-lock recovery, clean-clone, multi-generation và partial-loss release
proof vẫn là sáu gate tách biệt, không được khai pass từ W5.

## Ranh giới đã review

- Retention generation 1 chỉ inspect và archive exact selection explicit; mọi
  reference tiếp tục có `prune_eligible=false`, không có age/count executor hoặc
  prune mutation.
- `critical-active`, live required/state-aware, dependency target, completion
  evidence và recovery-pinned artifact luôn bị hold.
- Archive manifest, storage path, summary và receipt đều được derive lại; receipt
  `durable-verified` phải mở lại đúng exact file set, byte hash và reachable Git
  provenance.
- Export bundle bind project, Binding, Adapter fingerprint, provider-driven
  transitive closure, exact Git blob, portable W5 path, byte inventory và bounded
  privacy scan; destination có sẵn hoặc symlink drift bị từ chối.
- Restore chỉ chạm provider-authorized application target, tạo backup trước write,
  kiểm Core `verify-only`, rollback byte-for-byte và không giữ false receipt sau lỗi.
- Traversal directory/Git dùng entry, output, byte và timeout bounds; non-JSON entry
  cùng empty directory vẫn được tính vào giới hạn.
- CLI chỉ là adapter mỏng của canonical service; W5 không mở MCP mutation, không tự
  commit/push và không xác nhận Genesis.

## Finding và remediation

### `W5-FR-01` — compact plan re-derived có thể vượt no-delete intent

Mức ban đầu: `blocker`.

Plan validator cũ chỉ chứng minh field, hash, diff và path. Một plan được tạo lại đầy
đủ có thể bỏ original hoặc thêm projection tùy ý rồi vẫn qua self-integrity. Runtime
hiện bind exact before/after record set: unselected record giữ nguyên; selected
record chỉ đổi `active` thành `archived` cùng timestamp monotonic; một summary mới
duy nhất phải `supersedes` đúng selection. Cold store, manifest và projection đều
được tái dựng canonical. Hai fixture re-derived xác nhận delete-original và
projection rewrite đều fail trước write.

### `W5-FR-02` — creator/validator parity và projection recovery bị hở

Mức ban đầu: `blocker`.

Creator từng nhận duplicate record ID hoặc summary ID trùng cold record rồi tạo plan
mà validator của chính nó từ chối. Preflight hiện yêu cầu unique safe ID, selection
đầy đủ và summary ID mới. Doctor đồng thời kiểm exact Project Memory projection.
Projection drift đơn lẻ được sửa bằng plan `repair-projection` exact một file; source
stale, conflict hoặc lỗi khác không thể dùng operation này. Fixture tamper→repair
trả `FRESH`, còn projection kèm source drift bị repair-only validator từ chối.

### `W5-FR-03` — traversal boundary chưa thật sự bounded

Mức ban đầu: `blocker`.

Directory traversal từng dựa trên `os.walk`, còn Git helper có thể materialize output
lớn trước khi kiểm budget. Runtime hiện dùng incremental `os.scandir`, bounded
subprocess output, literal exact-path lookup và scoped prefix enumeration. Fixture
đếm cả non-JSON file, empty directory và oversized prefix output.

### `W5-FR-04` — receipt/rollback có thể overclaim durability

Mức ban đầu: `blocker`.

Archive, export và restore đã tách rõ durable/internal khỏi external provenance;
receipt bind exact contract Git blob. Successful restore chỉ khai
`rollback_ready`; injected failure chỉ khai `rollback_verified` sau exact recovery.
Backup-root symlink, post-receipt failure, cleanup failure và incomplete rollback có
reason code riêng, không được đổi thành success.

### `W5-FR-05` — portability và privacy claim cần giới hạn đúng generation

Mức ban đầu: `material`.

W5 giữ CRLF/binary byte-for-byte, chặn traversal, absolute, drive/UNC, symlink và các
signature secret/prompt/reasoning được contract hỗ trợ. Tài liệu không claim detector
tổng quát và không tính Windows collision, dependency ordering, stale-lock,
clean-clone, multi-generation hoặc partial-loss là đã hoàn tất.

### `W5-FR-06` — retry restore và regular-file read chưa fail-safe đầy đủ

Mức ban đầu: `material`.

Restore plan từng derive `backup_id` xác định từ cùng input, nên một lần rollback đã
thành công vẫn để lại durable backup và làm lần retry hợp lệ kế tiếp bị từ chối vì
collision. Mỗi restore attempt hiện dùng một cryptographically random backup ID;
plan, index và receipt vẫn bind exact ID nên không giảm provenance. Regular-file
reader đồng thời đã bỏ `Path.read_bytes()` không giới hạn: descriptor chỉ đọc tối đa
`maximum + 1`, so sánh `fstat` trước/sau cùng final `lstat`, và fail closed khi file
bị thay, đổi loại hoặc vượt budget. CLI JSON ingress dùng cùng bounded reader thay vì
pre-stat rồi `Path.read_bytes()`. Restore-plan validator kiểm type/path và bắt
traversal trước khi dereference. Fixture mới xác nhận identical retry sau rollback,
bounded CLI/runtime read và rehashed traversal fail closed không exception.

### `W5-FR-07` — scope task và consumer authority chưa khép kín

Mức ban đầu: `material`.

Ba file operator/contract cần thiết nằm ngoài scope task W5 chính, còn review và
evidence chưa có inbound authority link. Task `aos15-w5-review-remediation` sở hữu
chính xác `.agents/README.md`, `.agents/USER_GUIDE_VI.md` và
`.agents/core/contracts/context-memory-plan.schema.json`. Phase charter, current
status và roadmap hiện liên kết trực tiếp review cùng evidence để report không tồn
tại như bản nháp rời rạc.

### `W5-FR-08` — portability runtime parent có thể redirect write ra ngoài project

Mức ban đầu: `blocker`.

`plans`, `staging` và shared lock path từng dùng `mkdir(parents=True)` hoặc
`mkdtemp(dir=...)` mà chưa chứng minh mọi parent component là directory thật. Một
`staging` symlink có thể nhận toàn bộ bundle ở ngoài project trước khi validation về
sau trả lỗi. Runtime hiện có một central owned-directory guard: kiểm từng lexical
component, từ chối symlink/non-directory/out-of-root resolution, tạo tuần tự không
theo symlink và recheck trước publish. Plan, staging, shared locks, archive và receipt
roots đều dùng guard này. Sáu fixture xác nhận runtime, plan, staging, lock, archive
và receipt symlink không tạo external payload hoặc được rollback sạch trước claim.

## Historical verification snapshot trước rescue

Các kết quả dưới đây là evidence của snapshot trước source drift, không phải current
completion claim:

- Continuity portability: `78/78` executable; 6 case defer rõ sang W6.
- Context Memory: `55/55`, gồm semantic compact, creator parity, canonical
  projection và transactional projection recovery.
- Continuity W3 regression: `36/36`.
- Continuity transactions W4 regression: `16/16`; 2 metadata gate tiếp tục defer.
- Tổng focused executable: `185/185`.
- Independent reviewer verdict: đang chờ rerun trên toàn diff sau remediation.
- `py_compile`, JSON/schema parse và `git diff --check`: PASS.
- Core working manifest: `239/239`, release ID
  `aos15-w5-retention-portability-working`, provenance `working-baseline`.
- Aggregate Agent OS: `45/45`; lifecycle và Adapter `BOUND`.
- Context Memory doctor: `FRESH`; 23 historical v1 evidence reference tiếp tục được
  disclosure, không bị rewrite.
- Continuity doctor: topology `complete`, authority `unavailable` đúng dirty
  pre-checkpoint state; source W5 chưa commit và Genesis state-aware vẫn `missing`.

Không claim hosted CI hoặc verified release mới.

## Materialization state

Không archive, export hoặc restore artifact nào được apply lên canonical project
state trong W5 review; runtime proof dùng isolated fixtures. Current continuity
catalog vẫn là authority của W4, Genesis tiếp tục state-aware `missing`. Hai task W5
cũ đã được chuyển `cancelled` để loại scope conflict nhưng source vẫn được giữ nguyên.
R1 inventory đã trả `SALVAGE_SELECTIVE`. R2 test harness đã trả
`PASS_AFTER_REMEDIATION`: năm shard có import tường minh, static undefined-name gate
sạch, exact parity `83/83` và dual timeout probe đã đóng đường treo khi descendant
giữ pipe. R3a–R3d modularization, R4 integration, R4b static convergence và R5b
closeout review đều đã hoàn tất. Current verdict là `PASS_AFTER_REMEDIATION` theo
[`w5-r5b-closeout-review.md`](w5-r5b-closeout-review.md); R5b vẫn active cho đến
content checkpoint và durable handoff. W6 chưa được claim.
