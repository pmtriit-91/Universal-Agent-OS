# Lộ trình tổng thể Universal Agent OS

Ngày rà soát gần nhất: 2026-07-23

## Sứ mệnh

Xây dựng một hệ điều hành không phụ thuộc dự án, cho phép agent mới hoặc nhiều agent
đồng thời khôi phục được vì sao dự án tồn tại, điều gì đang đúng ở hiện tại, công việc
nào đang hoạt động và cách tiếp tục an toàn mà không cần cuộc trò chuyện cũ. Tăng mức
tự chủ vận hành cho suy luận, phản biện, lập kế hoạch, phân công, kiểm chứng và bàn giao
nhưng không làm suy yếu chủ quyền của chủ sở hữu, sự cô lập dự án, nguồn gốc bằng chứng
hoặc khả năng rollback.

## Tiêu chí North Star

Một agent mới trên clean clone, máy khác hoặc client được hỗ trợ khác phải có khả năng
thực hiện tất cả nội dung sau chỉ từ bằng chứng trong repository:

1. Xác minh danh tính dự án và tính toàn vẹn của Agent OS.
2. Khôi phục vấn đề của dự án, người dùng chính, đầu vào, quá trình biến đổi, đầu ra,
   kết quả mong muốn, tiêu chí thành công, non-goal và invariant.
3. Khôi phục trạng thái hiện tại, công việc đang hoạt động, quyết định bền vững, rủi ro
   chưa giải quyết và bằng chứng mà không dùng cuộc trò chuyện cũ.
4. Phát hiện context cũ, xung đột, nhiễm chéo, hỏng hoặc thuộc sai dự án.
5. Phản biện giả định, so sánh phương án, lập kế hoạch dựa trên bằng chứng và quyết định
   có cần subagent hoặc kiểm chứng độc lập hay không.
6. Chỉ thực thi trong phạm vi tự chủ và rủi ro đang có hiệu lực, với retry hữu hạn,
   thao tác ghi có transaction, rollback và điều kiện escalation rõ ràng.
7. Tạo bàn giao bền vững để agent tiếp theo có thể tiếp tục mà không bắt chủ sở hữu
   phải dựng lại lịch sử thủ công.

“Khôi phục đầy đủ” nghĩa là khôi phục mọi record được hợp đồng dự án có version phân
loại là critical. Khái niệm này không có nghĩa là giữ raw conversation, private
chain-of-thought hoặc mọi chi tiết triển khai tạm thời.

## Baseline đã hoàn thành

- AOS-0 đến AOS-5 đã thiết lập bằng chứng audit, tách ownership, V9 Core, vendor được
  quản trị, tính toàn vẹn của binding, canonical source đã xác minh và update planning
  chỉ đọc.
- AOS-6 đã bind source workspace độc lập này và bổ sung đóng gói tái lập được,
  update/rollback có transaction, bảo toàn protected scope, fixture và CI. GitHub
  remote được chỉ định đã tồn tại, `main` theo dõi `origin/main`, và trạng thái private
  đã được xác nhận trên giao diện GitHub có đăng nhập.
- AOS-7 đã bổ sung capability contract có thể đọc bằng máy và projection Router V2 có
  khả năng giải thích cho CLI và MCP chỉ đọc.
- AOS-8 đã bổ sung candidate lab không thực thi code, ranh giới connector tùy chọn,
  hard gate cho supply chain, overlap/shadow evaluation, kiểm tra trạng thái và
  research decision receipt bất biến.
- AOS-9 đã bổ sung Control Center chỉ chạy trên localhost, read domain dùng chung cho
  CLI/MCP/UI và approval cài đặt hai pha với bảo vệ stale plan cùng rollback tự động.
- AOS-10 đã bổ sung tích hợp capability bằng một approval, so sánh update, project
  override, usage review, state transition, compensating rollback, crash recovery và
  manifest working-baseline nhất quán nội bộ. Upstream code luôn là dữ liệu tĩnh trong
  suốt quá trình research và integration. Manifest đã xác minh trỏ tới content commit
  riêng của AOS-10.
- AOS-11 đã bổ sung memory hot/warm/cold có project binding, chẩn đoán freshness và
  contamination, refresh bằng chứng, proposal có transaction, điều phối scope của
  active task, handoff receipt, compaction không xóa, projection được sinh và bề mặt
  CLI/MCP chỉ đọc/Control Center. Manifest đã xác minh trỏ tới content commit riêng
  của AOS-11.
- AOS-12 đã bổ sung ba consumer fixture không liên quan, client-bridge registry được
  quản trị, migration V8/V9-baseline có transaction, kiểm tra portable path, đóng gói
  tái lập được và CI matrix Linux/macOS/Windows. AOS-12.2 bảo toàn chính xác byte của
  vendor qua Windows checkout và dùng timeout hữu hạn cho từng integration case.
  Acceptance local đạt 26/26, hosted run #6 pass cả ba hệ điều hành và trạng thái
  GitHub được quan sát là `Private`.
- Private-beta admission đã hoàn thành bằng một phiên recovery Codex sol-light mới có
  người chứng kiến. Phiên đó khôi phục đúng project, release, lifecycle, Context
  Memory và Git state mà không dùng context hội thoại trước đó hoặc gây mutation.
  Bằng chứng đã redaction và handoff receipt
  `handoff-92a32d1a7d35e2fc15eb42bc` lưu kết quả acceptance mà không lưu transcript.
- AOS-12.3 gia cố vận hành private beta bằng action CI pin bất biến, chính sách báo
  cáo bảo mật, third-party notice được quản trị và publication audit local chỉ đọc.
  Acceptance local đạt 27/27 và hosted run #9 pass Ubuntu, macOS và Windows. Giai đoạn
  này cố ý không chọn project license hoặc cho phép publication.
- Vận hành private host đã được xác minh lại sau AOS-12.3: hosted run #10 và #11 pass
  cả ba hệ điều hành; run #11 kiểm tra selected Actions allowlist đã gia cố và quy tắc
  full-SHA. Fork workflow bị tắt, workflow token chỉ đọc, Dependency graph và cảnh báo
  Dependabot được bật. Các lần thử recovery tùy chọn bằng Claude và Gemini vẫn chưa
  được xác minh vì bị chặn bởi điều kiện tài khoản bên ngoài, không phải vì đã quan sát
  thấy lỗi bridge.

## Quản trị chương trình

Roadmap này là authority duy nhất và canonical cho lộ trình. Chat, artifact NotebookLM,
task note hoặc Project Memory projection được sinh không thể thay thế nó.
`docs/context/current-status.md` sở hữu trạng thái đã xác minh hiện tại; file này sở
hữu thứ tự phase, mục tiêu và exit gate.

Chỉ một major phase được phép hoạt động tại một thời điểm. Mỗi phase đi qua chu trình:

```text
investigate -> design -> implement -> verify -> release -> handoff
```

Câu hỏi và ý tưởng mới phải được phân loại trước khi tác động tới việc thực thi:

```text
ý tưởng hoặc quan sát mới
        |
        +-- làm mất hiệu lực mission, safety hoặc dependency của phase
        |       -> rà soát roadmap có kiểm soát
        |
        +-- chặn phase hiện tại
        |       -> điều tra bên trong phase hiện tại
        |
        +-- thuộc phase sau
                -> ghi làm input cho phase sau; không đổi công việc hiện tại
```

Chỉ được ngắt phase đang hoạt động khi có mâu thuẫn hiến định, blocker về safety hoặc
integrity, hay bằng chứng cho thấy thứ tự dependency không khả thi. Hoàn thành runtime
đòi hỏi bằng chứng hiện tại từ code, test, Git và từng claim cụ thể; tài liệu hoặc
artifact NotebookLM không thể tự đóng một implementation phase.

### Invariant về công việc bền vững

Việc lập kế hoạch và điều phối quan trọng phải tồn tại lâu hơn cuộc trò chuyện đã tạo
ra nó. Quy trình canonical được định nghĩa trong
[`docs/work-governance-contract.md`](work-governance-contract.md). Roadmap, phase
charter, kế hoạch dựa trên bằng chứng, kết quả phản biện, quyết định, active task,
verification và handoff phải được lưu dưới authority được chỉ định khi chúng ảnh hưởng
tới công việc sau hoặc agent khác. Chat chỉ là nơi tiếp nhận; raw conversation,
scratchpad và private chain-of-thought không bao giờ là record của dự án.

