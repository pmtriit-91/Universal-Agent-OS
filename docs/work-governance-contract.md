# Hợp đồng quản trị công việc bền vững

Trạng thái: chính sách đang hoạt động của repository

## Mục đích

Làm cho công việc quan trọng có thể khôi phục, review và truy vết khoa học qua nhiều
phiên và agent. Một cuộc trò chuyện có thể đưa ra ý tưởng, nhưng không thể là nơi duy
nhất tồn tại plan đã chấp nhận, kết quả phản biện, ranh giới phase, task assignment,
decision, verification result hoặc handoff.

Contract này quản trị canonical source workspace của Universal Agent OS ngay từ hiện
tại. AOS-15 đến AOS-17 sẽ phổ quát hóa record schema, lifecycle automation, fixture và
projection của nó cho consumer repository.

## Ranh giới an toàn và riêng tư

Chỉ lưu kết luận và phần lý giải tối thiểu cần thiết để review. Không lưu:

- raw conversation hoặc raw prompt theo mặc định;
- private chain-of-thought, hidden scratchpad hoặc model deliberation chưa lọc;
- secret, credential, dữ liệu cá nhân không cần thiết hoặc nội dung bên ngoài chưa
  redaction;
- phát biểu suy đoán dưới dạng fact đã verified.

Bằng chứng suy luận bền vững gồm claim, source, assumption, alternative, challenge
finding, constraint, uncertainty, decision và acceptance result.

## Bản đồ authority

| Mối quan tâm | Authority canonical | Quy tắc |
| --- | --- | --- |
| Mission và định nghĩa dự án | Project Genesis contract sau AOS-14 | Sự thật hiến định do chủ sở hữu xác nhận; không bao giờ âm thầm suy diễn |
| Vị trí, vai trò và cách cập nhật tài liệu | `docs/README.md` | Chỉ sở hữu documentation placement/navigation; không sao chép roadmap hoặc current state |
| Thứ tự, mục đích và exit gate của phase | `docs/roadmap.md` | Chỉ một master roadmap |
| Trạng thái hiện tại đã xác minh | `docs/context/current-status.md` | Trạng thái dựa trên bằng chứng, không phải ý định tương lai |
| Mô hình làm việc của active phase | `docs/evolution/<phase-id>/phase-charter.md` | Liên kết tới authority; không sao chép toàn bộ nội dung |
| Ownership và scope của active task | `.agents/project/context/active-tasks.json` | Authority điều phối machine-readable |
| Decision và challenge bền vững | Phase dossier trong AOS-13; receipt được quản trị sau AOS-16 | Ghi alternative, evidence, outcome và supersession |
| Bằng chứng verification | Git, test, source evidence và `docs/evidence/**` khi cần report bền vững | Claim chỉ rõ bằng chứng; tài liệu không tự chứng minh runtime behavior |
| Handoff | `.agents/project/context/handoffs/**` | Outcome, risk, next action và evidence có thể xác minh bằng hash |
| Projection phục vụ recovery | Context Memory và Project Memory skill được sinh | Chỉ là projection; không thể override source |
| Research operating model | `docs/notebooklm-research-operating-model.md` | NotebookLM được dùng trực tiếp qua MCP; export không phải mặc định |
| Research synthesis | NotebookLM hoặc external research artifact | Chỉ mang tính tư vấn; phải đối chiếu với bằng chứng canonical |

Khi artifact người đọc được và record máy đọc được mô tả cùng một công việc, một bên
được chỉ định là authority còn bên kia lưu ID hoặc link. Chúng không được tiến hóa
như hai bản sao độc lập.

Trước khi tạo, đổi tên hoặc di chuyển durable documentation, agent phải đọc
[`docs/README.md`](README.md), phân loại concern và tìm authority hiện có. Thiếu map
không được làm hỏng Core boot hoặc chặn implementation task không liên quan; trong
consumer project, release workflow dùng project-local map nếu có và
`.agents/project-template/documentation-map.md` chỉ như scaffold thích nghi.

### NotebookLM là research runtime, không phải export pipeline

