# AOS15-W5 — Rescue plan và task decomposition

Trạng thái: **ACTIVE — R0–R4b complete; R5 attempt cancelled; R5b
checkpoint/handoff complete; post-checkpoint seal active**

Plan ID: `aos15-w5-rescue-plan`

Decision:
[`../decisions/w5-rescue-strategy.md`](../decisions/w5-rescue-strategy.md).

Owner: `codex-maintainer`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

## Mục tiêu

Cứu snapshot W5 hiện tại mà không tiếp tục phình scope, không mất untracked source và
không dùng verification stale để claim completion. Kết quả cuối phải cho phép agent
mới chỉ cần đọc phase charter, plan này và một active task để tiếp tục.

## Evidence baseline

| Claim | Trạng thái | Evidence |
| --- | --- | --- |
| Worktree W5 có 32 path: 18 modified, 14 untracked | `VERIFIED` | `git status --short` tại base `13fe73d` |
| Tracked diff có 1.893 additions/89 deletions; untracked files có 10.376 dòng | `VERIFIED` | `git diff --numstat` và line inventory 2026-07-28 |
| Engine portability có 6.418 dòng; test có 2.411 dòng | `VERIFIED` | Current source |
| Lifecycle là `DEGRADED` do ba Core manifest mismatch | `VERIFIED` | Lifecycle doctor 2026-07-28 |
| Final Review hiện hành là `REMEDIATION_REQUIRED`; independent verdict `PENDING` | `VERIFIED` | W5 review và verification artifact |
| Suite hiện tại là integration mega-test chậm nhưng có tiến triển trong probe đầu | `VERIFIED` trong cửa sổ probe | Bounded stack sampling; không phải full pass |
| Current snapshot pass `185/185` | `UNKNOWN` | Evidence cũ không còn bind current engine/test hash |

Output lệnh thô không được lưu vào plan. R1 sẽ tạo inventory evidence tối thiểu có
hash và kết luận đã lọc.

## Invariant rescue

1. Không `reset`, `clean`, delete, move hoặc rewrite hàng loạt snapshot trước salvage
   verdict.
2. Chỉ một W5 rescue task được `active` hoặc `blocked` tại một thời điểm.
3. Mỗi task chỉ sở hữu một concern; scope mới không được overlap task active.
4. Mọi review phải hợp nhất tracked diff và untracked inventory; `git diff` riêng lẻ
   không đủ.
5. Không rebuild manifest hoặc update verification receipt khi source còn thay đổi.
6. Không thêm behavior thuộc W6.
7. `agent_os_continuity_portability.py` tiếp tục là public canonical facade; module
   tách ra chỉ là implementation detail.
8. Mỗi command dài phải có hard timeout, progress định kỳ và không auto-retry.
9. Timeout hoặc failure dừng workstep để chẩn đoán; không mở rộng scope trong cùng
   phiên.
10. Commit/checkpoint/handoff vẫn tuân Final Review Gate và cần authorization riêng
    theo repository policy.

## Budget mặc định

- Một execution owner cho đến khi R2 chứng minh test shard ổn định.
- Một task không sửa quá 8 path, trừ R5 closeout đã liệt kê trước exact scope.
- Một workstep không tăng quá 1.200 dòng production nếu chưa challenge lại.
- Internal implementation module có budget mục tiêu tối đa khoảng 1.600 dòng; vượt
  budget phải ghi lý do coupling không thể tách an toàn.
- Public facade có budget mục tiêu tối đa khoảng 800 dòng sau extraction.
- Mỗi test shard phải có hard timeout tối đa 120 giây và không im lặng quá 15 giây.
- Không chạy aggregate khi targeted shard đang fail.

Các budget là escalation gate, không phải lý do cắt bỏ validation hoặc làm sai
behavior.

## Sub-plan P0 — Rescue control plane

### Task `aos15-w5-r0-rescue-control`

Trạng thái: **COMPLETE**

Scope:

- durable decision và rescue plan;
- task-ledger reconciliation;
- phase charter, current status, roadmap và W5 review/design status;
- không chạm implementation, test, schema hoặc manifest.

Acceptance:

