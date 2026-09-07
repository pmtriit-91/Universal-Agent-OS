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

Trạng thái phase: **HANDED_OFF — W1–W6 VERIFIED; P3c
`PASS_AFTER_REMEDIATION`**. Verified release `aos15-v9.1.0-canonical` dùng content
`2ce2084` và manifest `38a2679`; terminal receipt P3c
`handoff-37f6c7033294fc0a38972d41`, handoff commit `877382b`, refresh `3826859`.

Mục đích: bảo toàn đúng tri thức dự án qua nhiều agent, máy, thế hệ schema và thời
gian dài không hoạt động mà không cần raw conversation. State sai project, stale,
corrupt, contradictory hoặc incomplete không được trở thành authority.

Dependency:

- mở sau verified release AOS-14;
- W1–W5 đã verified, W5 Continuity seal tại `e9c386b`;
- W6 safety gates phải đóng trước recovery proofs;
- multi-generation phải đóng trước partial-loss, và partial-loss trước clean-clone;
- AOS-16 đủ điều kiện dependency sau AOS-15 release/handoff và Cumulative Phase
  Review Gate hợp lệ; phase mới vẫn cần claim riêng theo governance.

Phase authority và điều hướng:

- [phase charter](evolution/aos-15/phase-charter.md);
- [W6 parent registry/current boot card](evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md);
- [BR bloat-containment lane và resume contract](evolution/aos-15/analysis/w6-bloat-containment-plan.md);
- [cumulative review authority](evolution/aos-15/analysis/cumulative-roadmap-code-review.md).

Công việc:

- định nghĩa versioned critical set và durable reference envelope cho Genesis,
  roadmap, phase, task, verification và handoff mà không copy canonical payload;
- phát hiện completeness, corruption, dangling reference, wrong-project và
  content-hash drift trước khi trả authority;
- hỗ trợ reviewed schema migration, continuation/rebase, backup, rollback, repair,
  retention, archive và offline export/restore;
- bảo toàn source authority và supersession qua compaction; không âm thầm xóa
  mission, decision, active work hoặc handoff;
- chứng minh sáu W6 gate: portable Windows path, dependency-ordered restore,
  stale-lock recovery, multi-generation, partial-loss và clean-clone.

Cả sáu W6 gate, BR remediation, NAV containment, local/hosted verification, P3c
cumulative review và durable handoff đã hoàn tất. Trạng thái task, decomposition,
commit và receipt chi tiết thuộc W6 registry, Context Memory và current status,
không thuộc roadmap.

Exit gate:

- Fresh recovery trả về mọi critical record được contract hiện tại định nghĩa.
- Schema cũ migrate mà không mất ngữ nghĩa âm thầm.
- Memory sai project, stale, corrupt, contradictory hoặc incomplete không thể trở
  thành authority.
- Multi-generation, partial-loss và clean-clone proof đều pass trên exact frozen
  source trước release.
- Cumulative Phase Review Gate trả `PASS` hoặc `PASS_AFTER_REMEDIATION`, AOS-15
  handoff hoàn chỉnh trước khi mở AOS-16.

Final Review BR4d: **PASS_AFTER_REMEDIATION** — phase order, purpose, dependency và
exit gate được bảo toàn; execution diary và task-level receipt đã được trả về đúng
authority, các phase ngoài AOS-15 không thay đổi.

### AOS-16 — Suy luận tự chủ có quản trị

Trạng thái: **HANDED_OFF — W1–W6 VERIFIED; current Cumulative Phase Review Gate và
terminal Final Review đều `PASS`; verified release `aos16-v9.1.0-canonical` bind
content `340b634` bằng manifest `0637f53`. AOS-17 chưa mở.**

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

Terminal summary và claim limits:
[`evolution/aos-16/handoff.md`](evolution/aos-16/handoff.md).

### AOS-17 — Điều phối đa agent

