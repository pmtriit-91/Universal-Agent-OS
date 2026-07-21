# Nợ kỹ thuật: đọc trọn vẹn NotebookLM Studio artifact qua một MCP contract

ID: `AOS-NLM-DEBT-001`  
Trạng thái: `DEFERRED`  
Mức độ: `MATERIAL_FOLLOW_UP`, không phải blocker của AOS-14  
Authority: record nợ kỹ thuật canonical; roadmap và Context Memory chỉ liên kết hoặc
chiếu lại record này  
Phát hiện: 2026-07-21  
Thời điểm đánh giá lại: AOS-19; bằng chứng thực địa thuộc AOS-21

## Vấn đề

NotebookLM MCP 0.9.0 chưa có một read contract hợp nhất tương đương
`artifact_get_content`. Một agent muốn đọc chính xác Studio artifact hiện phải tự
điều phối nhiều bề mặt:

1. `studio_status(include_details=True)` để lấy metadata, prompt khi có và
   `source_ids`;
2. `download_artifact` để lấy exact content của data table, mind map, report hoặc
   artifact khác khi status không trả nội dung;
3. parser cục bộ theo từng định dạng;
4. `notebook_get` hoặc source inventory để resolve provenance;
5. browser fallback khi UI giữ citation mapping hoặc trạng thái tương tác mà MCP
   không biểu diễn.

Chuỗi này làm tăng tool round-trip, context switching, temporary-file handling và
khả năng agent nhầm semantic query mới với exact artifact đã được NotebookLM tạo.
Nó cũng khiến prompt, content, source scope, citation mapping, hash và limitation
không xuất hiện trong cùng một response có contract rõ ràng.

Đây là thiếu hụt ở lớp tích hợp, không phải bằng chứng rằng NotebookLM không lưu nội
dung artifact. Source cài đặt 0.9.0 đã cho thấy các mảnh dữ liệu tồn tại rời rạc:
`studio_status` có thể trả `custom_instructions`, `source_ids` và `report_content`;
`download_artifact` hỗ trợ exact retrieval cho các loại artifact; query response có
citation/source evidence riêng. Thiếu hụt là chưa có một operation hợp nhất, parse và
gắn provenance cho agent.

## Tác động người dùng và mission

Primary user là người sở hữu dự án dùng Codex qua nhiều phiên để nghiên cứu và phát
triển Agent OS. Tác động hiện tại:

- agent phải chạy nhiều thao tác cho cùng một ý định đọc;
- browser có thể bị dùng nhiều hơn mức cần thiết;
- exact content và semantic synthesis dễ bị trộn;
- phiên mới khó tiếp tục trực tiếp từ report/data table/mind map đã giao NotebookLM
  tạo;
- citation token có thể còn trong file nhưng mất ánh xạ tới source title/ID;
- bằng chứng completeness khó review nếu không giữ retrieval method và content hash.

Nếu không xử lý, NotebookLM vẫn dùng được như research runtime nhưng chưa đạt trải
nghiệm một-call, source-grounded artifact reading mà Agent OS hướng tới.

## Outcome mong muốn

Cung cấp một operation read-oriented ở cấp MCP hoặc companion adapter, tên contract
tạm thời là:

```text
artifact_get_content(
  notebook_id,
  artifact_id,
  include_content,
  include_prompt,
  include_source_map,
  parse_mode
)
```

Một lần gọi từ agent phải trả được, khi upstream evidence cho phép:

- identity, type, title, status và timestamp của artifact;
- exact content hoặc cấu trúc đã parse cùng format và SHA-256;
- generation prompt/custom instructions;
- source IDs và source metadata đã resolve;
- citation mapping với trạng thái `verified`, `partial`, `unavailable` hoặc
  `inferred`;
- retrieval method, temporary-file disposition và limitation;
- phân biệt rõ `exact_artifact` với một synthesis mới từ `notebook_query`.

Operation có thể thực hiện nhiều upstream call nội bộ. Yêu cầu “một lần gọi” áp dụng
cho interface mà agent sử dụng, không buộc Google phải cung cấp một RPC duy nhất.

## Phạm vi giải quyết đề xuất

V1 ưu tiên artifact có thể đọc và parse xác định:

- `report` → Markdown;
- `data_table` → CSV và rows/columns có cấu trúc;
- `mind_map` → JSON tree;
- `quiz` và `flashcards` → JSON/Markdown/HTML có cấu trúc.

V2 chỉ mở sau khi định nghĩa đúng semantic của việc “đọc trọn vẹn”:

- slide deck cần PDF/PPTX extraction và render verification;
- infographic cần image/vision hoặc OCR nhưng không được gọi OCR là exact source;
- audio/video cần media retrieval và transcript provenance; transcript không tự
  đồng nhất với exact audiovisual artifact.

## Non-goal và invariant