Mỗi loại sự thật chỉ có một authority. Tài liệu cho người đọc và record máy đọc được
liên kết với nhau thay vì trở thành các bản sao cạnh tranh. Agent phải cập nhật hoặc
supersede artifact hiện hành thay vì tạo roadmap, task tracker hoặc decision history
song song.

Sau mỗi major phase, và trước khi phase phụ thuộc kế tiếp được mở, agent phải tự chạy
`Cumulative Phase Review Gate` theo
[`docs/work-governance-contract.md`](work-governance-contract.md). Gate review từ
cumulative checkpoint đã chấp nhận gần nhất, gồm code, contract, test, release
provenance, durable evidence và hosted/cross-platform claim. Blocker ngăn phase kế
tiếp; chủ sở hữu không phải nhớ nhắc lại quy trình này.

### Invariant về nghiên cứu NotebookLM trực tiếp

NotebookLM là research runtime trung gian dùng trực tiếp qua MCP, không phải kho để
agent mặc định tải toàn bộ corpus hoặc Studio artifact về rồi tự đọc lại thủ công.
Agent phải ưu tiên notebook hiện có, truy vấn tập nguồn nhỏ nhất, tiếp tục follow-up
trên cùng research context và dùng report, data table, mind map, slides cùng các bề
mặt Studio khác để khám phá, phản biện và đào sâu. Export chỉ là ngoại lệ phục vụ
deliverable, offline evidence hoặc giới hạn tool cụ thể.

Quy trình đầy đủ, bao gồm Studio tương tác, semantic fallback, provenance, authority
và recovery cho agent mới, được quản trị duy nhất tại
[`docs/notebooklm-research-operating-model.md`](notebooklm-research-operating-model.md).
Kết luận NotebookLM vẫn phải quay về Git/source/test/runtime để verification trước khi
thay đổi authority canonical hoặc claim completion.

Khi host đồng thời phát hiện skill NotebookLM global, registered repository
capability thắng về workflow và safety trong Agent OS `BOUND`; skill host chỉ là
reference. Routing PASS không phải behavioral PASS: release phải có trace fixture và
live acceptance phù hợp trước khi claim vận hành end-to-end.

### Chính sách ngôn ngữ

Artifact quản trị dành cho chủ sở hữu như roadmap, current status, phase charter,
plan, checklist, report và handoff summary dùng tiếng Việt làm ngôn ngữ chính. Tên
file, đường dẫn, ID, JSON key, enum, status token, CLI, schema, code, Core contract,
manifest và receipt máy đọc được vẫn dùng tiếng Anh. Không duy trì hai bản authority
Việt–Anh song song; bản dịch hoặc UI khác chỉ là projection có liên kết.

Evidence report và receipt lịch sử đã bất biến được giữ nguyên ngôn ngữ và byte để
không phá hash hoặc provenance. Khi cần cho người dùng, phase charter cung cấp tóm tắt
tiếng Việt liên kết tới artifact gốc.

## Trình tự chương trình đang hoạt động

### AOS-13 — Khảo cổ kiến trúc và tái lập baseline

Trạng thái: **Đã hoàn thành điều tra, review, verification, handoff và checkpoint Git
W6 tại `cb780a5`.**

Mục đích: dựng lại mô tả đáng tin cậy nhất về Agent OS cũ, so sánh với
V9.1/AOS-12.3, phát hiện regression và mission drift, đồng thời thiết lập baseline
hiến định cho mọi công việc sau trước khi thay đổi kiến trúc runtime.

Công việc:

- Chia bằng chứng thành lịch sử khái niệm cũ, snapshot V7/V8 được Git theo dõi, giai
  đoạn chuyển đổi V9, source/runtime canonical hiện tại và ý định tương lai được người
  dùng xác nhận.
- Dựng lại capability đã bị xóa hoặc rút gọn như Mission Before Build, Constitution
  First, khám phá intent, specification, context engineering và planning mà không coi
  bản sao bị nhiễm từ consumer project là authority canonical.
- Phân loại mọi claim quan trọng thành `VERIFIED`, `INFERRED`, `UNKNOWN` hoặc
  `REJECTED`.
- Tạo bản dựng lại kiến trúc cũ, đánh giá kiến trúc hiện tại, capability regression
  register, comparison matrix, đánh giá mission drift và đề xuất hiến pháp tương lai
  trong một cấu trúc `docs/evolution/**` đã được review.
- Thiết lập durable-work contract cấp repository và duy trì dossier AOS-13 liên kết
  mục tiêu, workstream, bằng chứng, phản biện, quyết định, active task và exit gate mà
  không sao chép authority canonical.
- Tạo một notebook NotebookLM có ownership rõ ràng, chuyên cho tiến hóa kiến trúc.
  Duy trì source manifest gồm thời kỳ, path hoặc commit, hash, authority, source ID và
  ngày.
- Dùng NotebookLM Studio tạo báo cáo tiếng Việt, bảng so sánh có cấu trúc, mind map và
  slide deck. Mọi Studio artifact chỉ là synthesis tư vấn và phải được đối chiếu với
  bằng chứng Git/source.

Kết quả review W6 được lưu tại:

- [`Target Constitution`](evolution/aos-13/analysis/target-constitution-proposal.md):
  primary user, input/transformation/output/outcome, North Star hữu hạn, 12 invariant
  và risk envelope;
- [`Target Constitution Challenge`](evolution/aos-13/analysis/target-constitution-challenge.md):
  phản biện product, UX, architecture, scale, operations, cost, compliance và black
  swan;
- [`Dependency Sequence Review`](evolution/aos-13/analysis/dependency-sequence-review.md):
  xác nhận thứ tự AOS-14 → AOS-22 và gate chuyển phase.

Exit gate:

- Mọi claim lịch sử/hiện tại quan trọng đều có bằng chứng hoặc nhãn bất định rõ ràng.
- Capability được giữ nguyên, cải thiện, xóa, regression hoặc chủ động loại bỏ có thể
  phân biệt được.
- Bản đánh giá trả lời liệu hệ thống hiện tại có rời xa sứ mệnh ban đầu hay không và
  phần mất mát nào phải được phục hồi.
- Agent mới có thể tìm phase dossier đang hoạt động và phân biệt công việc planned,
  challenged, decided, active, verified, deferred và superseded mà không cần hội
  thoại cũ.
- Có target constitution và thứ tự dependency đã review trước khi thiết kế AOS-14.

### AOS-13.1 — Phổ quát hóa NotebookLM Research Runtime

Trạng thái: **Đã hoàn thành, verify và release local.**

Mục đích: đưa mô hình direct MCP research, Studio exploration và export-by-exception
vào chính release-owned NotebookLM capability để mọi consumer nhận cùng behavior,
đồng thời pin và kiểm chứng upstream `notebooklm-mcp-cli` 0.9.0.

Checkpoint này không đổi dependency sequence AOS-14 → AOS-22. Nó chỉ hoàn thiện
research runtime dùng cho các phase sau. Phase authority nằm tại
[`docs/evolution/aos-13-1/phase-charter.md`](evolution/aos-13-1/phase-charter.md).

Exit gate:

- Universal skill tự đủ nghĩa, không phụ thuộc docs riêng của canonical repository.
- Upstream version/commit/license/hash, routing và behavior eval được refresh.
- Global Codex integration được cài và live MCP 0.9.0 được xác minh sau reconnect.
- Core/release gate pass và checkpoint hai commit hoàn tất trước khi claim release.

Bằng chứng release:

- Content commit: `9626f00b9faceb3eefcf91d2be0b6a5305ca4a79`.
- Manifest commit: `38ce7a6aba6f5ade48512cda38d65d511777cd97`.
- Release ID: `aos13.1-v9.1.0-canonical`; Core 196/196 và aggregate eval 29/29 PASS.
- Live Codex MCP sau restart: 0.9.0, auth configured, 40-tool surface và safe read
  thành công. Đây là local/fresh-client evidence, không phải hosted CI claim.

