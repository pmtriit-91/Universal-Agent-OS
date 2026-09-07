# AOS20 R0 — Ranh giới HTTP của Owner

Trạng thái: `LOCAL-VERIFIED` trong localhost fixture.

Control Center chỉ công bố bốn nhóm ngữ nghĩa cho Owner: orient, explain, reviewed
settings và reviewed Context recovery. Các route overview/research/lifecycle/routing rộng,
task/handoff history, generic approval queue và memory/capability plan cũ trả lỗi
`unsupported` cùng `next_safe_action`; adapter không âm thầm suy luận transaction domain.

`/api/owner/orient` và `/api/owner/explain` dùng projection có source hash, freshness,
coherence, temporality và giới hạn. `/api/owner/settings` chỉ trả allowlist đã chứng minh
consumer. Review/apply/result của settings và review/apply recovery nhận nguyên review tuple,
kiểm tra project/domain/plan version/effect và yêu cầu confirmation tại owning service.

Mọi JSON response bị giới hạn 256 KiB; request review bị giới hạn 64 KiB. Token, exact Host,
same-origin mutation, CSP và session expiry vẫn được giữ. Kiểm chứng mục tiêu gồm HTTP fixture
và security contract; client tĩnh được thay ở workstep kế tiếp rồi mới kiểm chứng bằng browser.