Với nghiên cứu nhiều nguồn, agent dùng notebook đã tồn tại và MCP để truy vấn,
follow-up, tìm xung đột, phản biện và khai thác Studio just-in-time. Report, data table,
mind map, slides và artifact Studio khác là bề mặt khám phá có thể dẫn tới câu hỏi tiếp
theo; chúng không chỉ là file đầu ra để tải về.

Agent không bulk-download corpus hoặc tái dựng kho nghiên cứu local theo mặc định.
Chỉ kết luận đã lọc cùng notebook/source/query/artifact ID, limitation và bằng chứng
verification cần thiết mới được lưu bền vững. Quy trình chi tiết và fallback khi MCP
không biểu diễn đầy đủ tương tác Studio nằm tại
[`docs/notebooklm-research-operating-model.md`](notebooklm-research-operating-model.md).

## Lifecycle bắt buộc

```text
intake
  -> phân loại theo mission và roadmap
  -> lưu hoặc cập nhật phase charter và plan dựa trên bằng chứng
  -> phản biện assumption, risk, dependency và alternative
  -> decide, defer, reject hoặc yêu cầu owner truth
  -> claim task hữu hạn có owner, scope, base commit và acceptance gate
  -> thực thi và gắn bằng chứng
  -> kiểm chứng độc lập khi mức rủi ro yêu cầu
  -> cập nhật current state
  -> handoff hoặc close
  -> supersede hoặc archive mà không xóa âm thầm
```

Nếu chưa được phép ghi, agent có thể phân tích trong chat nhưng phải gắn nhãn kết quả
là ephemeral và không được tuyên bố dự án có thể khôi phục nó về sau.

## Lifetime và mutation currentness

Nguyên tắc canonical là: **cache stable orientation; revalidate mutation-relevant
authority và volatile execution facts tại use boundary**. Tối ưu startup không được
đo bằng số bước ít nhất; nó phải loại bỏ replay thừa mà vẫn đặt kiểm tra ở đúng lifetime
và nơi dữ kiện được dùng.

Bốn lifetime có trách nhiệm riêng:

1. **SESSION — orientation.** Khi bắt đầu làm việc với repository hoặc tiếp tục bằng
   một phiên/agent khác, agent xác lập project, constitution, lifecycle và context
   orientation cần thiết từ canonical evidence. Trong cùng phiên, orientation ổn định
   có thể được tái sử dụng khi evidence nền vẫn current; một chat message mới không tự
   làm mất hiệu lực orientation. Không persist `SESSION_VALID`, global boot cache hay
   session authority flag.
2. **REQUEST — intent/risk classification.** Với mỗi request, agent phân loại đủ để
   biết đây là explanatory/read-only inspection hay durable/mutating work. Phân loại
   này chỉ phục vụ routing sớm, không phải task, permission hoặc completion authority.
   Read-only work có thể dừng sau orientation và classification đủ dùng.
3. **TASK — activation/admission.** Durable hoặc mutating work dùng canonical task
   ledger hiện có với owner, exact scope, base/currentness, Capacity Gate, acceptance
   và handoff. Task-local `Orient` của workflow vẫn có lifecycle riêng và không bị
   session orientation thay thế. Chuyển phiên/account không tạo task mới: successor
   tiếp tục cùng task khi clean committed checkpoint và current task authority chứng
   minh được phép tiếp tục.
4. **MUTATION — currentness barrier.** Ngay trước protected mutation batch hoặc
   transaction, agent revalidate các fact biến động mà mutation thực sự dựa vào. Đây
   là recurring barrier tại use boundary, không phải full boot trước từng edit hoặc
   keystroke.

Mutation currentness barrier phải kiểm các mục applicable:

- canonical task vẫn tồn tại và cho phép continuation; owner, scope và writable scope
  vẫn khớp;
- Capacity envelope và acceptance vẫn bao phủ batch sắp ghi;
- task base/currentness hợp lệ theo chính task-ledger continuation semantics hiện hành;
- current HEAD, source target và user worktree changes liên quan chưa làm assumption
  của batch stale;