- strategy `SALVAGE_FIRST` được owner-authorized;
- hai task cũ là `cancelled`, source vẫn giữ nguyên;
- đúng một task R1 active;
- các authority không còn claim current `PASS_AFTER_REMEDIATION`;
- JSON/docs/link review pass.

## Sub-plan P1 — Snapshot inventory và salvage gate

### Task `aos15-w5-r1-snapshot-inventory`

Trạng thái: **COMPLETE — SALVAGE_SELECTIVE**

Inventory:
[`w5-rescue-inventory.md`](w5-rescue-inventory.md).

Write scope duy nhất:

- `docs/evolution/aos-15/analysis/w5-rescue-inventory.md`.

Read scope:

- toàn bộ 32 path W5;
- base `13fe73d`;
- manifest, W5 review/evidence và direct W3/W4 dependencies.

Required output:

1. Exact path inventory gồm tracked state, ownership, byte/line count và SHA-256.
2. Phân loại từng path: `KEEP_AS_IS`, `SALVAGE_WITH_CHANGE`,
   `REGENERATE_AT_CLOSEOUT`, `OUT_OF_RESCUE_SCOPE`.
3. Dependency map giữa CLI, Context Memory, continuity, portability, schema, test,
   docs và application projection.
4. Bounded syntax/JSON/schema/privacy checks; không chạy full mega-suite.
5. Một verdict:
   - `SALVAGE_ALL`;
   - `SALVAGE_SELECTIVE`;
   - `RESTART_FROM_W4`.
6. Exact next task scope và acceptance; không tự claim task tiếp theo trước Final
   Review của inventory.

Exit gate:

- inventory bao phủ cả 14 untracked path;
- không có destructive action;
- finding được phân loại blocker/material/follow-up;
- salvage verdict có evidence và rollback path.

## Sub-plan P2 — Test observability và characterization

### Task `aos15-w5-r2-test-harness`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Final Review:
[`w5-r2-test-harness-review.md`](w5-r2-test-harness-review.md).

Verification:
[`aos15-w5-r2-test-harness-verification.json`](../evidence/aos15-w5-r2-test-harness-verification.json).

Được claim sau verdict `SALVAGE_SELECTIVE`.

Mục tiêu:

- biến mega-test thành case registry/shard có thể chạy độc lập;
- tách ít nhất `retention-archive`, `export`, `restore`, `path-security` và
  `cli-integration`;
- giữ hoặc tăng toàn bộ current executable case count, không silently drop case;
- phát progress và case ID trước thao tác dài;
- hard timeout theo shard, zero automatic retry;
- lưu baseline kết quả trước production extraction.

Non-goal:

- không sửa production để làm test xanh;
- không đổi W5 contract;
- không cập nhật manifest/evidence closeout.

Exit gate:

- từng shard chạy độc lập;
- failure chỉ ra exact case;
- aggregate parity được chứng minh;
- targeted runtime đủ bounded để agent không poll mù.

Kết quả:

- 5 shard vật lý độc lập, `83/83` case pass;
- hash tập case khớp baseline trước split;
- supervisor 880 dòng, shard lớn nhất 776 dòng và shared support 277 dòng;
- shard chậm nhất 53,273 giây, dưới hard timeout 120 giây;
- heartbeat 5 giây, fail-fast, zero automatic retry;
- dependency là import tường minh; Ruff `F821` sạch, Pyright phân tích đúng 7 file
  với 0 diagnostic, direct-module representative call đạt `5/5`;
- dual timeout self-test kill cả leader-alive sleeper và orphan pipe-holder trong
  khoảng 1,1 giây, với `timed_out=true` và `streams_closed=true`;
- production, schema, policy, manifest và historical evidence giữ nguyên hash R1.

Finding `W5-R2-F06` từng mở lại R2 vì năm shard phụ thuộc dynamic `globals()`
injection của supervisor. Remediation đưa shared fixture/helper vào support module,
thêm import tường minh và loại bỏ namespace injection. Finding blocker
`W5-R2-F07` sau đó phát hiện leader có thể thoát trong khi descendant giữ pipe làm
supervisor chờ vô hạn; vòng giám sát và process-tree cleanup đã được sửa, rồi dual
timeout probe chứng minh cả hai nhánh đều bounded. Exact parity `83/83` vẫn giữ
nguyên trên source cuối.