### AOS-13.2 — Hardening hành vi NotebookLM và host-skill precedence

Trạng thái: **Đã hoàn thành, verify và release local.**

Mục đích: khép hai acceptance gap được audit sau AOS-13.1: routing eval chưa chứng
minh tool sequence và local/global NotebookLM skill có interface-selection policy
mâu thuẫn. Checkpoint này giữ AOS-13.1 là release lịch sử hợp lệ và không đổi thứ tự
AOS-14 → AOS-22.

Phase authority:
[`docs/evolution/aos-13-2/phase-charter.md`](evolution/aos-13-2/phase-charter.md).

Exit gate:

- Repository-local capability precedence được code hóa và test.
- Behavioral fixture chấm source scope, conversation continuity, Studio follow-up,
  forbidden mutation/download và targeted-export exception.
- Live workflow trên notebook hiện hữu PASS mà không download hoặc mutation.
- Full release verification và checkpoint hai commit hoàn tất trước handoff AOS-14.

Bằng chứng release:

- Content commit: `78f2b3d081bc36afc94205e2a7aeb88f423c448b`.
- Manifest commit: `133705f1ecd3747aa5f60dcf2b7c9d837a3c516f`.
- Release ID: `aos13.2-v9.1.0-canonical`; Core 199/199, aggregate eval 30/30,
  behavioral fixture 7/7 và live trace acceptance PASS.
- Đây là local release evidence; hosted CI AOS-13.2 chưa được claim.

Nợ kỹ thuật hậu kiểm `AOS-NLM-DEBT-001`: MCP chưa có một read contract hợp nhất cho
exact Studio artifact content, prompt, source/citation mapping, hash và limitation.
Record canonical nằm tại
[`notebooklm-artifact-read-debt.md`](evolution/aos-13-2/analysis/notebooklm-artifact-read-debt.md).
Nợ này được `DEFERRED`, không mở lại AOS-13.2, không chặn AOS-14 và không thay đổi thứ
tự AOS-14 → AOS-22. Cửa sổ đánh giá implementation là AOS-19; field proof thuộc
AOS-21.

### AOS-14 — Project Genesis và Constitution

Trạng thái: **Verified và local release hoàn tất.**

Mục đích: phục hồi lifecycle định nghĩa dự án dạng machine-readable ngay trong hệ
thống, thay vì phụ thuộc optional vendor skill hoặc narrative memory.

Genesis contract thuộc project phải biểu diễn:

- danh tính, vấn đề, người dùng chính và bằng chứng why-now;
- đầu vào dự án, core transformation, đầu ra và kết quả người dùng mong muốn;
- thước đo thành công, bằng chứng acceptance và điều kiện thất bại rõ ràng;
- scope, non-goal, invariant, constraint, assumption và unknown;
- authority của từng fact cùng cơ chế evolution và supersession có kiểm soát.

Agent nên suy ra các field có bằng chứng từ repository và chỉ hỏi chủ sở hữu về sự
thật sản phẩm có ảnh hưởng lớn mà không thể suy ra an toàn. Core sở hữu schema,
validation, lifecycle, template và projection; mỗi consumer sở hữu constitution thực
tế của mình.

Phase charter và W1 inventory canonical nằm tại
[`aos-14/phase-charter.md`](evolution/aos-14/phase-charter.md) và
[`genesis-contract-inventory.md`](evolution/aos-14/analysis/genesis-contract-inventory.md).
W1 xác nhận Project Binding, Context Memory và `project-overview.md` là nền tái sử
dụng nhưng không phải Genesis contract. W2 phải thiết kế schema cùng field-authority
matrix trước khi sửa engine; owner cho phép tiếp tục roadmap không được diễn giải
thành confirmation ngầm cho mọi product truth.

W2 schema proposal nằm tại
[`genesis-schema-proposal.md`](evolution/aos-14/analysis/genesis-schema-proposal.md).
Thiết kế dùng claim group có provenance riêng, state được derive, confirmation bằng
durable application-owned receipt và actual Genesis ở `.agents/project/genesis.json`.
AOS14-R1 audit lại toàn bộ W1–W5, sửa inline-confirmation trust gap, evidence-basis
drift, empty truth, bare project-decision, schema/runtime parity, boot budget và
non-executable assurance overclaim. W3/R1 hiện có Core schema, confirmation receipt
schema, read-only validator, stable reason code và focused fixture 9/9; invalid
document được phân loại `draft`, không bị gọi sai là semantic conflict. W4 design tại
[`genesis-template-projection-migration.md`](evolution/aos-14/analysis/genesis-template-projection-migration.md)
khóa unbound placeholder, confirmed-only source-hash-bound projection và migration
transaction tách khỏi owner confirmation. W5/R1 verify 46/46 executable fixture gồm
ba domain và release selection. W6 đã implement unbound template, verified-binding
initializer, migration/confirmation/projection transaction, write-ahead backup,
rollback/recovery và boot integration. Focused W6 pass 7/7; clean-clone recovery
không cần chat và adversarial corpus pass 52/52 executable, nên sáu
migration/projection case không còn specification-only. Predicted manifest hiện có
209 entry, không có unclassified path và pass aggregate 33/33 gồm package/update/
migration/cross-project. Canonical release `aos14-v9.1.0-canonical` dùng content
commit `15858b5` và manifest commit `5d9389f`; Core 209/209, lifecycle `BOUND` và
aggregate 33/33 PASS tại manifest commit.
Audit canonical:
[`w1-w5-integrity-audit.md`](evolution/aos-14/analysis/w1-w5-integrity-audit.md).
Fresh-session recovery đã được chứng minh bằng clean-clone fixture. Actual Genesis
của canonical workspace vẫn không được tạo hoặc xác nhận; bước kế tiếp là mở AOS-15
Context Continuity theo governance contract.

Exit gate:

- Phát hiện deterministic các trạng thái constitution missing, draft, confirmed,
  stale, conflicting và contaminated.
- Agent mới khôi phục confirmed Genesis contract và gắn cờ implementation hoặc
  roadmap mâu thuẫn với nó.
- Không có dữ liệu Genesis riêng của project lọt vào universal release payload.

### AOS-15 — Context Continuity dài hạn

Trạng thái: **W1–W5 và CR-F01–CR-F10 đã checkpoint/handoff; cumulative gate
PASS_AFTER_REMEDIATION; W5 Continuity seal hoàn tất tại `e9c386b`; W6 P0a–P0c2 đã
handoff; P1a bị tách thành P1a1/P1a1r/P1a2; P1a1 đã supersede sau continuation
regression; P1a1r đã handoff; P1a2 inventory trả `STOP_AND_SPLIT` thành bốn node
P1a2a–P1a2d; planning index và P1a2a export admission đã handoff; P1a2b archive
admission, P1a2c restore admission và P1a2d Windows-path activation đã handoff; P1b
inventory trả `STOP_AND_SPLIT` thành bốn node P1b1–P1b4 trước code; capacity split
và P1b1–P1b4 đã handoff; P1c inventory trả `STOP_AND_SPLIT` thành hai sub-plan;
planning/P1c1–P1c4 đã handoff; P2a capacity split/P2a1/P2a2 planning/P2a2a đã
handoff; P2a2b frozen bởi BR bloat-containment lane tại `b6473c9`.**

Mục đích: bảo toàn đúng tri thức dự án qua nhiều agent, máy, thế hệ schema và thời
gian dài không hoạt động.

