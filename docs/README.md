# Bản đồ tài liệu của Universal Agent OS

Trạng thái: authority về **vị trí, vai trò và cách cập nhật tài liệu** của canonical
source workspace.

File này trả lời ba câu hỏi cho agent và maintainer:

1. một loại thông tin phải được đọc ở đâu;
2. khi thông tin thay đổi thì file nào được cập nhật;
3. khi nào được tạo thêm file hoặc thư mục.

File này không sở hữu mission, roadmap, trạng thái phase, task, decision hay bằng
chứng runtime. Nó chỉ điều hướng tới authority tương ứng và không được trở thành bản
sao tóm tắt trạng thái thứ hai.

## Nguyên tắc kiến trúc

1. **Một concern chỉ có một authority canonical.** Các file khác liên kết tới authority,
   không sao chép nội dung rồi tiến hóa độc lập.
2. **Phân biệt loại artifact trước khi chọn path.** Policy, current state, phase plan,
   analysis, decision, evidence và handoff có lifecycle khác nhau.
3. **Tài liệu người đọc được không thay thế record máy đọc được.** Task ledger,
   transaction receipt, Context Memory và manifest tiếp tục thuộc `.agents/project/**`
   hoặc contract tương ứng.
4. **Không chứng minh implementation bằng tài liệu.** Claim runtime, release hoặc
   recovery phải quay về Git, source, test, compiler, hosted CI hoặc runtime evidence.
5. **Không di chuyển lịch sử chỉ để làm đẹp cây thư mục.** Path và hash cũ có thể đang
   được receipt, handoff hoặc manifest tham chiếu. Mọi relocation cần migration map,
   supersession và kiểm tra lại link/hash.
6. **Agent phải chủ động tìm authority trước khi vá file.** Nếu chưa có nơi phù hợp,
   agent ghi rõ concern, owner và lifecycle rồi mới tạo artifact tối thiểu.

Normative work lifecycle nằm tại
[`work-governance-contract.md`](work-governance-contract.md). File hiện tại là
documentation-placement authority được contract đó chỉ định.

## Cấu trúc hiện hành

```text
docs/
├── README.md                         # bản đồ vị trí và quy tắc cập nhật tài liệu
├── roadmap.md                        # master roadmap duy nhất
├── work-governance-contract.md       # lifecycle của durable work
├── notebooklm-research-operating-model.md
│                                      # policy nghiên cứu NotebookLM của workspace
├── release-policy.md                 # policy release/cross-project hiện hành
├── aos11-context-memory-contract.md   # contract lịch sử được giữ nguyên path
├── aos12-cross-project-release.md     # contract lịch sử được giữ nguyên path
├── private-beta-checklist.md          # checklist của mốc private beta
├── private-beta-hardening-audit.md    # audit của mốc private beta
├── context/
│   └── current-status.md             # trạng thái đã xác minh hiện tại
├── evolution/
│   └── <phase-id>/
│       ├── phase-charter.md           # bề mặt điều hướng và boundary của phase
│       ├── analysis/                  # phân tích/challenge có nguồn
│       ├── decisions/                 # decision bền vững khi phase cần
│       ├── evidence/                  # evidence riêng của phase
│       └── handoff.md                 # summary khi handoff/close phase
└── evidence/                          # evidence dùng xuyên phase hoặc cấp host
```

Thư mục chỉ được tạo khi có artifact thật. Việc `decisions/` chưa xuất hiện trong một
phase không có nghĩa là contract bị thiếu; nó có nghĩa decision hiện đang nằm ở
authority khác hoặc phase chưa tạo decision receipt riêng.

## Vai trò của từng khu vực

### `docs/` — authority ổn định xuyên phase

Root chỉ dành cho tài liệu có phạm vi toàn repository hoặc cho artifact lịch sử đang
được tham chiếu rộng. Không đặt workstep report, note tạm, output test hay status riêng
của một phase tại đây.

| File | Sở hữu concern | Cập nhật khi | Không dùng để |
| --- | --- | --- | --- |
| `README.md` | Taxonomy, placement, navigation | Cấu trúc docs hoặc quy tắc đặt tài liệu thay đổi | Ghi trạng thái tiến độ |
| `roadmap.md` | Thứ tự, purpose, dependency và exit gate của phase | Roadmap được quyết định lại hoặc phase đạt transition có bằng chứng | Lưu task chi tiết hay nhật ký |
| `work-governance-contract.md` | Lifecycle plan/challenge/task/review/handoff | Durable-work policy thay đổi | Lặp roadmap |
| `notebooklm-research-operating-model.md` | Policy nghiên cứu NotebookLM của source workspace | Research boundary, trigger hoặc limitation thay đổi | Chứng minh code/runtime |
| `release-policy.md` | Release gate và provenance xuyên project | Contract phát hành thay đổi | Ghi kết quả riêng của một run |
| `aos11-context-memory-contract.md` | Baseline Context Memory lịch sử | Chỉ sửa khi có correction được truy vết hoặc supersession rõ | Mô tả trạng thái AOS-15 hiện tại |
| `aos12-cross-project-release.md` | Baseline cross-project release lịch sử | Chỉ sửa khi có correction được truy vết hoặc supersession rõ | Thay thế release policy mới hơn |
| `private-beta-checklist.md` | Acceptance checklist của private beta | Evidence/gate của đúng mốc beta thay đổi | Checklist chung cho phase mới |
| `private-beta-hardening-audit.md` | Audit bền vững của private beta | Có addendum/remediation của đúng audit | Current status |