## Sub-plan P3 — Behavior-preserving modularization

Chỉ bắt đầu sau khi P2 characterization pass. Mỗi task dưới đây được claim tuần tự,
không tạo cùng lúc trong ledger.

### Task `aos15-w5-r3a-portability-foundation`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Tách bounded IO, path validation, owned-directory guard, Git access và shared models
thành implementation module nội bộ. Public imports/reason code/JSON shape không đổi.

Constitution gate: **PROCEED_WITH_GATES**. R3a phục vụ maintainer cần một facade nhỏ,
có thể review và tiếp tục qua nhiều phiên. Giá trị đo được là giảm coupling/size của
facade trong khi exact characterization giữ nguyên; non-goal là thêm behavior,
thay public contract hoặc kéo domain extraction của R3b–R3d/W6 vào task này.

Exit gate: foundation shard và toàn bộ characterization shard liên quan pass; không
circular import; facade vẫn là canonical entrypoint.

Kết quả:

- facade giảm từ 6.418 xuống 5.234 dòng;
- foundation 1.268 dòng, dưới budget 1.600, sở hữu 28 method IO/path/Git;
- dependency một chiều: facade kế thừa foundation, foundation không import facade;
- public imports/reason code/JSON shape giữ nguyên;
- targeted `64/64`, aggregate exact parity `83/83`, dual timeout self-test pass;
- Final Review:
  [`w5-r3a-portability-foundation-review.md`](w5-r3a-portability-foundation-review.md);
- evidence:
  [`aos15-w5-r3a-portability-foundation-verification.json`](../evidence/aos15-w5-r3a-portability-foundation-verification.json).

### Task `aos15-w5-r3b-retention-archive`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Tách retention inspection, archive plan/apply, archive manifest và receipt validation.
Không thêm prune hoặc age/count executor.

Exit gate: retention/archive shard pass; no-delete, hold và provenance invariant giữ
nguyên.

Kết quả:

- facade giảm từ 5.234 xuống 4.313 dòng;
- mixin retention/archive 1.020 dòng, sở hữu 9 method domain/helper;
- dependency một chiều: facade → retention/archive mixin → foundation;
- apply/receipt orchestration chung chỉ gọi helper archive, không kéo export sang R3b;
- retention/archive `17/17`, path-security `9/9`, export regression `32/32`;
- aggregate exact parity `83/83`, dual timeout self-test pass;
- Final Review:
  [`w5-r3b-retention-archive-review.md`](w5-r3b-retention-archive-review.md);
- evidence:
  [`aos15-w5-r3b-retention-archive-verification.json`](../evidence/aos15-w5-r3b-retention-archive-verification.json).

### Task `aos15-w5-r3c-export`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Tách export closure, Git provenance, bundle inventory/publish và export receipt.

Exit gate: export/path-security shard pass; bundle byte/hash/project binding và
`external-unverified` semantic giữ nguyên.

Kết quả:

- facade giảm từ 4.313 xuống 2.926 dòng;
- export mixin 1.493 dòng, sở hữu 14 method domain/helper;
- provider closure, Git provenance, bundle inspect/plan/apply và receipt binding đã
  tách sau facade;
- export `32/32`, path-security `9/9`, restore regression `23/23`;
- aggregate exact parity `83/83`, dual timeout self-test pass;
- Final Review:
  [`w5-r3c-export-review.md`](w5-r3c-export-review.md);
- evidence:
  [`aos15-w5-r3c-export-verification.json`](../evidence/aos15-w5-r3c-export-verification.json).

### Task `aos15-w5-r3d-restore`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Tách inspect bundle, restore plan/apply, backup, rollback và receipt validation.

Exit gate: restore/path-security shard pass; backup-before-write, rollback exact và
false-receipt cleanup giữ nguyên.

Kết quả:

- facade giảm từ 2.926 xuống 1.423 dòng;
- restore mixin 1.604 dòng, sở hữu 11 method domain/helper;
- bundle admission dùng một validator đã tách ở R3c, không sao chép hoặc import
  ngược facade;