Phase charter:
[`aos-15/phase-charter.md`](evolution/aos-15/phase-charter.md).
W1 authority:
[`durable-context-contract-inventory.md`](evolution/aos-15/analysis/durable-context-contract-inventory.md).
W1 chọn versioned critical-set declaration, shared durable reference envelope và
type-specific schema/authority. Không copy Genesis, roadmap, phase dossier, task hoặc
handoff vào một memory database cạnh tranh; không tạo universal event journal.
W1 checkpoint tại `f0ee4d8`, handoff tại `b459fb9`.
W2 proposal:
[`critical-set-reference-envelope-proposal.md`](evolution/aos-15/analysis/critical-set-reference-envelope-proposal.md).
W2 chọn application-owned continuity catalog cùng Core type registry/recovery
profile, giữ payload tại canonical authority và tách topology completeness khỏi
authority readiness. Compatibility overlay không rewrite Context Memory/Genesis v1;
29 adversarial case khóa boundary trước W3. Final Review Gate đã sửa Core ownership,
registry/profile hash binding, role/cardinality, lifecycle và application-extension
boundary; evidence nằm tại
[`w2-final-review.md`](evolution/aos-15/analysis/w2-final-review.md).
W2 content checkpoint: `b085bdb4852c3729e6e426732f51739d261b510d`.
Cumulative review từ roadmap baseline đến W2:
[`cumulative-roadmap-code-review.md`](evolution/aos-15/analysis/cumulative-roadmap-code-review.md).
Review xác minh các release checkpoint lịch sử replay PASS nhưng tìm thấy blocker về
durable handoff evidence, verified-release provenance, telemetry privacy và Genesis
Windows fresh-clone. Repair gate phải PASS trước khi mở W3.
Gate hiện được enforce qua `.agents` boot/runtime/routing/reviewer projection và
focused fixture, trong khi governance contract vẫn là normative authority. Working
manifest cho projection này không phải verified release mới.
CR-F01 đã checkpoint exact reachable Git-blob binding tại content `1e4939f` và
handoff `273180a`. CR-F02 đã checkpoint verified builder proof tại content `87611bc`
và handoff `8154279`, khóa existing
exact HEAD, configured remote và exact release-owned snapshot, cùng consumer equality
guard. CR-F03 đã checkpoint receipt v2 HMAC-only tại content `850af15d` và handoff
`ae5ebd1`, với strict
runtime/read validation và legacy privacy disclosure; focused privacy PASS 9/9,
Core 214/214, aggregate 40/40 và Final Review PASS sau remediation. CR-F04 đã
đạt `PASS_AFTER_REMEDIATION` với Git-canonical Genesis evidence, exact-blob Context
Memory fixture và POSIX/Windows-native telemetry key protection; focused local PASS
Genesis 7/7, Context Memory 32/32 và telemetry 10/10. Working head `f8294b9` PASS
Core 215/215, aggregate 41/41 và hosted run `30016001782` PASS Ubuntu, macOS lẫn
Windows. CR-F05–CR-F08 đã checkpoint/handoff; cumulative gate đã được rerun trên
source hợp nhất và kết quả được mô tả dưới đây.

CR-F05 đã đạt `PASS_AFTER_REMEDIATION`: Context Memory doctor validation
nested manifest shape trước semantic và luôn trả `DEGRADED` + reason code có cấu
trúc cho repository, sources, source field hoặc budgets sai type. Corruption matrix
PASS 33/33; working baseline PASS Core 215/215 và aggregate 41/41. Hosted
[`run #44`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30059654882)
tại commit `fb10e87` PASS Ubuntu, macOS và Windows. CR-F05 chờ durable
checkpoint/handoff tại thời điểm scope verification.

CR-F05 sau đó đã checkpoint/handoff tại `28b38b3`. CR-F06 đã đạt
`PASS_AFTER_REMEDIATION` cục bộ: validator task ledger thực thi đủ status enum,
string/list bound, full commit, timezone-aware timestamp, evidence shape và privacy
scan; transaction writer từ chối proposal không thể tạo ledger hợp lệ. Focused
Context Memory PASS 35/35, Core 215/215 và aggregate 41/41 trên working baseline
`aos15-cr-f06-task-ledger-parity-working`. Việc quan sát hosted CI thông thường được
giao cho chủ sở hữu; CR-F06 chờ durable checkpoint/handoff, còn CR-F07–CR-F08 tiếp
tục giữ W3 bị chặn.

CR-F06 sau đó đã checkpoint/handoff tại `e53aba7`. CR-F07 đã đạt
`PASS_AFTER_REMEDIATION` cục bộ: CI checker dùng push/PR base-to-HEAD committed
range, fail closed khi base không hợp lệ/không có object, fallback kiểm root/merge
HEAD và vẫn kiểm working/staged diff. Checkout dùng full history để range evidence
có sẵn. Git fixture tái hiện working-tree no-op, committed defect ở HEAD và defect
nằm sau clean tip; focused PASS 5/5. Working baseline PASS Core 217/217 và aggregate
42/42. Hosted CI observation được giao cho chủ sở hữu; CR-F07 đã checkpoint content
`4b1e05e` và handoff `bf9d4dd`.

CR-F08 đã gia cố implementation aggregate diagnostic hiện hữu: partial timeout bytes
được decode, secret được redaction trước khi cắt bounded tail, JSON key/bearer được
che, shape lạ fallback về stdout an toàn và chỉ tối đa 20 failed child được project.
Focused end-to-end fixture PASS 7/7; working baseline
`aos15-cr-f08-bounded-child-diagnostics-working` PASS Core 217/217 và aggregate
42/42. Hosted CI observation thuộc chủ sở hữu, integration timeout giữ tối thiểu 120
giây. CR-F08 đã checkpoint tại content `c4b8790` và handoff `75753e3`.

Cumulative rerun trên base `5f44fd4` phát hiện rồi remediate thêm CR-F09 và CR-F10.
CR-F09 khóa parity giữa handoff schema, project binding, privacy validator và list
surface; focused Context Memory PASS 39/39, 35/35 live receipt hợp lệ và 23 legacy
unrecoverable evidence reference vẫn được disclosure. CR-F10 che sensitive key có
namespace prefix trong bounded child diagnostic và giữ false-positive guard; focused
fixture PASS 15/15. Integrated lifecycle `BOUND`, Core 217/217, aggregate 42/42 trên
working manifest `aos15-cumulative-security-remediation-working`.

Cumulative gate trả `PASS_AFTER_REMEDIATION`, 0 blocker/material finding còn mở.
CR-F09/CR-F10 được checkpoint tại content `0b825ce` và handoff `eec3a21`. W3 hiện
đã được claim tại base `73f63b9` và implement contract read-only cho catalog schema
v1, Core type registry/recovery profile, unbound template, topology/authority doctor
cùng CLI/MCP surface. Final Review W3 trả `PASS_AFTER_REMEDIATION` sau khi sửa
identity tuple, revision rule, task-ledger mapping và bounded failure path. Focused
continuity PASS `36/36`, Context Memory `39/39`, Core working manifest `223/223` và
aggregate `43/43`. Canonical application catalog chưa được materialize đúng non-goal
W3. Content checkpoint là `8cb40e4`; durable receipt
`handoff-7359d25602e5aa0599449819` đã đóng task. W4 được claim tại base `4870f74`,
implement continuity transaction service cùng task continuation, backup/rollback,
repair và migration v0→v1 đã đăng ký. Final Review W4 trả
`PASS_AFTER_REMEDIATION`: transaction fixture `16/16`, Continuity W3 `36/36`,
Context Memory `43/43`, Core working manifest `228/228` và aggregate `44/44`.
Catalog application-owned đã được materialize bằng receipt
`continuity-tx-88f803695e92cfc847a35a49`; topology `complete`, còn authority
`unavailable` có chủ đích trong dirty pre-checkpoint state vì source canonical chưa
ở content commit và Genesis vẫn `missing`. Sau đó W4 đã checkpoint content tại
`551e6e8`, đóng bằng durable receipt `handoff-b2d23e2ee8d15b230c1297b7` và seal
Continuity revision 3 tại `13fe73d`; topology `complete`, 6/6 required reference
`available`, Genesis tiếp tục state-aware `missing`. W5 được claim ban đầu bằng task
`aos15-w5-retention-portability`; task này sau đó được chuyển `cancelled` khi owner
mở rescue vì source phình lớn, verification drift và review surface bỏ sót untracked
files. Design/acceptance authority là
[`w5-retention-portability-design.md`](evolution/aos-15/analysis/w5-retention-portability-design.md).
Generation 1 chỉ inspect retention và archive explicit no-delete; age/count/prune
chưa chạy. Export closure phải khớp exact Git commit reachable; archive receipt là
durable, external export receipt chỉ là provenance. Restore giữ durable rollback
backup và không đánh đồng `rollback_ready` với rollback đã xảy ra. Historical
pre-rescue Final Review/evidence từng ghi focused executable `185/185`, nhưng không
bind snapshot rescue lúc đó. Rescue decision
[`w5-rescue-strategy.md`](evolution/aos-15/decisions/w5-rescue-strategy.md) và plan
[`w5-rescue-plan.md`](evolution/aos-15/analysis/w5-rescue-plan.md) bắt buộc một task
active, inventory/salvage gate, test sharding, modularization tuần tự và source freeze
trước closeout. R1 đã trả `SALVAGE_SELECTIVE`. R2
`aos15-w5-r2-test-harness` đã complete với `PASS_AFTER_REMEDIATION`: exact parity
`83/83`, static module-boundary gate sạch và dual timeout probe đóng đường treo do
descendant giữ pipe. R3a–R3d modularization, R4 integration và R4b static convergence
đã đóng lần lượt. R5 attempt bị supersede sau static finding; R5b replacement
manifest có 250/250 entry, Context Memory `FRESH`, aggregate `45/45` và Final Review
`PASS_AFTER_REMEDIATION`. R5b content checkpoint là `e2c53a2`; durable handoff
`handoff-6bbc34c31e47dc7c5c414d34` được ghi tại `52d1d0e`. Post-checkpoint task đã
handoff bằng `handoff-90dac2de4a44eb3255e373a5`; final Continuity refresh được
commit tại `e9c386b` bằng transaction
`continuity-tx-9f8da7710427d9eb42e65569`, topology complete, 6/6 required available
và Genesis state-aware missing đúng boundary.

