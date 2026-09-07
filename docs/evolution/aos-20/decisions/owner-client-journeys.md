# AOS20 R0 — Client journeys J1–J4

Trạng thái: `LOCAL-VERIFIED` ở mức static/client contract; browser evidence được ghi ở
workstep kế tiếp.

Client localhost chỉ còn năm màn hình: Orient, Explain, Settings, Recovery và Support.
J1 hiển thị project, freshness, coherence, phase authority, recovery và liveness với source
metadata hữu hạn. J2 giải thích Context/settings/recovery từ current observation và luôn
phân biệt với historical receipt.

J3 chỉ cho sửa hai budget đã chứng minh consumer. Review hiển thị project, domain, plan
version, effect và before/after; nút apply bị khóa cho đến khi Owner xác nhận đã đọc tuple.
Historical result lookup không replay. J4 chỉ bật khi có validated pending journal; review
hiển thị target hash, expected outcome và consequence trước confirmation riêng.

Client không còn raw JSON textarea, approval queue, diagnostics dump, research URL, raw
plan/receipt hay memory history. DOM được tạo bằng `textContent`; dữ liệu từ API không đi
qua HTML injection. Token vẫn được xóa khỏi URL và lưu trong session scope. Support matrix
nêu rõ MCP read-only cho mutation.
