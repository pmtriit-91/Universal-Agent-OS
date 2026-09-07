# AOS20 R0 — settings review binding

Trạng thái: **LOCAL R0 CHECKPOINT — bounded implementation evidence**, chưa phải
phase acceptance. Task `aos20-r0-settings-binding` gắn review settings vào
`TransactionService`, là authority transaction hiện có.

## Kết quả

- Review giữ `project_id`, binding digest, transaction domain, plan/version,
  effect digest, preconditions và allowlist effect có consumer đã xác minh.
- `budgets.max_snapshot_bytes` và `budgets.plan_expiry_seconds` là các effect
  bounded được hỗ trợ; capability override chỉ nhận ID đã có trong registry và
  enum hợp lệ. Những field khác bị từ chối thay vì quảng bá hiệu lực chưa chứng minh.
- Apply rederive review dưới lock của owning service trước khi ghi. Thay đổi
  target, HEAD, protected scope, expiry, plan hoặc policy làm review stale/mismatch.
- Receipt giữ review tuple. Tra cứu kết quả sau response mất chỉ đọc receipt đã
  bind; thiếu hoặc không xác minh được receipt trả `OUTCOME_UNKNOWN_DO_NOT_REPLAY`.

## Bằng chứng và giới hạn

`test_settings_review.py` chạy disposable Git repositories và kiểm effect thực,
stale target, hard safety, unsupported consumer, bounded historical result và
receipt binding. Đây là local service evidence; chưa phải browser, hosted,
cross-platform hay actual-user evidence. Không tạo authority store, telemetry,
analytics hoặc thay đổi runtime resolver/routing.

Final Review workstep: **PASS** cho scope bounded; các gap HTTP adapter, Context
recovery, read projection, UI/CLI/MCP và cumulative V0 còn là R0 work tiếp theo.
