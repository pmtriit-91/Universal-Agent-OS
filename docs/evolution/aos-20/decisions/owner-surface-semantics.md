# AOS20 R0 — Ngữ nghĩa bề mặt CLI/MCP cho Owner

Trạng thái: `LOCAL-VERIFIED` trong phạm vi repository cục bộ.

CLI và MCP dùng cùng projection quan sát hữu hạn cho J1/J2. Projection nêu rõ project,
nguồn, độ mới, coherence, temporality, giới hạn và `mutation_authority=false`; không liệt
kê toàn bộ handoff, receipt hoặc nội dung tự do. Warm/cold history và các danh sách lịch sử
rộng trả về `unsupported` thay vì ngầm coi dữ liệu là hiện hành.

Settings chỉ hiển thị các trường đã có consumer được kiểm chứng:
`budgets.max_snapshot_bytes`, `budgets.plan_expiry_seconds` và capability override hợp lệ.
Mỗi trường có loại quyết định, hệ quả và yêu cầu review. Các cấu hình chưa chứng minh consumer
không được quảng bá như control cho Owner; hard safety được hiển thị là locked.

CLI hỗ trợ review/apply/result cho settings và review/apply cho Context recovery. Apply nhận
nguyên review tuple do owning service phát hành và vẫn yêu cầu `--confirm`. MCP vẫn là adapter
read-only: J3/J4 mutation trả `UNSUPPORTED_READ_ONLY_ADAPTER` trong support matrix. Đây là
khác biệt được khai báo, không phải semantic drift âm thầm.

Kiểm chứng mục tiêu: `test_owner_surfaces.py` gồm 14 case về parity, giới hạn dữ liệu,
allowlist settings, trạng thái unsupported và fail-closed input. HTTP và browser journey được
kiểm chứng ở workstep kế tiếp.