W6 đã mở planning/control plane, chưa mở implementation. Decision
[`AOS15-D-W6-BOUNDED-001`](evolution/aos-15/decisions/w6-bounded-execution-strategy.md)
và parent index
[`w6-opening-and-decomposition-plan.md`](evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md)
chia workstream thành control plane, safety contracts, recovery proofs và release.
Capacity Gate bắt buộc dừng/tách khi scope, LOC, test case hoặc runtime vượt ngưỡng;
mỗi executable node phải có task, Final Review, commit và handoff riêng. P0b
enforcement và P0c bounded harness chặn sáu behavior gate. P0a đã checkpoint tại
`6bada65`, handoff tại `e27fb87`; P0b checkpoint tại `f72641d`, handoff tại
`398e6f9`. P0c inventory vượt 12-path ceiling nên đã tách thành P0c1 shared supervisor
và P0c2 six-shard registry. P0c1 giữ exact W5 parity `83/83`, đã
PASS_AFTER_REMEDIATION sau khi conservative source/test churn được hạ từ 527 về đúng
trần 500, rồi handoff tại `dbb1c21`. P0c2 actual giữ 11 non-generated path, 427 dòng
test-source và đúng sáu case non-executable; focused registry/selector fail closed,
Final Review PASS_AFTER_REMEDIATION rồi handoff tại `8fdce61`. P1a inventory tiếp tục
`STOP_AND_SPLIT` thành P1a1 shared portable-path primitive và P1a2 consumer
admission/shard activation để tránh một checkpoint sát trần 500 dòng. P1a1 đã tạo
strict primitive tại `fa10f89`, nhưng continuation phát hiện Context Memory đang
dùng concrete-path validator cho historical task glob. P1a1 vì vậy được supersede;
P1a1r đã tách scope semantics, phục hồi strict primitive và PASS focused `12/12` +
`8/8` trong 290 dòng source/test churn, content tại `1769623`, handoff tại `304ca50`
và refresh `FRESH` tại `07f1085`. Read-only P1a2 inventory đo ba consumer là
1.493/1.020/1.604 dòng và trả `STOP_AND_SPLIT`: P1a2 chỉ còn là index cho P1a2a export
admission, P1a2b archive admission, P1a2c restore-artifact admission và P1a2d shard
activation/integration. Mỗi node có scope, case/runtime budget, Final Review, commit
và handoff riêng. P1a2 planning content/handoff/refresh nằm tại
`5540c33`/`b0a2dd8`/`9103095`. P1a2a đã thêm export inventory/manifest collision
admission trong 232 dòng source/test churn, PASS focused `7/7` và export regression
`32/32`; content/handoff/refresh tại `857c05c`/`9b27351`/`632c1ca`. P1a2b đã thêm
archive builder/manifest collision admission trong 249 dòng source/test churn, PASS
focused `8/8` và retention/archive regression `17/17`; content/handoff/refresh tại
`0e250ce`/`8ee9259`/`97d3ec6`. P1a2c đã thêm restore plan/backup/receipt collision
admission trong 213 dòng source/test churn, PASS focused `10/10` và W5 restore
regression `23/23`; content/handoff/refresh tại `778b692`/`c30cc55`/`9f7be7e`.
P1a2d giữ 215 dòng test churn, activate đúng một Windows-path case, selector PASS
`1/1`; mixed aggregate báo đúng `1 pass / 5 deferred` và vẫn fail closed;
content/handoff/refresh tại `44bfb2d`/`3d821f0`/`66b9349`. Read-only P1b inventory
trên base `66b9349` xác định restore owner `1.631` dòng, continuity doctor `1.364`
dòng và W5 restore shard `719` dòng; plan/apply, graph validation, hai schema
boundary và W6 integration là bốn concern độc lập. P1b nguyên khối vì vậy bị chặn
trước code và trở thành parent index cho P1b1 stable graph primitive, P1b2 staged
catalog + restore-plan order contract, P1b3 ordered apply/receipt/rollback và P1b4
dependency-order activation. Mỗi node có exact 6–7 non-generated path, ceiling
`300–380` dòng, case budget hữu hạn, watchdog `120s`/heartbeat `5s`/process-tree
kill/zero retry, Final Review, commit và durable handoff riêng. P1c chỉ mở sau P1b4.
Planning checkpoint PASS với đúng bốn durable doc path, `0` source/test/schema churn,
documentation/phase-review `6/6`, working manifest `263/263` và
lifecycle/Adapter `BOUND`; content/handoff/refresh tại
`471216b`/`f74474d`/`90e21fa`, receipt
`handoff-280cec118675567251b3cfd1`. P1b1 giữ đúng hai source/test path với
`319/320` dòng, pure filesystem-free stable topological order và fail-closed
missing/cycle/duplicate/ambiguous/permutation guards. Focused proof PASS `10/10`;
exact-file compile, Ruff check/format và Pyright đều PASS. Restore
plan/apply/schema/W6 registry chưa đổi; dependency-order vẫn deferred. Working
manifest `265/265`, documentation/phase-review `6/6`, lifecycle/Adapter `BOUND` và
Final Review toàn diff PASS. P1b1 đã content/handoff/refresh tại
`f17f484`/`82117fb`/`46703d2`, receipt
`handoff-004a5ef6561428a0d22cb3e4`.

P1b2 giữ canonical target inventory và thêm restore-plan projection
`target_execution_order` được recompute từ staged catalog đã hash-bind. Focused
proof PASS `10/10`; malformed/unbound catalog, dangling/cycle/ambiguous graph và
forged/missing order đều fail closed trước write. Actual source/test/schema churn
đúng `380/380` dòng; compile, test-file Ruff/format, Pyright và schema JSON PASS.
Apply/W6 registry chưa đổi; dependency-order vẫn deferred và repository Final Review
PASS với working manifest `266/266`, documentation/phase-review `6/6`, Core PASS,
Adapter `BOUND` và diff check sạch. Tại checkpoint đó P1b3 còn chờ
content commit/continuation/handoff P1b2.
GitHub-hosted Actions không được chạy hoặc claim từ 2026-07-29 đến hết 2026-07-31 vì
monthly minutes đã cạn, dự kiến reset ngày 2026-08-01; failure chỉ do exhausted
minutes không phải product finding, còn local failure vẫn chặn. AOS-14 vẫn là
verified release gần nhất và chưa có hosted CI claim mới.

