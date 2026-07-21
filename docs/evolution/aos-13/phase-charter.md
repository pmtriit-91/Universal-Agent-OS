# Phase Charter AOS-13

- Phase: AOS-13 — Khảo cổ kiến trúc và tái lập baseline
- Trạng thái: đã hoàn thành điều tra, review, verification và handoff W6; chờ
  checkpoint Git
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
| AOS13-W4 | So sánh regression và mission drift | Verified | [Comparison matrix và regression register](analysis/architecture-comparison-matrix.md) |
| AOS13-W5 | NotebookLM synthesis độc lập | Verified | [Notebook manifest](evidence/notebooklm-manifest.json) và [reconciliation report](analysis/notebooklm-independent-synthesis.md) |
| AOS13-W6 | Review target constitution và dependency | Verified | [Target Constitution](analysis/target-constitution-proposal.md), [challenge record](analysis/target-constitution-challenge.md) và [dependency review](analysis/dependency-sequence-review.md) |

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

## Kết quả W4

- Không tìm thấy mission reversal: mission-before-build, source thắng memory, JIT
  context, one-primary capability, Core project-agnostic và tool-not-permission đều
  được giữ hoặc cải thiện.
- Project isolation, integrity, vendor governance, transaction, Context Memory,
  portability và eval là material improvement có code/fixture evidence.
- Safe observability breadth là regression đã xác định: V8 trace không an toàn đã bị
  loại đúng, nhưng replacement hiện có 0 usage observation và chưa đủ cho learning.
- Creative/UI route breadth bị remove; user harm vẫn `UNKNOWN`, không được khôi phục
  trước field corpus/AOS-22.
- Direct project input/output contract từng bị xóa vẫn `UNKNOWN`. Project Genesis là
  current gap `DEFERRED` AOS-14, không phải legacy regression đã chứng minh.
- Drift hiện tại là implementation imbalance: safety/release trưởng thành hơn
  meaning/autonomy/learning. Không cần rewrite foundation; phải khóa target
  constitution và risk envelope trước implementation tiếp.
- Constitution First và Architecture Challenge Framework đã được dùng làm review
  gate; NotebookLM vẫn chưa được dùng trước W5.

## Kết quả W5

- Đã tạo notebook owned/private riêng `f8cadf96-6ffb-4e5b-afe2-7d8c258ca7b1`, nạp
  23 nguồn independent trước khi nạp ba report reconciliation W2/W3/W4.
- Independent synthesis xác nhận một số kết luận W4 nhưng cũng trộn legacy,
  consumer và advisory claim vào current runtime. Reconciliation đã bác current
  P0/P1/P3 triage, plan-file blast radius, generator–critic runtime, SQL memory và
  LiveTube-as-Core.
- Correction query W3/W4 xác nhận current `apply-update` đã implement/fixture-tested;
  creative/UI R-02 là `REMOVED`, user harm `UNKNOWN`, không phải regression đã chứng
  minh.
- Studio report, data table, mind map và slide deck đã hoàn tất. MCP misclassify
  mind-map ID thành `flashcards` nhưng UI xác minh đúng card; slide ban đầu bị MCP
  báo `unknown`, sau đó final UI + MCP đều xác minh `completed`.
- W4 verdict không đổi. NotebookLM run này chứng minh citation không đủ nếu resolver
  không cưỡng chế authority, temporal scope, project boundary và runtime-vs-design.
- W5 đã handoff bằng receipt bất biến
  [`handoff-5e219fd2d7f43eef648004e1`](../../../.agents/project/context/handoffs/handoff-5e219fd2d7f43eef648004e1.json)
  sau khi lifecycle/Core/routing và aggregate eval 27/27 đều pass.

## Kết quả W6

- Đã khóa primary user và contract input → transformation → output → outcome cho
  Agent OS; “100% recovery” được giới hạn thành 100% tập critical record có version,
  không phải raw conversation hoặc mọi chi tiết tạm thời.
- Đã review 12 điều khoản target constitution: mission-first, owner/agent authority,
  one-authority, project isolation, durable work, evidence, risk-tiered autonomy,
  transaction/recovery, JIT context, controlled learning, offline Core và field
  evidence.
- Đã phân ranh `AUTO-READ`, `AUTO-WORK`, `APPROVAL-BOUND`, `ALWAYS-EXPLICIT` và
  `FORBIDDEN`; tự động hóa reasoning/planning/delegation không được hiểu thành quyền
  tự đổi mission hoặc gây external/irreversible effect không approval.
- Architecture challenge đã giải quyết ba blocker khái niệm: recovery vô hạn,
  authority trùng lặp và constitution tự sửa. Remaining risk có phase owner rõ ở
  AOS-14 đến AOS-21.
- Dependency review giữ nguyên AOS-14 → AOS-22. AOS-14 Genesis phải đi trước
  continuity, decision intelligence, orchestration, learning, scale, UI, field proof
  và skill assembly.
- W6 chỉ đóng design/review gate; Project Genesis runtime chưa được implement.
- Repository gate pass lifecycle `BOUND`, Core 195/195, routing sync và aggregate eval
  27/27. W6 đã handoff bằng receipt bất biến
  [`handoff-3f5cb9b4d6b8d80406378278`](../../../.agents/project/context/handoffs/handoff-3f5cb9b4d6b8d80406378278.json).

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

W5 đã hoàn thành independent synthesis, Studio generation và reconciliation tại
[`notebooklm-independent-synthesis.md`](analysis/notebooklm-independent-synthesis.md).
Notebook/source/artifact ID và connector anomaly nằm trong
[`notebooklm-manifest.json`](evidence/notebooklm-manifest.json). Machine handoff
receipt bất biến
[`handoff-5e219fd2d7f43eef648004e1`](../../../.agents/project/context/handoffs/handoff-5e219fd2d7f43eef648004e1.json)
lưu exact evidence hash; W4 vẫn là comparison verdict authority.

W6 đã hoàn thành review tại
[`target-constitution-proposal.md`](analysis/target-constitution-proposal.md),
[`target-constitution-challenge.md`](analysis/target-constitution-challenge.md) và
[`dependency-sequence-review.md`](analysis/dependency-sequence-review.md). Handoff W6
là
[`handoff-3f5cb9b4d6b8d80406378278`](../../../.agents/project/context/handoffs/handoff-3f5cb9b4d6b8d80406378278.json)
và lưu exact hash của evidence tại thời điểm verification.

## Hành động tiếp theo

Sau checkpoint/handoff W6, mở AOS-14 bằng một task investigation/design riêng cho
Project Genesis schema, lifecycle, authority và adversarial fixture. Không nhảy thẳng
vào implementation trước phase charter và design gate AOS-14. NotebookLM vẫn chỉ là
advisory cold research.
