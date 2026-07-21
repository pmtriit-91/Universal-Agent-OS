# Phase Charter AOS-13

- Phase: AOS-13 — Khảo cổ kiến trúc và tái lập baseline
- Trạng thái: đang điều tra
- Roadmap authority: [`docs/roadmap.md`](../../roadmap.md)
- Work-governance authority: [`docs/work-governance-contract.md`](../../work-governance-contract.md)
- Task authority: [`.agents/project/context/active-tasks.json`](../../../.agents/project/context/active-tasks.json)
- Base commit ban đầu: `354aa1ea61ed18ca65933629d9ecfd20c8751083`

## Vấn đề

Hệ thống hiện tại có nền tảng kỹ thuật đã xác minh vững chắc, nhưng mối quan hệ giữa
nó và sứ mệnh ban đầu của Agent OS chưa được dựng lại một cách nghiêm ngặt. Tiếp tục
mở rộng runtime trước khi so sánh có nguy cơ giữ lại regression, xây lại ý tưởng đã
loại bỏ một cách mù quáng hoặc tạo cấu trúc rời rạc theo các quan sát riêng lẻ trong
chat.

## Mục tiêu

Xây dựng mô tả có phân loại bằng chứng về kiến trúc cũ, giai đoạn chuyển tiếp, hiện tại
và tương lai mong muốn; xác định điểm mạnh được giữ lại, regression, khái niệm đã loại
bỏ và mission drift; sau đó tạo target constitution cùng thứ tự dependency được review
cho AOS-14 trở đi.

## Đầu vào và authority

- Git history và legacy snapshot được theo dõi: bằng chứng lịch sử chính.
- Canonical source, test, manifest và runtime behavior hiện tại: bằng chứng hiện tại
  chính.
- Ý định được người dùng xác nhận: authority cho outcome mong muốn và giá trị do chủ
  sở hữu kiểm soát.
- Bản sao project bị contamination: chỉ là bằng chứng forensic.
- NotebookLM và Studio artifact: chỉ là advisory synthesis.

Mỗi claim quan trọng phải được gắn nhãn `VERIFIED`, `INFERRED`, `UNKNOWN` hoặc
`REJECTED` và liên kết tới bằng chứng.

## Workstream

| ID | Workstream | Trạng thái | Đầu ra bền vững |
| --- | --- | --- | --- |
| AOS13-W0 | Nền tảng work governance | Đã áp dụng cho canonical workspace; chưa universal hóa | Work Governance Contract và phase charter này |
| AOS13-W1 | Inventory bằng chứng và phân chia thời kỳ | Planned | Source manifest có provenance và authority |
| AOS13-W2 | Dựng lại kiến trúc cũ | Planned | Báo cáo legacy có phân loại bằng chứng |
| AOS13-W3 | Đánh giá kiến trúc hiện tại | Planned | Báo cáo hệ thống hiện tại và capability map |
| AOS13-W4 | So sánh regression và mission drift | Planned | Comparison matrix và regression register |
| AOS13-W5 | NotebookLM synthesis độc lập | Planned | Notebook manifest có ownership và Studio artifact đã đối chiếu |
| AOS13-W6 | Review target constitution và dependency | Planned | Constitution đề xuất, challenge record và thứ tự phase đã review |

Ownership và scope chi tiết của task chỉ thuộc active-task ledger. Bảng này là index
điều hướng cấp phase, không phải task tracker thứ hai.

## Kết quả phản biện

- **Blocker đã giải quyết:** roadmap và phase plan chỉ nằm trong chat sẽ không tồn tại
  qua phiên mới. Canonical roadmap, work-governance contract, phase charter và task
  ledger hiện cung cấp authority vật lý.
- **Material risk:** legacy evidence có thể bị nhiễm fact từ consumer project.
  Mitigation: phân loại rõ thời kỳ và authority trước synthesis.
- **Material risk:** NotebookLM có thể tạo narrative mạch lạc nhưng không được bằng
  chứng hỗ trợ. Mitigation: đối chiếu mọi claim quan trọng với Git hoặc source.
- **Material risk:** tài liệu phát triển có thể tạo authority song song. Mitigation:
  một authority cho mỗi concern, projection có liên kết và chỉ tạo file theo phase khi
  có bằng chứng.
- **Material risk:** task ledger hiện coi mọi active task có `base_commit != HEAD` là
  stale nhưng chưa có transaction rebase/continuation. Mitigation tạm thời: handoff
  trước checkpoint; AOS-15 phải bổ sung lifecycle đúng nghĩa.
- **Follow-up:** schema và automation universal thuộc AOS-15 đến AOS-17; không được
  triển khai sớm trong quá trình điều tra AOS-13.

## Non-goal

- Không redesign runtime Agent OS hoặc implement feature trong giai đoạn khảo cổ.
- Không phục hồi legacy capability chỉ vì nó từng tồn tại.
- Không dùng raw chat, prompt, private chain-of-thought hoặc claim NotebookLM chưa
  verified làm project authority.
- Không assembly skill diện rộng trước AOS-22.

## Exit gate

- Claim lịch sử và hiện tại critical có bằng chứng hoặc uncertainty rõ ràng.
- Capability preserved, improved, removed, regressed và rejected được phân biệt.
- Mission-drift assessment và target constitution đã review.
- Dependency của phase sau được biện minh bằng bằng chứng.
- Agent mới khôi phục được mục đích phase, workstream hiện tại, risk, evidence,
  unresolved work và next action mà không dùng hội thoại cũ.

## Tóm tắt bàn giao gần nhất

Machine receipt bất biến:
[`handoff-4e2a3e55dae0d58ab9e0c756`](../../../.agents/project/context/handoffs/handoff-4e2a3e55dae0d58ab9e0c756.json).

Checkpoint đã xác minh roadmap, Durable Work Governance Contract và phase charter đã
được lưu; lifecycle `BOUND`, Core integrity 195/195, Project Adapter `BOUND` và full
regression suite 27/27. Chưa hoàn thành evidence inventory, dựng lại lịch sử,
NotebookLM synthesis, comparison scorecard hoặc target constitution.

## Hành động tiếp theo

Claim một task AOS13-W1 hữu hạn tại HEAD hiện tại, sau đó tạo evidence inventory và
source manifest trước khi yêu cầu NotebookLM synthesis.
