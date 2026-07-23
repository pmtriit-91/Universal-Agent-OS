# Mô hình vận hành nghiên cứu NotebookLM qua MCP

Trạng thái: chính sách nghiên cứu đang hoạt động của canonical source workspace

## Phạm vi phát hành và nguồn hành vi phổ quát

Tài liệu này là governance authority của canonical source workspace. Hành vi phải đi
theo mọi bản Agent OS được đóng gói tại
`.agents/skills/notebooklm-research/SKILL.md` cùng các reference của skill đó. Vì vậy:

- consumer agent chỉ cần boot release skill vẫn biết direct-research-first, cách dùng
  Studio để khám phá, mutation boundary và yêu cầu đối chiếu bằng chứng;
- docs này giải thích rationale, ownership và policy dài hạn nhưng không phải điều
  kiện để capability hoạt động trong một project consumer;
- khi hai bề mặt lệch nhau, release không được tuyên bố hoàn tất cho tới khi projection
  trong skill được đồng bộ và eval lại; không duy trì hai catalog hành vi độc lập.

## Mục đích

NotebookLM là research runtime trung gian để agent làm việc trực tiếp với một corpus
nguồn đã được tuyển chọn, không phải kho artifact mà agent phải tải toàn bộ về rồi đọc
lại thủ công. MCP là bề mặt truy cập mặc định cho việc chọn notebook, kiểm tra nguồn,
truy vấn, tiếp tục hội thoại nghiên cứu và sử dụng các khả năng Studio.

Mục tiêu vận hành là giảm việc nạp tài liệu lặp lại vào context window, bảo toàn môi
trường nghiên cứu qua nhiều phiên và giúp agent dành context cho phản biện, quyết định
và verification. Download/export chỉ phục vụ một deliverable vật lý, offline evidence
hoặc định dạng mà công cụ trực tiếp chưa thể đọc; nó không phải bước mặc định.

## Heuristic kích hoạt chủ động

Agent không cần chờ người dùng gọi tên NotebookLM nếu read-only research đã nằm trong
scope và project có notebook/corpus liên quan. Capability nên được chọn khi giá trị
tổng hợp dự kiến lớn hơn chi phí tool/context, đặc biệt trong các trường hợp:

- tổng hợp hoặc tìm xung đột giữa nhiều nguồn đã được tuyển chọn;
- reconstruct lịch sử, quyết định hoặc architecture qua nhiều phase/report/phiên;
- phản biện một quyết định quan trọng trên corpus quá lớn để đọc tuần tự hiệu quả;
- tiếp tục research conversation hoặc khai thác Studio surface đã tồn tại;
- tạo source-grounded research artifact mà NotebookLM hỗ trợ.

Không dùng NotebookLM cho một file local, Git state, test/compiler output, runtime
behavior, simple lookup hoặc câu hỏi đã có durable research còn fresh. Agent kiểm
local evidence trước cho local fact, dừng research khi đã đủ hypothesis hoặc decision
input, lưu kết luận lọc cùng provenance tối thiểu rồi quay về repository verification.
Việc query lặp lại không được dùng để trì hoãn một quyết định kỹ thuật hữu hạn.

NotebookLM hỏng hoặc không được cấu hình chỉ làm research path chuyển sang degraded
fallback; nó không chặn boot, implementation, review hoặc completion nếu claim vẫn có
thể kiểm chứng bằng authority khác.

## Vị trí trong authority

```text
NotebookLM notebook + sources + Studio
        -> research, retrieval, synthesis, critique và discovery
        -> claim có source ID/query ID/artifact ID và mức bất định
        -> đối chiếu với repository, Git, test hoặc runtime
        -> chỉ kết luận đã kiểm chứng mới đi vào authority canonical
```

NotebookLM và Studio là `research-only`. Chúng không thể bind project, xác định Git
state, tự thay đổi mission, chứng minh runtime completion hoặc thắng source canonical.
Sự cố NotebookLM, MCP hoặc giao diện Studio phải làm research capability chuyển sang
degraded mode; nó không được làm hỏng boot, routing hoặc recovery của Agent OS.

## Precedence khi host có skill NotebookLM riêng

