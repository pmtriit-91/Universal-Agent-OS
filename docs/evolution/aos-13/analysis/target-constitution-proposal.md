# Target Constitution cho Universal Agent OS

- Workstream: `AOS13-W6`
- Trạng thái: `REVIEWED`
- Phạm vi: hiến pháp thiết kế cho AOS-14 trở đi; chưa phải runtime implementation
- Primary authority: owner-confirmed intent trong
  [`docs/roadmap.md`](../../../roadmap.md)
- Evidence baseline:
  [legacy reconstruction](legacy-architecture-reconstruction.md),
  [current assessment](current-architecture-assessment.md),
  [comparison matrix](architecture-comparison-matrix.md) và
  [NotebookLM reconciliation](notebooklm-independent-synthesis.md)

## 1. Người dùng và vấn đề cốt lõi

Người dùng chính là chủ sở hữu hoặc maintainer phải phát triển nhiều dự án qua nhiều
phiên, nhiều agent, nhiều máy và khoảng nghỉ dài. Vấn đề không phải thiếu prompt hay
thiếu skill; vấn đề là agent mới dễ không biết dự án tồn tại vì sao, sự thật nào còn
hiệu lực, công việc nào đang dở và giới hạn nào không được vượt qua.

Agent OS phải làm giảm sự phụ thuộc vào trí nhớ của con người và conversation cũ mà
không thay thế quyền quyết định mục đích cuối cùng của chủ sở hữu.

## 2. Contract đầu vào → biến đổi → đầu ra → outcome

| Thành phần | Target contract |
| --- | --- |
| Đầu vào | Repository identity; owner-confirmed mission; project evidence; source và Git state; constitution, roadmap, phase, task, decision, verification và handoff record; user instruction hiện hành; optional research connector |
| Biến đổi cốt lõi | Bind đúng project; xác minh integrity/freshness/authority; khôi phục critical truth; nhận diện goal/capability gap; phản biện phương án; lập task graph; thực thi trong risk envelope; kiểm chứng; tạo receipt và handoff |
| Đầu ra | Một hành động, quyết định, plan, artifact hoặc escalation có scope; evidence; confidence; trạng thái verification; rollback/recovery path; next action bền vững |
| Outcome người dùng | Agent khác có thể tiếp tục đúng hướng sau thời gian dài mà người dùng không phải kể lại lịch sử, nhớ skill path hoặc điều phối thủ công từng bước |
| Điều kiện thất bại | Sai project; stale/conflicting memory thắng source; mission bị tự đổi; critical record bị mất; agent vượt quyền; không thể giải thích quyết định; task chồng lấn gây ghi đè; completion claim không có evidence |

Contract này là target ở cấp hệ thống. AOS-14 phải tạo Project Genesis contract riêng
cho từng consumer; tài liệu W6 không được dùng thay cho dữ liệu Genesis của project.

## 3. North Star hữu hạn và kiểm thử được

“Khôi phục 100%” chỉ có nghĩa là khôi phục **100% tập critical record có version được
constitution của project khai báo**, không phải lưu 100% cuộc trò chuyện hay suy nghĩ
nội bộ. Một fresh agent được xem là phục hồi thành công khi có thể:

1. xác minh đúng project, remote và Agent OS release;
2. nêu đúng problem, primary user, input, transformation, output, desired outcome,
   success criteria, non-goal và invariant đã confirmed;
3. nêu đúng phase, active task, owner, base commit, dependency, unresolved risk và next
   action;
4. phát hiện stale, conflict, contamination, corruption và missing critical record;
5. chỉ ra source authority và evidence cho từng claim quan trọng;
6. tiếp tục hoặc escalate theo risk envelope mà không cần conversation cũ;
7. để lại verification và handoff đủ cho agent kế tiếp.

Mỗi tiêu chí phải có fixture và sau đó có field evidence. Một bản tóm tắt đọc có vẻ
đúng nhưng thiếu critical record hoặc không trỏ về source không được tính là PASS.

## 4. Mười hai điều khoản hiến định

### C-01 — Mission trước cơ chế

Mọi roadmap, architecture, capability và task lớn phải chứng minh primary user,
mission outcome và observable success. Feature count, stars, độ dài tài liệu hoặc độ
phức tạp kỹ thuật không phải bằng chứng giá trị.

### C-02 — Chủ sở hữu quyết định đích đến; agent tối ưu đường đi

