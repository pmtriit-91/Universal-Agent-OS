# Handoff AOS-13.2 — NotebookLM behavioral hardening

Ngày: 2026-07-21

## Kết quả đã xác minh

- AOS-13.1 vẫn là prior release hợp lệ; audit mới được phân loại đúng là acceptance
  gap thay vì release corruption.
- Khi Agent OS `BOUND`, local `notebooklm_research` thắng global `nlm-skill` về
  workflow, permission và safety; skill host chỉ là reference cho tool semantics.
- Trace contract và fixture chấm cả positive path lẫn source-scope, conversation,
  interface-choice, bulk-download và mutation negative cases.
- Live MCP 0.9.0 acceptance dùng notebook AOS-13 hiện hữu, hai source đã pin, cùng
  conversation và existing mind map; không download hoặc external mutation.
- Studio MCP vẫn không trả mind-map node graph. Semantic query fallback đã disclosure,
  không claim exact click.
- Release local hoàn tất content `78f2b3d` và manifest `133705f`; Core 199/199,
  aggregate 30/30 PASS.

## Giới hạn và rủi ro còn lại

- Một live session không chứng minh mọi model/client tương lai. Field evidence đa
  session/account/client thuộc AOS-21.
- Host-global skill có thể đổi ở upstream version sau; mỗi update phải audit lại
  protected policy.
- Context Memory chưa có public task-rebase command. Phiên này dùng transaction
  primitive hiện hữu để refresh evidence và rebase đúng active task sau release;
  lifecycle chính thức vẫn thuộc AOS-17.
- Hosted CI chưa được chạy hoặc claim cho AOS-13.2.

## Hành động kế tiếp

Bắt đầu investigation/design AOS-14 Project Genesis theo roadmap và
`docs/work-governance-contract.md`. Trước implementation phải tạo AOS-14 phase charter,
phân biệt owner-confirmed product truth với fact suy ra từ repository và chạy challenge
gate. Không quay lại Skill Assembly AOS-22 hoặc source LiveTube.