P1b2 đã content/handoff/refresh tại `76f3372`/`b11d983`/`9d0c391`, receipt
`handoff-075c8297164c8ba80c3bb679`. P1b3 apply theo validated dependency order,
giữ backup/receipt target inventory path-sorted, bind receipt order và rollback
reverse execution order. Actual source/test/schema churn `268/380`; focused PASS
`8/8`, W5 restore shard PASS `23/23`, compile/Ruff/format/Pyright/schema PASS.
Forged/malformed order fail closed trước backup/write hoặc receipt admission;
injected failure rollback byte-for-byte. Working manifest và Core PASS `267/267`;
documentation-governance/phase-review PASS `6/6`; Adapter `BOUND`, diff check sạch;
Final Review toàn diff PASS. W6 registry và dependency-order gate vẫn deferred; tại
checkpoint đó P1b4 còn chờ content commit, continuation và handoff P1b3.

P1b3 đã content/handoff/refresh tại `37169d0`/`1696542`/`6794ec7`, receipt
`handoff-a5027f2a02a2604855baf4dd`. P1b4 activation chỉ sửa hai test-owner file với
conservative churn `137/300`, replay ba proof `10/10 + 10/10 + 8/8`. Selector
dependency-order PASS `1/1`; mixed aggregate expected exit `2` báo đúng `2 passed /
4 deferred`, một attempt, zero retry, closed streams và không timeout. Compile,
Ruff/format/Pyright PASS; working manifest/Core `267/267`,
documentation/phase-review `6/6`, Adapter `BOUND`, diff check sạch và Final Review
toàn diff PASS. Dependency-order behavior gate được tính PASS; P1c chỉ mở sau
content commit, continuation và handoff P1b4.

P1b4 đã content/handoff/refresh tại `81d2103`/`db4f624`/`d6040c3`, receipt
`handoff-014eaaad9d8d5fd463291993`. Read-only P1c inventory đo trực tiếp `10.732`
dòng qua Context Memory, Continuity transaction, portability facade/foundation và
các regression owner, vì vậy trả `STOP_AND_SPLIT` trước implementation. P1c trở
thành parent index cho P1c-L (`P1c1` shared kernel-backed lock primitive → `P1c2a`
Context Memory → `P1c2b` Continuity) và P1c-P (`P1c3` portability three-domain
coordination → `P1c4` stale-lock activation). Mỗi node giữ 6–7 non-generated path,
ceiling `260–340` dòng, case budget hữu hạn, watchdog
`120s`/heartbeat `5s`/process-tree kill/zero retry, Final Review, commit và durable
handoff riêng. Liveness phải dựa trên kernel advisory lock; TTL/PID-only takeover
không được dùng, còn legacy empty lock thiếu evidence phải fail closed. Planning
checkpoint chỉ sửa bốn durable doc, `0` source/test/schema churn; P1c1 chưa mở trước
handoff planning. Claim đầu thiếu working manifest đã dừng trước durable-doc commit
tại `0dfc449`; corrected claim mở tại `b558a7d` với exact manifest/generated scope.

P1c planning đã content/handoff/refresh tại `a0e872e`/`3756cfd`/`d4dc025`, receipt
`handoff-ada524619129329a5aee6bbc`. P1c1 trên base `d4dc025` giữ đúng hai
code/test owner + bốn durable doc và conservative churn `318/320`: shared primitive
giữ stable lock file, dùng `flock`/`msvcrt` làm liveness authority, giới hạn metadata
diagnostic `1.024` byte, không TTL/PID takeover và fail closed legacy empty/corrupt
lock. Focused shard PASS `10/10`; compile/Ruff/Pyright PASS. Registry vẫn `6
registered / 2 executable / 4 deferred`, selector `stale-lock` expected exit `2`
với `W6_CASE_DEFERRED`, zero retry và không timeout. Working manifest/Core
`269/269`, documentation/phase-review `6/6`, Adapter `BOUND`; Final Review PASS.
P1c1 đã content/handoff/refresh tại `65aa806`/`7a1d7e4`/`9667ff4`, receipt
`handoff-f616322327fb46f33f234b13`.

P1c2a trên base `9667ff4` migrate riêng Context Memory sang shared primitive và một
focused shard mới, giữ đúng 2 code/test owner + 4 durable doc, churn `199/260`.
Stable file được giữ; live owner trả compatibility + kernel reason, legacy
empty/corrupt fail closed trước write/receipt. Focused `6/6`, Context Memory
acceptance `55/55`, compile/Ruff lint/Pyright PASS, shard mới PASS format check;
whole-file formatter drift của monolith là baseline và không được hấp thụ. Task-scope
supplemental `7/8` do fixture P1a1r đã handed-off tại `HEAD`, out-of-scope. Registry
vẫn `6/2/4`, stale selector expected deferred, working manifest/Core `270/270`,
docs/phase `6/6`, Adapter `BOUND`; Final Review PASS. P1c2b chỉ mở sau content
commit/continuation/handoff P1c2a. P1c2a đã content/handoff/refresh tại
`09df4e2`/`0ad9b44`/`ced55fb`, receipt
`handoff-a80baac58276abca14c21a04`.

P1c2b trên base `ced55fb` migrate riêng Continuity sang shared primitive và một
focused shard mới, giữ đúng 2 code/test owner + 4 durable doc, churn `204/260`.
Stable `apply.lock` được giữ; live owner trả compatibility + kernel reason, legacy
empty/corrupt fail closed trước write/receipt. Rollback giữ verified backup evidence,
xóa false catalog/projection/receipt và nhả kernel lock. Focused ban đầu `5/6` do
assertion test sai về backup retention; production không đổi, lượt remediation PASS
`6/6`. Continuity regression baseline/post-change `16/16`; compile/Ruff import
lint/Pyright và shard Ruff check/format PASS, production `F401`/`BLE001` là debt có
sẵn không hấp thụ. Registry vẫn `6/2/4`, stale selector expected deferred, working
manifest/Core `271/271`, docs/phase `6/6`, Adapter `BOUND`; Final Review PASS. P1c3
chỉ mở sau content commit/continuation/handoff P1c2b. P1c2b đã
content/handoff/refresh tại `a9ab638`/`44d1aea`/`5922e12`, receipt
`handoff-352283139e2695d34888e9da`.

P1c3 trên base `5922e12` bind portability coordinator vào ba stable kernel lock theo
fixed order portability → Context Memory → Continuity và release reverse order.
Three-parent preflight giữ nguyên path/link/runtime guard trước mọi lock write;
stable owner metadata được giữ, live owner trả `PORTABILITY_TRANSACTION_BUSY`,
legacy empty/corrupt fail closed và crash không tạo receipt giả. Scope giữ 2
code/test owner + 4 durable doc, conservative churn `304/340`; focused PASS `7/7`.
Path-security ban đầu `8/9` phơi ra downstream symlink được phát hiện sau portability
lock write; production được siết, không nới test, remediation PASS `9/9`. Export
PASS `32/32`, retention/archive PASS `17/17`; compile/Ruff import lint/Pyright và
shard Ruff check/format PASS. Registry giữ `6/2/4`, stale selector expected
deferred; working manifest/Core `272/272`, docs/phase `6/6`, lifecycle/Adapter
`BOUND`; Final Review **PASS_AFTER_REMEDIATION**. P1c4 chỉ mở sau content
commit/continuation/handoff P1c3.

P1c3 đã content/handoff/refresh tại `167f5fa`/`8293ed6`/`712b311`, receipt
`handoff-ae3e82d44d07d7228d531666`. P1c4 trên base `712b311` chỉ kích hoạt
`stale-lock` trong hai test-owner file, không sửa production. Conservative churn
`147/300`; bốn proof đã handoff replay PASS `10/10 + 6/6 + 6/6 + 7/7`, selector
PASS `1/1`, static exact-file PASS. Registry hiện đúng `6/3/3`; mixed aggregate
expected exit `2` báo `3 passed / 3 deferred`, mọi worker một attempt, zero retry,
closed streams và không timeout. Ba shard P2a/P2b/P2c giữ nguyên byte hash; working
manifest/Core `272/272`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, diff check
sạch; Final Review **PASS**. P1c4 đã content/handoff/refresh tại
`320e47b`/`9f562ee`/`cf7cbce`, receipt
`handoff-9c82e04e243a13453fccddff`. Không hosted Actions nào được chạy hoặc claim.

