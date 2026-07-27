# AOS15-W4 — Final Review Gate

Trạng thái: **PASS_AFTER_REMEDIATION — chờ content checkpoint và durable handoff**

Task authority: `aos15-w4-continuity-transactions`.

Base commit: `4870f74619aa9a0db016957a29e730ae96621367`.

Design authority:
[`w4-migration-recovery-design.md`](w4-migration-recovery-design.md).

Verification:
[`aos15-w4-continuity-transactions-verification.json`](../evidence/aos15-w4-continuity-transactions-verification.json).

## Kết luận

W4 đã biến Continuity Doctor read-only của W3 thành transaction lifecycle có plan,
explicit apply, backup byte-for-byte, atomic write, post-apply doctor, rollback và
durable receipt. Migration chỉ chạy cho generation đã đăng ký; unknown field hoặc
future generation fail closed. Context Memory có continuation transaction để đưa
active task hợp lệ tới current `HEAD` mà không patch ledger thủ công.

CLI và MCP là adapter mỏng quanh cùng service. Chúng không tự commit, push, xác nhận
Genesis, lưu raw conversation hoặc sửa canonical source được catalog tham chiếu.
Retention, archive và offline export/restore vẫn thuộc W5; clean-clone release
recovery vẫn thuộc W6.

## Ranh giới đã review

- Plan bind exact `HEAD`, project/binding, Adapter fingerprint, Core manifest,
  registry/profile/migration registry, source inventory, target before/after bytes,
  expiry và exact diff.
- Apply chỉ nhận pending plan có `confirm=true`, giữ exclusive lock, verify source và
  target không drift, tạo backup trước mutation rồi chạy Continuity Doctor.
- Backup index pin exact project, operation, target path, storage path, presence,
  byte length và SHA-256; restore không normalize line ending hoặc JSON.
- Transaction receipt strict-field bind backup index, semantic result, critical set
  trước/sau và privacy/non-mutation invariant.
- Catalog, projection, backup và receipt là application-owned dưới
  `.agents/project/context/**`; release package tiếp tục loại trừ `project/**`.
- Task continuation yêu cầu active/blocked task, exact owner, base là ancestor của
  current `HEAD` và evidence đã commit; scope/status/owner không bị đổi.

## Finding và remediation

### `W4-FR-01` — self-hash chưa đủ ngăn plan bị tạo lại

Mức: `blocker`.

Plan ban đầu kiểm `content_sha256`, nhưng một file local bị sửa rồi rehash vẫn có thể
đưa path hoặc metadata ngoài ý định review. Runtime hiện kiểm exact field set, derive
lại plan ID, project, time window, target allowlist, before/after hash, exact diff,
operation-specific metadata, critical set và source inventory từ target catalog.
Fixture rehash plan sang `active-tasks.json` xác nhận apply fail trước write.

### `W4-FR-02` — backup/receipt cần runtime-schema parity và path pinning

Mức: `blocker`.

Backup index và receipt ban đầu có self-hash nhưng chưa reject mọi extra field hoặc
storage redirect đã rehash. Validator hiện dùng exact field set đồng nhất với schema,
pin `catalog.bin`/`projection.bin` vào exact backup ID, verify index bytes từ receipt
và reject wrong project. Adversarial fixture cho wrong-project, redirected storage
và extra receipt field đều fail closed.

### `W4-FR-03` — MCP tool registry không chạy do JSON literal trong Python

Mức: `material`.

Schema mới dùng nhầm `false`/`true` thay vì `False`/`True`, khiến module ném
`NameError` trước handshake và aggregate chỉ thấy toàn bộ MCP tool bị thiếu. Literal
đã sửa, direct JSON-RPC handshake trả đủ tool và aggregate rerun PASS `44/44`.

### `W4-FR-04` — receipt có thể sống sót sau rollback muộn

Mức: `material`.

Nếu lỗi xảy ra sau khi durable receipt vừa được tạo nhưng trước khi plan chuyển sang
`applied`, handler cũ rollback target nhưng có thể để lại receipt báo sai kết quả.
Failure path hiện xóa đúng receipt vừa tạo, kiểm target rollback, receipt cleanup và
failed-plan recording; nếu một bước không hoàn tất, reason code chuyển thành
`CONTINUITY_APPLY_FAILED_RECOVERY_INCOMPLETE`. Fixture inject lỗi ngay sau receipt
write xác nhận catalog/projection và false receipt đều không còn.

### `W4-FR-05` — wildcard transaction module bị gắn nhầm task

Mức: `material`.

Claim ban đầu để W4 giữ exact `agent_os_continuity.py`, trong khi wildcard cho module
transaction mới lại bị sửa nhầm vào task W3 đã handed-off. Context Memory transaction
`repair-task-scope` đã khôi phục exact scope lịch sử của W3 và gắn
`.agents/_tools/agent_os_continuity*.py` vào đúng active task W4; manifest/task hash
được tái sinh và doctor trở lại `FRESH`. Ledger không bị patch trực tiếp.

Không còn blocker hoặc material finding mở trong scope W4.

## Verification sạch sau remediation

- Continuity transaction/recovery: `16/16` executable; C23 được defer đúng W5 và C26
  defer đúng W6, không khai pass.
- Continuity W3 regression: `36/36`.
- Context Memory, gồm bốn continuation case: `43/43`.
- Core working manifest: `228/228`, release ID
  `aos15-w4-continuity-transactions-working`.
- Aggregate Agent OS, gồm MCP handshake: `44/44`.
- Lifecycle: `BOUND`; actual Genesis vẫn `missing` có chủ đích.
- `git diff --check` và JSON parse: PASS.

Không claim hosted CI hoặc verified release mới. Manifest vẫn là
`working-baseline`.

## Materialization state

Initialize transaction `continuity-tx-88f803695e92cfc847a35a49` đã tạo catalog,
projection, empty-state backup và durable receipt. Doctor trả topology `complete`.
Authority đang `unavailable` trong dirty pre-checkpoint state vì catalog cố ý bind
committed source tại base trong khi W4 manifest, task ledger và Context Memory đang
chờ content commit; Project Genesis cũng tiếp tục `missing` theo state-aware
contract. Đây là trạng thái chuyển tiếp có disclosure, không phải release authority.

Sau content checkpoint, task phải dùng continuation transaction trên exact commit,
refresh catalog và tạo durable handoff. Chỉ khi đó W4 mới đóng và W5 mới đủ điều kiện
được claim.
