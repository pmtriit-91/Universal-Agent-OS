# AOS19 R0 — Chi phí kiểm tra current evidence

Owner Codex; task `aos19-r0-growth-batch`, base
`deab88d64c342dbae7e8685b6533964bc95540b3`, authority V2 tại
[charter](../phase-charter.md). Concern thuộc Root01; không thêm root hoặc authority.

## Finding và lựa chọn

[B0](baseline-findings.md) đã chứng minh medium validation không hoàn tất trong
120 giây. Cùng source/ref được kiểm bằng nhiều Git subprocess trong một traversal.
Chọn tái dùng existing Git batch reader trong đúng một invocation và memoize
cleanliness theo file, với guard kiểm lại các dependency tại mỗi lần sử dụng.
Không bỏ evidence check, không tăng acceptance limit, không xóa historical evidence.
Không có cache xuyên invocation, TTL, persisted analytical result hoặc authority flag.

Fast path giới hạn ordinary local `.git`, config origins có thể kiểm tra và direct
HEAD ref. Guard bind HEAD/ref, index, config, packed refs, shallow/grafts, environment,
source bytes/mode và ancestor attributes. Thay đổi quan sát được làm validation fail
closed bằng `CONTEXT_EVIDENCE_CHANGED_DURING_VALIDATION`. Commit existence và blob
reads vẫn dùng existing per-use Git protocol; không cache existence verdict.
Replacement refs, custom environment/storage, include config, worktree indirection,
global/info attributes hoặc unsupported layout dùng existing one-shot path.
File có worktree attributes không reuse cleanliness verdict.

Git porcelain có thể refresh index khi kiểm tra một file vừa được touch/restore.
Dùng bản sao index tạm <=16 MiB để Git giữ nguyên semantics mà không sửa index thật.
Guard vẫn bind index thật; copy không là canonical state, được xóa khi scope kết thúc.
Thiếu writable temp space quay về existing path, không làm read-only validation mất
khả dụng. Tối đa 8192 cached paths, mỗi input hash <=16 MiB; vượt bounded input không
được coi là current snapshot. Không claim atomic snapshot trước uncooperative ABA,
arbitrary power loss, network filesystem hoặc concurrent config retarget ngoài model.

Alternative cache chỉ theo HEAD bị loại vì không phát hiện dirty index/source/config.
Tắt Git index refresh bị loại sau fixture touch/restore phát hiện verdict khác legacy.
Copy index theo invocation bảo toàn original Git comparison và giới hạn lifetime.

## Evidence quan sát được

Darwin arm64, Python 3.14.6; disposable real Git/service fixtures. Workload tuple là
records / refs mỗi record / history depth / repository files; không sửa E0 envelope.

| Workload | Tuple | Validation | Git subprocesses | Returned result bytes |
| --- | --- | --- | --- | --- |
| B0 medium | 200 / 8 / 32 / 2000 | TIMEOUT 120.062 s | Incomplete | Incomplete |
| R0 medium | 200 / 8 / 32 / 2000 | 2.5332 s | 23 | 674306 |
| R0 large | 2000 / 1 / 128 / 10000 | 5.0413 s | 9 | 2122306 |
| R0 fanout | 2000 / 8 / 128 / 10000 | 38.1939 s | 23 | 6742306 |

Load đầu/cuối: medium 0.1181/0.1227 s; large 0.2625/0.2670 s;
fanout 0.8044/0.8890 s. Worker peak RSS tương ứng 38338560/50528256/66863104 bytes.
Đây là self RSS, không phải process-tree peak. Service I/O counter không bao gồm Git
internals. Không claim OS-page-cache-cold, p95 hoặc measurement completeness.
Mỗi shard watchdog120 s, heartbeat10 s, một attempt, zero automatic retry.

Các measurement trên source worktree kế thừa base; benchmark không là exact final
commit V0. Final optional-temp fallback được thêm và kiểm riêng sau khi launch fanout;
normal fast path giữ nguyên. Runtime result `growth-*-r0-final.json` là working output;
bảng này giữ selected observations. V0 phải bind source/manifest cuối cùng và rerun
matched envelope trước phase-exit claim.

Harness `PASS` ở đây chỉ chứng minh predicates đã implement trong B0 driver. Returned
validation result vẫn vượt summary64 KiB; process-tree memory, full filesystem I/O,
history/bounds, contention và compound C1–C4 chưa được chứng minh. Không promote bảng
này thành Root01 PASS hoặc AOS19 exit. `AOS19-HARNESS-01` còn mở và có owner Codex,
gate V0: hoàn thiện measurement/output contract và coverage còn thiếu.

## Review và checkpoint

Final Review **PASS_AFTER_REMEDIATION** cho bounded batching, relation `correlated`.
`test_current_batch.py` 18/18: legacy verdict parity; guarded reuse; dirty bytes,
index/HEAD/config/mode/environment/attributes drift; replacement/include/symbolic-ref
fallback; symlink rejection; service/lifetime isolation; temp index cleanup và
no-temp fallback. Existing evidence-extraction10/10, evidence-batch8/8,
commit-batch14/14, deep-batch8/8, health-extraction10/10 PASS.
Không dùng correlated tests như independent acceptance.

Governance 2/2 PASS. Lần đầu gọi summary chỉ có JSON path bị collector reject
`COMPACT_SUMMARY_OUTPUT_PAIR_REQUIRED`; sửa invocation cung cấp JSON+Markdown rồi
rerun đúng hai checks, exit0. Đây là invocation error đã xác định, không blind retry
và không product failure. Primitive Capacity/root-cardinality phải PASS trước commit;
source/test growth <=480, docs<=200, data<=6000, cases<=18, root direct files40 giữ nguyên.
Generated manifest/Context chỉ theo governed transaction và exact-path inventory.

Rollback bằng reviewed revert batching/delegation và regenerate manifest; giữ nguyên
application-owned state. Không thay Root02 recovery protocol, AOS18 D0, resolver,
routing registry hoặc ROUTER-SEM-01. Không hosted/cross-platform/release claim.
Next: hoàn thiện HARNESS-01, liveness và compound envelope, rồi matched V0.