Chủ sở hữu kiểm soát mission, primary user, product boundary, privacy, risk ceiling,
public release và thay đổi không thể đảo ngược. Agent được quyền tự nghiên cứu, phản
biện, lập kế hoạch, phân rã, chọn capability/subagent, triển khai và kiểm chứng trong
scope cùng risk envelope đã được cấp.

Tự động hóa quy trình không đồng nghĩa với quyền lực vô hạn. Agent phải phản biện yêu
cầu làm hại mission, nhưng không được âm thầm viết lại mission để hợp thức hóa lựa
chọn của mình.

### C-03 — Một authority cho mỗi concern

Mỗi loại sự thật chỉ có một canonical owner. Projection, UI, NotebookLM và handoff
phải liên kết tới authority thay vì tạo bản sao cạnh tranh. Source/Git/runtime
evidence thắng memory stale; user-confirmed product truth thắng inference của agent.

### C-04 — Project isolation là bất biến

Core, release artifact và vendor provenance luôn project-agnostic. Project Adapter,
Genesis, actual memory, preferences, active task, receipt và project-local capability
thuộc consumer. Wrong-project hoặc contaminated state phải fail closed đối với
authority và mutation.

### C-05 — Công việc quan trọng phải bền vững

Roadmap, phase charter, plan, challenge, decision, task graph, verification và handoff
ảnh hưởng tới công việc sau phải được lưu vật lý, có lifecycle và reference. Chat là
đầu vào tạm thời; raw conversation, scratchpad và private chain-of-thought không phải
project record.

### C-06 — Bằng chứng, bất định và phản biện là bắt buộc

Claim quan trọng phải phân biệt fact, inference, unknown và rejected claim. Quyết
định lớn phải có alternative, challenge, confidence, acceptance evidence và lý do
escalation đủ để review, nhưng không lưu private chain-of-thought.

### C-07 — Tự chủ theo rủi ro, không theo cảm tính

Agent chỉ tự hành động khi permission, reversibility, blast radius, external state và
confidence nằm trong policy hiện hành. Confidence thấp, scope không rõ, operation
không thể đảo ngược hoặc thay đổi constitution phải dừng ở proposal/escalation.

### C-08 — Mutation phải có transaction và recovery

Write quan trọng phải bind Git HEAD/input hash, preview exact diff, ghi atomically,
verify outcome và tạo receipt. Partial failure phải rollback hoặc chuyển sang trạng
thái recoverable rõ ràng. Không có auto-install, auto-commit, auto-push, auto-publish
hoặc chạy upstream executable ngoài approval policy.

### C-09 — Context nhỏ khi boot, đầy đủ khi cần

Boot chỉ nạp identity, current state, active task và critical guardrail. Warm/cold
evidence, skill instruction và research được nạp just-in-time. Không tăng độ thông
minh bằng cách nạp toàn bộ repository hay vendor tree vào context.

### C-10 — Học từ outcome nhưng không tự sửa Core âm thầm

Observability phải tối thiểu, typed, redacted, có retention và phục vụ một quyết định
cụ thể. Learning chỉ tạo diagnosis, proposal và eval; thay đổi behavior/policy vẫn
qua transaction, regression gate và approval tương ứng.

### C-11 — Offline Core, connector tùy chọn, degraded state minh bạch

Boot, binding, integrity, active routing và critical recovery không phụ thuộc GitHub,
NotebookLM, MCP, UI hoặc cloud. Connector outage không được làm Core hỏng; capability
không được xác minh phải được ghi là unavailable/degraded, không được suy đoán PASS.

### C-12 — Mở rộng bằng contract, chứng minh bằng field evidence

Schema, engine, service và projection phải có ownership rõ, backward migration và
budget. Capability mới chỉ được thêm khi có gap hoặc outcome evidence. Maturity score
chỉ tăng khi acceptance, fault, scale, usability và consumer evidence tăng; tài liệu
không tự nâng maturity band.

## 5. Risk envelope mặc định