P2a inventory tại base `cf7cbce` đo `14` direct owner/regression path với `9.631`
dòng; phạm vi vượt `12` path và `500` diff line nên bắt buộc **STOP_AND_SPLIT**
trước code/schema/test. Current generation `1` và registry chỉ có hop `0→1`, vì vậy
acceptance two-hop cần explicit generation-2 contract; không fake hop, silent
downgrade hoặc nới assertion. Parent P2a không executable, chia bốn sub-plan:
`P2a-G` (`P2a1→P2a2`) cho pure bounded chain và generation contract; `P2a-T`
(`P2a3a→P2a3b→P2a3c`) cho plan, atomic apply/rollback và canonical
materialization; `P2a-P` (`P2a4a→P2a4b`) cho export/restore; `P2a-I` (`P2a5`) chỉ
activate multi-generation shard. Mỗi node giữ tối đa `8` non-generated path,
source/test churn `300–380`, focused case tối đa `10` hoặc integration assertion
tối đa `20`, watchdog `120s`/heartbeat `5s`/kill-tree/zero-retry và handoff riêng.
Unknown extension chỉ được preserve trong bounded non-authoritative envelope qua
secret/payload/budget guard; future generation unsupported giữ source bytes và fail
closed. Planning checkpoint có `0` source/test/schema churn; P2a1 chỉ mở sau planning
handoff/refresh. Planning diff giữ đúng `8` path đã claim; diff/JSON PASS, working
manifest/Core `272/272`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, mọi gate một
attempt, zero timeout/retry; Final Review **PASS**. Planning đã
content/handoff/refresh tại `5eb6c46`/`7c46830`/`2ef68cc`, receipt
`handoff-c9b9fd61c604d7c239b1b9bc`.

P2a1 trên base `2ef68cc` chỉ thêm pure migration-chain resolver và focused shard;
không sửa registry/schema/transaction/export/restore hoặc deferred W6 shard. Contract
khóa unique stable path, registry-wide cycle/non-monotonic validation, missing và
ambiguous fail-closed cùng hard cap `8` hop; chưa claim generation-2 support hay
production binding. Source/test churn `276/300`, focused PASS `10/10`, compile/Ruff
check+format/Pyright exact-file PASS sau remediation executable bit + format cơ học.
Final Review thay path enumeration có nguy cơ tổ hợp bằng bounded dynamic counting;
clean rerun vẫn PASS. Whole diff đúng `10` claimed path/`6` non-generated path;
working manifest/Core `274/274`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, ba
deferred shard giữ nguyên hash. Final Review **PASS_AFTER_REMEDIATION**. P2a1 đã
content/handoff/refresh tại `bae458d`/`2c388a0`/`d6f8088`, receipt
`handoff-ce7df590c599a6d0209f2ce9`; mọi invocation dùng watchdog và zero retry.

P2a2 inventory trên clean base `d6f8088` xác nhận tối thiểu `9` non-generated path
(schema, doctor, template, legacy regression, focused shard mới và bốn authority
doc), vượt ceiling riêng `8` và trộn hai ownership boundary. Quyết định bắt buộc là
**STOP_AND_SPLIT** trước source/test/schema/template mutation. Parent P2a2 không
executable: `P2a2a` giữ generation-2 schema, bounded non-authoritative
`migration_extensions` envelope, template và focused schema shard (`7` path,
contract/test churn tối đa `320`, tối đa `8` case); `P2a2b` giữ doctor admission,
legacy fixture và focused admission shard (`7` path, source/test churn tối đa `380`,
tối đa `10` case). P2a2b phải trả generation `1` thành migration-required/authority
unavailable, nhận generation `2`, và giữ future generation unsupported với exact
source hash; envelope qua recursive secret/forbidden-payload scan và byte budget.
Transaction, portability, canonical catalog và deferred W6 shard giữ read-only đến
node phụ thuộc. Mỗi node dùng watchdog `120s`/heartbeat `5s`/kill-tree/zero-retry,
Final Review và handoff riêng; planning checkpoint có `0`
source/test/schema/template churn. Diff đúng `8` claimed path/`4` non-generated
path; diff/JSON/path gate PASS, working manifest/Core `274/274`, docs/phase `6/6`,
lifecycle/Adapter `BOUND`, mọi command một attempt và zero timeout/retry; Final
Review **PASS**. Planning đã content/handoff/refresh tại
`d9526ce`/`c899bef`/`d3bfff0`, receipt
`handoff-b4ebb42a5fd7d4de3a3fc032`.

P2a2a trên base `d3bfff0` chỉ đổi catalog schema, project template và focused
generation-contract shard cùng bốn authority doc. Generation `2` explicit;
`migration_extensions` optional/non-authoritative, tối đa `8` strict envelope mang SHA-256 evidence,
envelope, mỗi envelope tối đa `32` field và chỉ giữ scalar hoặc shallow bounded
scalar collection. Doctor, legacy regression, transaction, portability, canonical
catalog và deferred shard đều read-only. Contract/test churn `181/320`, focused
PASS `8/8`, official Draft 2020-12 schema/instance gate PASS, legacy Continuity
`36/36`, compile/Pyright PASS. Ruff import-order lần đầu fail, đã remediation cơ học;
clean check/format PASS. Final Review sửa overclaim “self-hashed” thành SHA-256
evidence field và nhãn planning task lịch sử. Whole diff đúng `11` claimed path/`7`
non-generated path; focused/schema/legacy/static/docs/phase/Core/lifecycle đều clean,
ba deferred hash giữ nguyên. Final Review **PASS_AFTER_REMEDIATION**. P2a2a đã
content/handoff/refresh tại `da3349a`/`6bff064`/`b6473c9`, receipt
`handoff-33089512f004989c8ba8ef41`; mọi command có watchdog và zero retry.

W6 được ngắt có chủ đích tại exact refresh `b6473c9` trước khi claim P2a2b để
contain task-ledger, governance-document và oversized-module growth. BR0–BR5 là lane
độc lập; nó không thay P2a2b semantics hoặc mở transaction/portability sớm. Audit,
sub-plan registry và resume contract nằm tại
[`w6-bloat-containment-plan.md`](evolution/aos-15/analysis/w6-bloat-containment-plan.md).

Công việc:

- Biến khái niệm Genesis thành context record hạng nhất và định nghĩa hợp đồng khôi
  phục critical record.
- Biến tham chiếu phase, plan, challenge, decision, task graph, verification và
  handoff thành durable-work record hạng nhất với authority và supersession rõ ràng.
- Bổ sung schema evolution, migration, durable reference, retention, archival,
  repair, offline export/restore, phát hiện corruption và chẩn đoán dangling reference.
- Bảo toàn source authority và supersession qua compaction summarize-and-archive;
  không bao giờ âm thầm xóa mission, decision, active work hoặc handoff.
- Bổ sung clean-clone recovery, dựng lại sau mất dữ liệu một phần và fixture mô phỏng
  migration nhiều năm.
- Trước release W6, khóa Windows reserved/case-fold/Unicode path collision,
  dependency-ordered restore và stale-lock recovery; owner dự kiến là
  `aos15-w6-release-proof`.

Exit gate:

- Fresh recovery trả về mọi critical record được contract hiện tại định nghĩa.
- Schema cũ migrate mà không mất ngữ nghĩa âm thầm.
- Memory sai project, stale, corrupt, contradictory hoặc incomplete không thể trở
  thành authority.

### AOS-16 — Suy luận tự chủ có quản trị

Mục đích: cho phép agent chọn hướng phát triển tốt hơn mà không âm thầm định nghĩa lại
sứ mệnh của chủ sở hữu hoặc vượt quá risk envelope được duyệt.

Công việc:

- Goal hierarchy, objective function, constraint, assumption, confidence và
  uncertainty.
- So sánh generator–critic, xếp hạng phương án, plan/challenge/decision receipt bền
  vững, stop rule, retry budget và escalation policy. Receipt giữ bằng chứng và phần
  lý giải đủ để review, không bao giờ giữ private chain-of-thought.
