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
| AOS13-W1 | Inventory bằng chứng và phân chia thời kỳ | Verified | [Evidence inventory](analysis/evidence-inventory.md) và [source manifest](evidence/source-manifest.json) |
| AOS13-W2 | Dựng lại kiến trúc cũ | Verified | [Báo cáo legacy có phân loại bằng chứng](analysis/legacy-architecture-reconstruction.md) |
| AOS13-W3 | Đánh giá kiến trúc hiện tại | Verified | [Báo cáo hệ thống hiện tại và capability map](analysis/current-architecture-assessment.md) |
| AOS13-W4 | So sánh regression và mission drift | Planned | Comparison matrix và regression register |
| AOS13-W5 | NotebookLM synthesis độc lập | Planned | Notebook manifest có ownership và Studio artifact đã đối chiếu |
| AOS13-W6 | Review target constitution và dependency | Planned | Constitution đề xuất, challenge record và thứ tự phase đã review |

Ownership và scope chi tiết của task chỉ thuộc active-task ledger. Bảng này là index
điều hướng cấp phase, không phải task tracker thứ hai.

## Kết quả W1

- Đã pin hai repository, sáu thời kỳ, 17 milestone commit, 18 artifact trong Git và
  bốn external local source bằng full SHA hoặc SHA-256.
- Đã xác minh năm legacy artifact trong canonical import `95d81bf` có byte trùng với
  LiveTube V9 snapshot `8539a27`.
- Lịch sử V1–V7.7.6 chỉ có retrospective narrative nên được phân loại `INFERRED`,
  không được dùng để tuyên bố runtime behavior.
- LiveTube được giữ làm historical consumer evidence; không có project fact nào được
  nâng thành universal Core authority.
- NotebookLM chưa được dùng trong W1 và vẫn chỉ là cold research surface cho W5.

## Kết quả W2

- Đã dựng lại P0–P2 bằng claim ledger `VERIFIED`, `INFERRED`, `UNKNOWN` và
  `REJECTED`; không dùng điểm self-assessment V8 làm acceptance evidence.
- Snapshot V8 xác minh mô hình năm lớp, 590 file, 9 capability, 32 vendor skill, 10
  workflow, 10 eval và 6 MCP tool; đồng thời xác minh resolver chỉ dùng substring,
  preflight không hard-enforce exact approved plan và mixed manifest ký cả
  application-owned state.
- Đã xác minh Project Memory InsureGO tồn tại nguyên byte trong snapshot LiveTube V8
  và V9 working baseline. V9 xử lý đúng bằng cách giữ baseline `UNBOUND`, tách
  ownership/lifecycle; AOS-4 mới migration và bind LiveTube.
- V9 giảm trust surface xuống 123 file, 8 vendor skill và release-only manifest 118
  entry nhưng giữ nguyên 10 workflow cùng thuật toán resolver; đây là ownership
  transition, chưa phải Router V2 hay Context Memory hoàn chỉnh.
- Không tìm thấy direct contract “project input/output”. Constitution First, Project
  Overview và Planner đã xác minh bao phủ persona/mission/success, purpose/users/
  constraints và objective/scope/risk/test; claim mạnh hơn vẫn là `UNKNOWN`.
- NotebookLM chưa được dùng trong W2; independent synthesis vẫn thuộc W5.

## Kết quả W3

- Đã audit độc lập canonical source tại base commit `4f1fe72`: 210 file tracked dưới
  `.agents`, 195 release entry, 20 schema, 10 workflow, 15 active capability, 25 MCP
  read-only tool và 27 aggregate eval case.
- Local runtime evidence xác minh lifecycle `BOUND`, Core 195/195, vendor 9 file,
  skill validation 12 và Context Memory `FRESH`.
- Router V2 có lifecycle/override filter, descriptor, counterexample, confidence,
  alternatives và capability-gap output nhưng vẫn là lexical token scoring xác định,
  không phải model-based semantic reasoning.
- Research Lab và capability transaction đã có hard gate, rollback/crash-recovery
  fixture; connector discovery thực tế vẫn nhận pinned local directory. Canonical
  workspace có 0 candidate, 0 lifecycle receipt và 0 usage observation.
- Control Center có localhost/token/origin/CSP/session và read-domain parity test,
  nhưng chưa có browser DOM/UX/accessibility E2E.
- Context Memory có freshness, contamination, conflict, active-task, handoff và
  no-delete compaction; chưa có Project Genesis completeness contract hoặc task
  rebase lifecycle. Claim phục hồi “100% critical truth” vì vậy chưa đạt.
- NotebookLM chưa được dùng trong W3; synthesis độc lập vẫn thuộc W5.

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

W3 đã hoàn thành audit canonical architecture tại
[`current-architecture-assessment.md`](analysis/current-architecture-assessment.md).
Report phân biệt rõ capability đã implement/fixture-tested với capability đã có
operational evidence. Machine handoff receipt bất biến
[`handoff-c33667b56c3af8d8c29fcee0`](../../../.agents/project/context/handoffs/handoff-c33667b56c3af8d8c29fcee0.json)
lưu exact evidence hash và kết quả aggregate eval 27/27 của checkpoint W3; W1 source
manifest và W2 reconstruction tiếp tục là historical evidence authority riêng.

## Hành động tiếp theo

Sau checkpoint/handoff W3, claim AOS13-W4 tại HEAD mới và lập comparison matrix giữa
W2 với W3. Phân loại `preserved`, `improved`, `removed`, `regressed`, `deferred` và
`rejected`; không xem mọi gap hiện tại là regression nếu legacy chưa từng implement.
Chưa dùng NotebookLM synthesis trước W5.