- restore `23/23`, path-security `9/9`, export regression `32/32`;
- aggregate exact parity `83/83`, dual timeout self-test pass;
- Final Review:
  [`w5-r3d-restore-review.md`](w5-r3d-restore-review.md);
- evidence:
  [`aos15-w5-r3d-restore-verification.json`](../evidence/aos15-w5-r3d-restore-verification.json).

## Sub-plan P4 — Integration và remediation convergence

### Task `aos15-w5-r4-integration-remediation`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Mục tiêu:

- reconnect thin CLI adapter với canonical facade;
- verify Context Memory compaction/projection remediation như concern riêng;
- kiểm schema/runtime field parity;
- resolve blocker/material finding còn lại mà không kéo W6 vào;
- chạy targeted regressions W3/W4/Context Memory trước aggregate.

Exit gate:

- mọi shard W5 pass trên current source;
- W3/W4 và Context Memory regression pass;
- source freeze được tuyên bố với exact path/hash inventory;
- không còn blocker/material trong scope.

Kết quả:

- CLI tiếp tục gọi canonical facade; bounded JSON ingress giữ nguyên;
- Context Memory `55/55`, W3 `36/36`, W4 `16/16`;
- 12 JSON Schema pass meta-schema validation trong isolated environment;
- W5 aggregate exact parity `83/83`, zero timeout/retry;
- source freeze 32 release-owned path, digest
  `96bf81ca0564e79ee6da5e28e3aa8b85b0baa5be1c04504a898727f47bf9f8a3`;
- Final Review:
  [`w5-r4-integration-remediation-review.md`](w5-r4-integration-remediation-review.md);
- evidence:
  [`aos15-w5-r4-integration-remediation-verification.json`](../evidence/aos15-w5-r4-integration-remediation-verification.json).

### Task `aos15-w5-r4b-static-convergence`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION**

Final full-source static gate sau manifest attempt phát hiện import hygiene debt trong
ba source path chưa thuộc focused scope R2–R4. R4b sở hữu đúng ba path đó, một
review/evidence kết hợp và bốn authority; không sửa behavior, schema, manifest hoặc
application projection.

Exit gate:

- Ruff `F821,F401,I001,UP035` sạch trên toàn frozen Python surface;
- Context Memory `55/55`, W3 `36/36` và W5 aggregate `83/83` giữ nguyên;
- source freeze mới bind exact 32 path/hash;
- không còn blocker/material trong scope.

Kết quả:

- remediation chỉ chạm import trong ba exact source path;
- Ruff `F821,F401,I001,UP035` sạch trên 17 frozen Python path;
- Pyright sạch trên 7 test-harness path và 3 remediation path;
- Context Memory `55/55`, W3 `36/36`, W5 exact parity `83/83`;
- lượt W5 chạy song song bị outer watchdog dừng đúng thiết kế; rerun độc lập pass
  trong 123,492 giây, mỗi shard vẫn giữ timeout 120 giây và zero retry;
- source freeze thay thế 32 path có digest
  `bab298b31516f6ecaf920f742db19a79b8965ce98943fad8bc2ba958637153a5`;
- digest R4 cũ và manifest attempt `dc342a...` đều superseded-precheckpoint;
- Final Review:
  [`w5-r4b-static-convergence-review.md`](w5-r4b-static-convergence-review.md).

## Sub-plan P5 — Closeout

### Task `aos15-w5-r5-closeout`

Trạng thái: **CANCELLED — SOURCE_FREEZE_INVALIDATED**

Post-manifest gate tìm thấy material static debt trong ba frozen source path. Manifest
attempt hash `dc342a595a1f8d552301a6a391a1186caef044fa6c1e0ed7eaa6ad80caa122b7`
vì vậy bị supersede trước checkpoint và không được dùng làm completion proof. R5
không âm thầm sửa source hoặc rebuild lần hai trong cùng task.

### Task `aos15-w5-r5b-closeout`

Trạng thái: **COMPLETE — PASS_AFTER_REMEDIATION; HANDED_OFF**

R5b chỉ được claim sau Final Review R4b. Write scope ngoại lệ phải enumerate lại toàn
dirty surface và exact regeneration/handoff path. R5b được phép tạo đúng một
replacement working manifest trên source freeze mới; evidence phải phân biệt rõ
attempt R5 đã supersede.

