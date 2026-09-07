# AOS20 R0 — Context recovery review binding

Trạng thái: **LOCAL R0 SERVICE EVIDENCE**, chưa phải
phase acceptance. Task `aos20-r0-recovery-binding` dùng recovery engine AOS19 đang
sở hữu journal, plan, receipt và byte validation.

Review trước xác nhận gồm project ID + binding digest + root fingerprint, transaction
domain, plan version, transaction ID, operation/subject metadata, digest của từng
target state và kết quả, receipt digest, expected outcome và affected scope. Review được
tính lại dưới cùng transaction lock ngay trước recovery. Nếu journal, receipt,
target bytes hoặc outcome đổi, thao tác fail closed và yêu cầu review mới.

`ContextMemoryService.review_recovery` và `recover_reviewed` chỉ là adapter gọi
engine hiện tại. Không có manual restore, lock thứ hai, receipt store mới hay
thay đổi thuật toán no-loss/no-blind-replay của AOS19. Receipt hiện hữu được
finalize; thiếu receipt giữ rollback deterministic theo engine.

Bằng chứng correction tại base `b3757e551d4db88b9d825e14d010063f75568093`:
shard mới10 ban đầu fail3: missing operation/subject, cloned-root substitution và
missing acknowledged receipt vẫn có review. Sau correction10/10, 2,478s local.
Oracle kiểm actual target bytes, journal còn tồn tại khi reject, prior acknowledged
record được giữ khi rollback và record mới được giữ khi finalize. Test không chỉ
kiểm result.ok hoặc byte conflict vốn đã bị engine cũ chặn.

Counterexamples thêm: valid journal ID đổi, valid before→after target đổi, receipt
xuất hiện làm rollback→finalize đổi; mỗi case reject review cũ, new review mới cho
effect. Duplicate recovery không tạo effect thứ hai. Existing recovery16/16 vẫn PASS.
Review không đưa raw plan/images/summary vào display; effect không biểu diễn được
trong20 target/64KiB hoặc label không an toàn thì unsupported. Native recovery cũ
giữ algorithm; supported new review chỉ cho listed operations có meaningful metadata.
Đây là repository-local service evidence; chưa browser/HTTP, hosted, cross-platform
hoặc actual-user evidence. Lost response sau rollback không có durable recovery
receipt mới: surface phải đọc state hiện tại hoặc UNKNOWN, không tự replay.

Final Review correction: **PASS_AFTER_REMEDIATION** cho bounded service predicates;
scope/Capacity/manifest kiểm trước commit. HTTP adapter,
derived read/privacy, CLI/MCP, frontend và V0 còn là work tiếp theo.