- matching intent, permission, confirmation và transaction gate vẫn hợp lệ;
- Lifecycle, Genesis hoặc Context Memory health khi mutation phụ thuộc vào authority
  tương ứng.

HEAD equality chỉ là freshness evidence, không phải lock. Không áp invariant giả
`base_commit == original session HEAD`; canonical continuation/rebind của task ledger
quyết định base hợp lệ. Revalidation được kích hoạt bởi evidence/event như pause-resume
trước mutation tiếp theo, session/agent continuation, known owner/agent/source
publication, task rebind, active-task authority đổi, lifecycle/Genesis/Context state
đổi, hoặc bước vào protected mutation boundary có assumption có thể stale. Không dùng
TTL tùy ý và không replay toàn bộ boot chỉ vì thời gian trôi qua.

Nếu successor nhận clean committed checkpoint và current authority đầy đủ, nó tiếp
tục cùng task từ repository evidence mà không cần lịch sử chat. Nếu state inherited
dirty, uncommitted, ambiguous, contradictory, unexpectedly diverged hoặc không chứng
minh được current authority, agent phải fail closed bằng `STOP_AND_REPORT`. Session hay
account count chỉ là best-effort diagnostic telemetry, không phải correctness gate và
không được dùng làm task identity.

FAST/read-only path được giảm ceremony theo authority thực sự cần. Mọi mutating FAST
path vẫn phải qua task admission khi contract yêu cầu, mutation currentness barrier và
permission/safety gate hiện hành. Contract này không tạo preflight database, startup
state machine, task authority thứ hai hoặc router mới.

## Điều kiện bắt buộc lưu vật lý

### Evidence thực thi và intake giữa agent

Executor giữ handle của tool đang chạy tới final exit hoặc cancellation được xác
nhận; phải resume đúng operation theo host contract. Partial stdout, response đã
yield hoặc thời gian chờ không chứng minh completion hay tổng runtime. Evidence ghi
command/predicate, inputs/base liên quan, exit code và kết quả cần cho claim. Tìm và
đọc phạm vi hữu hạn; output bị truncate phải được xem là chưa đọc đủ, không phải PASS.

Một validation chỉ bao hàm validation khác khi chính invocation đó đã thực thi
predicate cần thiết trên đúng inputs. Reuse kết quả nested không tạo authority cache;
quick load không thay full doctor, và check khác environment/oracle vẫn giữ vai trò
riêng. Khi input hoặc authority đổi, áp dụng mutation currentness barrier ở trên.

Packet giữa planner, executor và reviewer gồm outcome, acceptance độc lập với giải
pháp đề xuất, base/scope, authority/evidence links, quyết định đã freeze, finding còn
mở và stop trigger. Chỉ nạp tài liệu hỗ trợ khi cần. Reviewer ưu tiên kiểm requirement
và diff trước verdict cũ khi khả thi; không bị giao quota phải tìm đủ số lỗi hay
chứng minh tuyệt đối rằng không thể có lỗi. Cùng model/context/oracle phải khai báo
correlated. Team Lead hợp nhất finding cùng root cause nhưng giữ material dissent,
counterexample, disposition và bằng chứng; số vai trò hoặc số PASS không đo chất
lượng acceptance. Workflow executor/reviewer là projection của contract này.

Evidence của remediation xuyên phase được lưu tại
[`process-remediation.md`](evidence/process-remediation.md); report này không thay
current status, task ledger hoặc canonical acceptance.

### Trigger lưu record

Tạo hoặc cập nhật durable artifact khi công việc:

- thay đổi mission, scope, thứ tự roadmap, trạng thái phase, architecture, public
  contract, data model, security boundary, permission hoặc acceptance criteria;
- kéo dài sang phiên hoặc agent khác;
- tạo, phân rã, phân công, block, cancel hoặc complete một task quan trọng;
- lựa chọn giữa các alternative có ý nghĩa hoặc loại bỏ một phương án đáng tin;
- ghi risk, assumption, unknown, failure hoặc follow-up chưa giải quyết có thể ảnh
  hưởng công việc sau;
