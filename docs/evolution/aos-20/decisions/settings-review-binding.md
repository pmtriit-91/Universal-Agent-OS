# AOS20 R0 — settings review binding

Trạng thái: **LOCAL R0 SERVICE EVIDENCE**, chưa phải
phase acceptance. Task `aos20-r0-settings-binding` gắn review settings vào
`TransactionService`, là authority transaction hiện có.

## Kết quả

- Review giữ `project_id`, binding digest, transaction domain, plan/version,
  effect digest, preconditions và allowlist effect có consumer đã xác minh.
- `budgets.max_snapshot_bytes` và `budgets.plan_expiry_seconds` là các effect
  bounded được hỗ trợ; capability override chỉ nhận ID đã có trong registry,
  descriptor active và enum hợp lệ. Những field khác bị từ chối. Consumer
  source hashes bind registry/descriptor/policy và actual executing code; drift
  khiến approval cũ fail closed, không đổi behavior của consumer/router.
- Apply rederive review dưới lock của owning service trước khi ghi. Thay đổi
  target, HEAD, protected scope, expiry, plan hoặc policy làm review stale/mismatch.
- Receipt giữ review tuple. Tra cứu kết quả sau response mất chỉ đọc receipt đã
  bind; thiếu hoặc không xác minh được receipt trả `OUTCOME_UNKNOWN_DO_NOT_REPLAY`.

## Bằng chứng và giới hạn

Correction base `78399d5ef726db9a59700c19d824438778a34975`: shard16 ban đầu15/16,
consumer descriptor đổi sau review vẫn apply. Sau correction16/16 (<1s local):
project/domain/plan-version/effect substitution, cùng ID/root clone, target drift,
descriptor quarantine và valid registry-trigger change đều reject trước byte effect.
Duplicate giữ byte; mất receipt trả UNKNOWN/DO_NOT_REPLAY. Test consumer gọi actual
CapabilityLifecycleService.budget() và actual route_capability với fixture source
paths: snapshot byte limit đọc đúng; capability disabled được consumer loại khỏi
eligible list. Không sửa ROUTER-SEM-01 hoặc suy rộng fallback/field improvement.
Existing settings transaction regression10 PASS; confirmation chính xác True cho
new reviewed API, native API giữ contract. Lookup kiểm receipt ID/status/op/hash.
Đây là local service evidence; chưa phải browser, hosted,
cross-platform hay actual-user evidence. Không tạo authority store, telemetry,
analytics hoặc thay đổi runtime resolver/routing.

Final Review correction: **PASS_AFTER_REMEDIATION** cho scope bounded; các gap HTTP adapter, Context
recovery, read projection, UI/CLI/MCP và cumulative V0 còn là R0 work tiếp theo.