Trạng thái: **AOS-17 ACCEPTED — LOCAL-VERIFIED BASELINE**
Team Lead decision `TL-AOS17-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-04` bind exact
accepted HEAD `69117848c23574654c82fbc1df628cdac140aec3`, accept W6 final phase-exit và
close confirmed các finding/root được liệt kê trong decision. Bounded graph
`S0 → P1 → G1 → H1` đã hoàn tất package/update/application-state `13/13`, cumulative
phase-exit `PASS_AFTER_REMEDIATION` và terminal handoff. Canonical verified release
vẫn `false`; hosted/actual cross-platform/multi-environment proof thuộc project Owner → AOS21 evidence/maturity gate; verified release/publication thuộc current release-policy transaction sau matching evidence. Trạng thái
phase kế tiếp nằm tại [AOS-18 charter](evolution/aos-18/phase-charter.md). Authority:
[`team-lead-final-acceptance.md`](evolution/aos-17/decisions/team-lead-final-acceptance.md).
Plan:
[`aos17-w6-final-lvb-closeout-plan.md`](evolution/aos-17/analysis/aos17-w6-final-lvb-closeout-plan.md).
Team Lead final R2.2 adjudication tại exact start HEAD `681ceb53` giữ các root R2/R2.1
đã đóng và mở hai independent root: per-record certificate lineage 4096 chặn
terminalization, cùng per-kind live inventory 256 có thể tự ghi record 257 rồi làm
canonical read fail. Codex đã reproduce và remediate cả hai; finite authority nằm tại
[`aos17-r2-2-capacity-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-2-capacity-closeout-plan.md).
R2.1 finite graph
`G0 → D1 → D2 → T1 → T2 → I1 → V1 → R1 → H1` đã hoàn tất bounded
implementation, local evidence, cumulative gate `PASS_AFTER_REMEDIATION` và terminal
alignment. Durable service-issued membership sống qua disposable runtime loss;
record + certificate dùng crash-consistent protocol; progress-bearing mutation bind
exact canonical Context snapshot tại visibility. Kế hoạch authority:
[`aos17-r2-1-remediation-plan.md`](evolution/aos-17/analysis/aos17-r2-1-remediation-plan.md).
Hosted proof remains deferred to the Owner-owned AOS21 evidence/maturity gate; hosted dispatch count R2.1 là `0`.
Không có Local-Verified Baseline acceptance, canonical verified release, phase
acceptance hoặc AOS-18 authority. Terminal artifact hiện hành:
[`handoff.md`](evolution/aos-17/handoff.md).

Historical R2.2 đã thực thi Root A certificate reserve, Root B bounded live/history, fresh V1,
cumulative R1 `PASS_AFTER_REMEDIATION` và H1 alignment. V1 đạt mandatory matrix
`56/56`, full orchestration `678/678` trên `50/50` driver, behavioral `67/67`,
portability `83/83` trên `11/11` shard và package/update/fresh-service `13/13`.
R1 fresh falsification đạt `348/348` trên `26/26` driver, attempt một, zero automatic
retry và zero timeout; reviewer relation là `correlated-self-review`, không phải
independent acceptance. Hosted dispatch count R2.2 là `0`; không mở AOS-18.

Team Lead R2.3 authority tại exact start HEAD `a0167adf` mở đúng một bounded
Root-B successor closeout, không đổi purpose/dependency/exit gate AOS-17. Ba sub-root
là durable convergence sau runtime loss, failed/cancelled attempt closure bằng
successor-or-handoff và graph candidate/current/capacity/legacy repair. Numeric graph
`generation` không còn là currentness/winner authority; historical R2.1 `>257` và
current pre-R2.3 graph overgrowth phải có finite strictly-decreasing repair. Finite
authority:
[`aos17-r2-3-root-b-successor-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-3-root-b-successor-closeout-plan.md).
S0–GL5 và V1 đã bounded handoff. V1 đạt local orchestration `814/814` trên
`60/60` driver; current cumulative R1 đạt fresh `419/419` trên `34/34` driver,
zero retry/timeout, `PASS_AFTER_REMEDIATION` và không có `NEW_ROOT`. H1 đã align
current status, roadmap, phase charter, evidence registry, terminal handoff và
Context projection tới exact ceiling do packet đặt. AOS-18 vẫn unopened; Team Lead
post-R2.3 audit là acceptance authority kế tiếp. Đây không phải AOS-17 COMPLETE,
accepted Local-Verified Baseline, verified release hoặc hosted/three-OS proof.