- đưa ra claim về implementation, migration, release hoặc recovery result.

Không tạo durable artifact cho lời tường thuật tạm thời, output lệnh thông thường
không hỗ trợ claim hoặc micro-choice có thể đảo ngược và không có ảnh hưởng phía sau.

## Nội dung tối thiểu của durable record

Một artifact quan trọng chỉ ghi các field phù hợp với loại của nó, được chọn từ:

- ID ổn định, title, type, lifecycle state, owner và timestamp;
- project/phase binding, scope, base commit, dependency và authority bị ảnh hưởng;
- problem, objective, input, expected output, outcome, non-goal và invariant;
- evidence reference với claim status như `VERIFIED`, `INFERRED`, `UNKNOWN` hoặc
  `REJECTED`;
- assumption, constraint, risk, confidence, alternative, challenge finding và lý do
  loại bỏ;
- acceptance gate, verification result, unresolved item và next action;
- predecessor, supersedes hoặc replacement reference.

Record phải đủ gọn để agent mới nạp just-in-time. Bằng chứng được liên kết, không sao
chép toàn bộ.

## Phase dossier

Mỗi major phase đang hoạt động có một thư mục:

```text
docs/evolution/<phase-id>/
  phase-charter.md
  analysis/       # chỉ tạo khi có phân tích dựa trên bằng chứng
  decisions/      # chỉ tạo khi có phase decision cần lưu bền vững
  evidence/       # chỉ tạo khi bằng chứng chưa có authority ở nơi khác
  handoff.md      # chỉ tạo khi phase được handoff hoặc close
```

`phase-charter.md` là bề mặt điều hướng của phase. Nó ghi purpose, boundary,
workstream, dependency, risk, output, exit gate và link tới task ledger cùng evidence.
Nó không được trở thành roadmap hoặc task database thứ hai.

## Phase Outcome Essence và đồng bộ semantic

Mỗi major phase phải có một semantic essence ngắn gọn nhưng đủ nghĩa. Ba projection
sau phải phân biệt rõ, không phải ba bản sao đổi cách diễn đạt:

- **PHASE ESSENCE**: năng lực chính mà phase tạo ra, authority/safety boundary quan
  trọng nhất và outcome giúp phân biệt phase này với phase khác;
- **HUMAN OUTCOME**: điều owner/user có thể hiểu, tin cậy hoặc hoàn thành nhờ phase,
  dùng ngôn ngữ hướng người dùng và tránh implementation jargon không cần thiết;
- **AGENT OUTCOME**: điều agent/system có thể làm an toàn và deterministic dưới các
  boundary vật chất đã khai báo.

Ba field này là semantic projection, không phải authority độc lập và không tự tạo
product truth, scope, acceptance, completion hoặc quyền mở phase. Ownership được giữ
theo topology sau:

1. roadmap là authority canonical cho intended purpose, phase order và exit gate;
2. phase charter chiếu intended purpose vào boundary, acceptance và execution state
   hiện hành;
3. terminal handoff ghi outcome thực tế đã đạt trong đúng declared evidence envelope;
4. task ledger, decision và evidence vẫn giữ authority riêng cho execution,
   adjudication và verification; semantic projection chỉ liên kết tới chúng.

Khi purpose, user capability, agent capability, scope, authority/safety boundary hoặc
achieved outcome thay đổi ở mức material, owner của workstep phải review và đồng bộ
các bề mặt đang chịu ảnh hưởng trước checkpoint/handoff. Wording cleanup, link repair
hoặc bổ sung traceability không đổi nghĩa không bắt buộc rewrite các bề mặt khác,
nhưng vẫn phải qua Final Review. Không được mass-rewrite historical decision,
evidence hoặc handoff chỉ để áp template mới; historical artifact phải giữ đúng sự
thật tại thời điểm tạo và chỉ được sửa khi đang là current authority, có contradiction
vật chất, hoặc có explicit correction/supersession authority.