Hai file `aos11-*` và `aos12-*` được giữ tại root để bảo toàn liên kết lịch sử. Quy ước
mới không lấy chúng làm mẫu đặt file phase tiếp theo.

### `docs/context/` — trạng thái người đọc được hiện tại

`current-status.md` là authority duy nhất cho trạng thái đã xác minh mà con người cần
đọc: phase đang ở đâu, gate nào pass/fail, blocker nào còn hiệu lực và evidence nằm ở
đâu.

Không đưa vào thư mục này:

- ý tưởng hoặc future plan chưa được roadmap chấp nhận;
- task ownership chi tiết đã thuộc active-task ledger;
- transcript, raw prompt hoặc narrative theo từng phiên;
- bản sao của phase charter.

Agent cập nhật `current-status.md` sau khi verification làm thay đổi trạng thái thật,
không cập nhật chỉ vì một plan được viết ra.

### `docs/evolution/` — hồ sơ tiến hóa theo phase

Mỗi thư mục con là một phase dossier độc lập. Tên thư mục dùng stable phase ID như
`aos-15`, không dùng tên phiên, tên agent hoặc ngày ngẫu nhiên.

| Thành phần | Chức năng | Điều kiện tạo/cập nhật |
| --- | --- | --- |
| `phase-charter.md` | Purpose, scope, non-goal, workstream, dependency, risk, output, exit gate và link authority | Bắt buộc khi phase được mở hợp lệ |
| `analysis/` | Inventory, comparison, proposal, challenge, audit và reconciliation dựa trên evidence | Chỉ khi phân tích cần tồn tại qua phiên |
| `decisions/` | Decision có alternative, evidence, outcome và supersession | Khi chưa có machine receipt hoặc authority khác phù hợp |
| `evidence/` | Manifest, verification receipt, live acceptance hoặc evidence riêng của phase | Khi evidence chưa có authority canonical ở nơi khác |
| `handoff.md` | Outcome đã verify, risk chưa giải quyết, next action và evidence link | Chỉ khi handoff hoặc close phase |

`phase-charter.md` là trang điều hướng, không phải roadmap thứ hai hay task database.
Một workstep review đặt trong `analysis/` phải được charter/current status liên kết nếu
nó ảnh hưởng gate; chỉ tạo report rồi để rời rạc không thay đổi trạng thái dự án.

### `docs/evidence/` — evidence xuyên phase

Thư mục này dành cho witnessed evidence có giá trị vượt khỏi một phase, ví dụ:

- fresh-agent recovery của toàn hệ thống;
- host security hardening hoặc môi trường CI dùng chung;
- bằng chứng vận hành mà nhiều phase cùng tham chiếu.

Evidence chỉ phục vụ một phase phải nằm trong
`docs/evolution/<phase-id>/evidence/`. Log thông thường, cache, generated output và
secret không được commit vào cả hai nơi.

### `.agents/project/**` — durable authority máy đọc được

Đây không phải một phần của `docs/`, nhưng là nửa còn lại của information
architecture:

- `context/active-tasks.json` sở hữu task claim, owner, scope và base commit;
- `context/handoffs/**` sở hữu handoff receipt có hash;
- Context Memory stores sở hữu record hot/warm/cold;
- `skills/project-memory/SKILL.md` là projection được sinh, không phải database.

Tài liệu trong `docs/` chỉ giữ ID/link cần thiết. Không chép ledger hoặc receipt thành
một bộ dữ liệu Markdown song song.

## Ma trận cập nhật