- Tách rõ constitution do chủ sở hữu kiểm soát khỏi suy luận vận hành tự chủ.

Exit gate:

- Quyết định lớn hiển thị phương án, bằng chứng, bất định và lý do loại bỏ.
- Agent có thể phản biện implementation được đề xuất mà vẫn giữ owner intent.
- Quyết định confidence thấp hoặc không thể đảo ngược phải escalate thay vì đoán.

### AOS-17 — Điều phối đa agent

Mục đích: tự động hóa phân rã task, phân công, điều phối, validation và handoff giữa
nhiều agent đồng thời.

Công việc:

- Task graph nhận biết dependency và kích thước task hữu hạn.
- Chọn role và subagent theo nhu cầu task, không theo nghi thức cố định.
- Scope lease, base commit, phát hiện overlap, budget, timeout, retry, cancellation và
  crash recovery.
- Trạng thái task graph bền vững, validator độc lập, hợp nhất bằng chứng, xử lý xung
  đột và handoff bền vững.

Exit gate:

- Agent không âm thầm làm trùng hoặc ghi đè công việc có scope chồng lấn.
- Claim được phân công phải được xác minh độc lập trước khi hoàn thành.
- Mất một agent không làm mất active task, bằng chứng, rủi ro hoặc next action.

### AOS-18 — Tự đánh giá và học có kiểm soát

Mục đích: học từ kết quả mà không tự sửa đổi Core một cách thiếu an toàn.

Công việc:

- Outcome telemetry đã redaction và review chất lượng quyết định.
- Failure taxonomy, phát hiện lỗi lặp lại, đánh giá chất lượng routing và plan, chẩn
  đoán memory không dùng hoặc gây hiểu sai, cùng improvement proposal dựa trên bằng
  chứng.
- Shadow eval và regression bổ sung trước khi behavioral change được đề xuất có thể
  đi vào release transaction.

Exit gate:

- OS giải thích được điều gì thất bại, vì sao, lỗi có lặp lại không và bằng chứng nào
  hỗ trợ cải tiến.
- Learning tạo proposal và eval có thể review, không âm thầm thay đổi policy.

### AOS-19 — Scale, resilience và portability

Mục đích: chứng minh kiến trúc chịu được tăng trưởng và lỗi thực tế.

Công việc:

- Repository lớn, hàng nghìn context record, nhiều agent đồng thời, token budget hạn
  chế và latency hữu hạn.
- Corruption một phần, stale plan, write bị gián đoạn, connector outage, thiếu tool,
  thế hệ schema cũ và degraded mode trên client không được hỗ trợ.
- Đánh giá và, nếu được owner activate, giải quyết `AOS-NLM-DEBT-001` bằng read
  contract versioned cho NotebookLM Studio artifact; không patch host package ẩn và
  không biến connector thành boot dependency.
- macOS, Linux, Windows, đóng gói tái lập được và Core vận hành offline.

Exit gate:

- Performance budget và mục tiêu failure recovery pass load/fault suite đã định nghĩa.
- GitHub, NotebookLM, MCP, UI hoặc client connector tùy chọn không thể làm hỏng Core
  boot, recovery hoặc active routing.

### AOS-20 — Control Center và cá nhân hóa

Mục đích: làm cho mission, memory, automation, decision, permission, task graph và
recovery dễ hiểu, dễ điều chỉnh mà không buộc người dùng thao tác file nội bộ thô.

Công việc:

- Bề mặt Project Genesis và mission health.
- Current phase, task graph, trạng thái agent/subagent, giải thích decision, memory
  freshness, conflict, recovery và rollback.
- Mức automation, approval/risk budget, preference do người dùng sở hữu và giải thích
  lỗi dễ tiếp cận.

Exit gate:

- UI, CLI và MCP chỉ đọc trình bày cùng một domain state.
- Personalization không thể vượt Core hard safety hoặc project ownership.
- Người không phải maintainer vẫn hiểu vì sao OS hành động và cách recovery an toàn.

### AOS-21 — Chứng minh độ trưởng thành thực tế

Mục đích: thay tự tin từ synthetic test bằng bằng chứng thực địa.

Công việc:

- Ít nhất ba project thực không liên quan ngoài disposable fixture.
- Fresh recovery qua nhiều phiên, máy hoặc tài khoản và client được hỗ trợ khi điều
  kiện bên ngoài cho phép.
- Điều phối đa agent thực, legacy migration, fault injection, long-horizon replay và
  owner usability review.
- Nếu `AOS-NLM-DEBT-001` đã được implement ở AOS-19, một fresh-session Codex run phải
  chứng minh one-call artifact read, provenance/limitation đúng và failure degradation
  an toàn trước khi claim nợ đã đóng.

Exit gate:

- Điểm dựa trên bằng chứng đạt ít nhất 9.2/10 tổng thể.
- Không dimension critical nào dưới 9.0; Project Genesis, Context Continuity và Safety
  đều đạt ít nhất 9.5.
- Không còn P0 blocker chưa giải quyết và bằng chứng consumer thực hỗ trợ điểm số.

### AOS-22 — Skill Intelligence và Assembly

Trạng thái: **Hoãn đến khi nền tảng AOS-14 đến AOS-21 pass.**

Chỉ tiếp tục discovery và assembly skill diện rộng sau khi OS có thể xác định
capability gap thực tế từ mission ổn định, context sống lâu, routing đáng tin cậy,
kết quả orchestration và bằng chứng self-evaluation. Các supply-chain gate và approval
gate hiện có vẫn hoạt động trong khi phase này bị hoãn.

## Bảng điểm trưởng thành

Độ trưởng thành gần tối đa được đánh giá bằng bằng chứng trên mười một dimension;
số lượng feature và dung lượng tài liệu tự thân không làm tăng điểm.

| Dimension | Bằng chứng bắt buộc |
| --- | --- |
| Project Genesis | Mission, input, output, outcome, success và non-goal có contract đã validation |
| Context continuity | Clean-clone recovery, migration, contamination và partial-loss test |
| Work governance | Authority roadmap, phase, plan, challenge, decision, task, verification và handoff luôn liên kết và khôi phục được |
| Decision intelligence | Phương án, bằng chứng, confidence và escalation có thể quan sát |
| Multi-agent orchestration | Decomposition, lease, independent validation và handoff hoạt động khi concurrent |
| Safety và ownership | Permission boundary, transaction rollback và project isolation được giữ vững |
| Reliability | Mục tiêu fault injection và recovery đạt yêu cầu |
| Scale và efficiency | Workload context/task lớn vẫn nằm trong budget |
| Explainability và UX | Chủ sở hữu hiểu state, decision và recovery mà không phải khảo cổ nội bộ |
| Portability | Có bằng chứng trên nhiều project, hệ điều hành và client được hỗ trợ |
| Evolvability | Nâng cấp schema/release bảo toàn ý nghĩa hiến định và dữ liệu application-owned |

## Track hoãn và song song

- **Vận hành private beta:** tiếp tục thu thập bằng chứng consumer thực mà không thay
  đổi thứ tự phase đang hoạt động.
- **Public publication:** giữ inactive tới khi chủ sở hữu chọn project license,
  public-boundary review pass và publication được duyệt rõ ràng.
- **Phát triển sản phẩm ứng dụng:** LiveTube và feature của consumer khác nằm ngoài
  chương trình Agent OS canonical trừ khi được dùng làm field fixture có scope rõ ràng.

## Mặc định cố định

- Control Center là local web, không phải extension riêng cho IDE.
- Discovery theo event và manual; không có background daemon ẩn.
- Agent tự động research và evaluation; activation vào release cần approval.
- GitHub và NotebookLM là research connector tùy chọn, không bao giờ là boot authority.
  Khi NotebookLM khả dụng, agent ưu tiên direct MCP research trên notebook/corpus hiện
  có và không bulk-download hoặc dựng lại corpus theo thói quen.
- Không tự động install, commit, push, publish hoặc thực thi upstream script.
- Candidate `project-local` luôn thuộc consumer và không bao giờ được activate vào
  canonical distributable portfolio.