Khi Agent OS ở trạng thái `BOUND` và capability `notebooklm_research` đã đăng ký,
release skill trong repository là authority cho workflow, permission và safety. Skill
global của host như `nlm-skill` chỉ được dùng làm reference bổ sung cho live tool
semantics; nó không được override MCP-first, mutation approval, export-by-exception
hoặc research-only authority.

Vì vậy agent không hỏi người dùng chọn CLI hay MCP chỉ do cả hai cùng được cài. Chỉ
hỏi khi outcome thực sự phụ thuộc một lựa chọn interface mà live capability, policy
và evidence không tự giải quyết được. Policy máy đọc được nằm trong
`.agents/routing/capability-registry.json`; overlap với host skill không được ghi sai
thành conflict giữa hai capability active.

## Quy trình mặc định: direct-research-first

1. Kiểm tra live MCP schema và authentication hiện hành; không suy đoán tool hoặc
   parameter từ trí nhớ.
2. Tìm và chọn notebook hiện có trước khi tạo notebook mới. Dùng notebook/source
   manifest nếu repository đã pin ID, ownership, purpose và provenance.
3. Kiểm tra source inventory và chỉ chọn tập nguồn nhỏ nhất đủ trả lời câu hỏi. Không
   tải toàn corpus về chỉ để agent tự đọc tuần tự.
4. Dùng MCP truy vấn trực tiếp. Với chuỗi nghiên cứu liên tục, giữ `conversation_id`
   để follow-up dùng đúng ngữ cảnh; mở conversation mới khi câu hỏi hoặc authority
   boundary thay đổi đáng kể.
5. Yêu cầu NotebookLM tách sourced fact, xung đột nguồn, phản biện, evidence gap và
   inference. Câu trả lời quan trọng phải giữ notebook ID, source ID và query hoặc
   conversation ID khi tool cung cấp.
6. Dùng Studio như các bề mặt nghiên cứu, không chỉ như sản phẩm xuất bản:
   - report cho synthesis dài;
   - data table cho extraction và so sánh có cấu trúc;
   - mind map cho khám phá quan hệ và chọn nhánh đào sâu;
   - slides/infographic/audio/video cho góc nhìn truyền đạt hoặc review;
   - quiz/flashcards cho kiểm tra coverage khi phù hợp.
7. Đặt câu hỏi tiếp theo trực tiếp trên notebook từ finding hoặc nhánh Studio đáng chú
   ý. Không coi artifact đầu tiên là kết luận cuối.
8. Đối chiếu claim ảnh hưởng tới architecture, roadmap, implementation hoặc completion
   với Git/source/test/runtime của repository.
9. Chỉ lưu kết luận đã lọc, provenance tối thiểu, conflict, unknown và quyết định cần
   tồn tại lâu dài. Không sao chép toàn bộ notebook, raw conversation hoặc corpus vào
   Git.

## Mind map và Studio tương tác

Mind map là một research navigator. Agent dùng node, quan hệ cha-con và nhánh lân cận
để tạo vòng lặp hỏi đáp có ngữ cảnh, ví dụ chọn một node về `Durable Work Governance`
rồi truy vấn nó trong ngữ cảnh nhánh `Governance` và các nguồn đã chọn.

Ưu tiên theo thứ tự:

1. dùng tool Studio/MCP trực tiếp nếu live schema hỗ trợ thao tác cần thiết;
2. nếu thao tác click/expand chưa được MCP biểu diễn nhưng UI được phép và khả dụng,
   dùng browser đã đăng nhập để tương tác với Studio;
3. nếu chỉ có cấu trúc artifact, dùng node và ancestry để tạo truy vấn tương đương qua
   `notebook_query`, đồng thời ghi rõ đây là semantic fallback chứ không phải exact UI
   interaction.

Không được thay thế một thao tác Studio thiếu bằng việc bulk-download toàn bộ nguồn.
Nếu metadata MCP và UI mâu thuẫn, giữ artifact ID, ghi conflict và xác minh qua bề mặt
thứ hai trước khi kết luận type hoặc trạng thái.

## Nợ kỹ thuật về exact artifact read