Team Lead R2.4 authority tại exact start HEAD `d4d652a0` giữ nguyên purpose,
dependency và exit gate AOS-17, đồng thời mở finite Root-B graph
`S0 → I1 → G1A → G1B → B1 → L1 → R1 → V1 → C1 → H1`. R2.4 chỉ xử lý bootstrap
durable non-authoritative precommit, repair terminal commit recovery, monotonic older
lease cleanup, plural identity, exact-256 count-neutral bootstrap và durable replay
truth; F02 handoff contract không đổi. Authority:
[`aos17-r2-4-root-b-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-4-root-b-closeout-plan.md).
S0–R1 cùng mechanical splits I1A/G1A1/G1A2/I1B đã bounded handoff. V1B đạt fresh
full orchestration `857/857` trên `67/67` driver, focused R2.4 `176/176`, Root A
`32/32` cùng cross-version `4/4`, behavioral `67/67`, portability `83/83` trên
`11/11` shard và package/update/application-state `13/13`; hosted dispatch,
automatic retry và timeout đều `0`. C1 fresh correlated review đạt `438/438` trên
`36/36` driver, verdict `PASS_AFTER_REMEDIATION`, `NEW_ROOT=false` và chỉ authorize
H1 terminal alignment. AOS-18 vẫn unopened; Team Lead post-R2.4 audit là acceptance
authority kế tiếp. Đây không phải AOS-17 COMPLETE, accepted Local-Verified Baseline,
verified release hoặc hosted/three-OS proof.

Team Lead R2.5 authority tại exact start HEAD `c7d34ed3` giữ nguyên purpose,
dependency và exit gate AOS-17, nhưng xác nhận F04 `OPEN_CONFIRMED`, F05
`REOPENED_DEPENDENT` cùng same-ID certificate consequence ở mức HIGH blocker. Finite
graph `S0 → C1 → T1 → S1 → B1 → V1 → V2 → C2 → H1` tách tolerant classification
khỏi exact mutation admission, chặn noncanonical state-shaped target tại transaction
plan/apply, align service/recovery/certificate boundary và trả explicit conflict cho
unexpected child tại exact-256. Authority:
[`aos17-r2-5-canonical-target-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-5-canonical-target-closeout-plan.md).
S0–C2 cùng mechanical Capacity splits đã có bounded checkpoint, Final Review và
durable handoff. V2 đạt O1–O16 `16/16` trên `95/95` case, full orchestration
`936/936` trên `72/72` driver, behavioral `67/67`, portability `83/83` trên `11/11`
shard và package/update/application-state `13/13`. C2 fresh correlated falsification
đạt `113/113` trên `7/7` driver, verdict `PASS_AFTER_REMEDIATION`,
`NEW_ROOT=false`, chỉ authorize H1. F04/F05 được remediate trong declared envelope;
same-ID certificate consequence bị ngăn cho mutation mới. Tolerant classifier giữ
nguyên, recovery fail closed và preserve bytes; không recursive storage work,
automatic legacy handling, hosted dispatch, AOS-17 completion hoặc AOS-18 authority.