Một phase không được activate, advance sang gate kế tiếp hoặc handoff khi semantic
essence hiện hành stale ở mức material so với roadmap, charter, authority hoặc
evidence. Đối với phase đã terminal, inconsistency mới phát hiện phải được phân loại
và route qua correction/supersession có provenance thay vì âm thầm sửa lịch sử.

## Quy tắc chống lan man

1. Một master roadmap, một current-status authority, một active-task ledger và một
   phase charter cho mỗi active phase.
2. Tìm authority hiện có trước khi tạo file hoặc schema.
3. Cập nhật hoặc supersede artifact thay vì tạo `copy`, `final-v2` hoặc alternative
   không liên kết.
4. Tách rõ trạng thái planned, approved, active, verified, released, deferred,
   rejected và superseded. Plan không bao giờ là bằng chứng implementation.
5. Liên kết source evidence thay vì sao chép nội dung lớn.
6. Archive qua quan hệ supersession rõ ràng; không âm thầm xóa decision, failure, risk
   hoặc handoff quan trọng.
7. Giữ record application-owned ngoài release payload và bảo toàn chúng khi Core
   update.
8. Summary được sinh và UI view là projection, không phải authority mới.

## Capacity Gate và phân rã bắt buộc

Trước khi claim một implementation task, agent phải ghi một **capacity envelope**
trong plan hoặc task authority:

- đúng một outcome chính và một concern hành vi có thể review độc lập;
- exact writable scope; file sinh tự động, manifest, projection và receipt phải được
  liệt kê riêng, không dùng chúng để che độ lớn source;
- ước lượng non-generated source/test diff; nếu chưa thể ước lượng thì task đầu tiên
  chỉ được inventory;
- verification budget, hard timeout, heartbeat và cách kill toàn bộ process tree;
- checkpoint, Final Review và handoff boundary độc lập.

Task phải **dừng trước production mutation và được tách thành sub-plan/sub-task** nếu
chạm bất kỳ ngưỡng mặc định nào:

1. chứa hơn một behavior domain hoặc hơn một ownership boundary độc lập;
2. dự kiến thêm/sửa quá 500 dòng non-generated source/test, hoặc đồng thời đổi behavior
   và tái cấu trúc một file trên 2.000 dòng;
3. cần ghi quá 12 path non-generated; generated projection/manifest/receipt không tính
   vào số này nhưng vẫn phải có exact scope;
4. đặt quá 20 executable case trong một test driver, hoặc dùng driver trên 1.000 dòng
   mà không có selector, progress và shard độc lập;
5. có command dự kiến quá 120 giây mà thiếu hard timeout, heartbeat tối đa 15 giây,
   process-tree kill và zero automatic retry; hoặc verification tổng dự kiến quá
   10 phút mà không chia thành shard có thể chạy lại độc lập;
6. gộp design, nhiều implementation concern, integration, manifest/release và
   closeout/handoff vào cùng một task;
7. không thể review, commit và handoff tại một checkpoint coherent mà task sau có thể
   tiếp tục từ Git cùng durable authority, không cần lịch sử chat.

Parent plan có hơn 8 executable node hoặc hơn 3 tầng dependency chỉ được làm index
điều phối. Nó phải chia thành sub-plan tối đa 8 node; mỗi node implementation lại có
task claim, scope, acceptance và verification budget riêng. Một claim không được sở
hữu toàn bộ parent plan chỉ vì các node cùng phase.

Nếu chỉ phát hiện vượt ngưỡng sau khi đã bắt đầu, agent không được “cố làm cho xong”.
Agent phải bảo toàn byte hiện có, inventory/hash trạng thái, ghi finding, đóng hoặc
supersede claim theo lifecycle phù hợp rồi mở task nhỏ hơn. Chỉ read-only inventory
hoặc closeout không đổi behavior mới được vượt path-count; ngoại lệ phải ghi rõ
freeze, exact scope và vẫn tách khỏi implementation.

Mỗi sub-task phải có một active owner cho scope không chồng lấn, base commit có thật,
acceptance gate hữu hạn, verification được watchdog bảo vệ, Final Review riêng và
handoff độc lập. Chat hoặc quyền rộng của chủ sở hữu không miễn Capacity Gate.

## Challenge gate

