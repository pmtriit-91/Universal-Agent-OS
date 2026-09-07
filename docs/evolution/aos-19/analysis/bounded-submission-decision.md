# AOS19 R0 — Bounded submission và useful progress

Owner Codex, task `aos19-r0-bounded-record-submission`; frozen Root01 tại
[charter](../phase-charter.md), [eligible denominator](acceptance-envelope.md).

## API và authority

Existing primitives `plan_upsert`/`apply` bảo vệ conflict bằng kernel lock và target
hash nhưng trả BUSY/STALE cho caller, không tự chứng minh progress. Thêm explicit
`submit_record(proposal, confirm, deadline_seconds, max_attempts)` và CLI
`submit-record --input ... --confirm`: chỉ tạo **new record ID**, không overwrite.
Không implicit task admission, permission bypass, background queue hoặc external effects.
Caller phải có scope/approval tương ứng; `confirm` không tự cấp authority ngoài task.

Giữ same kernel lock khi kiểm new ID và lập canonical plan; nhả lock trước existing
apply, apply dùng target-byte currentness để loại race. Chỉ thử lại sau BUSY hoặc
STALE_TARGET_HASH: các branch đó trả trước target mutation. Mỗi retry replan từ state
hiện tại, giữ HEAD baseline. HEAD drift, existing ID, recovery pending, apply failure,
unknown outcome hoặc authority failure trả ngay; không replay ambiguity.

Deadline0–30seconds, attempt count1–64; default30/32. Jittered exponential backoff
0.05→0.8s giới hạn contention pressure và tránh tiêu attempts trước deadline. Không
persist retry platform/reservation/cache. Pending plans vẫn existing runtime artifacts,
không tự delete evidence. Không claim arbitrary scheduler fairness, perpetual arrivals,
adversarial lock holder hoặc distributed storage.

Deadline kiểm trước mỗi attempt/apply và trên acknowledgement; synchronous canonical
apply không bị kill nửa chừng bởi helper. Nếu operation vượt deadline nhưng đã ack thì
giữ ok/effect identity, `within_deadline=false`; liveness oracle phải FAIL. Outer
verification watchdog120s vẫn quản whole process tree. Không gọi timeout thành success.

## Falsification và remediation

Fixture dùng public API,2/4 actual processes,4 distinct IDs mỗi worker, simultaneous
start gate chỉ đồng bộ arrivals; không test mutex serializing work. Eligible8/16 IDs
khóa trước start. Useful progress = actual canonical effect count1 + distinct receipt
ack + within deadline. Mọi failed item giữ trong result/denominator, final doctor FRESH.

Initial short jitter0.02–0.12s:2workers8/8 PASS3.5191s, max24 attempts;4workers
**15/16 PRODUCT_FAILURE**7.3131s, một item hết64attempts trong khi deadline25s còn dư.
Đây là `AOS19-LIVENESS-01`, không bỏ item hoặc tính retry như progress. Remediate delay
growth/backoff giữ nguyên25s/64attempts và16work denominator. Changed-source rerun:
**16/16 PASS8.2154s**, max13attempts, zero failed/starved, tất cả effects đúng một lần.
Một finite batch chứng minh observation trong envelope, không probability/universal
fairness theorem. V0 cần matched source và compound runs, không lấy một PASS đóng phase.

Focused8/8 PASS: confirmation/bounds, actual apply, duplicate ID không thêm receipt,
real rival commit gây stale target rồi fresh replan, ambiguous failure không retry,
one-attempt BUSY exhaustion, recovery pending không auto apply. Test fake stale ban đầu
không thay bytes nên deterministic plan ID giữ nguyên; sửa test dùng actual rival
transaction, không sửa production để thỏa mock expectation.

## Review và scope

Final Review **PASS_AFTER_REMEDIATION** cho bounded submission checkpoint, correlated.
Source/test<=490lines,docs<=200,data<=6000,driver<=18cases; root tools40 giữ nguyên.
Additive facade/CLI delegation, nested submission/test/contention driver/topology,
analysis/charter và generated manifest/Context. Existing Core/router/eval domains khác
không đổi. No AOS19 acceptance hoặc AOS20 opening. Revert bằng reviewed source rollback
và regenerated manifest, giữ application-owned canonical effects/receipts.

Remaining: actual C1load+crash,C2contention+recovery,C3replay+contention,C4history+repair;
W-real repeated orientation/deep; package/portability/hosted claim-matched V0 và cumulative
review. Không claim Root01/Root02/phase PASS từ isolated contention. Recovery-pending
caller cần explicit recovery result và governed resubmission, không blind replay.

Checkpoint checks: Core613/613, governance2/2, Capacity/diff/links PASS;
source/test growth214lines, docs<200, data347bytes, no root direct-file growth.