| Tình huống thay đổi | Authority phải cập nhật | Artifact bổ sung khi cần |
| --- | --- | --- |
| Mission, primary user hoặc success criteria | Project Genesis sau owner confirmation | Phase analysis chỉ ghi challenge/link |
| Thứ tự hoặc exit gate của phase | `roadmap.md` | Challenge/decision trong phase dossier |
| Trạng thái đã verify, blocker hoặc gate result | `context/current-status.md` | Evidence hoặc audit report |
| Scope/workstream của một phase | `evolution/<phase-id>/phase-charter.md` | Roadmap chỉ đổi nếu dependency/exit gate đổi |
| Task owner, scope, base commit | `.agents/project/context/active-tasks.json` qua transaction | Charter chỉ giữ task ID |
| Architecture proposal/challenge | `evolution/<phase-id>/analysis/` | Decision authority khi phương án được chốt |
| Decision quan trọng | Existing machine decision authority hoặc `decisions/` | Analysis liên kết, không sao chép outcome |
| Verification riêng của phase | `evolution/<phase-id>/evidence/` | Current status nếu state đổi |
| Verification xuyên phase/host | `evidence/` | Các phase liên kết tới cùng artifact |
| Handoff phase | Machine handoff receipt và `handoff.md` summary | Current status/roadmap nếu transition đạt gate |
| Policy vận hành xuyên phase | File policy root đang sở hữu concern | Sửa map này nếu placement thay đổi |
| Nghiên cứu nhiều nguồn/xung đột lịch sử | NotebookLM research runtime khi phù hợp | Chỉ lưu kết luận lọc + provenance tối thiểu |

Một thay đổi có thể chạm nhiều authority, nhưng mỗi file chỉ nhận phần concern mà nó
sở hữu. Ví dụ phase hoàn tất có thể cập nhật evidence, `phase-charter.md`,
`current-status.md`, `roadmap.md` và handoff receipt; điều đó không phải duplication
nếu mỗi nơi giữ một loại sự thật khác nhau.

## Quy trình đặt hoặc sửa tài liệu

Trước khi tạo hoặc sửa durable documentation, agent phải:

1. đọc root `AGENTS.md`, work-governance contract và bản đồ này;
2. phân loại nội dung thành policy, roadmap, current state, phase charter, analysis,
   decision, evidence, task hay handoff;
3. tìm authority hiện có và kiểm tra inbound reference bằng `rg`;
4. cập nhật authority hiện có thay vì tạo `copy`, `final`, `final-v2` hoặc report không
   có consumer;
5. nếu cần file mới, đặt stable ID/path, owner, lifecycle và nơi liên kết nó;
6. giữ raw conversation, chain-of-thought, secret và output tạm ngoài Git;
7. chạy link/path review, authority-duplication review và test phù hợp;
8. cập nhật Context Memory/task/handoff nếu thay đổi cần sống qua phiên;
9. thực hiện Final Review Gate trên toàn diff trước checkpoint hoặc commit.

Nếu không tìm thấy map trong một consumer project, agent không được chặn boot hay task
code không liên quan. Với task thực sự tạo hoặc tái cấu trúc documentation, agent phải
inventory cấu trúc hiện có, dùng
`.agents/project-template/documentation-map.md` làm scaffold, rồi tạo một map
application-owned phù hợp với dự án khi scope cho phép.

## Quy tắc evolution và migration

- Sửa trực tiếp khi artifact vẫn sở hữu cùng concern và thay đổi là evolution hợp lệ.
- Tạo addendum khi artifact cần giữ nguyên lịch sử nhưng có remediation mới.
- Supersede khi authority mới thay thế semantic của authority cũ; hai bên phải liên kết.
- Move/rename chỉ khi có migration map, sửa toàn bộ inbound link và kiểm hash/receipt
  bị ảnh hưởng.
- Archive không đồng nghĩa delete; giữ predecessor, replacement và reason.
- Không tái tổ chức lịch sử theo taxonomy mới nếu lợi ích chỉ là thẩm mỹ.

## Vai trò chủ động của NotebookLM

NotebookLM nên được agent tự chọn cho read-only research khi task cần:

- tổng hợp nhiều nguồn đã được tuyển chọn;
- tìm xung đột giữa report, policy hoặc giai đoạn lịch sử;
- reconstruct quyết định qua nhiều phase/phiên;
- phản biện architecture trên một corpus lớn;
- tiếp tục một research thread hoặc khai thác Studio artifact đã tồn tại.

Không gọi NotebookLM để đọc một file local, kiểm Git state, chạy test, xác nhận runtime
hoặc thay thế source inspection. Agent dừng research khi đã đủ hypothesis/decision
input, quay về repository để verification và không hỏi lại cùng một câu nếu durable
research record còn fresh.

Quy trình và mutation boundary đầy đủ nằm tại
[`notebooklm-research-operating-model.md`](notebooklm-research-operating-model.md).

## Ranh giới phổ quát

`docs/README.md` này là application-owned map của canonical source workspace; nó
không được đóng gói như một cấu trúc bắt buộc cho mọi consumer. Universal behavior
được mang theo trong `.agents/` qua:

- task-time guard trong `.agents/AGENTS.md`;
- planner/reviewer workflow;
- `.agents/project-template/documentation-map.md` làm scaffold thích nghi;
- behavioral eval chống drift.

Do đó một consumer có thể dùng `docs/`, `documentation/`, ADR tool hoặc cấu trúc khác
mà không làm Core `DEGRADED`. Điều bắt buộc là concern/authority/lifecycle rõ ràng,
không phải tên thư mục giống repo nguồn.
