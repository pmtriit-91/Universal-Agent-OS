# Reconciliation audit vận hành NotebookLM sau AOS-13.1

Ngày rà soát: 2026-07-21

## Verdict

Báo cáo Codex độc lập do owner cung cấp đúng về hai acceptance gap chính và được chấp
nhận làm input cho AOS-13.2:

- ba case NotebookLM cũ chỉ kiểm tra resolver trả về đúng capability;
- Skill Research Lab là static candidate research, không chạy NotebookLM MCP;
- skill local MCP-first và `nlm-skill` global có chỉ dẫn interface-selection mâu
  thuẫn;
- `studio_status` 0.9.0 cung cấp metadata/provenance nhưng không cung cấp đầy đủ report
  body, table row, mind-map node graph hoặc slide content.

## Hiệu chỉnh cần giữ

1. Hai finding là acceptance blocker cho mục tiêu vận hành nhất quán, không phải bằng
   chứng release AOS-13.1 bị hỏng hoặc có security incident.
2. Trạng thái chính xác trước hardening là: AOS-13.1 đã release; policy, packaging,
   integrity và connectivity đã verify; cross-session behavioral acceptance còn
   thiếu bằng chứng.
3. `conflicts` trong capability descriptor mô tả capability đã đăng ký. Global
   `nlm-skill` thuộc host discovery, nên chỉ thêm tên nó vào `conflicts` sẽ không tạo
   enforcement. Cần precedence contract ở tầng repository-versus-host.
4. Một fresh-session transcript chỉ chứng minh phiên được quan sát. Hệ thống cần cả
   fixture deterministic và live acceptance, sau đó lặp field evidence ở AOS-21 nếu
   muốn claim độ tin cậy đa model/client.

## Bằng chứng source

- `.agents/evals/agent-os-evals.json`: ba NotebookLM routing case cũ.
- `.agents/_tools/run-agent-os-evals.py`: routing evaluator chỉ so sánh workflow và
  capability ID.
- `.agents/_tools/test-skill-research-lab.py`: acceptance cho static candidate
  research.
- `.agents/skills/notebooklm-research/SKILL.md`: MCP-first local policy.
- `~/.agents/skills/nlm-skill/SKILL.md`: upstream policy yêu cầu hỏi user khi cả MCP
  và CLI tồn tại.
- `.agents/routing/capability-descriptors.json`: capability active vẫn không có
  capability conflict nội bộ.

## Kết luận tích hợp

Không uninstall global skill vì nó hữu ích ngoài Agent OS hoặc khi cần tham chiếu tool
chi tiết. Khi Agent OS `BOUND`, local capability là authority; global skill chỉ là
reference. Behavioral contract chấm operation trace và negative assertions thay vì
gán thêm ý nghĩa sai cho routing PASS.