Team Lead R2.6 authority tại exact start HEAD `44d069a5` không accept R2.5, reopen
F04 như HIGH acceptance blocker và giữ F05 `REMEDIATED_PENDING_FINAL`; các root còn
lại đóng subject to regression. Residual defect là matching malformed record ID có
thể vượt strict path-only admission. R2.6 thêm schema-derived kind-aware identifier
validation vào shared strict mutation contract trước runtime residue hoặc durable
mutation, đồng thời giữ tolerant historical classifier, generic JSON compatibility,
recovery preservation, F05 và Root A semantics. Finite graph đúng tám node
`S0 → C1 → T1 → S1 → V1 → V2 → C2 → H1` nằm tại
[`aos17-r2-6-canonical-identifier-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-6-canonical-identifier-closeout-plan.md).
S0–C2 cùng mechanical T1 splits đã có bounded checkpoint, Final Review và durable
handoff. V1 đạt O1–O16 `16/16`, `226/226` underlying case trên `18/18` driver. V2
đạt full orchestration `980/980` trên `74/74` driver, behavioral `67/67`, portability
`83/83` trên `11/11` shard và package/update/application-state `13/13`. C2 fresh
correlated falsification đạt `175/175` trên `11/11` driver, verdict
`PASS_AFTER_REMEDIATION`, `NEW_ROOT=false` và chỉ authorize H1 terminal alignment.
F04 cùng dependent certificate-lineage consequence và F05 được remediate trong
declared local envelope; closed roots và Root A giữ regression floor. Hosted
dispatch, automatic retry và Codex push đều `0`; Owner publication được ghi riêng.
`TL-GOV-01` và `STARTUP-OPT-01` là separate future concerns ngoài R2.6 authority.
Team Lead post-R2.6 audit giữ acceptance authority; không có AOS-17 accepted/
complete, accepted LVB, verified release, hosted proof hoặc AOS-18 authority.

Team Lead R2.7 authority tại exact start HEAD `792da167` không accept R2.6 và reopen
F04 như HIGH blocker: canonical singular target còn cho phép required bound ID
absent/null đi qua raw mutation preflight; recovery path-only decision có thể
delete/restore malformed singular bytes. R2.7 giữ schema-derived identifier authority,
tách strict admission khỏi tolerant classification, và chỉ thêm document-aware
identity check tại recovery decision boundary. Finite graph
`S0 → I1 → R1 → V1 → V2 → C1 → H1` nằm tại
[`aos17-r2-7-singular-identity-recovery-closeout-plan.md`](evolution/aos-17/analysis/aos17-r2-7-singular-identity-recovery-closeout-plan.md).
F05 không reopen; F01A/F01B/F03/F06/F02 và Root A giữ regression floor; `NEW_ROOT=NO`.
Finite graph đã hoàn tất. V1 đạt `18/18` oracle và `128/128` case; V2 đạt effective
direct orchestration `1005/1005` trên `76/76` driver, behavioral `67/67`, portability
`83/83` trên `11/11` shard và package/update/application-state `13/13`. C1 fresh
correlated falsification đạt `235/235` trên `15/15` driver, verdict
`PASS_AFTER_REMEDIATION`, `NEW_ROOT=false`, và chỉ authorize H1 alignment. F04 cùng
dependent recovery adjacency là `REMEDIATED_IN_DECLARED_ENVELOPE`; F05 và closed
roots được preserve. Team Lead post-R2.7 audit giữ acceptance authority. Không claim
AOS-17 complete, accepted LVB, verified release, hosted proof hoặc AOS-18 authority;
Codex push và hosted dispatch đều `0`.

R2.1 V1 đạt full orchestration `473/473`, behavioral `67/67` và portability
`83/83` trên `11/11` shard; R1 fresh falsification `137/137` trả
`PASS_AFTER_REMEDIATION` với reviewer relation `correlated-self-review`. R1 local
source composition cũ tại `97fec23` đạt `294/294` trên `18/18` driver; record
[`aos17-r1-remediation-verification.json`](evolution/aos-17/evidence/aos17-r1-remediation-verification.json)
chỉ là input cho E2 cumulative review, không tự phục hồi completion/release authority.

Mục đích: điều phối an toàn nhiều bounded work attempt trên cùng canonical project
truth để giảm manual micro-orchestration; scope/authority phải rõ ràng và conflict,
stale hoặc invalid state phải fail closed thay vì âm thầm trở thành authority. Task
authority, owner sovereignty, project isolation và evidence-based completion vẫn là
invariant.

Công việc:

- Dependency graph hữu hạn là projection trên canonical task ledger; không tạo task
  database thứ hai.
- Deterministic readiness và bounded assignment recommendation dựa trên dependency,
  capability registry, declared capacity và witnessed host availability. Core không
  tự chọn model/host hoặc tự cấp quyền spawn.
- Versioned scope lease, base commit, overlap detection, budget, timeout, heartbeat,
  cancellation, explicit retry attempt và crash recovery. Blind replay bị cấm.
- Durable orchestration state, evidence merge có provenance, validator
  correlation/oracle disclosure, conflict fail-closed, explicit resolution plan và
  durable handoff. Automatic semantic merge ngoài scope.
- Host-neutral service là authority; CLI, MCP và client/agent spawning chỉ là adapter
  được witness riêng, không phải boot hoặc constitution authority.

Exit gate:

- Hai attempt có scope/base/lease xung đột không thể cùng được admit hoặc ghi đè âm
  thầm; resolution luôn có reason và durable evidence.
- Assigned claim chỉ hoàn thành khi acceptance oracle, evidence provenance và
  validator-separation disclosure hợp lệ; correlated validation không được gọi là
  independent.
- Mất một agent hoặc interruption không làm mất active task, lease state, attempt,
  evidence, rủi ro hoặc next action; recovery deterministic trong declared envelope.
- Core package giữ project-agnostic và bảo toàn application-owned orchestration data;
  Cumulative Phase Review Gate, Local-Verified Baseline package checkpoint và
  terminal handoff đều hoàn tất. Hosted/canonical verified release có thể defer chỉ
  với owner, phase đích và finite acceptance; baseline không được gọi là release.

Charter và finite decomposition:
[`evolution/aos-17/phase-charter.md`](evolution/aos-17/phase-charter.md).

### AOS-18 — Tự đánh giá và học có kiểm soát

Mục đích: học từ kết quả mà không tự sửa đổi Core một cách thiếu an toàn.

Trạng thái: **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE** theo
[Team Lead final acceptance](evolution/aos-18/decisions/team-lead-final-acceptance.md)
`TL-AOS18-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-06`, accepted HEAD `f5de9256`.
S0–V1 và cumulative `PASS_AFTER_REMEDIATION` đã được chấp nhận; D0 derive-on-demand,
zero new persistent analytical state. Architecture **FROZEN** theo
`TL-AOS18-PAR-02-CANONICAL-ARCHITECTURE-FREEZE-2026-09-05` giữ nguyên.
[Charter](evolution/aos-18/phase-charter.md), [handoff](evolution/aos-18/handoff.md).
ROUTER-SEM-01 là NONBLOCKING governed proposal, không behavioral correction authority.
AOS19 opening thuộc V2 packet/charter ở phase kế tiếp; acceptance AOS18
không hosted/cross-platform/verified release hoặc real-world improvement claim.

**PHASE ESSENCE:** Agent OS suy ra analytical claim hữu hạn, có thể review từ
canonical execution evidence về outcome, pattern lặp lại và chất lượng
routing/plan/memory; uncertainty được bảo toàn và learning luôn non-authoritative.

**HUMAN OUTCOME:** Owner hiểu điều đã quan sát, điều lặp lại, evidence ủng hộ hoặc
phản bác improvement hypothesis, cùng điều còn `UNKNOWN` hoặc `NOT IDENTIFIABLE`
trước khi quyết định có cho behavioral change đi tiếp hay không.

**AGENT OUTCOME:** Agent có thể evaluation canonical evidence theo nhu cầu, tham chiếu
typed canonical subject, tách các chiều outcome, giữ confounder/uncertainty, dùng
frozen deterministic corpus khi phù hợp, chỉ lưu sparse irreducible analytical fact
khi đã được biện minh và đưa improvement input vào governed decision hiện có. Agent
không được biến evaluation thành acceptance, proposal thành decision, score thành
routing policy, shadow pass thành release, hoặc âm thầm đổi Core, policy, risk ceiling
hay phase authority.

Hai architecture root của AOS-18 là:

- `AOS18-PAR-ROOT-01 — EPISTEMIC SEMANTICS & CLAIM CEILING`: định nghĩa nghĩa của
  observation/claim, comparability, mức causal claim hợp lệ và lúc bắt buộc trả
  `UNKNOWN` trước khi learning conclusion trở thành durable.
- `AOS18-PAR-ROOT-02 — LEARNING NON-AUTHORITY & FAILURE ISOLATION`: learning,
  evaluation và proposal state phải structurally non-authoritative; failure hoặc
  corruption của chúng không được làm hỏng ordinary Agent OS continuity. `NEW_ROOT=YES`
  chỉ áp dụng cho AOS-18 pre-activation architecture review và không reopen AOS-17.

Epistemic contract:

- Không dùng một scalar generic success/failure learning label. Factual terminal
  disposition có thể tồn tại, nhưng evaluation phải tách `execution`, `task
  completion`, `acceptance`, `safety/governance` và `owner outcome`; mỗi chiều có thể
  độc lập là known, unknown hoặc not applicable.
- Analytical claim tham chiếu typed canonical subjects như `task`, `attempt`,
  `validation`, `mutation`, `handoff`, `incident`, `phase`, `eval_case`; một task
  không mặc nhiên bằng một analytical episode và AOS-18 không tạo subject authority
  trùng lặp.
- Observation không chứng minh cause. Evaluation phân biệt factual observation/oracle
  result, association/pattern, hypothesis, competing explanation, discriminating
  evidence và causal identification chỉ khi thực sự được biện minh. `UNKNOWN` hoặc
  `NOT IDENTIFIABLE` là evaluation result hợp lệ.
- Phân biệt `REPEATED_OBSERVATION`, `RECURRING_PATTERN` và
  `RECURRENCE_RATE_OR_PREVALENCE`. Pattern cần comparability, dedup, version và
  confounder discipline; rate/prevalence cần denominator/exposure, nếu thiếu thì kết
  quả là `UNKNOWN`. Chưa hardcode ngưỡng N.
- Giữ riêng deterministic oracle result, producer/evaluator profile relation,
  evaluator ancestry/correlation, human review và causal confidence. Chỉ dùng
  `INDEPENDENT` khi evaluation-specific independence envelope đã khai báo được thỏa;
  nếu không thì `UNKNOWN` hoặc `CORRELATION_NOT_ESTABLISHED`. Không sửa lại thuật ngữ
  AOS-17 trong lịch sử.

Durability mặc định là derive evaluation on demand từ canonical evidence hiện có,
không tạo universal per-task Observation Record. Mỗi candidate fact phải được phân
loại `DERIVABLE_LATER`, `MUST_CAPTURE_CONTEMPORANEOUSLY_IF_CLAIM_DEPENDS_ON_IT`,
`MAY_REMAIN_UNKNOWN` hoặc `UNNECESSARY`. Sparse durable annotation chỉ hợp lệ khi fact
không thể derive, durable claim phụ thuộc vật chất vào nó, fact không thể an toàn giữ
unknown và privacy cost đã được biện minh. Quyết định physical durable analytical
state vẫn bị chặn ở architecture decision gate; contract này chưa cấp quyền tạo schema
hoặc storage.

Authority topology bắt buộc:

```text
existing canonical authority
  -> read-only/on-demand AOS18 evaluation
  -> optional sparse analytical evidence khi đã biện minh
  -> existing governed plan/challenge/decision
  -> existing task/mutation/release authority
```

`evaluation != acceptance`; `proposal != decision`; `score != routing policy`;
`finding != task authority`; `shadow pass != release`. Không có learning-specific
approval authority hoặc direct learning-to-policy mutation path.

Learning fail closed cho learning claim nhưng không trở thành dependency của ordinary
continuity. Missing, corrupt hoặc stale analytical state có thể vô hiệu hoặc hạ claim,
nhưng tự nó không được block boot, normal task continuation, mutation authority,
orchestration recovery, rollback hoặc release rollback; learning index không phải boot
authority.

Privacy dùng nguyên tắc **MINIMIZE BEFORE COLLECTION**. Durable allowlist ưu tiên
opaque canonical ID, evidence/source hash hiện có, bounded reason code,
workflow/capability ID, version/config identity có liên quan, coarse outcome dimension,
claim/hypothesis status và chỉ confounder metadata liên quan hypothesis. Mặc định cấm
raw conversation, raw prompt, private chain-of-thought/scratchpad, credential/secret,
dữ liệu private không cần thiết, task title, arbitrary literal project path, free-form
error dump, account/session ID và broad future-proof telemetry. Feature combination
cũng phải privacy review; `UNKNOWN` tốt hơn thu thập dữ liệu riêng tư không được biện
minh.

Model, host và session chỉ là execution-context confounder, không phải task identity
hay authority. Exact model/version chỉ được giữ khi đã có hợp lệ, liên quan vật chất
và privacy-safe; model family hoặc unknown đều hợp lệ. Không tạo account census,
session identity infrastructure hoặc host-instance tracking.

Shadow/counterfactual ưu tiên frozen synthetic/adversarial corpus với exact legitimate
input và expected behavior. Historical exact replay chỉ hợp lệ nếu original input đã
tồn tại dưới durable authority; không reconstruct “same prompt” từ task title, handoff,
memory hay inferred intent, và không thêm prompt logging để replay. Counterfactual route
selection không chứng minh counterfactual task outcome.

`ROUTER-SEM-01` được giữ làm AOS-18 evaluation seed: source-proven semantic mismatch,
có synthetic wrong-selection evidence, field impact `UNKNOWN / NOT VERIFIED`, không
phải pre-AOS18 remediation blocker. Resolver không được dùng làm ground-truth oracle
của chính nó; contract này không sửa resolver.

Charter project sequence hữu hạn sau; opening không thực thi node hoặc tự claim task:

```text
S0 Authority Reuse Map
-> S1 Epistemic Contract
-> S2 Irreducible Field + Privacy Proof
-> D0 Architecture / Durability Decision Gate
-> I1 Smallest falsifiable ROUTER-SEM-01 read-only evaluator over frozen corpus
-> I2 Routing/plan/memory diagnosis after observability contract holds
-> G1 Proposal into existing governed decision path
-> G2 Privacy / recovery / learning-failure isolation
-> V1 Shadow/regression + Cumulative Phase Review
```

Không có durable learning schema hoặc engine trước `D0`. Scale/load/large-dataset proof
vẫn thuộc AOS-19 trừ khi có dependency evidence mới.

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

Trạng thái **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**, theo Team Lead packet `TL-AOS19-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-07`; frozen authority `TL-AOS19-V2-FULL-GOAL-EXECUTION-2026-09-06`.
[Charter](evolution/aos-19/phase-charter.md) materialize V2 bounded technical autonomy.

**PHASE ESSENCE:** Preserve useful progress and canonical owner work under declared
 growth/contention, and recover correctly under declared faults/environments,
 with bounded cost and claim-matched evidence.
**HUMAN OUTCOME:** Owner tiếp tục công việc hợp lệ, biết trạng thái đã bảo toàn và phục hồi
mà không âm thầm mất/lặp/bỏ sót công việc. **AGENT OUTCOME:** Bounded orientation/continuation,
useful progress và recovery đúng acknowledged/partial/replayed state trong declared envelope.

Hai roots: `AOS19-PAR-ROOT-01` BOUNDED CONTINUITY UNDER GROWTH AND CONTENTION;
`AOS19-PAR-ROOT-02` RECOVERABLE EXECUTION ACROSS DECLARED ENVIRONMENTS.
Growth/history/fan-out, cold/warm, cost/capacity/liveness/fairness thuộc Root 01;
durability/replay/fault/portability/degraded/optional connector/evidence thuộc Root 02.
Cross-root load × fault bắt buộc; safe-but-no-progress và silent loss đều FAIL.
Repository-local/Git-backed/same-host; không Root C, distributed scope hoặc analytical store mới.

Execution: O0 → E0 → B0 → F0 → evidence-driven R0 → V0. NotebookLM debt evaluation REQUIRED,
implementation CONDITIONAL; không connector phase-wide dependency, field maturity thuộc AOS21.
Exit: measured workload/budget và useful-progress oracle PASS; acknowledged work preserved,
partial/replay reconciled, roots và compound suite PASS; environment evidence match claims,
package/recovery/cumulative review và owned deferrals/handoff. Hosted không gate local-only
claims; verified release theo policy. V0 evidence tại `docs/evolution/aos-19/evidence/v0-verification.json`; Team Lead đã chấp nhận local baseline, technical blockers `0`, `NEW_ROOT=NO`; AOS20 UNOPENED tại snapshot acceptance này; opening V2 hiện hành được ghi ở phase kế tiếp.

### AOS-20 — Control Center và cá nhân hóa

Trạng thái **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**, theo
[Team Lead final decision](evolution/aos-20/decisions/team-lead-final-acceptance.md),
`TL-AOS20-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-07`, baseline `1d30579f`.
[Charter](evolution/aos-20/phase-charter.md) giữ frozen architecture;
O0 → V0, hai roots, XR-01 và local J1–J4 accepted; cumulative
[PASS_AFTER_REMEDIATION](evolution/aos-20/analysis/v0-cumulative-review.md),
blockers0/unowned material0/NEW_ROOT=NO. [Claim matrix](evolution/aos-20/analysis/v0-claim-matrix.md)
và [handoff](evolution/aos-20/handoff.md) giữ support/claim limits: bounded local security,
correlated Chrome localhost fixtures; không actual-user/field/hosted/cross-platform/
release/publication claim. PROCESS-01 nonblocking historical deviation,
NOT RETROACTIVELY COMPLIANT. AOS21 UNOPENED. Next canonical action:
**AOS21 Codex-first pre-activation admission / architecture audit**.

**PHASE ESSENCE:** Enable the Owner to understand authoritative project state and
operational consequences faithfully, then exercise supported controls whose effects
remain exactly bound to the reviewed intent through existing governed authorities.
**HUMAN OUTCOME:** Owner hiểu state/consequence và dùng control hợp lệ mà không sửa raw
internal files. **AGENT OUTCOME:** Faithful presentation và service-bound mutation.

`AOS20-PAR-ROOT-01` FAITHFUL UNDERSTANDING sở hữu identity, authority/freshness/coherence,
provenance, explanation temporality, status/UNKNOWN và minimized/redacted presentation.
`AOS20-PAR-ROOT-02` FAITHFUL CONTROL sở hữu intent/project/domain, confirmation/currentness,
personalization, recovery-control và supported adapter equivalence.
`AOS20-XR-01`: PROJECT + DOMAIN + PLAN/VERSION + REVIEWED EFFECT không được đổi dưới
approval cũ; view có zero mutation authority. Không Root C/store thứ hai.

O0 → A0 → C0 → F0 → R0 → V0; J1 Orient, J2 Understand action/block, J3 Adjust, J4 Recover.
Exit cần local matched evidence cho hai roots, XR-01, journeys, privacy, stale/mixed/
UNKNOWN, recovery và semantic equivalence cho supported operations. Không feature-count
parity, không fixture-as-real-user claim. AOS21 giữ actual comprehension/fresh-session/
field maturity, hiện UNOPENED. Team Lead giữ AOS20 canonical acceptance.
AOS18 D0 và AOS19 recovery boundaries giữ nguyên; reuse Control Center/services hiện hữu.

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
