# AOS20 R0 — Context recovery review binding

Trạng thái: **LOCAL R0 CHECKPOINT — bounded implementation evidence**, chưa phải
phase acceptance. Task `aos20-r0-recovery-binding` dùng recovery engine AOS19 đang
sở hữu journal, plan, receipt và byte validation.

Review trước xác nhận gồm project, transaction domain, plan version, transaction
ID, digest của từng target state, expected outcome và affected scope. Review được
tính lại dưới cùng transaction lock ngay trước recovery. Nếu journal, receipt,
target bytes hoặc outcome đổi, thao tác fail closed và yêu cầu review mới.

`ContextMemoryService.review_recovery` và `recover_reviewed` chỉ là adapter gọi
engine hiện tại. Không có manual restore, lock thứ hai, receipt store mới hay
thay đổi thuật toán no-loss/no-blind-replay của AOS19. Receipt hiện hữu được
finalize; thiếu receipt giữ rollback deterministic theo engine.

Bằng chứng `test_recovery_review.py` đạt 4/4 trong fixture crash thật: interrupted
journal, target drift rejection, receipt-preserving finalize và bounded review.
Regression `test_recovery.py` đạt 16/16. Đây là repository-local evidence; chưa
phải browser, hosted, cross-platform hoặc actual-user evidence.

Final Review workstep: **PASS** cho bounded recovery-control binding; HTTP adapter,
derived read/privacy, CLI/MCP, frontend và V0 còn là work tiếp theo.