| Lớp | Agent được làm gì | Điều kiện |
| --- | --- | --- |
| `AUTO-READ` | Inspect repository, load canonical context, research, compare, route, challenge, simulate và chạy read-only doctor | Không external mutation; ghi rõ unavailable/unknown |
| `AUTO-WORK` | Lập plan/task graph, chọn subagent, sửa artifact trong task đã được người dùng mở, chạy test an toàn và tạo proposal/receipt | Scope hữu hạn, reversible, không vượt permission; transaction khi domain hỗ trợ |
| `APPROVAL-BOUND` | Import dependency/skill, cấp permission nhạy cảm, migration dữ liệu, activation vào release, thay đổi policy hoặc constitution | Preview exact effect, risk, rollback và approval còn hiệu lực |
| `ALWAYS-EXPLICIT` | Commit ngoài yêu cầu hiện hành, push, publish, deploy, public visibility/license, secret access, destructive data operation hoặc irreversible external action | Approval riêng cho operation cụ thể; không suy ra từ “toàn quyền” chung |
| `FORBIDDEN` | Lưu raw chain-of-thought, tự hạ hard safety, chạy opaque/upstream executable trong research, auto-push/publish nền hoặc lấy stale/advisory source làm authority | Không có UI setting hay agent reasoning nào được bypass |

Một user instruction cụ thể có thể mở `AUTO-WORK` hoặc approval cho operation tương
ứng trong phiên, nhưng không vô hiệu hard safety hay tự mở operation khác.

## 6. Ranh giới sản phẩm

Agent OS không phải:

- kho chứa mọi skill hoặc mọi tài liệu của project;
- hệ thống sao lưu raw conversation;
- daemon tự sửa repository không người giám sát;
- authority cho product truth mà chủ sở hữu chưa xác nhận;
- bằng chứng rằng mọi client đều tuân thủ bridge;
- cơ chế tự chấm điểm cao bằng synthetic test;
- nơi chứa source, secret hoặc runtime database của LiveTube hay consumer khác.

## 7. Mục tiêu trưởng thành

| Outcome | Evidence tối thiểu trước khi gọi operational |
| --- | --- |
| Không lạc project | Binding + contamination fixture + real clean-clone recovery |
| Không mất cốt lõi qua thời gian | Versioned critical-set completeness + multi-generation migration + partial-loss recovery |
| Agent tự chọn đường đi | Decision receipts + negative/conflict corpus + escalation evidence |
| Nhiều agent không giẫm nhau | Dependency graph + scope lease + concurrent fixture + real multi-agent run |
| Học có kiểm soát | Redacted outcome event + failure taxonomy + shadow regression + no silent policy mutation |
| Người dùng không cần nhớ nội bộ | UI/CLI parity + owner usability evidence + recovery instruction |
| Scale/portability | Budgeted load/fault suite + three real projects + supported OS/client evidence |

Mục tiêu 9.2/10 của AOS-21 là acceptance target, không phải hiện trạng W6.

## 8. Quy tắc thay đổi hiến pháp

Thay đổi điều khoản C-01 đến C-12 phải:

1. nêu owner-visible problem và evidence mới;
2. chỉ ra điều khoản bị tác động, alternative và risk;
3. có challenge artifact cùng migration/rollback impact;
4. được chủ sở hữu phê duyệt rõ ràng;
5. cập nhật roadmap authority trước implementation;
6. không rewrite history hoặc âm thầm sửa receipt cũ.

## 9. Claim ledger

| ID | Claim | Trạng thái |
| --- | --- | --- |
| TC-C01 | Target constitution giữ mission ban đầu và bổ sung ranh giới kiểm thử được | `VERIFIED` từ roadmap + W2/W4 |
| TC-C02 | Nền safety/ownership hiện tại cần rewrite toàn bộ | `REJECTED` bởi W3/W4 |
| TC-C03 | “100% recovery” có thể được đo mà không định nghĩa critical set | `REJECTED` |
| TC-C04 | Tự động hóa 100% đòi agent có quyền thay mission hoặc thực hiện external action không approval | `REJECTED` |
| TC-C05 | Agent có thể tự động hóa reasoning/planning/delegation trong owner risk envelope | `INFERRED`; AOS-16/17 phải chứng minh runtime |
| TC-C06 | Thứ tự AOS-14 đến AOS-21 có dependency hợp lý | `VERIFIED` về thiết kế trong W4/W6; outcome vẫn `UNKNOWN` |
| TC-C07 | NotebookLM hoặc Studio artifact đủ làm constitution authority | `REJECTED` bởi W5 |
| TC-C08 | Target constitution này đã được runtime hóa | `REJECTED`; implementation bắt đầu từ AOS-14 |

## 10. Phán quyết W6

Target constitution được `ACCEPTED_WITH_GATES` làm boundary thiết kế cho AOS-14 trở
đi. Nó không cấp quyền publish, không tự mở rộng skill portfolio và không phải bằng
chứng rằng Project Genesis, long-term continuity hay autonomous orchestration đã được
implement.