MCP 0.9.0 chưa cung cấp một operation hợp nhất trả exact Studio artifact content,
generation prompt, source scope, citation mapping, content hash và limitation trong
cùng một contract. Các dữ liệu này hiện nằm rải rác giữa `studio_status`, targeted
`download_artifact`, source inventory, parser cục bộ và đôi khi browser UI. Vì vậy
agent có thể cần nhiều round-trip chỉ để hoàn thành một ý định đọc artifact.

Nợ kỹ thuật canonical là
[`AOS-NLM-DEBT-001`](evolution/aos-13-2/analysis/notebooklm-artifact-read-debt.md).
Nợ đang `DEFERRED`, không chặn AOS-14 và không cho phép bulk-download như một
workaround. Cho tới khi contract được giải quyết, agent tiếp tục ưu tiên direct query,
chỉ targeted-download khi exact content thực sự cần và phải công khai khi citation
mapping hoặc completeness không thể xác minh.

## Khi nào được tạo, thay đổi hoặc export

Các thao tác tạo notebook, thêm nguồn, chạy research tìm nguồn mới, tạo/revise Studio
artifact, share, download/export hoặc delete là external state change. Chúng chỉ được
thực hiện khi user intent hoặc active task cho phép và phải giữ ID/provenance trả về.

Export hợp lệ khi ít nhất một điều kiện đúng:

- người dùng yêu cầu deliverable cục bộ;
- cần file để review định dạng, offline handoff hoặc bằng chứng tái lập được;
- live tool không thể đọc loại artifact nhưng nội dung cần thiết cho task;
- retention policy yêu cầu snapshot đã redaction và có scope rõ ràng.

Export không hợp lệ chỉ vì agent quen đọc file local hoặc chưa thử MCP direct query.

## Durable record tối thiểu

Khi research ảnh hưởng công việc sau, record chỉ giữ phần cần thiết:

- notebook ID, ownership và purpose;
- source ID hoặc source subset thực sự được dùng;
- query/conversation/artifact ID nếu công cụ trả về;
- sourced claim, conflict, unknown và inference đã tách rõ;
- repository evidence dùng để xác minh hoặc bác claim;
- quyết định, limitation và next action.

Studio output không tự trở thành source authority. Không thêm lại artifact do
NotebookLM sinh vào chính notebook như nguồn mới nếu không có mục đích rõ ràng, vì có
thể tạo vòng lặp tự trích dẫn và làm mờ provenance.

## Behavioral acceptance

Routing PASS chỉ chứng minh agent chọn đúng capability. Claim vận hành cần thêm trace
đã redaction chứng minh thứ tự observable:

```text
server_info
  -> existing notebook
  -> explicit minimal source scope
  -> notebook query
  -> Studio status or visible branch
  -> focused query with the same conversation
  -> minimal durable handoff
```

Trace phải chứng minh mutation và download không được gọi trong read-only workflow.
Targeted download chỉ hợp lệ khi có explicit intent và một ngoại lệ như deliverable,
offline evidence, retention hoặc exact visual inspection. Không lưu raw answer, raw
prompt, credential, account identifier hoặc transcript. Fixture deterministic chứng
minh policy; live acceptance chứng minh một phiên được quan sát; cả hai không được
suy rộng thành bảo đảm tuyệt đối cho mọi model tương lai.

## Recovery cho agent mới

Khi task cần research nhiều nguồn, agent mới phải:

1. đọc policy này và notebook manifest được phase/project chỉ định;
2. kết nối notebook hiện có thay vì dựng lại corpus;
3. kiểm tra source/artifact freshness và limitation đã ghi;
4. truy vấn trực tiếp, tiếp tục nghiên cứu just-in-time;
5. quay về repository để verify claim trước khi thay đổi authority hoặc tuyên bố hoàn
   thành.

Notebook AOS-13 hiện tại được pin tại
[`docs/evolution/aos-13/evidence/notebooklm-manifest.json`](evolution/aos-13/evidence/notebooklm-manifest.json).
Đây là ví dụ application-owned cho một workstream nghiên cứu; ID của notebook đó không
được hard-code vào universal release hoặc dùng cho project khác.
