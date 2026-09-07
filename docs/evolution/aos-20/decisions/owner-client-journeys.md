# AOS20 R0 — Client journeys J1–J4

Trạng thái: `LOCAL-VERIFIED` bằng static contract, HTTP fixture và actual localhost browser.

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

Browser evidence tại `evidence/browser-journey.json` đạt 9/9. Actual project cho thấy J1/J2
giữ đúng freshness/coherence/temporality và fail-closed `DIRTY_GIT` khi task evidence đang
làm worktree bẩn. Clean repository fixture tạo exact settings review, khóa apply trước
confirmation, bật sau confirmation, rồi bỏ confirmation mà không apply. Lookup trước effect
trả `OUTCOME_UNKNOWN_DO_NOT_REPLAY`; recovery `NONE_OBSERVED` khóa control. Không có lỗi hay
warning từ origin ứng dụng; warning duy nhất thuộc Chrome extension bên ngoài trang.

Final Review browser workstep: PASS cho observations BR-01–BR-09, **R0 còn
REMEDIATION_REQUIRED**. Các observation không chứng minh đầy đủ J1–J4: Orient chưa
render phase labels/task/next action; degraded response chưa thay view cũ; CLI/MCP
chưa có entrypoint Explain dù matrix quảng bá supported; J4 pending recovery và J3
effect/receipt qua actual browser còn thiếu. Codex sở hữu correction và matched
verification trước V0; browser evidence lịch sử được giữ đúng phạm vi quan sát.