Trước khi activate major plan hoặc đổi thứ tự phase, phải ghi:

- mức phù hợp với mission và giá trị người dùng có thể quan sát;
- alternative đã xem xét và lý do không chọn;
- risk liên quan về product, UX, architecture, scale, operation, cost, compliance và
  black swan;
- assumption và evidence gap;
- đường rollback hoặc recovery;
- blocker, material risk và follow-up.

Blocker ngăn activation. Material risk phải có owner hoặc mitigation. Follow-up được
đặt vào đúng phase sau thay vì ngắt công việc đang hoạt động.

## Revalidation kiến trúc ngay trước major phase

Roadmap tiếp tục là authority cho purpose, thứ tự và exit gate của major phase. Khi
platform đã tiến hóa vật chất kể từ lúc phase được lập, trước activation phải thực
hiện một lượt revalidation kiến trúc just-in-time cho đúng một major phase kế tiếp.
Lượt này phải đối chiếu capability hiện có, assumption triển khai có thể stale,
authority duplication, safety boundary, dependency/currentness, alternative đáng tin,
minimum sufficient architecture cùng unknown/blocker còn mở.

Revalidation ưu tiên canonical evidence hiện hành, không viết lại evidence lịch sử,
không redesign chỉ vì novelty và không tự activate phase. Architecture kết quả phải
được freeze trước khi implementation authority được cấp; review không tạo governance
subsystem, roadmap hoặc phase authority thứ hai.

## Final Review Gate sau mỗi workstep

Trước checkpoint, commit hoặc handoff của mỗi workstep, agent phải thực hiện một lượt
review cuối dựa trên **toàn bộ diff/output của chính workstep**, không chỉ phần vừa sửa
gần nhất:

1. đối chiếu outcome với objective, scope, acceptance gate, authority và non-goal;
   đồng thời kiểm roadmap purpose, charter projection và handoff actual outcome có
   còn nhất quán về phase essence, human outcome, agent outcome, scope,
   authority/safety boundary và achieved claim hay không;
2. review ownership, backward compatibility, security/privacy, failure/recovery,
   portability, cost và complexity;
3. chạy diagnostics/test phù hợp; với design/docs phải tìm contradiction,
   unenforceable rule, authority duplication và implementation claim chưa có bằng
   chứng;
4. phân loại finding thành `blocker`, `material` hoặc `follow-up`;
5. sửa mọi blocker/material nằm trong scope; chỉ defer khi có owner, phase đích và
   acceptance gate rõ;
6. chạy lại verification sạch sau remediation;
7. ghi kết quả review và evidence cần thiết vào phase/task/handoff authority.

Semantic mismatch material là `blocker`: không được checkpoint như PASS, advance
phase, activate phase phụ thuộc hoặc handoff cho tới khi bề mặt current được đồng bộ
hoặc một correction/supersession hợp lệ đã giải quyết mismatch. Reviewer phải trả lời
rõ: phase đang tạo năng lực gì; người dùng có thể dựa vào outcome nào; agent có thể
làm gì; boundary nào vẫn fail-closed; actual evidence đã đạt đến đâu; và có claim nào
đang vượt quá declared envelope hay không.

Self-report của phiên implementation không thay thế review. Chỉ commit khi Final
Review Gate trả `PASS` hoặc `PASS_AFTER_REMEDIATION`. Gate này không tự mở rộng quyền
push, deploy, release, gửi dữ liệu hoặc thực hiện external mutation.

## Cumulative Phase Review Gate sau mỗi major phase

Final Review Gate của từng workstep không thay thế lượt review tích lũy. Khi một major
phase đi tới `verify`, `release` hoặc `handoff`, và trước khi phase phụ thuộc kế tiếp
được mở, agent phải tự kích hoạt Cumulative Phase Review Gate; chủ sở hữu không phải
nhớ yêu cầu lại.

Gate này phải:

1. lấy roadmap baseline hoặc cumulative checkpoint đã chấp nhận gần nhất làm mốc và
   đọc toàn bộ unresolved finding còn hiệu lực;