- Không biến NotebookLM hoặc Studio artifact thành project/runtime authority.
- Không bulk-download toàn notebook hoặc corpus.
- Không lưu credential, cookie, raw conversation hoặc temporary artifact vào Git.
- Không đoán citation mapping chỉ từ thứ tự `[1]`, `[2]` và `source_ids`.
- Không patch trực tiếp package trong `site-packages`; upgrade sẽ ghi đè và phá khả
  năng review/reproduce.
- Không làm NotebookLM thành boot, binding hoặc completion dependency.
- Không chen implementation này trước AOS-14 hoặc thay đổi thứ tự AOS-14 → AOS-22.

## Hướng kiến trúc ưu tiên

Ưu tiên một companion MCP adapter hoặc một thay đổi upstream được pin, thay vì fork
ẩn trên máy người dùng. Adapter hợp nhất status, targeted retrieval, parsing, source
resolution, hashing và limitation reporting; file trung gian phải nằm trong temporary
directory, được xóa sau khi parse trừ khi user yêu cầu deliverable/retention.

Sau khi contract và fixture ổn định, đánh giá đóng góp upstream để giảm maintenance
fork. Release Agent OS chỉ nhận integration đã có provenance, license, pin, rollback
và cross-platform verification phù hợp.

## Challenge finding

| Nhóm | Phân loại | Finding và mitigation bắt buộc |
| --- | --- | --- |
| Product | Follow-up | Nhu cầu thật và giảm thao tác rõ; tránh mở rộng sang artifact creation hoặc publishing. |
| UX | Material risk | “Một call” có thể che giấu partial result; response phải công khai retrieval method và limitation. |
| Architecture | Material risk | Coupling với unofficial RPC/format; dùng adapter có parser tách biệt, version pin và contract test. |
| Scale | Follow-up | Artifact lớn có thể vượt MCP/context budget; cần metadata-first, truncation/chunk contract và content handle an toàn. |
| Operations | Material risk | RPC rotation, expired auth và partial download phải fail rõ, dọn temp file và không làm Core degraded. |
| Cost | Follow-up | Targeted retrieval/parse cục bộ là chấp nhận được; không tự động sweep artifact. |
| Compliance | Material risk | Không log cookie/token/raw private artifact; retention chỉ theo user intent. |
| Black swan | Material risk | Citation map không có hoặc format đổi; trả `unavailable/partial`, không fabricate mapping. |

Không có blocker constitution cho hướng giải quyết. Material risk phải được đóng bằng
design contract và acceptance fixture trước implementation/release.

## Acceptance gate để đóng nợ

Nợ chỉ được chuyển sang `RESOLVED` khi có bằng chứng cho tất cả điều kiện sau:

1. Một MCP call ở phía agent trả content, prompt, source scope, provenance và
   limitation theo schema versioned.
2. Exact artifact và semantic re-query được phân biệt bằng field máy đọc được.
3. Contract test pass cho report, data table, mind map, quiz và flashcards; unsupported
   modality fail rõ hoặc trả limitation, không giả vờ completeness.
4. Citation mapping không được suy đoán âm thầm; fixture bao phủ `verified`, `partial`
   và `unavailable`.
5. Không bulk-download; temporary file được cách ly và cleanup; secret/raw chat không
   đi vào log hoặc durable memory.
6. Upstream version drift, auth failure, artifact-not-ready, malformed content và
   connector outage không làm Agent OS boot/recovery hỏng.
7. macOS, Linux và Windows có acceptance phù hợp; ít nhất một fresh-session Codex run
   chứng minh giảm luồng thao tác trên notebook hiện hữu.
8. Technical claim lấy từ artifact vẫn phải qua repository/Git/test/runtime
   verification trước khi thành canonical conclusion.

## Scheduling và ownership

- Hiện tại: `DEFERRED`; không có active implementation task.
- AOS-14 đến AOS-18 tiếp tục theo roadmap hiện hành.
- AOS-19 là cửa sổ đánh giá implementation phù hợp vì phase này sở hữu connector
  outage, version drift, portability và failure recovery.
- AOS-21 sở hữu field evidence/fresh-session proof trước khi claim production
  maturity.
- Owner phải mở task hữu hạn và challenge gate mới trước khi code; record này không
  tự cấp quyền thay đổi MCP config, cài package hoặc phát hành upstream.

## Evidence hiện có

- `docs/notebooklm-research-operating-model.md` — authority workflow và export
  boundary.
- `.agents/skills/notebooklm-research/SKILL.md` — release behavior projection.
- `docs/evolution/aos-13-2/evidence/live-notebooklm-acceptance.json` — live scoped
  query/Studio follow-up, không chứng minh exact artifact read.
- Báo cáo kiểm thử trung gian ngày 2026-07-21 và CSV tạm đã xác minh khả năng targeted
  data-table retrieval; external report không phải repository authority và file tạm
  không phải durable evidence.
- Source cài đặt `notebooklm-mcp-cli 0.9.0` được inspect read-only; implementation
  tương lai phải pin lại upstream source thay vì dựa vào byte trong host environment.