Claim R5b ban đầu enumerate 64 path. Canonical refresh plan phát hiện
`.agents/project/context/warm.json` cũng là exact projection write, trong khi hai
Continuity seal file chỉ cần sau content checkpoint. Patch correction đầu nhắm nhầm
task R5 đã cancelled, nên final containment gate phải khôi phục scope lịch sử và sửa
đúng R5b trước commit. Current R5b scope là 63 path: 59 dirty path ban đầu, hai
closeout artifact, `warm.json` và handoff directory; hai seal file chuyển sang
post-checkpoint sub-task. Context Memory correction transaction
`94a454fe834548b667f6d3f5` trả doctor về `FRESH`. Context Memory doctor ở
pre-closeout boundary ban đầu trả `DEGRADED` chỉ với
`CONTEXT_PROJECTION_NON_CANONICAL` và
`TASK_LEDGER_STALE`, nên canonical `plan-claim` fail-closed. Rescue bootstrap ghi
trực tiếp đúng một ledger task; manifest/projection phải được canonical workflow tái
sinh trong R5b trước completion.

Thứ tự bắt buộc:

1. Review toàn bộ source freeze, gồm mọi previously-untracked file.
2. Rebuild working manifest đúng một lần.
3. Chạy focused và aggregate verification trên exact hashes.
4. Ghi evidence mới hoặc supersession rõ; không sửa lịch sử để giả current.
5. Independent Final Review trả `PASS` hoặc `PASS_AFTER_REMEDIATION`.
6. Trình owner exact diff và checkpoint proposal.
7. Chỉ sau authorization riêng mới commit; sau content checkpoint mới tạo durable
   handoff và continuity refresh/seal.

Exit gate:

- lifecycle `BOUND`;
- Context Memory `FRESH`;
- Continuity topology `complete`, authority state được diễn giải đúng checkpoint
  boundary;
- evidence bind exact current hashes;
- content checkpoint và handoff không overclaim hosted/cross-platform evidence;
- W6 vẫn chưa mở cho đến khi W5 handoff hợp lệ.

Final Review R5b: **PASS_AFTER_REMEDIATION**.

- replacement working manifest build đúng một lần, 250/250 entry, hash
  `3d2f7cba63cdc7ecd0c1043e58d6e3dc5e05baccdf1de399f3f31b047a1d3c86`;
- lifecycle/Core và Adapter `BOUND`; Context Memory `FRESH`;
- source freeze replay đúng digest `bab298b...`;
- JSON Schema `12/12`, focused `55/55 + 36/36 + 16/16 + 83/83`;
- aggregate `45/45`, zero timeout/retry;
- Continuity topology `complete`, authority `unavailable` đúng dirty
  pre-checkpoint/Genesis-missing boundary;
- review:
  [`w5-r5b-closeout-review.md`](w5-r5b-closeout-review.md);
- evidence:
  [`aos15-w5-r5b-closeout-verification.json`](../evidence/aos15-w5-r5b-closeout-verification.json).
- content checkpoint: `e2c53a2`;
- durable handoff: `handoff-6bbc34c31e47dc7c5c414d34`, commit `52d1d0e`.

## Agent boot card cho W5 rescue

Agent mới chỉ làm theo thứ tự:

1. chạy lifecycle doctor;
2. đọc decision này và plan này;
3. đọc active-task ledger;
4. chỉ thực hiện task W5 rescue đang `active`;
5. dừng nếu scope khác plan, source hash khác inventory hoặc có task W5 thứ hai
   active;
6. không tự chạy full suite, rebuild manifest, commit hoặc mở W6.

## Current next action

Task active duy nhất là `aos15-w5-post-checkpoint-seal`. Exact next action là
checkpoint authority/task state, handoff task seal, rồi tạo và apply một Continuity
refresh plan mới từ clean HEAD. Plan `fc0d41494362ee73800b36ac` đã sinh khi task
ledger còn dirty nên bị stale và tuyệt đối không được reuse. Receipt runtime cùng
Continuity doctor là authority cho seal cuối. Không push; W6 tiếp tục bị chặn cho đến
khi có quyết định mở workstream riêng.