2. đối chiếu output của mọi workstream trong phase với constitution, roadmap,
   authority boundary, public contract và dependency sequence;
3. replay release/checkpoint lịch sử ở mức cần thiết, chạy verification tích lũy trên
   source hiện tại và kiểm hosted/cross-platform evidence khi claim phụ thuộc nó;
4. audit provenance, privacy/redaction, schema/runtime parity, portability,
   transaction/recovery và khả năng truy xuất durable evidence chứ không chỉ self-hash
   của receipt;
5. challenge độc lập product, UX, architecture, scale, operation, cost, compliance và
   black-swan failure;
6. phân loại kết quả thành `PASS`, `PASS_AFTER_REMEDIATION` hoặc
   `REMEDIATION_REQUIRED`, lưu report trong phase dossier và đồng bộ roadmap/current
   status;
7. chặn release, handoff cuối hoặc mở phase phụ thuộc khi còn blocker; material
   finding chỉ được defer khi có owner, phase đích và acceptance gate rõ.

Mỗi phase charter phải chỉ ra cumulative checkpoint gần nhất và trigger kế tiếp.
Agent khởi động phase hoặc chuẩn bị handoff phải kiểm gate này như một phần boot/work
governance, không chờ nhắc trong chat. Gate không tự mở rộng quyền sửa code, commit,
push, deploy, publish hoặc mutation bên ngoài.

Contract này là normative authority. Cơ chế release-owned trong `.agents` chỉ là
enforcement projection: `AGENTS.md` và `core/bootstrap.md` phát hiện phase transition,
`routing/workflow-registry.json` chọn reviewer,
`workflows/reviewer.md` thực thi gate, còn
`skills/agent-os-maintenance/SKILL.md` bổ sung guard khi chính Agent OS đóng phase.
Behavioral fixture phải chặn drift giữa các projection này. Không projection nào
được tự định nghĩa status, acceptance criteria hoặc roadmap thứ hai.

## Completion và handoff gate

Công việc không hoàn thành chỉ vì chat response, plan, report hoặc NotebookLM artifact
nói như vậy. Completion cần bằng chứng cụ thể cho claim từ source, Git, test, runtime
hoặc review cùng authoritative state đã cập nhật.

Công việc mà phiên hoặc agent khác có thể cần phải kết thúc bằng handoff bền vững gồm
verified outcome, unresolved risk, next action chính xác, base/final commit liên quan
và evidence reference. Agent mới phải tiếp tục được mà không dựng lại cuộc trò chuyện.

## Chính sách ngôn ngữ

- Artifact quản trị cho chủ sở hữu dùng tiếng Việt: roadmap, current status, phase
  charter, plan, checklist, report và handoff summary.
- Thành phần kỹ thuật giữ tiếng Anh: code, schema, JSON key, enum, ID, status token,
  CLI, file/path identifier, Core contract, manifest và machine receipt.
- Không tạo bản authority tiếng Anh và tiếng Việt song song. Projection bản dịch phải
  liên kết tới authority và không được tự thay đổi semantic.
- Evidence hoặc receipt bất biến giữ nguyên byte. Tóm tắt tiếng Việt được đặt trong
  phase dossier hoặc Control Center thay vì sửa artifact gốc.

## Roadmap enforcement

- AOS-13 áp dụng contract này vào canonical source workspace và validation mẫu phase
  dossier qua quá trình khảo cổ kiến trúc.
- AOS-14 biến mission và project definition thành constitutional authority
  machine-readable.
- AOS-15 bổ sung schema, migration, freshness, recovery và retention cho durable work
  có tính portable.
- AOS-16 sinh và validation plan, challenge và decision receipt dựa trên bằng chứng.
- AOS-17 tự động hóa task graph, delegation, lease, validation và handoff.
- AOS-20 trình bày cùng các authority đó qua Control Center mà không tạo UI database
  song song.

Contract chỉ vận hành đầy đủ trong universal release khi clean-clone và multi-agent
fixture chứng minh mọi critical work record có thể recovery mà không cần hội thoại cũ
và không nạp raw chain-of-thought.
