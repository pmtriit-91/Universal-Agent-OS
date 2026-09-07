# AOS20 R0 — explicit HTTP adapter semantics

Trạng thái: **R0 HTTP IMPLEMENTED — FIXTURE MIGRATION REQUIRED**, chưa phase PASS.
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

Regression audit phát hiện hai stale fixtures, không runtime regressions được che:
`test_security_contracts.py` 11/14 vì ba expectations cũ còn yêu cầu raw queue,
timestamp-exact read equality và generic settings apply. `baseline_probe.py` hiện
raise ở constructor cross-root—đúng remediation nhưng harness chưa phân loại outcome.
Các fixture này ngoài exact writable scope đã admit và phải migrate ở checkpoint kế
tiếp; adapter task không tự mở rộng path. Cho tới khi migration và regression sạch,
HTTP workstream chưa đủ Final Review PASS hoặc handoff phase.

Không thêm remote listener, authority store, telemetry hay recovery algorithm. MCP,
CLI và browser journey còn pending. Final Review task: **PASS_WITH_MANDATORY_NEXT_FIXTURE
MIGRATION** cho implementation diff; overall R0 vẫn REMEDIATION_REQUIRED.
