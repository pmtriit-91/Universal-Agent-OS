# AOS15-W5 R3d — Final Review restore

Trạng thái: **PASS_AFTER_REMEDIATION**

Task: `aos15-w5-r3d-restore`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Verification:
[`aos15-w5-r3d-restore-verification.json`](../evidence/aos15-w5-r3d-restore-verification.json).

## Kết luận

R3d đã tách compatibility/admission của restore, staging, reviewable plan/diff,
backup-before-write, apply/rollback và receipt validation khỏi canonical facade.
Facade giảm từ 2.926 xuống 1.423 dòng; restore mixin có 1.604 dòng và 11 method.

Dependency không import ngược facade. Canonical service kế thừa theo thứ tự restore,
export, retention/archive và foundation. `inspect_bundle` đã nằm trong export mixin
từ R3c vì cả export publish verification và restore admission cùng dùng một
validator; R3d gọi validator đó qua MRO thay vì sao chép hoặc tạo reverse dependency.

Không đổi target authorization, project/Core admission, backup-before-write,
byte-exact rollback, provisional-receipt cleanup, public reason code, JSON shape,
CLI/MCP surface hoặc guard an toàn P2.

## Boundary và cách tách

R3d đưa các concern restore vào module riêng:

- compatibility và project/Core admission;
- bounded staging và bounded diff rendering;
- restore plan cùng drift validation;
- backup index, backup creation và durable rollback;
- restore apply với failure injection/fail-closed cleanup;
- restore receipt build và validation.

Facade giữ orchestration dùng chung cho plan, domain lock, artifact/receipt publish
và receipt listing. Đây là shared transaction boundary của export/archive/restore,
không phải behavior riêng của restore.

Restore module dài 1.604 dòng, cao hơn bốn dòng so với budget mục tiêu xấp xỉ 1.600.
Việc tách thêm chỉ để đạt số dòng sẽ chia cắt transaction apply/rollback/receipt
đang cần fail-closed cùng nhau; sai lệch bốn dòng được chấp nhận và ghi rõ. Facade
1.423 dòng vẫn cao hơn mục tiêu cuối khoảng 800 dòng; R4 phải review phần
orchestration chung còn lại thay vì kéo nó vào R3d.

## Verification

- `py_compile`: PASS cho 5 source module.
- Ruff `F821,F401,I001,UP035`: 0 diagnostic.
- Pyright exact-target: 5 file, 0 error/warning/info.
- Import/AST boundary: facade 18 direct method; restore 11; export 14;
  retention/archive 9; foundation 28; không internal module nào import facade.
- Targeted: restore `23/23`, export `32/32`, path-security `9/9`,
  retention/archive `17/17`, CLI integration `2/2`.
- Aggregate: exact parity `83/83`; case-set hash và ordered registry hash khớp R2.
- Dual timeout self-test: hai probe bounded, `streams_closed=true`, zero retry.

## Final Review finding

### `W5-R3D-F01` — Public compatibility imports trở thành unused sau extraction

Mức ban đầu: `material`.

Sau khi restore callers chuyển module, focused unused-import gate xác định các
constant/helper facade không còn được dùng nội bộ, dù test và consumer lịch sử có
thể import chúng từ canonical module.

Remediation giữ các symbol tương thích dưới dạng explicit same-name re-export, loại
chỉ hai stdlib import thực sự không còn dùng và sắp lại import theo gate. Static
gate, toàn bộ năm shard và aggregate đều pass.

Trạng thái: **resolved**.

## Review toàn scope

| Mặt review | Kết quả |
| --- | --- |
| Objective/scope | PASS — chỉ restore extraction và authority R3d |
| Public contract | PASS — facade/reason code/JSON shape giữ nguyên |
| Admission | PASS — sai project và Core overwrite vẫn fail trước write |
| Backup/rollback | PASS — backup-before-write và rollback byte-exact |
| Receipt semantic | PASS — provisional/false receipt cleanup fail closed |
| Path/runtime safety | PASS — symlink/reparse/drift guards giữ nguyên |
| Backward behavior | PASS — aggregate exact parity `83/83` |
| P2/W6 boundary | PASS — watchdog giữ nguyên; không thêm deferred behavior |

Không còn blocker hoặc material finding trong R3d. Verdict:
**PASS_AFTER_REMEDIATION**.

## Checkpoint và next action

R3d chưa tạo commit riêng vì W5 source vẫn chưa source-freeze; manifest và content
checkpoint chỉ được tạo sau integrated remediation tại R5.

Task kế tiếp là `aos15-w5-r4-integration-remediation`, chưa claim tại thời điểm
review.
