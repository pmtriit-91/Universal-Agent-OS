# AOS20 R0 — explicit HTTP adapter semantics

Trạng thái: **R0 HTTP LOCAL-VERIFIED**, chưa phase PASS.
Control Center constructor bind ba owning services vào cùng resolved Agent OS root và
project ID. `/api/memory` dùng bounded observer. Raw transaction queue, capability
generic recover và plan-ID-only apply trả explicit `UNSUPPORTED`; không file-presence
fallback. Reviewed settings và Context recovery dùng endpoint/domain riêng, 64KiB
request bound và exact review tuple do owning service kiểm dưới transaction lock.

`test_http_semantics.py` đạt13/13 (1,442s) trên localhost server và disposable Git
repositories: root/project binding, bounded read, raw queue unsupported, ambiguous
generic apply zero effect, reviewed plan/apply/result, domain/effect substitution,
lost-response lookup, generic recovery unsupported, body bound và reviewed Context
rollback. Security guards token/Host/Origin/CSP tiếp tục được thực thi bởi cùng server.

Regression audit trước migration phát hiện hai stale fixtures: security11/14 và
baseline probe raise tại cross-root constructor. Task riêng
`aos20-r0-http-fixture-migration` giữ Capacity boundary rồi sửa expectations.
Current security14/14 PASS; HTTP semantics13/13 PASS. Current F0 probe chạy hoàn tất,
F01–F05 `gap_observed=false`; F06 frontend/raw settings advertising còn true nên
overall classification đúng là `REMEDIATION_REQUIRED`. Historical failure artifact
không bị rewrite.

Không thêm remote listener, authority store, telemetry hay recovery algorithm. MCP,
CLI và browser journey còn pending. Final Review sau fixture migration:
**PASS_AFTER_REMEDIATION** cho HTTP workstream; overall R0 vẫn
REMEDIATION_REQUIRED vì F06/surfaces/V0.
