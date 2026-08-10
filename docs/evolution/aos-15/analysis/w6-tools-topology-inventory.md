# AOS-15 W6 BR5-NAV0 — Inventory topology và cardinality của `_tools`

Trạng thái: **VERIFIED INVENTORY; STOP_AND_SPLIT trước implementation**

Task: `aos15-w6-br5-nav0-tools-topology-inventory`

Base: `1e746adc5943732b7da8720adc7b44f2090eb6e3`

Owner/lifecycle: artifact phân tích của NAV0; W6 BR plan sở hữu disposition và
Context Memory sở hữu trạng thái task/handoff. Artifact này không phải source
behavior, release receipt hoặc authority thay thế cho plan gốc.

## Outcome và boundary

NAV0 đo hiện trạng root `.agents/_tools`, phân loại family/owner, truy vết inbound
reference và khóa cách chia remediation mà không đổi behavior. Scope cố ý chỉ gồm
tài liệu; source, test, schema, eval, manifest semantics và path trong `_tools` đều
read-only.

NAV0 không:

- move, rename, copy hoặc tạo file trong `_tools`;
- thay test discovery, import, CLI, public facade hoặc release payload;
- claim RS2b0, P2a2b hay bất kỳ migration child nào;
- sửa historical receipt/evidence;
- gọi GitHub Actions.

## Baseline có thể tái lập

Tree `.agents/_tools` tại base là
`f2db2bd66edf56daba5d39902361ab9d3fbe32a3`. Danh sách tên của `110` file trực
tiếp, sort theo byte và kết thúc bằng newline, có SHA-256
`8df2271b5e6dc1ed51468546c2d7585d1f38edb94be3692c1f54784243b10f1e`.

| Chỉ số | Giá trị |
| --- | ---: |
| File trực tiếp ở root `_tools` | 110 |
| Python trực tiếp | 107 |
| Test/test-support/test-config trực tiếp | 72 |
| Production/operations/topology trực tiếp | 38 |
| Tổng physical line của file trực tiếp | 40.027 |
| Tổng byte của file trực tiếp | 1.642.510 |
| File nested đã track | 9 |
| Domain folder đã khai topology | 2 |

`__pycache__` xuất hiện trong IDE nhưng bị Git ignore và có `0` file tracked; nó là
UI/runtime noise, không được tính vào cardinality release.

### Tốc độ tăng

| Checkpoint | Direct root | Test-like | Nested |
| --- | ---: | ---: | ---: |
| AOS-14 implementation `78175aa` | 41 | 17 | 0 |
| W5 seal `e9c386b` | 65 | 33 | 0 |
| P2a2a refresh `b6473c9` | 90 | 55 | 0 |
| NAV0 base `1e746ad` | 110 | 72 | 9 |

Trong 17 ngày lịch sử của `_tools`, root tăng `69` file; phần test-like tăng `55`.
Vì vậy vấn đề chính hiện tại là **root cardinality và placement debt**, không chỉ là
kích thước từng file. File-growth ratchet hiện kiểm line/byte/path diff nhưng chưa
chặn một chuỗi task hợp lệ riêng lẻ cùng tạo thêm root file.

## Phân loại root hiện tại

Các nhóm dưới đây phủ đúng `110/110` file. Đây là inventory theo concern, chưa phải
lệnh move và không suy public API chỉ từ prefix.

| Family | File | Dòng | Disposition |
| --- | ---: | ---: | --- |
| Context Memory facade | 1 | 1.886 | Giữ stable root facade |
| Context Memory tests | 15 | 4.105 | Giữ aggregate compatibility driver; focused shard là migration candidate |
| Continuity production | 9 | 9.931 | Giữ facade/public path; internal owner đi theo BR5 extraction |
| W5 portability tests/support | 11 | 3.957 | Giữ aggregate driver; shard/support/config đi theo domain migration |
| W6 portability tests | 17 | 2.666 | Giữ aggregate driver; focused/deferred shard đi theo domain migration |
| Cross-domain/other tests | 29 | 6.667 | Chia theo owner; không tạo một “misc tests” mega-folder |
| Operations/support/config | 10 | 920 | Root allowlist chỉ giữ global runner/index/ops có caller thật |
| Other production/facades | 18 | 9.895 | Phân biệt facade với internal module trước mọi move |

Hai domain folder hiện hữu là `context_memory/` với sáu module và
`continuity_portability_restore/` với hai module cùng một topology. Root
`module-topology-index.json` mới chỉ đăng ký hai domain. Root
`module-topology.json` thực chất chỉ sở hữu Context Memory nên tên/vị trí hiện tại
vẫn là navigation debt; không được move trước parity task riêng.

## Inbound reference và path coupling

Scan literal basename/module stem trên toàn bộ tracked text, loại chính file đang
được xét, cho coverage bảo thủ sau. Số file có reference quan trọng hơn raw
occurrence vì stem có thể làm count cao hơn call-site thật.

| Surface | Root artifact được nhắc đến |
| --- | ---: |
| Release manifest | 110 |
| Tool/source khác | 65 |
| Eval registry | 33 |
| Topology | 25 |
| Workflow/GitHub CI | 4 |
| Current non-evolution docs | 3 |
| Historical runtime receipts/state | 90 |
| Historical evolution docs | 46 |

Historical reference không cấm move: commit/path cũ vẫn phải reachable và receipt
không được rewrite. Ngược lại, current source/eval/topology reference phải được
migrate trong cùng bounded compatibility checkpoint.

Structural scan xác nhận các path không độc lập:

- `61` root file dùng `Path(__file__).resolve().parents[1]`; move sâu một tầng làm
  biến `ROOT` từ `.agents` thành `_tools` nếu không sửa;
- `68` file lấy thư mục chứa script làm navigation base;
- `10` file dùng `Path(__file__).with_name(...)` để gọi sibling;
- `70` file import module `agent_os_*` ở root, tạo ít nhất `157` cạnh import;
- `13` test mutate `sys.path`, `9` dùng path-based module loader và `2` dùng
  `runpy.run_path`;
- aggregate W5/W6 drivers giữ filename shard tương đối; Pyright config cũng include
  glob theo root;
- eval registry gọi trực tiếp `33` path root, gồm các aggregate continuity/context,
  lifecycle, release, update và governance fixture.

Do đó rename thuần túy có thể vẫn compile nhưng fail ở fixture root, aggregate
loader, manifest hoặc clone. `py_compile` một file không chứng minh discovery/path
parity sau move.

## Tác động đến khả năng tìm file của agent

Chia theo domain **không làm giảm trí tuệ hoặc khả năng truy cập file đích** nếu giữ
đủ bốn navigation invariant:

1. public facade/CLI ổn định ở root;
2. root topology index trỏ đúng một hop đến mỗi domain topology;
3. topology ghi owner, role, dependency direction, aggregate driver và focused
   shard;
4. tên domain/concern nhất quán và độ sâu tối đa hai tầng dưới `_tools`.

Với các invariant này, search surface giảm từ `110` tên đồng cấp xuống vài facade
và domain. Điều làm agent khó hơn là folder tên tùy ý, cây sâu, một file có hai
owner, duplicate facade, topology stale hoặc wrapper tồn tại vô hạn — không phải
việc có folder con.

## Target topology và placement rule

Sơ đồ là target navigation, không phải exact move list:

```text
.agents/_tools/
├── agent_os_*.py                 # stable facade/CLI đã chứng minh caller
├── run-agent-os-evals.py         # global runner/ops allowlist
├── module-topology-index.json    # one-hop domain registry
├── test-context-memory.py        # compatibility aggregate tạm giữ
├── test-continuity-portability.py
├── test-continuity-portability-w6.py
├── context_memory/
│   ├── topology.json
│   ├── implementation modules
│   └── focused test shards
├── continuity_portability/
│   ├── topology.json
│   ├── harness support/config
│   └── focused test shards
└── <bounded-domain>/
    ├── topology.json
    ├── internal implementation
    └── focused test shards
```

Rule prospective được chọn:

- không tạo thêm direct root file cho internal implementation, focused test,
  support hoặc config;
- root file mới chỉ hợp lệ khi là stable public entrypoint/global runner có caller
  được khai rõ và vượt một exception review độc lập;
- direct root name set là ratchet theo Git base: move ra được phép, thêm vào mặc
  định fail closed; count chỉ giảm hoặc giữ nguyên;
- file mới của RS2b0 phải nằm trong domain
  `continuity_portability_restore/`, kể cả focused shard; aggregate/root facade giữ
  đường dẫn cũ;
- historical receipt giữ nguyên; current manifest/eval/topology/import được cập nhật
  cùng migration child;
- không để compatibility wrapper cho focused test không có external contract. Chỉ
  aggregate/public path có caller thật mới được giữ facade.

Sau khi di chuyển `69` test-like artifact không phải ba aggregate compatibility
driver và chuyển Context Memory topology về domain, ceiling mục tiêu riêng của lane
này là **không quá 40 direct root file**. Các BR5 extraction sau đó có thể giảm tiếp;
`40` không phải quyền thêm lại file đã loại.

## Architecture challenge

| Vector | Finding | Class | Control |
| --- | --- | --- | --- |
| Product | Genesis vẫn `missing`; giá trị được xác nhận chỉ là giảm cost/continuation risk | Material | Không suy product truth mới |
| UX | 110 sibling làm Explorer/search nhiễu | Blocker | One-hop domain index và stable facade |
| Architecture | 157 import edge cùng path-relative loader làm mass move phá contract | Blocker | Migration theo owner + exact parity |
| Scale | Root tăng 41 → 110 dù từng task nằm trong line budget | Blocker | Direct-name/cardinality ratchet |
| Operations | Eval/aggregate/config có hard-coded path | Blocker | Update caller cùng child, watchdog và zero retry |
| Cost | One-shot move tạo diff/review/CI surface quá lớn | Material | Bounded batch, local focused proof; hosted CI manual |
| Compliance | Rewrite historical receipt làm mất provenance | Blocker | Giữ old commit/path reachable |
| Black swan | Partial move pass compile nhưng clone/Windows loader fail | Material | Clean-clone/path parity ở integration gate |

### Alternatives bị bác bỏ

- **Không làm gì:** root tiếp tục tăng dù owner file đã được tách.
- **Move toàn bộ test vào một `_tools/tests/`:** giảm root nhưng tạo owner “misc”,
  làm domain navigation và dependency direction kém rõ.
- **Mass move 69 file:** vượt path/runtime/review capacity, khó rollback và trộn ít
  nhất ba ownership boundary.
- **Giữ wrapper tại mọi path cũ:** gần như không giảm cardinality và tạo hai bề mặt
  maintenance.
- **Chỉ thêm index, không có ratchet:** cải thiện search nhưng không chặn tái phát.

## STOP_AND_SPLIT và graph hữu hạn

NAV0 trả `STOP_AND_SPLIT` trước implementation. NAV là interruption sibling của BR5,
không được nuốt hoặc viết lại graph RS/TX/LC/CL/X.

| Node | Outcome duy nhất | Dependency/boundary |
| --- | --- | --- |
| NAV0 | Inventory và disposition hiện tại | Complete khi handoff; `0` source/test |
| NAV1 parent | Prospective placement enforcement | Hai child NAV1a primitive rồi NAV1b activation; không move file |
| NAV-CM parent | Di chuyển Context Memory focused shards/topology | Hai sub-plan A/B, mỗi sub-plan bảy migration leaf; giữ aggregate facade |
| NAV-CP parent | Di chuyển W5/W6 portability shard/support/config | Tối đa sáu migration child; giữ hai aggregate facade |
| NAV-DOM parent | Nhóm 29 test còn lại theo owner | Tối đa bảy domain child; không có misc mega-folder |
| NAV-X | Exact root ceiling, topology, eval, clone/path integration | Chỉ sau ba migration parent |

Mỗi migration child tối đa `8` non-generated path, `420` source/test line churn và
`10` executable case. Move có before/after path đều phải nằm trong envelope. Mỗi
command tối đa `120s`, heartbeat tối đa `5s`, kill process tree, zero retry. Nếu một
family không vừa ba tầng hoặc tám node, parent chỉ làm index và tách sub-plan mới;
không tăng trần.

NAV1 được tách trước khi code vì có hai ownership boundary:

- **NAV1a:** primitive so sánh direct-name set/cardinality giữa Git base và
  worktree, exact offending path, nested file không bị tính là root growth;
- **NAV1b:** activation bắt buộc trên task chạm `_tools`, workflow/reviewer parity và
  exception contract cho stable public entrypoint.

Sau NAV1b durable handoff, RS2b0 được resume trên original five-path/`380`-line
contract nhưng new module và focused shard đều phải nested trong
`continuity_portability_restore/`. RS2b0 không được kéo legacy migration vào scope.
NAV-CM/NAV-CP/NAV-DOM chạy ở checkpoint riêng trước NAV-X; P2a2b chỉ được resume sau
cả BR5 handoff và NAV-X handoff.

## Acceptance và exact next

NAV0 đạt acceptance khi:

- count/hash/timeline có thể tái lập từ Git;
- `110/110` file được phân family và current/historical reference được tách;
- path/discovery risk có evidence source;
- target giữ facade, one-hop topology và historical provenance;
- migration được tách hữu hạn, không có move/source mutation trong NAV0;
- authority hiện tại vẫn giữ RS2b0/P2a2b frozen đúng dependency.

Exact next sau terminal handoff NAV0 là **NAV1a inventory-to-primitive claim**, không
phải RS2b0 hoặc migration. NAV1a phải có capacity riêng và dừng nếu primitive cùng
focused proof vượt một concern hoặc `420` source/test line.

## NAV1a — direct-root cardinality primitive

NAV1a triển khai đúng một concern prospective, không kích hoạt gate và không di
chuyển legacy artifact:

- primitive: `_tools/tooling_topology/root_cardinality.py`;
- focused shard: `_tools/tooling_topology/test_root_cardinality.py`;
- discovery: `_tools/module-topology-index.json` trỏ một hop tới
  `_tools/tooling_topology/topology.json`;
- tổng source/test growth là `323` dòng, gồm `3` dòng consumer parity, dưới trần
  `420`; không thêm direct root file.

Hợp đồng fail closed:

- resolve Git base thành full commit trước khi đo;
- so sánh direct file **name set** và cardinality, không chỉ count;
- direct name mới luôn block với exact offending path; cardinality tăng có reason
  riêng;
- nested/ignored file không bị tính là root growth; removal được phép;
- base, directory hoặc UTF-8 path không hợp lệ đều block;
- NAV1a chưa có exception. Exception stable public entrypoint thuộc NAV1b.

Proof bounded bằng supervisor `120s`, heartbeat `5s`, zero retry:

- focused shard: `8/8`, không timeout;
- existing topology consumer parity: `8/8`, không timeout;
- live root check tại base `bd924aa7e5e116318d2bcb5df8ebf906e8592126`:
  `110 → 110`, name-set hash hai phía đều là
  `8df2271b5e6dc1ed51468546c2d7585d1f38edb94be3692c1f54784243b10f1e`;
- Ruff, Pyright và `py_compile`: pass;
- working manifest `310/310`, cross-project fixture `3/3`, release package `1/1`;
- final capacity replay: `ADMITTED`, không có reason hoặc offending path.

NAV1a terminal handoff phải giữ exact next là **NAV1b activation**: tích hợp primitive
vào task chạm `_tools`, đồng bộ planner/reviewer và định nghĩa exception contract.
Không resume RS2b0, không mở migration NAV-CM/NAV-CP/NAV-DOM và không claim P2a2b
trước NAV1b durable handoff.

## NAV1b — activation decomposition

NAV1b là parent coordination, không phải một implementation claim. Read-only trace
xác nhận `preflight.py` đã gọi canonical `agent_os_capacity.check_growth`; vì vậy
activation phải nằm tại capacity primitive, không tạo thêm admission engine hoặc
direct-root wrapper.

NAV1b trả `STOP_AND_SPLIT` thành ba implementation child tuần tự:

| Child | Outcome duy nhất | Exact non-generated scope dự kiến | Trần |
| --- | --- | --- | --- |
| NAV1b1 | Default fail-closed activation khi envelope khai path dưới `.agents/_tools` | `agent_os_capacity.py`, `test-task-growth-ratchet.py`, `tooling_topology/topology.json` | `220` source/test line, `12` case |
| NAV1b2 | Base-bound stable-public-entrypoint exception contract | `root_cardinality.py`, `test_root_cardinality.py`, `agent_os_capacity.py`, `test-task-growth-ratchet.py`, `tooling_topology/topology.json` | `300` source/test line, `12` case |
| NAV1b3 | Planner/reviewer/maintenance parity và behavioral fixture | `workflows/planner.md`, `workflows/reviewer.md`, `skills/agent-os-maintenance/SKILL.md`, `test-task-capacity-contract.py` | `180` source/test line, `12` case |

Generated manifest, Context Memory projection, task ledger và handoff receipt luôn
được khai riêng. Mỗi child có capacity envelope, Final Review, content commit,
terminal handoff và refresh độc lập. Mọi command có thể dài dùng supervisor `120s`,
heartbeat tối đa `5s`, process-tree kill và zero retry.

### NAV1b1 contract

- trigger nếu ít nhất một declared envelope path bằng `.agents/_tools` hoặc nằm dưới
  prefix đó; generated path ngoài prefix không tạo trigger;
- dùng chính `base_commit` đã resolve của capacity envelope;
- preserve nguyên `reason_codes` và exact `offending_paths` của root primitive;
- root block được chuẩn hóa thành `STOP_AND_SPLIT`; nested-only hoặc sửa root name đã
  tồn tại vẫn được admit;
- `preflight.py` không reimplement logic và không cần sửa.

NAV1b1 cố ý chưa có exception. Khoảng này chặn mọi direct-root name mới; không chặn
sửa facade hiện có hoặc tạo module/test/config trong folder con.

### NAV1b2 exception contract

- exception chỉ dành cho stable public entrypoint hoặc global runner có owner, role
  và caller path cụ thể; internal implementation, focused test, support và config
  không hợp lệ;
- gate chỉ đọc exception đã committed tại Git base, không đọc exception mới trong
  worktree. Một task không thể tự thêm exception rồi dùng nó trong cùng diff;
- exact name matching, canonical relative caller path và malformed/missing contract
  đều fail closed;
- exception chỉ miễn đúng direct name được duyệt; undeclared-path, line/byte budget,
  max-file và mọi capacity guard khác vẫn giữ nguyên.

### NAV1b3 parity và terminal boundary

Planner phải yêu cầu root admission cho task chạm `_tools`; reviewer phải replay cùng
base-bound result và coi self-authorized exception là blocker; maintenance skill chỉ
chiếu cùng contract, không tạo threshold khác. Existing capacity fixture là consumer
được cập nhật; không tạo thêm root test driver hoặc eval registry song song.

Sau NAV1b3 durable handoff, exact next trở lại **RS2b0** theo five-path/`380`-line
contract với new module và focused shard nested trong
`continuity_portability_restore/`. Legacy migration NAV-CM/NAV-CP/NAV-DOM vẫn ở các
checkpoint riêng; P2a2b tiếp tục frozen đến BR5 và NAV-X handoff.

NAV1b0 Final Review: `PASS`. Capacity replay là `ADMITTED` tại `65/100` dòng tài
liệu; documentation fixture đạt `6/6`. Capacity-contract fixture rộng đạt `9/10` do
case `w6-parent-is-subplan-index` đã stale tại Git base: bốn literal bị compact khỏi
W6 opening plan nhưng test vẫn khóa chuỗi cũ. Finding này không thuộc NAV1b0; NAV1b3
sở hữu remediation trong existing `test-task-capacity-contract.py`, acceptance là
fixture kiểm đúng authority hiện hành mà không khôi phục prose trùng lặp vào W6 plan.
Exact next sau NAV1b0 terminal handoff là **NAV1b1 default fail-closed activation**.

## NAV-CM inventory và nested decomposition

Inventory trên base `5b8c5be0a150f2110dcecd1061e35c7e6c947f68` xác nhận root có
14 Context Memory focused shard, tổng `2520` dòng và `119` executable case; aggregate
compatibility driver `test-context-memory.py` giữ nguyên ở root. Contract NAV0 cũ
cho tối đa ba migration child không thể chứa family này: ceiling `420` dòng/child
chỉ cho tổng `1260` dòng, và mỗi shard riêng đã có `5–10` case nên không cặp shard
nào giữ được ceiling `10` case. Kết quả là **STOP_AND_SPLIT**, zero source/test
mutation.

NAV-CM trở thành coordination parent không executable với hai sub-plan tuần tự;
mỗi sub-plan có bảy leaf, mỗi leaf chỉ move đúng một shard và cập nhật current
topology/eval/loader reference cần thiết. Mỗi leaf giữ tối đa tám non-generated
path, `420` source/test growth, `10` executable case, timeout `120s`, heartbeat `5s`
và zero automatic retry.

| Leaf | Focused shard | Dòng | Case | Baseline |
| --- | --- | ---: | ---: | --- |
| NAV-CM-A1 | `test-context-memory-task-ledger.py` | 151 | 10 | PASS |
| NAV-CM-A2 | `test-context-memory-task-ledger-v2-transition.py` | 176 | 10 | PASS |
| NAV-CM-A3 | `test-context-memory-task-ledger-v2-migration.py` | 189 | 10 | 9/10; `cli-schema-topology` thuộc NAV-X |
| NAV-CM-A4 | `test-context-memory-task-ledger-v2-clean-clone.py` | 164 | 8 | PASS |
| NAV-CM-A5 | `test-context-memory-task-scopes.py` | 127 | 8 | 7/8; hard-coded historical task continuation phải fixture-isolate trong leaf |
| NAV-CM-A6 | `test-context-memory-transaction-lock.py` | 169 | 6 | PASS |
| NAV-CM-A7 | `test-context-memory-bounded-load.py` | 184 | 10 | PASS |
| NAV-CM-B1 | `test-context-memory-health-extraction.py` | 136 | 10 | PASS |
| NAV-CM-B2 | `test-context-memory-evidence-extraction.py` | 275 | 10 | PASS |
| NAV-CM-B3 | `test-context-memory-evidence-batch.py` | 210 | 8 | PASS |
| NAV-CM-B4 | `test-context-memory-handoff-validation.py` | 235 | 8 | PASS |
| NAV-CM-B5 | `test-context-memory-deep-batch.py` | 210 | 8 | PASS |
| NAV-CM-B6 | `test-context-memory-deep-cache.py` | 188 | 8 | PASS |
| NAV-CM-B7 | `test-context-memory-deep-receipt.py` | 106 | 5 | PASS |

Architecture challenge phân loại mass move là blocker vì path-relative root,
topology/eval caller và partial-migration risk. Một-shard-per-leaf giữ rollback và
failure attribution rõ, không tạo compatibility wrapper. A5 được phép sửa duy nhất
fixture isolation để loại phụ thuộc active ledger hiện hành; không đổi Context Memory
runtime. A3 giữ known `9/10` đến NAV-X theo owner đã ghi ở handoff NAV1a consumer;
migration leaf phải chứng minh chín case còn lại và zero behavior drift, không được
âm thầm claim topology correction sớm.

Exact next sau terminal handoff inventory này chỉ là claim **NAV-CM-A1** trên exact
refreshed base. A2–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked.

## NAV-CM-A1 Final Review

NAV-CM-A1 trên base `2ac31ce62c33c1c6081dba3699611c54b9d96274` đã chuyển duy
nhất focused shard task-ledger từ root `_tools/` vào
`_tools/context_memory/test_task_ledger.py`. Thay đổi nội dung duy nhất của shard là
neo `ROOT` từ `parents[1]` sang `parents[2]` do file sâu thêm một tầng; hai current
caller trong `module-topology.json` cùng trỏ tới path mới. Eval registry không có
literal path này nên không cần mutation; các reference trong task-ledger segment và
handoff lịch sử được giữ nguyên như bằng chứng immutable.

Final Review: **PASS**. Focused shard giữ parity `10/10` trước và sau move; Context
Memory aggregate đạt `55/55`. Documentation governance và phase-review contract đều
`6/6`, capacity contract `10/10`, portable paths `12/12`. Capacity replay là
`ADMITTED` với `151/420` source/test growth và `22/100` documentation growth; root
cardinality giảm `110 -> 109`,
không thêm root file và chỉ bỏ `test-context-memory-task-ledger.py`. Không có product
runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A1 chỉ là **NAV-CM-A2**. A3–B7, NAV-CP,
NAV-DOM, NAV-X và P2a2b tiếp tục blocked; known debt A3 `cli-schema-topology` vẫn do
NAV-X sở hữu và A5 fixture isolation vẫn chỉ thuộc leaf A5.

## NAV-CM-A2 Final Review

NAV-CM-A2 trên base `b2beb15a953bc5b20399e5a2d348130d5365b7dc` đã chuyển duy
nhất task-ledger v2 transition shard vào
`_tools/context_memory/test_task_ledger_v2_transition.py`. Nội dung shard chỉ đổi neo
`ROOT` từ `parents[1]` sang `parents[2]`; hai `transition_shard` current caller trong
`module-topology.json` cùng trỏ path mới. Eval registry không có literal caller này,
còn task-ledger segment và handoff lịch sử giữ nguyên.

Final Review: **PASS**. Focused shard giữ parity `10/10` trước và sau move; Context
Memory aggregate đạt `55/55`. Documentation governance và phase-review contract đều
`6/6`, capacity contract `10/10`, portable paths `12/12`. Capacity replay là
`ADMITTED` tại `176/420` source/test và `22/100` documentation; root cardinality
giảm `109 -> 108`, không thêm root file và chỉ bỏ
`test-context-memory-task-ledger-v2-transition.py`; không có runtime/API/UX mutation,
compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A2 chỉ là **NAV-CM-A3** với known baseline
`9/10`; leaf A3 chỉ được chứng minh chín case còn lại và giữ debt
`cli-schema-topology` cho NAV-X. A4–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục
blocked; A5 fixture isolation vẫn chỉ thuộc leaf A5.

## NAV-CM-A3 Final Review

NAV-CM-A3 trên base `1650f61c6f72fe9ac5c3077f89ee68c859155ec4` đã chuyển duy
nhất task-ledger v2 migration shard vào
`_tools/context_memory/test_task_ledger_v2_migration.py`. Nội dung shard chỉ đổi neo
`ROOT` từ `parents[1]` sang `parents[2]`; bốn `migration_shard` current caller trong
`module-topology.json` cùng trỏ path mới. Eval registry không có literal caller này,
còn task-ledger segment và handoff lịch sử giữ nguyên.

Final Review: **PASS** theo baseline đã duyệt. Focused shard giữ chính xác parity
`9/10` trước và sau move: cùng chín case còn lại pass và chỉ
`cli-schema-topology` fail; debt này vẫn thuộc NAV-X, không bị sửa hoặc claim sớm.
Context Memory aggregate đạt `55/55`. Documentation governance và phase-review
contract đều `6/6`, capacity contract `10/10`, portable paths `12/12`. Capacity
replay là `ADMITTED` tại `189/420` source/test và `22/100` documentation; root
cardinality giảm `108 -> 107`, không thêm root file và chỉ bỏ
`test-context-memory-task-ledger-v2-migration.py`; không có runtime/API/UX mutation,
compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A3 chỉ là **NAV-CM-A4**. A5–B7, NAV-CP,
NAV-DOM, NAV-X và P2a2b tiếp tục blocked; A5 fixture isolation vẫn chỉ thuộc leaf A5.

## NAV-CM-A4 Final Review

NAV-CM-A4 trên base `6c86551d99406c4a82bf4fdad255b46ffef9985e` đã chuyển duy
nhất task-ledger v2 clean-clone shard vào
`_tools/context_memory/test_task_ledger_v2_clean_clone.py`. Nội dung shard chỉ đổi
neo `ROOT` từ `parents[1]` sang `parents[2]`; bốn `clean_clone_shard` current caller
trong `module-topology.json` cùng trỏ path mới. Eval registry không có literal caller
này, còn task-ledger segment và handoff lịch sử giữ nguyên.

Final Review: **PASS**. Focused shard giữ parity `8/8` trước và sau move; Context
Memory aggregate đạt `55/55`. Documentation governance và phase-review contract đều
`6/6`, capacity contract `10/10`, portable paths `12/12`. Capacity replay là
`ADMITTED` tại `164/420` source/test và `21/100` documentation; root cardinality
giảm `107 -> 106`, không thêm root file và chỉ bỏ
`test-context-memory-task-ledger-v2-clean-clone.py`; không có runtime/API/UX
mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A4 chỉ là **NAV-CM-A5** với fixture isolation
đã giới hạn trong leaf. A6–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked;
debt `cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-A5 Final Review

NAV-CM-A5 trên base `fbd977444b7224315c89443f6027cdc8af9d8b5d` đã chuyển duy
nhất task-scopes shard vào `_tools/context_memory/test_task_scopes.py`. Neo `ROOT`
đổi từ `parents[1]` sang `parents[2]` và leaf tự thêm `_tools` vào import path. Không
có current caller literal trong `module-topology.json` hoặc eval registry nên hai
authority này không cần mutation; task-ledger segment và handoff lịch sử giữ nguyên.

Fixture isolation chỉ nằm trong leaf theo authority A5: test tạo ledger v1 tổng hợp
gồm một active target có canonical scope và một handed-off historical sibling có
legacy glob, rồi patch read boundary trong phạm vi lập continuation plan. Baseline
khi ledger rỗng từng crash `StopIteration`; sau claim tái hiện đúng `7/8` với duy nhất
`historical-globs-do-not-block-continuation` fail. Sau isolation, focused shard đạt
`8/8` mà không đổi Context Memory runtime/API/UX.

Final Review: **PASS**. Context Memory aggregate đạt `55/55`. Documentation
governance và phase-review contract đều `6/6`, capacity contract `10/10`, portable
paths `12/12`; Ruff/format sạch và Pyright không có lỗi. Capacity replay là
`ADMITTED` tại `188/420` source/test và `26/100` documentation;
root cardinality giảm `106 -> 105`, không thêm root file và chỉ bỏ
`test-context-memory-task-scopes.py`. Không có compatibility wrapper hoặc automatic
retry.

Exact next sau durable handoff NAV-CM-A5 chỉ là **NAV-CM-A6**. A7–B7, NAV-CP,
NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt `cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-A6 Final Review

NAV-CM-A6 trên base `4f54db133cefbf3281e965ca954e7d3afbc9bb98` đã chuyển duy
nhất transaction-lock shard vào `_tools/context_memory/test_transaction_lock.py`.
Neo `ROOT` đổi từ `parents[1]` sang `parents[2]` và leaf thêm `_tools` vào import
path trước khi import facade. Current stale-lock aggregate caller đã đổi sang path
nested; `module-topology.json` và eval registry không có literal path này nên không
cần mutation. Base manifest được rebuild thay vì sửa tay; task-ledger segment và
handoff lịch sử giữ nguyên.

Final Review: **PASS**. Focused shard giữ parity `6/6`; W6 stale-lock selector đạt
`4/4` proof, gồm Context Memory lock adoption `6/6`. Context Memory aggregate đạt
`55/55`; documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`. Ruff/format sạch và Pyright không có lỗi.
Capacity replay là `ADMITTED` tại `172/420` source/test và `23/100`
documentation; root cardinality giảm `105 -> 104`, không thêm root file và chỉ bỏ
`test-context-memory-transaction-lock.py`. Không có Context Memory runtime/API/UX
mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A6 chỉ là **NAV-CM-A7** bounded-load shard.
B1–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-A7 Final Review

NAV-CM-A7 trên base `26059503828ae865ba857d43655690c7015dd7d7` đã chuyển duy
nhất bounded-load shard vào `_tools/context_memory/test_bounded_load.py`. Neo
`ROOT` đổi từ `parents[1]` sang `parents[2]`; current `bounded_load_shard` caller
trong `module-topology.json` đã trỏ sang path nested và được xác minh tồn tại. Eval
registry không có literal path này nên không cần mutation; task-ledger segment và
handoff lịch sử giữ nguyên. Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong
shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `10/10`; Context Memory aggregate
đạt `55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch và Pyright không có lỗi.
Capacity replay là `ADMITTED` tại `194/420` source/test, `22/100` documentation và
zero data growth; root cardinality giảm `104 -> 103`, không thêm root file và chỉ
bỏ `test-context-memory-bounded-load.py`. Không có Context Memory health
runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-A7 chỉ là **NAV-CM-B1** health-extraction
shard. B2–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-B1 Final Review

NAV-CM-B1 trên base `07be319498ff0efb9d2152951bac8cdc604aa7a6` đã chuyển duy
nhất health-extraction shard vào `_tools/context_memory/test_health_extraction.py`.
Neo `ROOT` đổi từ `parents[1]` sang `parents[2]`; current `focused_shard` caller
trong `module-topology.json` đã trỏ sang path nested và được xác minh tồn tại. Eval
registry không có literal path này nên không cần mutation; task-ledger segment và
handoff lịch sử giữ nguyên. Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong
shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `10/10`; Context Memory aggregate
đạt `55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `213/420` source/test, `22/100`
documentation và zero data growth; root cardinality giảm `103 -> 102`, không thêm
root file và chỉ bỏ `test-context-memory-health-extraction.py`. Không có Context
Memory health runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-B1 chỉ là **NAV-CM-B2** evidence-extraction
shard. B3–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-B2 Final Review

NAV-CM-B2 trên base `bb3049ab5f8c2ca065c3bf015f91396d3754212f` đã chuyển duy
nhất evidence-extraction shard vào
`_tools/context_memory/test_evidence_extraction.py`. Neo `ROOT` đổi từ
`parents[1]` sang `parents[2]`; current `focused_shard` caller trong
`module-topology.json` đã trỏ sang path nested và được xác minh tồn tại. Eval
registry không có literal path này nên không cần mutation; task-ledger segment và
handoff lịch sử giữ nguyên. Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong
shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `10/10`; Context Memory aggregate
đạt `55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `344/420` source/test, `24/100`
documentation và zero data growth; root cardinality giảm `102 -> 101`, không thêm
root file và chỉ bỏ `test-context-memory-evidence-extraction.py`. Không có Context
Memory evidence runtime/API/UX mutation, compatibility wrapper hoặc automatic
retry.

Exact next sau durable handoff NAV-CM-B2 chỉ là **NAV-CM-B3** evidence-batch shard.
B4–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-B3 Final Review

NAV-CM-B3 trên base `cd7d7df545964e331046da2e42b7baa006da1903` đã chuyển duy
nhất evidence-batch shard vào `_tools/context_memory/test_evidence_batch.py`. Neo
`ROOT` đổi từ `parents[1]` sang `parents[2]`; current `focused_shard` caller trong
`module-topology.json` đã trỏ sang path nested và được xác minh tồn tại. Eval
registry không có literal path này nên không cần mutation; task-ledger segment và
handoff lịch sử giữ nguyên. Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong
shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `8/8`; Context Memory aggregate đạt
`55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `291/420` source/test, `22/100`
documentation và zero data growth; root cardinality giảm `101 -> 100`, không thêm
root file và chỉ bỏ `test-context-memory-evidence-batch.py`. Không có Context Memory
git-batch runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-B3 chỉ là **NAV-CM-B4** handoff-validation
shard. B5–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-B4 Final Review

NAV-CM-B4 trên base `710a85eacb006bc3b3f290dc3971c9adc152dd88` đã chuyển duy
nhất handoff-validation shard vào
`_tools/context_memory/test_handoff_validation.py`. Neo `ROOT` đổi từ `parents[1]`
sang `parents[2]`; current `focused_shard` caller trong `module-topology.json` đã
trỏ sang path nested và được xác minh tồn tại. Eval registry không có literal path
này nên không cần mutation; task-ledger segment và handoff lịch sử giữ nguyên. Ruff
formatter chỉ chuẩn hóa wrap dòng legacy trong shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `8/8`; Context Memory aggregate đạt
`55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `255/420` source/test, `23/100`
documentation và zero data growth; root cardinality giảm `100 -> 99`, không thêm
root file và chỉ bỏ `test-context-memory-handoff-validation.py`. Không có Context
Memory handoff-validation runtime/API/UX mutation, compatibility wrapper hoặc
automatic retry.

Exact next sau durable handoff NAV-CM-B4 chỉ là **NAV-CM-B5** deep-batch shard.
B6–B7, NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt
`cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CM-B5 Final Review

NAV-CM-B5 trên base `18d2901f5ff68cc977f8908e75a64c739020a5d0` đã chuyển duy
nhất deep-batch shard vào `_tools/context_memory/test_deep_batch.py`. Neo `ROOT`
đổi từ `parents[1]` sang `parents[2]`; hai current `deep_batch_shard` caller trong
`module-topology.json` đã trỏ sang path nested và được xác minh tồn tại. Eval
registry không có literal path này nên không cần mutation; task-ledger segment và
handoff lịch sử giữ nguyên. Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong
shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `8/8`; Context Memory aggregate đạt
`55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `243/420` source/test, `22/100`
documentation và zero data growth; root cardinality giảm `99 -> 98`, không thêm root
file và chỉ bỏ `test-context-memory-deep-batch.py`. Không có Context Memory deep-batch
runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-B5 chỉ là **NAV-CM-B6** deep-cache shard. B7,
NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt `cli-schema-topology` vẫn
thuộc NAV-X.

## NAV-CM-B6 Final Review

NAV-CM-B6 trên base `32811e379db83ba88b2a7ecf0b607cbaf78e7e8c` đã chuyển duy
nhất deep-cache shard vào `_tools/context_memory/test_deep_cache.py`. Neo `ROOT`
đổi từ `parents[1]` sang `parents[2]`; Ruff formatter chỉ chuẩn hóa wrap dòng legacy
trong shard, không đổi hành vi. Inventory xác nhận `module-topology.json` và eval
registry không có current literal caller nên không cần mutation; task-ledger segment,
handoff lịch sử và base path trong active claim được giữ nguyên như bằng chứng.

Final Review: **PASS**. Focused shard giữ parity `8/8`; Context Memory aggregate đạt
`55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `237/420` source/test, `21/100`
documentation và zero data growth; root cardinality giảm `98 -> 97`, không thêm root
file và chỉ bỏ `test-context-memory-deep-cache.py`. Không có Context Memory
deep-cache runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

Exact next sau durable handoff NAV-CM-B6 chỉ là **NAV-CM-B7** deep-receipt shard.
NAV-CP, NAV-DOM, NAV-X và P2a2b tiếp tục blocked; debt `cli-schema-topology` vẫn
thuộc NAV-X.

## NAV-CM-B7 Final Review

NAV-CM-B7 trên base `ab321bde80a2cfa69ca18d13ae9c21debad0e0cf` đã chuyển duy
nhất deep-receipt shard vào `_tools/context_memory/test_deep_receipt.py`. Neo `ROOT`
đổi từ `parents[1]` sang `parents[2]`; current `focused_shard` caller trong
`module-topology.json` đã trỏ sang nested path và path được xác minh tồn tại. Eval
registry không có literal caller; task-ledger segment và handoff lịch sử giữ nguyên.
Ruff formatter chỉ chuẩn hóa wrap dòng legacy trong shard, không đổi hành vi.

Final Review: **PASS**. Focused shard giữ parity `5/5`; Context Memory aggregate đạt
`55/55`. Documentation governance và phase-review contract đều `6/6`, capacity
contract `10/10`, portable paths `12/12`; Ruff/format sạch, Pyright không có lỗi và
py_compile đạt. Capacity replay là `ADMITTED` tại `128/420` source/test, `21/100`
documentation và zero data growth; root cardinality giảm `97 -> 96`, không thêm root
file và chỉ bỏ `test-context-memory-deep-receipt.py`. Không có Context Memory
deep-receipt runtime/API/UX mutation, compatibility wrapper hoặc automatic retry.

NAV-CM kết thúc sau durable handoff NAV-CM-B7. Exact next chỉ là inventory và phân rã
bounded **NAV-CP** trên refreshed base; NAV-DOM, NAV-X và P2a2b tiếp tục blocked, còn
debt `cli-schema-topology` vẫn thuộc NAV-X.

## NAV-CP inventory và nested decomposition

Inventory read-only trên base `6b637c7c431111c89f201c125e8b52ef6285f79d`
xác nhận root `_tools` còn `96` file. Family Continuity portability có đúng `28`
file trực tiếp: `11` file W5/BR5 và `17` file W6. Hai compatibility aggregate
`test-continuity-portability.py` và `test-continuity-portability-w6.py` tiếp tục ở
root; `26` file còn lại là migration candidate, tổng `5.775` dòng. Terminal
cardinality riêng của NAV-CP là `96 -> 70`; file mới do reshard chỉ được nested và
không làm tăng direct-root set.

| Family hiện tại | File / dòng | Case hoặc vai trò | Disposition |
| --- | ---: | ---: | --- |
| W5 aggregate | `1 / 648` | `83` case registry | Giữ stable root aggregate |
| W5 bounded shard | `2 / 445` | `2 + 9` | Move từng leaf |
| BR5 restore focused shard | `2 / 381` | `7 + 8` | Move vào `continuity_portability_restore/` |
| W5 oversized shard | `3 / 1.981` | `17 + 32 + 23` | Reshard trước, không direct-move |
| Shared harness/config | `3 / 540` | support/supervisor/Pyright | Migration bridge hữu hạn |
| W6 aggregate | `1 / 238` | `6` registry case | Giữ stable root aggregate |
| W6 executable driver/proof | `11 / 2.078` | mỗi proof tối đa `10` | Move từng leaf |
| W6 generation focused shard | `2 / 239` | `8 + 10` | Move từng leaf |
| W6 deferred registry shard | `3 / 111` | `0` executable | Một metadata-placement leaf |

Baseline có watchdog xác nhận W5 retention `17/17`, path-security `9/9`,
CLI-integration `2/2`, restore stage-plan `7/7`, restore target-analysis `8/8`,
generation-contract `8/8` và migration-chain `10/10`. Registry W5 vẫn khóa đúng
`83` case với hash
`a1348e12a9e7777c20bcc857a6f4ec7eea69d9675e822976a9391d0948e837be`;
registry W6 có `6` case, trong đó `3` executable và `3` deferred, hash
`711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`.
Hai lượt export/restore và lượt W6 aggregate đã chạy trong watchdog nhưng output
orchestrator bị detach trước terminal result; chúng không được dùng làm PASS evidence
và không được auto-retry trong inventory này.

### Capacity result: STOP_AND_SPLIT

Contract cũ “tối đa sáu migration child” không thể được hiểu là sáu executable leaf.
Ba shard W5 đã tự vượt ceiling trước mutation:

- `test-continuity-portability-retention-archive.py`: `486` dòng, `17` case;
- `test-continuity-portability-export.py`: `776` dòng, `32` case;
- `test-continuity-portability-restore.py`: `719` dòng, `23` case.

Direct move bất kỳ file nào trong ba file trên sẽ vượt `420` dòng hoặc `10` case.
NAV-CP vì vậy là coordination parent với sáu sub-plan tối đa tám node; mỗi
implementation leaf vẫn giữ tối đa tám non-generated path, `420` dòng source/test,
`10` executable case, timeout `120s`, heartbeat `5s`, process-tree kill và zero
automatic retry. Reshard và placement là checkpoint tách biệt; không task nào vừa
đổi case partition vừa đóng toàn family.

### Graph sáu sub-plan

| Sub-plan | Tối đa node | Nội dung bounded |
| --- | ---: | --- |
| NAV-CP-A | `8` | topology bootstrap, support bridge, supervisor/config và bốn shard nhỏ |
| NAV-CP-B | `2` | retention `17` case: split tối đa `10/7`, rồi move residual |
| NAV-CP-C | `8` | export `32` case: mục tiêu bốn shard `8/8/8/8`, tách nhỏ hơn nếu line ceiling yêu cầu |
| NAV-CP-D | `6` | restore `23` case: mục tiêu ba shard `8/8/7`, tách nhỏ hơn nếu line ceiling yêu cầu |
| NAV-CP-E | `8` | Windows-path và dependency-order proof/driver |
| NAV-CP-F | `7` | stale-lock, generation, deferred metadata và terminal bridge cleanup |

NAV-CP-A chạy A0 trước các sub-plan khác; A1 tạo bridge tạm rồi các leaf chỉ chuyển
caller của chính chúng. B/C/D/E chạy sau bridge và có thể checkpoint tuần tự. F1–F6
chạy sau các dependency tương ứng; F7 chỉ chạy khi toàn bộ caller đã dùng nested
support. NAV-CP parent chỉ là index điều phối, không có claim source toàn graph.

#### NAV-CP-A — navigation và bounded W5 leaves

| Node | Outcome duy nhất | Current artifact |
| --- | --- | --- |
| A0 | Tạo `continuity_portability/topology.json` và one-hop root index, zero move | Hai topology path |
| A1 | Chuyển support implementation nested, giữ root re-export bridge có expiry F7 | `test_continuity_portability_support.py` |
| A2 | Move supervisor, cập nhật đúng hai aggregate import | `test_continuity_portability_supervisor.py` |
| A3 | Move Pyright config; include hai aggregate root và nested shards | `test-continuity-portability.pyrightconfig.json` |
| A4 | Move CLI-integration shard | `test-continuity-portability-cli-integration.py` |
| A5 | Move path-security shard | `test-continuity-portability-path-security.py` |
| A6 | Move stage-plan proof vào restore domain | `test-continuity-portability-restore-stage-plan.py` |
| A7 | Move target-analysis proof vào restore domain | `test-continuity-portability-restore-target-analysis.py` |

A1 là ngoại lệ migration bridge tạm, không phải stable facade hoặc root exception.
Bridge phải re-export một chiều từ nested canonical support, có source-identity/parity
proof, không chứa behavior riêng và bị F7 xóa. Nếu một leaf không thể cập nhật caller
trong tám path, leaf đó trả `STOP_AND_SPLIT`; không kéo thêm caller vào A1.

#### NAV-CP-B/C/D — reshard W5 trước placement

B1 tách một retention shard nested không quá `10` case và giữ residual root không quá
`10`; B2 move residual và cập nhật aggregate/topology. C1–C3 lần lượt tách ba export
bucket nested theo scenario boundary, mỗi bucket tối đa `8` case; C4 move residual
bucket thứ tư. D1–D2 tách hai restore bucket tối đa `8` case; D3 move residual tối đa
`7` case. Mỗi extraction phải khóa tổng case ID/hash trước và sau, không duplicate,
không bỏ case, không đổi deferred registry và chỉ chạy selected shard của checkpoint
cộng aggregate parity khi terminal sub-plan.

Exact bucket phải được inventory theo scenario/case ID tại đầu B1/C1/D1. Giới hạn
`10/7`, `8/8/8/8` và `8/8/7` là ceiling, không phải quyền cắt giữa một scenario có
shared fixture hoặc ép số dòng vượt `420`; nếu scenario không vừa, node lại
`STOP_AND_SPLIT` thành extraction nhỏ hơn mà không tăng depth quá ba.

##### NAV-CP-B1 — exact retention bucket

Tại base `5d931cd0982051e0cedb58250a14f9f3f08ab222`, shard retention gốc có
`486` dòng và baseline `17/17`. Case-set hash là
`ce2504cc1a4db266a84cb9d47d2321685a114d3b115950b9320891e5c2ebc083`;
registry hash theo thứ tự là
`0f2a4e2bc8b4be12cb29227556941a5f4b029a6f5160ec3b39cdd8a895022997`.
B1 khóa partition theo nguyên scenario như sau:

- nested `retention-policy-bounds`: `retention-policy-contract` (`1`),
  `retention-baseline-and-git-bounds` (`6`) và `retention-traversal-bounds` (`2`),
  tổng `9` case;
- residual root `retention-archive`: `archive-lifecycle-and-provenance` (`7`) và
  `schema-runtime-field-parity` (`1`), tổng `8` case.

Aggregate chạy nested trước residual để giữ nguyên thứ tự registry và cả hai hash;
không scenario nào bị cắt. Cả hai leaf đều nằm dưới ceiling `420` dòng. Phương án
tách riêng archive `7` case bị loại vì sẽ đảo vị trí schema/archive khi chạy hai
shard, làm mất parity thứ tự dù case-set vẫn đủ.

##### NAV-CP-C1 — exact export bundle contract bucket

Tại base `9b8ce2474518fdfb8cce47dc9661d700352ca584`, shard export gốc có
`776` dòng, `32` case và SHA-256
`978337fa6552fb7a24ca80ec2e6857e63f47c73d24bd470cd5217a9e1a2c3872`.
Case-set hash là
`a2c74d187298478a5cabc021c13503dd0555b3b79e056ea6b05f9c0e8bb3c2f8`;
registry hash theo thứ tự là
`638a7dd6f7c0a61ce1d16773cb235fc10643c46759d182f6c00b2ba8d3813114`.
Inventory khóa năm scenario lần lượt ở `20/5/3/3/1` case, với span nguồn
`36–458`, `461–567`, `570–680`, `683–700` và `703–753`.

Scenario đầu tự vượt cả ceiling `8` case lẫn `420` dòng nên C1 không thể giữ nguyên
scenario boundary. Architecture challenge cho phép cắt đúng prefix tám case cùng
fixture bất biến thành nested `export-bundle-contract`:

- deterministic manifest, confirmation gate và strict self-verifying bundle;
- external receipt provenance và forged-receipt rejection;
- CRLF/binary byte parity, destination non-overwrite và tampered-payload rejection.

Residual root `export` còn `24` case, bắt đầu từ
`extra-bundle-file-is-rejected`, và tự dựng bundle fixture tối thiểu trong process
riêng. Aggregate chạy nested trước residual, giữ nguyên registry order, case-set và
hai hash; không chia sẻ mutable fixture hoặc thay đổi product/API/UX. C1 chỉ yêu cầu
leaf mới nằm dưới `8` case và `420` dòng; các bucket C2–C4 tiếp tục giảm residual
theo graph đã khóa.

##### NAV-CP-C2 — export bundle adversarial guards bucket

Tại base `e817e88d54f9f1077b780e274cd3bba5951e4e2b`, residual root có `672`
dòng, `24` case và SHA-256
`e1d4f10545065168e41691f77d3600b6bf675ed3a6b6ca917e5e7172adb04e05`.
C2 lấy đúng prefix tám case tiếp theo của registry: extra-file, storage redirect,
traversal, Windows drive, UNC, bundle symlink, bundle-root symlink và injected target
không thuộc provider authority. Bucket này dùng một bundle fixture biệt lập và được
đặt tại nested `export-bundle-adversarial-guards`; không chia sẻ state với residual.

Residual root còn đúng `16` case, bắt đầu từ
`self-consistent-provider-omission-is-rejected`, và tự dựng bundle fixture mới cho
bốn source-closure/bound case đầu. Aggregate chạy C1, C2 rồi residual để giữ nguyên
case-set hash `a2c74d187298478a5cabc021c13503dd0555b3b79e056ea6b05f9c0e8bb3c2f8`
và ordered registry hash
`638a7dd6f7c0a61ce1d16773cb235fc10643c46759d182f6c00b2ba8d3813114`.
C2 không đổi behavior/API/UX; C3 và C4 vẫn là claim độc lập.

##### NAV-CP-C3 — export source closure và plan guards bucket

Tại base `de53a54695b9038831a98ed376a88e1de87fd1f7`, residual root có `496`
dòng, `16` case và SHA-256
`353216014610dca78ed8e9a259673fc59fb25f37efdd9d6f06e262ea8b6b0fd9`.
Inventory khóa năm scenario theo thứ tự `4/5/3/3/1`. Hai scenario đầu cộng
`9` case nên không thể cùng nằm trọn trong ceiling `8`; chỉ lấy scenario đầu sẽ để
residual C4 còn `12` case và vi phạm partition `8/8/8/8` đã khóa.

C3 vì vậy lấy đúng tám case kế tiếp: toàn bộ bốn source-closure/bound case và bốn
plan/lock guard đầu qua symlink-drift. Case thứ năm
`missing-context-transitive-source-blocks-export` được cô lập lại bằng fixture mới ở
đầu residual, không chia sẻ mutable state với shard nested
`export-source-and-plan-guards`. Shard mới có `287` dòng; residual root còn đúng
`8` case trong `262` dòng.

Aggregate chạy C1, C2, C3 rồi residual để giữ nguyên case-set hash
`a2c74d187298478a5cabc021c13503dd0555b3b79e056ea6b05f9c0e8bb3c2f8`
và ordered registry hash
`638a7dd6f7c0a61ce1d16773cb235fc10643c46759d182f6c00b2ba8d3813114`.
C3 không đổi behavior/API/UX; aggregate terminal và move residual chỉ thuộc C4.

##### NAV-CP-C4 — export cleanup và privacy placement

Tại base `6b63574a182d01840d6145d655ec24b1796207b4`, residual root có đúng
`262` dòng, `8` case và SHA-256
`7bd3fa0496f8993e947c0ab2a45d4211dc03bc5890c4b12925347ea0c9a46f77`.
C4 chuyển nguyên bốn scenario `1/3/3/1` case sang nested
`export-cleanup-and-privacy`: missing transitive context source, rollback/cleanup
recovery, privacy payload fixtures và privacy signature matrix. Chỉ shard identity,
canonical nested support import và aggregate caller path thay đổi; test predicate,
product behavior, API và UX không đổi.

Aggregate cuối cùng chạy bốn nested shard C1–C4 theo thứ tự `8/8/8/8`; root export
entry obsolete bị xóa khỏi registry/topology và root cardinality giảm `89` xuống
`88`. Acceptance yêu cầu focused C4 `8/8`, một terminal export-group `32/32`,
case-set hash
`a2c74d187298478a5cabc021c13503dd0555b3b79e056ea6b05f9c0e8bb3c2f8`
và ordered registry hash
`638a7dd6f7c0a61ce1d16773cb235fc10643c46759d182f6c00b2ba8d3813114`.
Focused C4 đã pass `8/8`; terminal export-group duy nhất đã pass `32/32` trong
`38.922` giây với heartbeat, process-tree timeout, một attempt và zero retry.
Capacity replay đạt `266/340` source-test, `24/60` documentation và không có path
vi phạm; Pyright `0/0/0`, documentation `6/6`, phase-review `6/6` và portable paths
`12/12` đều sạch.

##### NAV-CP-D1 — restore admission và backup guards extraction

Tại base `b5e39e781bbdbf9702039569e4af0a3610b062b3`, restore root có `719`
dòng, `23` case và SHA-256
`b5fcfd04581f7509840a6842790fa3e1632e5c1bb76325874cc8aaa35e76627a`.
Inventory khóa bảy scenario theo thứ tự `2/1/1/1/11/6/1`, với span nguồn
`39–83`, `86–120`, `123–148`, `151–215`, `218–503`, `506–672` và
`675–694`. Case-set hash là
`faef974588cd47c8b0eb630e62482fc339160e307e51526f8864d5e31a40d963`;
ordered registry hash là
`8e78dfec802fb891c8b9931a5067a7ede176650939c4f47fcbb46384e0968aed`.

Scenario apply/receipt `11` case tự vượt ceiling `8`, nên D1 lấy đúng prefix tám
case: năm admission/path-safety case đầu và ba apply/backup case qua tamper/missing
backup payload. Fixture apply/backup được dựng độc lập trong nested
`restore-admission-and-backup-guards`; residual root dựng fixture mới và bắt đầu từ
`restore-receipt-detects-extra-backup-file`. Partition còn lại khóa D2 đúng tám
receipt/drift case và D3 đúng bảy rollback/bounded-diff case, tạo `8/8/7` mà không
đổi thứ tự registry, product behavior, API hoặc UX.

Shard D1 có `318` dòng và root residual còn `466` dòng/`15` case. Focused D1 đạt
`8/8` trong `28.259` giây; residual sau remediation assertion-placement đạt `15/15`
trong `44.941` giây. Cả hai terminal result dùng timeout `120s`, heartbeat `5s`,
process-tree enforcement, một attempt và zero automatic retry. Static contract khóa
đúng `23` unique case, hai hash nêu trên, topology/support một chiều và root
cardinality `88→88`. Restore-group terminal `23/23` vẫn thuộc D3, không phải
acceptance command của D1. Capacity replay đạt `334/340` source-test và `30/80`
documentation; Pyright `0/0/0`, documentation `6/6`, phase-review `6/6`, portable
paths `12/12`, manifest provenance `10/10` và Core `382/382` đều sạch.

##### NAV-CP-D2 — restore receipt và drift guards extraction

Tại base `d5672a0deb6d278ca0f0a7d40b519fdda0e69f3e`, residual restore có
`466` dòng và partition scenario `8/6/1`. D2 chuyển nguyên scenario tám case
`restore-receipt-and-drift`, từ
`restore-receipt-detects-extra-backup-file` đến
`restore-plan-rejects-target-drift-before-write`, sang nested
`restore-receipt-and-drift`; không cắt fixture hoặc đổi predicate.

Architecture challenge không có blocker. Material risk là shared mutable fixture,
aggregate/topology order và partial registry update; control là fixture độc lập trong
mỗi process, canonical nested support import, AST parity với base, static partition
`8/8/7`, case-set SHA-256
`faef974588cd47c8b0eb630e62482fc339160e307e51526f8864d5e31a40d963`
và ordered registry SHA-256
`8e78dfec802fb891c8b9931a5067a7ede176650939c4f47fcbb46384e0968aed`.
Không có product, UX, API, schema hoặc runtime behavior mutation.

Shard D2 có `260` dòng; root residual D3-prep còn `232` dòng và đúng bảy case.
Focused D2 đạt `8/8` trong `13.253` giây, residual độc lập đạt `7/7` trong
`32.494` giây. Cả hai dùng timeout `120s`, heartbeat `5s`, process-tree
enforcement, một attempt và zero automatic retry. Restore-group terminal `23/23`
vẫn thuộc D3; D2 chỉ khóa deterministic registry parity và hai process độc lập.

Capacity replay đạt `276/320` dòng source-test và `32/80` dòng documentation,
root cardinality giữ `88→88`. Ruff policy-aligned, format, compile và Pyright
`0/0/0` sạch; documentation `6/6`, phase-review `6/6`, portable paths `12/12`,
capacity contract `10/10`, manifest provenance `10/10` và Core `383/383` đều
PASS. Final Review: **PASS_AFTER_REMEDIATION** sau khi sửa line-count documentation
từ số trước formatter; không còn blocker/material finding trong D2. D3 tiếp tục sở
hữu placement residual cùng terminal restore-group `23/23`.

##### NAV-CP-D3 — restore rollback và bounded-diff placement

Tại base `2c0d713e842ea874162a0644bfac517c4699e636`, root residual có `232`
dòng và đúng bảy case: sáu rollback/failure-injection cùng một bounded-diff.
D3 chuyển nguyên hai scenario sang canonical nested shard
`restore-rollback-and-diff-bounds`, đổi aggregate/topology atomically và xóa root
entry `reshard-before-placement` đã obsolete. Root cardinality vì vậy giảm `88→87`;
không có product, UX, API, schema hoặc runtime behavior mutation.

Architecture challenge không có blocker. Material risk là stale bridge import,
direct root caller hoặc registry update một phần; control là canonical nested support
import, AST parity với base, root-absence assertion, aggregate dependency order
`8/8/7`, case-set SHA-256
`faef974588cd47c8b0eb630e62482fc339160e307e51526f8864d5e31a40d963`
và ordered registry SHA-256
`8e78dfec802fb891c8b9931a5067a7ede176650939c4f47fcbb46384e0968aed`.

Focused pre-execution đầu tiên bị chặn trước mọi case do placement còn sót bridge
import cũ và thiếu `TOOLS_DIR`; remediation chuyển sang canonical support import và
bổ sung static import assertion. Focused sau remediation đạt `7/7` trong `31.377`
giây. Terminal restore-group duy nhất đạt `23/23` trong `71.426` giây, với shard
duration lần lượt `27.870`, `12.023` và `31.417` giây. Mọi execution dùng timeout
`120s`, heartbeat `5s`, process-tree enforcement, một attempt và zero automatic
retry.

Shard D3 cuối có `242` dòng. Capacity replay đạt `242/320` dòng source-test và
`34/80` dòng documentation; root removal là direct-file change duy nhất.
Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; documentation `6/6`,
phase-review `6/6`, portable paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và Core `383/383` đều PASS.
Final Review: **PASS_AFTER_REMEDIATION** vì stale bridge import được phát hiện trước
case execution, sửa trong scope và khóa bằng static contract; không còn blocker hay
material finding mở trong D3. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn
là P3c.

#### NAV-CP-E — W6 executable families

E1–E4 lần lượt move Windows export `206/7`, archive `227/8`, restore `182/10` và
driver `138/1`. E5–E8 lần lượt move dependency primitive `154/10`, plan `254/10`,
apply `233/8` và driver `138/1`. Proof đi trước driver; driver leaf cập nhật aggregate
registry và relative filename. Mỗi leaf phải chứng minh focused count, caller path,
support import, topology reachability và root ratchet giảm đúng một.

##### NAV-CP-E1 — Windows export proof placement

Tại base `db52dd18cc4fc3ffbd0cccffae8032214bd147ec`, root Windows export
proof có `206` dòng và đúng bảy case collision-admission. E1 chuyển nguyên
`InventoryHarness` cùng bốn function/predicate sang canonical nested shard
`test_windows_path_export.py`; chỉ thêm nested import bootstrap, đổi support import,
driver relative caller và topology path. Product, UX, API, schema và case behavior
không đổi; Windows archive/restore và driver terminal vẫn thuộc E2–E4.

Architecture challenge không có blocker. Material risk là direct root caller,
bridge support hoặc topology cập nhật một phần; control là AST parity với base cho
toàn bộ class/function, driver tuple khóa exact path/case count, canonical support
import, obsolete-root absence và root-cardinality assertion `87→86`.

Focused E1 đạt `7/7` trong `1.622` giây với timeout `120s`, heartbeat `5s`, một
attempt và zero automatic retry. Shard cuối có `211` dòng; không chạy Windows driver
aggregate vì terminal family proof thuộc E4. Capacity replay đạt `211/300` dòng
source-test và `24/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; documentation `6/6`,
phase-review `6/6`, portable paths `12/12` và capacity contract `10/10` đều PASS.
Final Review: **PASS**; không có blocker hoặc material finding mở trong E1.
Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E2 — Windows archive proof placement

Tại base `9306caf954697e5685cea9648150a6ecf1b9afc8`, root Windows archive
proof có `227` dòng, mode `0755`, SHA-256 `735e5e483551618c5bccc19d3073db3ab3c1f44f7c31efbc7878116204999748`
và đúng tám case collision-admission. Baseline focused đạt `8/8` trong `1.128`
giây. E2 chuyển nguyên `ArchiveBuilderHarness` cùng bốn function sang canonical
nested shard `test_windows_path_archive.py`; chỉ thêm nested import bootstrap, đổi
support import, driver relative caller, topology path và mode portable `0644`.

Architecture challenge không có blocker. Material risk là archive caller, support
bridge hoặc topology bị cập nhật một phần; control là AST parity với base cho toàn
bộ class/function, driver tuple khóa exact path/case count, canonical support import,
obsolete-root absence và root-cardinality assertion `86→85`.

Focused sau placement đạt `8/8` trong `1.173` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `232` dòng; không chạy
Windows driver aggregate vì terminal family proof thuộc E4. Capacity replay đạt
`232/320` dòng source-test và `27/80` dòng documentation, không có offending
path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch. Một invocation Ruff
trực tiếp trả exit `0` nhưng supervisor fail-close vì command không xuất JSON; adapter
JSON canonical xác nhận lại cùng command là PASS, không có source remediation hoặc
automatic retry. Documentation, phase-review, portable paths, capacity contract và
manifest provenance đều PASS. Final Review: **PASS**; không có blocker hoặc material
finding mở trong E2. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E3 — Windows restore proof placement

Tại base `169af3402b35e68c1d1724c9a9b5a7d70fdea86b`, root Windows restore
proof có `182` dòng, mode `0755`, SHA-256
`2da3f41a24917a7017965c9b0622e6af890bc76c1ce7e8465cf709ab83f20c5f`
và đúng mười case collision-admission. Baseline đầu tiên gặp
`PORTABILITY_PLAN_EXPIRED` sau khi phiên bị gián đoạn; probe độc lập chứng minh TTL
contract vẫn đúng `900` giây, còn `898.934` giây ngay trước apply và apply thành
công. Lượt baseline có chủ đích sau chẩn đoán đạt `10/10` trong `10.851` giây;
không sửa behavior hoặc tự động retry.

E3 chuyển nguyên sáu function sang canonical nested shard
`test_windows_path_restore.py`; chỉ thêm nested import bootstrap, đổi support import,
driver relative caller, topology path và mode portable `0644`. Product, UX, API,
schema và case behavior không đổi; Windows driver terminal vẫn thuộc E4.

Challenge không có blocker. Material risk là restore caller, support bridge hoặc
topology cập nhật một phần, cùng wall-clock jump hiếm tại boundary plan/apply; control
là AST parity với base cho toàn bộ function, driver tuple khóa exact path/case count,
canonical support import, obsolete-root absence, root-cardinality `85→84` và probe
TTL tách biệt khỏi acceptance behavior.

Focused sau placement đạt `10/10` trong `10.765` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `187` dòng; không chạy
Windows driver aggregate vì terminal family proof thuộc E4. Capacity replay đạt
`187/280` dòng source-test và `34/80` dòng documentation, không có offending
path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/support/root ratchet. Documentation `6/6`, phase-review `6/6`,
portable paths `12/12`, capacity contract `10/10` và manifest provenance `10/10`
đều PASS. Final Review: **PASS**; không có blocker hoặc material finding mở trong
E3. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E4 — Windows driver placement và terminal family proof

Tại base `51797dec8cf8d66c12450c3da4ca89cd2dd87b50`, root Windows driver có
`138` dòng, mode `0755`, SHA-256
`acf2eaa3c2fab41eace87b5c25ed9be5341aff1ca5ee7c353fe2716a79bbf4d8`
và điều phối đúng ba proof export `7`, archive `8`, restore `10`. E4 chuyển nguyên
bốn function cùng `CASE`/`PROOFS` sang canonical nested driver
`continuity_portability/test_windows_path.py`; chỉ đổi `TOOLS_DIR` lên tools parent,
aggregate registry, topology và mode portable `0644`. Product, UX, API, schema và
case behavior không đổi; root cardinality giảm `84→83`.

Architecture challenge không có blocker. Material risk là W6 registry còn caller
cũ, nested driver resolve proof sai parent, topology cập nhật một phần hoặc
JSON-lines bị đọc nhầm thành một JSON document. Control là AST/metadata parity,
exact aggregate caller, exact topology dependency/entry/focused shard, obsolete-root
absence, event-stream adapter bắt buộc parse đủ mọi event và terminal
`shard_result.ok`, cùng root ratchet `84→83`.

Baseline invocation trực tiếp qua single-document supervisor adapter trả protocol
failure dù child exit `0`, vì driver chủ ý phát JSON-lines. Event-stream adapter
canonical sau đó xác nhận `7` event, zero parse error và terminal aggregate `1/1`;
ba proof lần lượt đạt `7/7`, `8/8`, `10/10` trong `1.859`, `1.276`, `11.538`
giây. Đây là protocol-adapter correction, không có source remediation hoặc
automatic retry.

Terminal aggregate sau placement tiếp tục đạt `1/1`, ba proof `3/3` và mọi case
`7/7 + 8/8 + 10/10`; duration lần lượt `1.742`, `1.080`, `11.423` giây, tổng
supervised `14.362` giây. Execution dùng timeout `120s`, heartbeat `5s`, một
attempt và zero automatic retry. Driver cuối giữ đúng `138` dòng.

Capacity replay đạt `138/240` dòng source-test và `38/80` dòng documentation,
không có offending path. Ruff policy-aligned, format, compile và Pyright `0/0/0`
sạch; static contract khóa AST/metadata, caller/topology, mode, obsolete-root absence
và cardinality. Documentation `6/6`, phase-review `6/6`, portable paths `12/12`,
capacity contract `10/10`, manifest provenance `10/10` và Core `383/383` đều PASS.
Final Review: **PASS**; không có blocker hoặc material finding mở trong E4.
Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E5 — dependency-order primitive placement

Tại base `8059e860a53afd47ade986bfac6646c0c957dfd2`, root dependency-order
primitive có `154` dòng, mode `0755`, SHA-256
`6f88d7d68d4514d7c2db366bb7cd7e7584f9aa2f19cdd88eb43c02f4f7b2e3df`
và đúng mười case stable ordering/fail-closed. Baseline focused đạt `10/10` trong
`0.064` giây.

E5 chuyển nguyên ba helper cùng `main` sang canonical nested shard
`test_dependency_order_primitive.py`; chỉ thêm tools-root import bootstrap, đổi
dependency driver relative caller, topology path và mode portable `0644`. Product,
UX, API, schema và case behavior không đổi; dependency plan/apply/driver vẫn thuộc
E6–E8 và root cardinality giảm `83→82`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root dependency module, driver tuple còn filename cũ hoặc topology cập nhật một
phần; control là AST parity cho cả bốn function, exact caller/case count, bootstrap
anchor, topology reachability, obsolete-root absence và root ratchet `83→82`.

Focused sau placement đạt `10/10` trong `0.066` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `160` dòng; không chạy
dependency driver aggregate vì terminal family proof thuộc E8. Capacity replay đạt
`160/240` dòng source-test và `30/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/import/root ratchet. Documentation `6/6`, phase-review `6/6`,
portable paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và
Core `383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc material
finding mở trong E5. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E6 — dependency-plan proof placement

Tại base `85ec366c9a015c92bb0dba532dd3527ff0a4d392`, root dependency-plan
proof có `254` dòng, mode `0755`, SHA-256
`7a1b918b1897c2fecc80379350bdf9311e4bbb6debb5ea6d43a6c0750400f903`
và đúng mười case dependency-plan/fail-closed. Baseline focused đạt `10/10` trong
`7.432` giây.

E6 chuyển nguyên `staged_inputs` và `main` sang canonical nested shard
`test_dependency_plan.py`; chỉ thêm tools-root import bootstrap, sửa source-root
anchor, chuyển sang canonical nested support, đổi dependency driver relative caller,
topology path và mode portable `0644`. Product, UX, API, schema và case behavior
không đổi; dependency apply/driver vẫn thuộc E7–E8 và root cardinality giảm `82→81`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root module/support, source-root anchor trỏ sai contract tree, driver tuple còn
filename cũ hoặc topology cập nhật một phần; control là AST parity cho cả hai
function, exact caller/case count, bootstrap và source anchor, canonical support,
topology reachability, obsolete-root absence và root ratchet `82→81`.

Focused sau placement đạt `10/10` trong `7.484` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `259` dòng; không chạy
dependency driver aggregate vì terminal family proof thuộc E8. Capacity replay đạt
`259/360` dòng source-test và `31/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/import/root ratchet. Documentation `6/6`, phase-review `6/6`,
portable paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và
Core `383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc material
finding mở trong E6. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E7 — dependency-apply proof placement

Tại base `efc6ba8b8460d88dc7f2354876bcc0ae635bb6a7`, root dependency-apply
proof có `233` dòng, mode `0755`, SHA-256
`22d2bcf5376f25c94dc155b6e7059aab0ea60113b54d849d0067b4cf79a14528`
và đúng tám case ordered apply/receipt/rollback. Baseline focused đạt `8/8` trong
`13.764` giây.

E7 chuyển nguyên bốn function cùng `main` sang canonical nested shard
`test_dependency_apply.py`; chỉ thêm tools-root import bootstrap, sửa source-root
anchor, chuyển sang canonical nested support, đổi dependency driver relative caller,
topology path và mode portable `0644`. Product, UX, API, schema và case behavior
không đổi; dependency driver terminal vẫn thuộc E8 và root cardinality giảm `81→80`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root module/support, source-root anchor trỏ sai receipt schema, driver tuple còn
filename cũ hoặc topology cập nhật một phần; control là AST parity cho cả bốn
function, exact caller/case count, bootstrap và source anchor, canonical support,
topology reachability, obsolete-root absence và root ratchet `81→80`.

Focused sau placement đạt `8/8` trong `13.717` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `238` dòng; không chạy
dependency driver aggregate vì terminal family proof thuộc E8. Capacity replay đạt
`238/340` dòng source-test và `31/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/import/root ratchet. Documentation `6/6`, phase-review `6/6`,
portable paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và
Core `383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc material
finding mở trong E7. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-E8 — dependency-order driver placement

Tại base `bbf28f7c6ff116ad17d71ba2442df5c1de21ab31`, root dependency-order
driver có `138` dòng, mode `0755`, SHA-256
`b688e81447a847694b47307c977b2c8ee73240fe0870f5a9833dfa17d38f22aa`
và điều phối đúng ba proof đã handoff. Baseline đạt driver `1/1`, proofs `3/3`
với case `10/10 + 10/10 + 8/8` trong `21.307` giây.

E8 chuyển nguyên `CASE`, `PROOFS` và bốn function sang canonical nested driver
`test_dependency_order.py`; chỉ sửa tools-root anchor, W6 aggregate caller,
topology path và mode portable `0644`. Product, UX, API, schema và behavior không
đổi; root cardinality giảm `80→79`, kết thúc trọn NAV-CP-E.

Architecture challenge không có blocker. Material risk là nested driver resolve
sai ba proof, W6 aggregate còn root filename hoặc topology chỉ đổi một phần;
control là AST parity cho bốn function cùng `CASE`/`PROOFS`, exact aggregate
caller, topology reachability, obsolete-root absence và root ratchet `80→79`.

Focused canonical driver đạt `1/1`, proofs `3/3` và case
`10/10 + 10/10 + 8/8` trong `21.298` giây. Terminal W6 aggregate đạt `1/1`,
proofs `3/3` trong `21.342` giây với timeout `120s`, heartbeat `5s`, một attempt
và zero automatic retry. Direct multi-event stream ban đầu không khớp outer
supervisor parser; command wrapper chuẩn xác nhận worker không có lỗi behavior.

Shard cuối có `138` dòng. Capacity replay đạt `138/240` dòng source-test và
`32/80` dòng documentation, không có offending path. Ruff policy-aligned, format,
compile và Pyright `0/0/0` sạch; static contract khóa AST/caller/topology/anchor/
root ratchet. Documentation `6/6`, phase-review `6/6`, portable paths `12/12`,
capacity contract `12/12`, manifest provenance `10/10` và Core `383/383` đều PASS.
Final Review: **PASS**; không có blocker hoặc material finding mở trong E8.
Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

#### NAV-CP-F — remaining W6 và terminal cleanup

F1–F3 move stale-lock primitive `164/10`, coordination `239/7` và driver `143/1`.
F4 move generation-contract `110/8`; F5 move migration-chain `129/10`. F6 move cùng
ba deferred metadata shard `37 + 37 + 37` dòng vì chúng có zero executable behavior,
nhưng vẫn khóa ba identity P2a/P2b/P2c riêng trong W6 registry. F7 xóa root support
bridge, chuyển aggregate caller cuối sang nested support, bỏ root glob tạm khỏi
Pyright config và chứng minh không còn current caller tới path cũ.

##### NAV-CP-F1 — stale-lock primitive placement

Tại base `ee9b20e2ad14089201a1280da83c12c2907ba277`, root stale-lock primitive
có `164` dòng, mode `0755`, SHA-256
`7cdf713b4b433ddd693fffcc5ccfa1359b1e03713dcb75858bdd9e07a71687dc`
và đúng mười case kernel lock/fail-closed. Baseline focused đạt `10/10` trong
`0.197` giây.

F1 chuyển nguyên năm function sang canonical nested shard
`test_stale_lock_primitive.py`; chỉ thêm tools-root import bootstrap, đổi stale-lock
driver relative caller, topology path và mode portable `0644`. Product, UX, API,
schema và lock behavior không đổi; F2 coordination/F3 driver vẫn tách riêng và root
cardinality giảm `79→78`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root lock module, child process mất moved `__file__`, driver tuple còn filename cũ
hoặc topology cập nhật một phần; control là AST parity cho cả năm function, child
path proof, exact caller/case count, bootstrap anchor, obsolete-root absence và root
ratchet `79→78`.

Focused sau placement đạt `10/10` trong `0.189` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `168` dòng; không chạy
stale-lock aggregate vì terminal family proof thuộc F3. Capacity replay đạt
`168/260` dòng source-test và `32/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/import/child/root ratchet. Documentation `6/6`, phase-review
`6/6`, portable paths `12/12`, capacity contract `12/12`, manifest provenance
`10/10` và Core `383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc
material finding mở trong F1. Cumulative Phase Review Gate chưa đến hạn, trigger
vẫn là P3c.

##### NAV-CP-F2 — stale-lock coordination placement

Tại base `585e8fc2ae16f3fbecaf63b296be821f9f356f0a`, root stale-lock coordination
proof có `239` dòng, mode `0755`, SHA-256
`ba1cdc60046bf644bd2e1f0517dfaf6a6dd415af678c599186426d0adb1fc59a`
và đúng bảy case three-domain lock coordination. Baseline focused đạt `7/7` trong
`1.809` giây.

F2 chuyển nguyên chín function cùng `CASES`/`main` sang canonical nested shard
`test_stale_lock_coordination.py`; chỉ thêm tools-root import bootstrap, chuyển
canonical nested support, sửa child `PYTHONPATH`, stale-lock driver relative caller,
topology path và mode portable `0644`. Product, UX, API, schema và lock behavior
không đổi; F3 driver vẫn tách riêng và root cardinality giảm `78→77`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root portability/lock module, crash child dùng sai `PYTHONPATH`, support/caller còn
bridge cũ hoặc topology cập nhật một phần; control là AST parity cho chín function,
crash/no-false-receipt contract, exact caller/case count, canonical support,
obsolete-root absence và root ratchet `78→77`.

Focused sau placement đạt `7/7` trong `1.798` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `243` dòng; không chạy
stale-lock aggregate vì terminal family proof thuộc F3. Capacity replay đạt
`243/360` dòng source-test và `32/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/caller/topology/import/support/child/root ratchet. Documentation `6/6`,
phase-review `6/6`, portable paths `12/12`, capacity contract `12/12`, manifest
provenance `10/10` và Core `383/383` đều PASS. Final Review: **PASS**; không có
blocker hoặc material finding mở trong F2. Cumulative Phase Review Gate chưa đến
hạn, trigger vẫn là P3c.

##### NAV-CP-F3 — stale-lock driver placement

Tại base `b35c4782bdf0897fc0d4729690ddf86dcf351773`, root stale-lock driver có
`143` dòng, mode `0755`, SHA-256
`0c8ebae07b28ee9635290454d162756b92a7b2ffa7044fcf2ecbb04447de2f2b`
và điều phối đúng bốn proof đã handoff. Baseline đạt driver `1/1`, proofs `4/4`
với case `10/10 + 6/6 + 6/6 + 7/7` trong `14.232` giây.

F3 chuyển nguyên `CASE`, `PROOFS` và bốn function sang canonical nested driver
`test_stale_lock.py`; chỉ sửa tools-root anchor, W6 aggregate caller, topology path
và mode portable `0644`. Product, UX, API, schema và lock behavior không đổi; root
cardinality giảm `77→76`, kết thúc trọn stale-lock family placement.

Architecture challenge không có blocker. Material risk là nested driver resolve
sai bốn proof, W6 aggregate còn root filename, topology cập nhật một phần hoặc
Context Memory mất current-phase evidence sau commit; control là AST parity cho bốn
function cùng `CASE`/`PROOFS`, exact aggregate caller, topology reachability,
obsolete-root absence, root ratchet `77→76` và transaction-safe evidence repair.

Focused canonical driver đạt `1/1`, proofs `4/4` và case
`10/10 + 6/6 + 6/6 + 7/7` trong `20.381` giây. Terminal W6 aggregate đạt `1/1`,
proofs `4/4` trong `20.409` giây với timeout `120s`, heartbeat `5s`, một attempt
và zero automatic retry.

Shard cuối có `143` dòng. Capacity replay đạt `143/240` dòng source-test và
`32/80` dòng documentation, không có offending path. Ruff policy-aligned, format,
compile và Pyright `0/0/0` sạch; static contract khóa AST/caller/topology/anchor/
root ratchet. Documentation `6/6`, phase-review `6/6`, portable paths `12/12`,
capacity contract `10/10`, manifest provenance `10/10` và Core `383/383` đều PASS.
Final Review: **PASS**; không có blocker hoặc material finding mở trong F3.
Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-F4 — generation-contract proof placement

Tại base `776041f11edc6c191f01e2fec3c75408f5630a6d`, root generation-contract
proof có `110` dòng, mode `0755`, SHA-256
`1569d605606c354189a5478b23388dca2f6065820123713665ea583cf80d0daf`
và đúng tám case generation-2 catalog/migration envelope. Baseline đạt `8/8`
trong `0.081` giây.

F4 chuyển nguyên hai function sang canonical nested shard
`test_generation_contract.py`; chỉ sửa source-root anchor, topology path và mode
portable `0644`. Product, UX, API, schema, contract hash và case behavior không
đổi; proof không có aggregate caller và root cardinality giảm `76→75`.

Architecture challenge không có blocker. Material risk là nested source-root trỏ
sai Core/template/memory contracts hoặc topology cập nhật một phần; control là AST
parity cho hai function, exact four-path anchor contract, topology reachability,
obsolete-root absence và root ratchet `76→75`.

Focused canonical proof đạt `8/8` trong `0.084` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `110` dòng. Capacity
replay đạt `110/200` dòng source-test và `29/80` dòng documentation, không có
offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/topology/anchor/root ratchet. Documentation `6/6`, phase-review `6/6`, portable
paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và Core
`383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc material finding
mở trong F4. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-F5 — migration-chain proof placement

Tại base `4fcb5934d3e209ef1f599d75e53fed7736f2edeb`, root migration-chain proof
có `129` dòng, mode `0755`, SHA-256
`192b80f38639374c5bcb76ba20b833558899310ea677fd23bb689b99291f4654`
và đúng mười case bounded chain selection/fail-closed. Baseline đạt `10/10`
trong `0.128` giây.

F5 chuyển nguyên ba function sang canonical nested shard
`test_migration_chain.py`; chỉ thêm tools-root import bootstrap, sửa topology path
và mode portable `0644`. Product, UX, API, schema, reason code và case behavior
không đổi; proof không có aggregate caller và root cardinality giảm `75→74`.

Architecture challenge không có blocker. Material risk là nested shard không thấy
root migration-chain primitive, topology cập nhật một phần hoặc reason-code case bị
lệch; control là AST parity cho ba function, exact import bootstrap, topology
reachability, obsolete-root absence và root ratchet `75→74`.

Focused canonical proof đạt `10/10` trong `0.115` giây với timeout `120s`, heartbeat
`5s`, một attempt và zero automatic retry. Shard cuối có `135` dòng. Capacity
replay đạt `135/220` dòng source-test và `29/80` dòng documentation, không có
offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch; static contract khóa
AST/topology/import/root ratchet. Documentation `6/6`, phase-review `6/6`, portable
paths `12/12`, capacity contract `10/10`, manifest provenance `10/10` và Core
`383/383` đều PASS. Final Review: **PASS**; không có blocker hoặc material finding
mở trong F5. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

##### NAV-CP-F6 — deferred metadata shard placement

Tại base `44e00688983a67f552e62e63489bce90f4faa52e`, ba root deferred shard
multi-generation, partial-loss và clean-clone đều có `37` dòng, mode `0755`,
SHA-256 lần lượt là `3dc92fb024a4db2c1edf138cab4cdbacbfebad20d0646e5933acf08772028414`,
`548e1b7509dc5855b3bbc97b7a6339d7a35fcf8fd2de20ab5dd03ea55331e68a`
và `1074e7948b670e98a8a6ce69784bdd1b7039b77e3e14647d08096fd739dc6bbb`.
Baseline registry đạt `6` registered, `3` executable, `3` deferred, case-set SHA
`711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`
trong `0.251` giây.

F6 chuyển nguyên byte ba shard sang canonical nested family dưới tên
`test_multi_generation.py`, `test_partial_loss.py` và `test_clean_clone.py`; chỉ
sửa ba registry caller, sáu topology path và mode portable `0644`. Ba identity
P2a/P2b/P2c, `DEFERRED_CASE`, fail-closed exit `2/W6_CASE_DEFERRED` và zero
executable behavior không đổi; root cardinality giảm `74→71`.

Architecture challenge không có blocker. Material risk là gộp nhầm identity,
registry/topology partial move hoặc vô tình làm deferred shard executable; control là
byte parity ba file, exact registry/topology identity, direct worker contract,
obsolete-root absence, case-set hash và root ratchet `74→71`.

Registry canonical đạt lại `6/3/3` cùng case-set SHA trong `0.113` giây. Static
verifier lần đầu dừng trước contract evaluation vì runtime harness thiếu `_tools`
trên `sys.path`; harness tạm được sửa và invocation độc lập sau đó đạt `20/20`, mỗi
attempt đều zero automatic retry. Capacity replay đạt `111/300` dòng source-test và
`34/80` dòng documentation, không có offending path.

Ruff policy-aligned, format, compile và Pyright `0/0/0` sạch. Documentation `6/6`,
phase-review `6/6`, portable paths `12/12`, capacity contract `10/10`, manifest
provenance `10/10` và Core `383/383` đều PASS. Final Review: **PASS**; không có
blocker hoặc material finding mở trong F6. Cumulative Phase Review Gate chưa đến
hạn, trigger vẫn là P3c.

### Architecture challenge

| Vector | Finding | Class | Control |
| --- | --- | --- | --- |
| Product | Đây là navigation debt, không được suy product truth khi Genesis missing | Material | Zero runtime/API/UX mutation |
| UX | Move bỏ facade sẽ làm mất entrypoint quen thuộc | Blocker | Giữ đúng hai aggregate root và one-hop topology |
| Architecture | Shared support hiện có `13` caller, atomic move vượt tám path | Blocker | A1 bridge một chiều, caller-by-leaf, F7 bắt buộc xóa |
| Scale | Ba W5 shard vượt line/case ceiling | Blocker | B/C/D reshard trước placement |
| Operations | Aggregate dùng relative filename; nhiều shard dùng `parent`, `parents[1]`, `with_name` | Blocker | Update anchor/caller trong cùng leaf, selected proof + aggregate terminal |
| Cost | Full W5/W6 replay mỗi leaf vượt budget | Material | Focused shard mỗi leaf; aggregate tại sub-plan/terminal gate |
| Compliance | Historical handoff còn literal old path | Blocker | Không rewrite receipt; Git commit/path cũ vẫn reachable |
| Black swan | Partial bridge hoặc stale topology có thể pass compile nhưng fail clone/Windows | Material | Base-bound topology, root ratchet, Pyright, portable path và clean-clone tại terminal |

Challenge verdict: **PASS_AFTER_DECOMPOSITION** cho inventory, chưa phải quyền
implementation. Blocker đã được chuyển thành dependency/checkpoint hữu hạn; material
risk có owner trong A1/F7 và terminal NAV-CP gate. Final Review của inventory phải
chứng minh zero `_tools` mutation và capacity documentation replay sạch.

Exact next sau durable handoff inventory NAV-CP chỉ là **NAV-CP-A0 topology
bootstrap** trên refreshed base. A1–F7, NAV-DOM, NAV-X và P2a2b tiếp tục blocked;
không claim mass move, oversized W5 shard hoặc support bridge sớm.

### NAV-CP inventory Final Review

Final Review: **PASS_AFTER_REMEDIATION**. Review toàn bộ output phát hiện node ceiling
C/D ban đầu khóa cứng theo case count dù chưa inventory scenario-line distribution;
ceiling đã được nới trong giới hạn sub-plan `8` node, còn mọi leaf vẫn giữ `420`
dòng và `10` case. Không có source/test, runtime, schema, eval, topology hoặc path
trong `_tools` bị đổi. Capacity replay cuối đạt `ADMITTED` tại zero source/test,
`153` dòng documentation và zero data growth; documentation governance
`6/6`, phase-review contract `6/6`, capacity contract `10/10` và portable paths
`12/12` đều PASS.

Finding còn lại chỉ là material risk đã có owner: A1 sở hữu bridge một chiều và F7
sở hữu removal gate; C1/D1 phải inventory exact scenario/case/line trước extraction.
Không có blocker mở cho durable handoff inventory. Cumulative Phase Review Gate chưa
đến hạn; trigger vẫn là P3c trước AOS-15 release/handoff và AOS-16.

## NAV-CP-F7 — terminal support bridge cleanup

F7 đóng compatibility debt cuối của family continuity portability tại base
`6a43ff2`. Inventory xác nhận chỉ còn một current caller của root bridge:
aggregate W5 `test-continuity-portability.py`; Pyright còn hai include tạm là root
shard glob và bridge, còn topology giữ bridge node/dependency. Inventory cũng phát
hiện ba dependency edge W6 vẫn trỏ path F6 cũ dù owner entry đã canonical; đây là
topology finding thật nhưng không đổi runtime hoặc identity P2a/P2b/P2c.

Architecture challenge không có blocker sau khi khóa exact scope. Material risk là
aggregate import bootstrap, Pyright mất coverage, topology partial cleanup và rewrite
nhầm historical receipt. Control là canonical package import identity, hai stable
aggregate root include tường minh cộng nested glob, existence check cho mọi current
topology path, zero obsolete current reference và không sửa handoff/evidence lịch sử.

Capacity Gate `ADMITTED` với budget `120` dòng source-test, `80` dòng documentation,
zero data growth và root cardinality baseline `71`. Mutation đổi đúng một aggregate
import sang `continuity_portability.test_support`, xóa bridge 38 dòng, bỏ hai include
Pyright tạm, thay W5 dependency bằng canonical support, xóa bridge node và hội tụ ba
W6 dependency edge về nested path; root cardinality mục tiêu là `70`.

Baseline aggregate tuần tự chạm outer timeout 120 giây tại attempt 1/zero retry nên
không được dùng làm PASS. Mười một shard độc lập sau đó chạy song song và đạt đủ
`83/83` case, mỗi shard attempt 1/zero retry. Sau mutation, cả 11 supervisor command
đều exit `0`; bộ gom runtime tạm không parse được event payload và tự báo false
negative dù ghi nhận đủ 11 return code `0`, vì vậy không retry suite. Registry độc
lập khóa lại 11 shard, 83 case và baseline case-set SHA
`a1348e12a9e7777c20bcc857a6f4ec7eea69d9675e822976a9391d0948e837be`.

Static diagnostic đầu tiên cũng có lỗi riêng ở checker tạm do bỏ nhầm prefix
`_tools/`; invocation độc lập đã sửa path resolution và đạt `14/14`. Compile/JSON,
canonical function identity, Ruff, format và Pyright 31 file `0/0/0` đều sạch.
Historical receipt giữ nguyên; chỉ current source/config/topology phải đạt zero path
cũ. Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

Documentation `6/6`, phase-review `6/6`, portable paths `12/12`, capacity
contract `10/10`, manifest provenance `10/10` và Core `382/382` đều PASS.
Capacity replay cuối đạt `0/120` dòng source-test và `35/80` dòng documentation.
Final Review: **PASS**; không có blocker hoặc material finding mở trong F7.

## NAV-DOM — inventory và decomposition root tests còn lại

Inventory read-only tại base `7352b7a` lấy đúng tập hiện hành: `32` root
`test-*.py` trừ ba stable aggregate `test-context-memory.py`,
`test-continuity-portability.py` và `test-continuity-portability-w6.py`, còn `29`
file, `6.778` dòng. Đây là ảnh chụp current tree; các số liệu NAV0/F6 cũ và receipt
lịch sử không bị viết lại khi file tăng, giảm hoặc đổi owner.

Mỗi file được chạy bằng supervisor độc lập, tối đa tám process đồng thời, timeout
120 giây, attempt 1 và zero automatic retry. Kết quả đạt `29/29` file và `331/331`
case. `27` file có current caller trong eval registry; transaction-lock còn có tool
caller trực tiếp. Hai file không có caller hiện hành trong source/eval/workflow và
non-evolution docs đã quét là preflight-capacity-admission và task-ledger-v2-contract;
trạng thái này chỉ yêu cầu child inventory chứng minh parity hoặc retirement, không
được tự suy là dead code.

| Root test | Dòng | Case | Current caller | Owner child |
| --- | ---: | ---: | --- | --- |
| `test-agent-os-migrations.py` | 172 | 3 | eval | DOM-A |
| `test-capability-lifecycle.py` | 506 | 23 | eval | DOM-B |
| `test-committed-whitespace.py` | 130 | 7 | eval | DOM-F |
| `test-continuity-transaction-lock.py` | 170 | 6 | eval + tool | DOM-C |
| `test-continuity-transactions.py` | 423 | 16 | eval | DOM-C |
| `test-continuity.py` | 736 | 36 | eval | DOM-C |
| `test-control-center-security.py` | 167 | 14 | eval | DOM-D |
| `test-control-center-transactions.py` | 157 | 10 | eval | DOM-D |
| `test-cross-project-release.py` | 131 | 3 | eval | DOM-A |
| `test-documentation-governance.py` | 170 | 6 | eval | DOM-F |
| `test-eval-runner-diagnostics.py` | 286 | 15 | eval | DOM-F |
| `test-notebooklm-behavioral-contract.py` | 155 | 7 | eval | DOM-B |
| `test-phase-review-contract.py` | 154 | 6 | eval | DOM-F |
| `test-portable-paths.py` | 164 | 12 | eval | DOM-F |
| `test-preflight-capacity-admission.py` | 151 | 6 | none found | DOM-G |
| `test-project-genesis-adversarial.py` | 590 | 52 | eval | DOM-E |
| `test-project-genesis-transactions.py` | 302 | 7 | eval | DOM-E |
| `test-project-genesis.py` | 197 | 9 | eval | DOM-E |
| `test-publication-readiness.py` | 113 | 4 | eval | DOM-A |
| `test-release-manifest-provenance.py` | 340 | 10 | eval | DOM-A |
| `test-release-package.py` | 98 | 1 | eval | DOM-A |
| `test-router-v2.py` | 100 | 18 | eval | DOM-B |
| `test-skill-research-lab.py` | 131 | 14 | eval | DOM-B |
| `test-task-capacity-contract.py` | 213 | 10 | eval | DOM-G |
| `test-task-growth-ratchet.py` | 269 | 12 | eval | DOM-G |
| `test-task-ledger-v2-contract.py` | 79 | 8 | none found | DOM-G |
| `test-telemetry-privacy.py` | 320 | 10 | eval | DOM-B |
| `test-update-planner.py` | 147 | 4 | eval | DOM-A |
| `test-update-transaction.py` | 207 | 2 | eval | DOM-A |

Decomposition khóa theo durable owner, không tạo thư mục “misc” hoặc mass-move:

| Child | Durable owner boundary | File | Dòng | Case |
| --- | --- | ---: | ---: | ---: |
| DOM-A | lifecycle, release, publication và update | 7 | 1.208 | 27 |
| DOM-B | capability, routing, research và telemetry/privacy | 5 | 1.212 | 72 |
| DOM-C | continuity core, transaction và lock | 3 | 1.329 | 58 |
| DOM-D | control-center security và transaction | 2 | 324 | 24 |
| DOM-E | project genesis core, adversarial và transaction | 3 | 1.089 | 68 |
| DOM-F | governance, eval diagnostics và portable policy | 5 | 904 | 46 |
| DOM-G | capacity admission, growth và task ledger | 4 | 712 | 36 |
| **Tổng** |  | **29** | **6.778** | **331** |

### NAV-DOM architecture challenge và execution contract

Challenge verdict: **PASS_AFTER_DECOMPOSITION** cho inventory, chưa cấp quyền
implementation. Bốn root vượt ceiling `420` dòng là capability-lifecycle (`506`),
continuity-transactions (`423`), continuity (`736`) và project-genesis-adversarial
(`590`). Mười root vượt ceiling `10` case gồm bốn file trên cùng
control-center-security, eval-runner-diagnostics, portable-paths, router-v2,
skill-research-lab và task-growth-ratchet. Mỗi child phải inventory scenario/fixture,
caller và topology riêng rồi reshard trước placement, hoặc chứng minh canonical
nested parity trước khi retire facade; leaf vẫn bị khóa ở tối đa tám non-generated
path, 420 dòng và 10 case.

Rủi ro product/UX là suy dead code từ caller scan; architecture là trộn owner hoặc
đổi import identity; operations là relative path, dirty-path parsing và CLI parity;
scale/cost là replay tuần tự 331 case; compliance là rewrite historical evidence;
black-swan là nested suite pass nhưng eval registry hoặc clean clone mất entrypoint.
Controls tương ứng là current-versus-historical boundary, owner-scoped topology,
direct function identity, independent supervised shards, zero-retry evidence,
portable-path/provenance gates và terminal aggregate/registry parity.

Exact next sau durable handoff chỉ là **NAV-DOM-A inventory/decomposition** trên
refreshed base. DOM-B–G và mọi source implementation tiếp tục blocked cho đến khi
child trước đóng receipt; Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là
P3c.

### NAV-DOM inventory Final Review

Final Review: **PASS_AFTER_DECOMPOSITION**. Worktree có zero `_tools` mutation và
root cardinality giữ `70`; Capacity replay đạt zero source/data và `95/220` dòng
documentation. Documentation `6/6`, phase-review `6/6`, capacity `10/10`, portable
paths `12/12`, provenance `10/10` và Core `382/382` đều PASS tại attempt 1, zero
automatic retry. Không có blocker mở cho durable inventory handoff; quyền source
implementation vẫn bị khóa theo execution contract từng child ở trên.

## NAV-DOM-A — lifecycle, release, publication và update inventory

DOM-A mở trên base `f6099bd` từ handoff
`handoff-b26e8dcda8d65ccfa2efc361`. Exact set giữ đúng bảy root test, `1.208`
dòng và `27` case. Cả bảy đều được eval registry gọi trực tiếp; không có topology
hiện hành nào sở hữu các root path này.

| Root test | Dòng | Case | Runtime/tool boundary | Destination owner |
| --- | ---: | ---: | --- | --- |
| `test-update-planner.py` | 147 | 4 | lifecycle plan/update CLI | `lifecycle/test_update_planner_integration.py` |
| `test-update-transaction.py` | 207 | 2 | lifecycle apply/rollback CLI | `lifecycle/test_update_transaction_integration.py` |
| `test-release-manifest-provenance.py` | 340 | 10 | lifecycle manifest builder/provenance | `lifecycle/test_release_manifest_provenance.py` |
| `test-agent-os-migrations.py` | 172 | 3 | migrate + lifecycle compatibility | `migration/test_agent_os_migrations.py` |
| `test-release-package.py` | 98 | 1 | package-release purity | `release_packaging/test_release_package.py` |
| `test-cross-project-release.py` | 131 | 3 | package + lifecycle + Context Memory integration | `release_packaging/test_cross_project_release.py` |
| `test-publication-readiness.py` | 113 | 4 | publication audit | `publication/test_publication_readiness.py` |

Baseline chạy song song bằng bảy supervisor độc lập, timeout 120 giây, attempt 1,
zero automatic retry và đạt `7/7`, `27/27`. Tám focused shard hiện có trong
`lifecycle/` cũng chạy độc lập và đạt `64/64`. Hai shard update focused khóa AST,
identity, signature, topology và helper failure precedence; root update tests vẫn
sở hữu clean-source, protected-state, apply/rollback và injected-failure integration
scenarios. Tương tự, builders/release-tree focused tests không thay thế provenance,
package, migration, publication hoặc cross-project cases. Không root nào có
canonical nested case parity đủ để retire.

### DOM-A decomposition graph

| Leaf | Exact move | Topology action | Files/case ceiling | Root target |
| --- | --- | --- | --- | ---: |
| A1 | update planner → lifecycle integration | thêm lifecycle entry, retarget eval | 147 dòng, 4 case, ≤6 path | 69 |
| A2 | update transaction → lifecycle integration | thêm lifecycle entry, retarget eval | 207 dòng, 2 case, ≤6 path | 68 |
| A3 | manifest provenance → lifecycle | thêm lifecycle entry, retarget eval | 340 dòng, 10 case, ≤6 path | 67 |
| A4 | migrations → migration | bootstrap migration topology/index, retarget eval | 172 dòng, 3 case, ≤7 path | 66 |
| A5 | release package → release_packaging | bootstrap packaging topology/index, retarget eval | 98 dòng, 1 case, ≤7 path | 65 |
| A6 | cross-project release → release_packaging | thêm packaging entry, retarget eval | 131 dòng, 3 case, ≤6 path | 64 |
| A7 | publication readiness → publication | bootstrap publication topology/index, retarget eval | 113 dòng, 4 case, ≤7 path | 63 |

Mỗi leaf giữ nguyên file bytes trừ path-anchor correction bắt buộc, direct script
stdout/exit behavior và case IDs; eval registry phải đổi trong cùng transaction.
Topology mới dùng facade thật: `agent_os_migrate.py`, `package-release.py` và
`agent_os_publication.py`; không nhập chúng vào lifecycle chỉ vì cùng release flow.
Historical handoff/evolution path giữ nguyên và được chứng minh bằng Git
reachability, không search-and-replace.

### DOM-A architecture challenge và controls

Challenge verdict: **PASS_AFTER_DECOMPOSITION** cho inventory. Không file nào vượt
420 dòng hoặc 10 case, nhưng mass move bảy file là blocker vì trộn bốn owner và có
thể để eval/topology ở trạng thái nửa chừng. Bảy leaf một-file loại blocker này.
Product/UX risk là đổi command surface; control là zero runtime/API mutation.
Architecture risk là dùng lifecycle làm mega-owner; control là ba topology mới theo
facade thật. Operations risk là relative path sau move; control là anchor audit,
direct invocation và clean-clone/portable-path gate. Cost risk là replay lặp; control
là focused root + owner topology mỗi leaf và terminal `27/27` + `64/64`. Compliance
và black-swan risk là rewrite historical evidence hoặc eval pass trong worktree nhưng
fail clone; control là current-only retarget, provenance và terminal registry parity.

Capacity invocation đầu fail-closed `CAPACITY_ENVELOPE_INVALID` vì input tạm thiếu
`schema_version`, `oversized_source_test_lines` và `max_file_bytes`; invocation độc
lập với envelope đầy đủ đạt `ADMITTED` tại zero growth. Claim invocation đầu cũng
fail-closed `TASK_PROPOSAL_INVALID` vì input tạm chứa key `base_commit` do engine tự
sở hữu; proposal độc lập đã bỏ key này và claim thành công. Không source mutation
xảy ra trong hai lần fail-closed.

Exact next sau durable handoff DOM-A inventory chỉ là **NAV-DOM-A1 update-planner
integration placement** trên refreshed base. A2–A7, DOM-B–G, NAV-X và P2a2b tiếp
tục blocked; Cumulative Phase Review Gate chưa đến hạn, trigger vẫn là P3c.

### DOM-A inventory Final Review

Final Review: **PASS_AFTER_DECOMPOSITION**. Worktree có zero `_tools` mutation,
root cardinality giữ `70` và exact set vẫn là bảy root/`1.208` dòng/`27` case.
Capacity replay đạt zero source/data và `78/180` dòng documentation. Documentation
`6/6`, phase-review `6/6`, capacity `10/10`, portable paths `12/12`, provenance
`10/10` và Core `382/382` đều PASS. Không có blocker mở cho durable inventory
handoff; source implementation chỉ được mở tuần tự từ A1.

## NAV-DOM-A1 — update-planner integration placement

A1 mở trên base `ddd5140` từ handoff
`handoff-8a73c39bd064b8d2df087eb7`. Inventory hiện hành xác nhận chỉ eval case
`update-planner-preservation` gọi trực tiếp root test; lifecycle topology đã sở hữu
runtime `update_planning.py` và focused shard `test_update_planning.py`, nhưng chưa
sở hữu integration path. Baseline độc lập đạt root `4/4`, owner-focused `8/8` và
topology-foundation `8/8`, attempt 1, zero automatic retry.

A1 move `test-update-planner.py` sang
`lifecycle/test_update_planner_integration.py`, đổi duy nhất anchor `ROOT` từ
`parents[1]` sang `parents[2]`, retarget eval trong cùng transaction và thêm một
topology entry tự sở hữu. Integration shard chỉ phụ thuộc public lifecycle facade;
không thêm test vào runtime dependency graph, không đổi facade, command surface,
stdout, exit code hoặc bốn case ID. Root cardinality mục tiêu là `69`.

Architecture challenge giữ verdict **PASS_AFTER_DECOMPOSITION**: leaf có đúng sáu
non-generated path, `147` dòng và bốn case. Product/UX được khóa bằng zero runtime
mutation; architecture bằng dependency một chiều test → facade; operations bằng
anchor audit và direct invocation; cost bằng focused replay; compliance bằng chỉ
retarget current eval; black-swan bằng provenance, portable-path và clean worktree
proof. Capacity envelope đầu dùng budget `40` nên post-mutation replay fail-closed:
ratchet tính relocation thành `147` dòng mới cộng `7` dòng topology. Toàn bộ
non-generated mutation được hoàn nguyên; Gate chạy lại trước mutation với ceiling
chính xác `160` và đạt `ADMITTED`. Không commit hoặc push trạng thái fail-closed.

### NAV-DOM-A1 Final Review

Final implementation đạt integration `4/4`, owner-focused `8/8` và
topology-foundation `8/8`; Ruff lint và compile sạch. Ruff format giữ nguyên ba
đoạn pre-existing của root baseline vì byte-parity contract chỉ cho phép anchor
correction; đối chiếu `HEAD:test-update-planner.py` trả cùng format status.
Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12`, provenance `10/10` và Core `382/382` đều PASS tại attempt 1, zero
automatic retry. Capacity replay cuối đạt `154/160` source-test và `26/120` docs;
Final Review `12/12` khóa exact scope, move/anchor-only parity, eval/topology,
manifest, active task và root cardinality `69`. A2 vẫn blocked cho đến durable A1
handoff.

## NAV-DOM-A2 — update-transaction integration placement

A2 mở trên base `5a3afae` từ handoff
`handoff-1645cde25ab72fa981ddd97d`. Inventory hiện hành xác nhận chỉ eval case
`update-transaction-recovery` gọi trực tiếp root test; lifecycle topology đã sở hữu
runtime `update_transaction.py` và focused shard `test_update_transaction.py`, nhưng
chưa sở hữu integration path. Baseline độc lập đạt root `2/2`, owner-focused `8/8`
và topology-foundation `8/8`, attempt 1, zero automatic retry.

A2 move `test-update-transaction.py` sang
`lifecycle/test_update_transaction_integration.py`, đổi duy nhất anchor `ROOT` từ
`parents[1]` sang `parents[2]`, retarget eval trong cùng transaction và thêm một
topology entry tự sở hữu. Integration shard chỉ phụ thuộc public lifecycle facade;
không thêm test vào runtime dependency graph, không đổi facade, command surface,
stdout, exit code hoặc hai case ID. Root cardinality mục tiêu là `68`.

Architecture challenge giữ verdict **PASS_AFTER_DECOMPOSITION**: leaf có đúng sáu
non-generated path, `207` dòng và hai case. Product/UX được khóa bằng zero runtime
mutation; architecture bằng dependency một chiều test → facade; operations bằng
anchor audit, direct invocation và recovery replay; cost bằng focused replay;
compliance bằng chỉ retarget current eval; black-swan bằng provenance,
portable-path và clean-worktree proof. Capacity Gate chạy trước mutation trên exact
base, dùng ceiling `220` để bao trọn relocation `207` dòng cùng topology growth và
đạt `ADMITTED`; không có fail-closed mutation state.

### NAV-DOM-A2 Final Review

Final implementation đạt integration `2/2`, owner-focused `8/8` và
topology-foundation `8/8`; Ruff lint, AST parse, JSON validation và whitespace
check sạch. Ruff format giữ nguyên các đoạn pre-existing của root baseline theo
byte-parity contract; đối chiếu file tại `HEAD` trả cùng exit status. Documentation
`6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`,
provenance `10/10` và bounded Final Review `12/12` đều PASS tại attempt 1, zero
automatic retry. Capacity replay đạt `214/220` source-test và `25/120` docs trước
final evidence append; root cardinality đạt `68`. A3 tiếp tục blocked cho đến durable
A2 handoff.

## NAV-DOM-A3 — release-manifest provenance integration placement

A3 mở trên base `d7f0080` từ handoff
`handoff-b029436fb549d638137ac1f6`. Inventory hiện hành xác nhận chỉ eval case
`release-manifest-provenance` gọi trực tiếp root test; lifecycle topology đã sở hữu
runtime `builders.py` và focused shard `test_builders.py`, nhưng chưa sở hữu
integration path. Baseline độc lập đạt root `10/10`, owner-focused `8/8` và
topology-foundation `8/8`, attempt 1, zero automatic retry.

A3 move `test-release-manifest-provenance.py` sang
`lifecycle/test_release_manifest_provenance.py`, đổi anchor `ROOT` từ `parents[1]`
sang `parents[2]` và bootstrap public facade bằng pattern `sys.path` + `importlib`
đã dùng trong lifecycle focused tests. Eval được retarget và topology entry tự sở
hữu được thêm trong cùng transaction. Không đổi facade, command surface, stdout,
exit code hoặc mười case ID. Root cardinality mục tiêu là `67`.

Architecture challenge giữ verdict **PASS_AFTER_DECOMPOSITION**: leaf có đúng sáu
non-generated path, `340` dòng và mười case. Product/UX được khóa bằng zero runtime
mutation; architecture bằng dependency một chiều test → facade; operations bằng
hai path-anchor correction, direct invocation và Git fixture replay; cost bằng
focused replay; compliance bằng chỉ retarget current eval; black-swan bằng
provenance, portable-path và clean-worktree proof. Capacity Gate chạy trước mutation
trên exact base với ceiling `360` và đạt `ADMITTED`.

### NAV-DOM-A3 Final Review

Integration invocation đầu sau move fail-closed trước mọi commit vì bootstrap đã
đưa `.agents` thay vì `.agents/_tools` vào `sys.path`. Anchor được sửa đúng thành
`ROOT / "_tools"`; một supervisor độc lập với label mới sau correction đạt `10/10`,
attempt 1 và zero automatic retry. Owner-focused và topology-foundation đều đạt
`8/8`; Ruff lint, AST parse, JSON validation và whitespace check sạch. Ruff format
giữ nguyên hai đoạn pre-existing của root baseline theo path-anchor parity contract.

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12`, provenance `10/10` và bounded Final Review `12/12` đều PASS. Capacity replay
trước final evidence append đạt `348/360` source-test, `24/120` docs và zero data;
root cardinality đạt `67`. Không trạng thái fail-closed nào được commit hoặc push;
A4 tiếp tục blocked cho đến durable A3 handoff.

## NAV-DOM-A4 — Agent OS migration integration placement

A4 mở trên base `1deed44` từ handoff
`handoff-1790eea73bebefa14d6bf0ff`. Inventory xác nhận chỉ eval case
`v8-v9-migration-transactions` gọi trực tiếp root test; target domain chưa tồn tại.
Baseline độc lập đạt migration integration `3/3` và one-hop index consumer `8/8`,
attempt 1, zero automatic retry.

A4 move `test-agent-os-migrations.py` sang
`migration/test_agent_os_migrations.py`, đổi duy nhất file anchor `ROOT` từ
`parents[1]` sang `parents[2]`, bootstrap `migration/topology.json`, đăng ký domain
trong root `module-topology-index.json`, retarget eval và mở rộng index-consumer proof
trong cùng transaction. Facade thật giữ nguyên là `agent_os_migrate.py`; không đổi
runtime facade, command surface, stdout, exit code hoặc ba case ID. Root cardinality
mục tiêu là `66`.

Architecture challenge verdict **PASS_AFTER_DECOMPOSITION**: exact scope có bảy
non-generated path và một behavior concern. Product/UX được khóa bằng zero runtime
mutation; architecture bằng facade thật và one-hop discovery; operations bằng
transaction/rollback, protected digest và dirty-target fail-closed; scale/cost bằng
hai supervised shard; compliance bằng chỉ retarget current eval; black-swan partial
topology/clean-clone được khóa bằng index consumer, provenance và portable-path gate.
Capacity Gate chạy trước mutation trên exact base với ceiling `220` và đạt
`ADMITTED`.

### NAV-DOM-A4 Final Review

Final implementation đạt migration integration `3/3` và one-hop index consumer
`8/8`, attempt 1, zero automatic retry. Bounded Final Review invocation đầu đạt
`11/12`: reviewer dùng Git porcelain mặc định nên co hai file untracked trong domain
mới thành path `migration/`; implementation không có scope drift. Reviewer được sửa
dùng `--untracked-files=all`, supervisor độc lập sau correction đạt `12/12`.

AST, JSON và whitespace validation sạch. Ruff giữ nguyên import-order và format debt
có sẵn của root baseline theo anchor-only parity contract; đối chiếu file tại `HEAD`
trả cùng status. Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
portable paths `12/12` và provenance `10/10` đều PASS. Capacity replay trước final
evidence append đạt `200/220` source-test, `25/120` docs và zero data; manifest có
`383` entry do topology mới, root cardinality đạt `66`. A5 tiếp tục blocked cho đến
durable A4 handoff.

## NAV-DOM-A5 — release-package integration placement

A5 mở trên base `bc9b19c` từ handoff
`handoff-6a2e1adf8a78a28244c00375`. Inventory xác nhận chỉ eval case
`release-package-purity` gọi trực tiếp root test; target domain chưa tồn tại. Baseline
độc lập đạt package integration `1/1` và one-hop index consumer `8/8`, attempt 1,
zero automatic retry.

A5 move `test-release-package.py` sang
`release_packaging/test_release_package.py`, đổi duy nhất anchor `ROOT` từ
`parents[1]` sang `parents[2]`, bootstrap domain topology quanh facade thật
`package-release.py`, đăng ký root index, retarget eval và mở rộng index-consumer
proof trong cùng transaction. Không đổi packaging runtime, client bridge contract,
stdout, exit code hoặc case ID. Root cardinality mục tiêu là `65`.

Architecture challenge verdict **PASS_AFTER_DECOMPOSITION**: exact scope có bảy
non-generated path và một behavior concern. Package purity, application-owned scope
exclusion, deterministic tree digest, client bridge parity và partial topology được
khóa bằng integration case, one-hop consumer, Core/provenance và portable-path gates.
Capacity Gate chạy trước mutation trên exact base với ceiling `140` và đạt
`ADMITTED`.

### NAV-DOM-A5 Final Review

Final implementation đạt package integration `1/1`, one-hop index consumer `8/8`
và bounded Final Review `12/12`, attempt 1, zero automatic retry. JSON, AST và
whitespace validation sạch. Ruff giữ nguyên import-order/format debt có sẵn của root
baseline theo anchor-only parity contract; đối chiếu file tại `HEAD` trả cùng status.

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12` và provenance `10/10` đều PASS. Capacity replay trước final evidence append
đạt `127/140` source-test, `22/120` docs và zero data; manifest có `384` entry do
topology mới, root cardinality đạt `65`. A6 tiếp tục blocked cho đến durable A5
handoff.

## NAV-DOM-A6 — cross-project release integration placement

A6 mở trên base `4c3d07f` từ handoff
`handoff-77e35cd4c43a51ba8c19a8f4`. Inventory xác nhận eval case
`cross-project-release-recovery` là caller trực tiếp duy nhất của root test; owner
`release_packaging` và facade `package-release.py` đã tồn tại từ A5. Baseline độc
lập đạt cross-project integration `3/3` và package owner `1/1`, attempt 1, zero
automatic retry.

A6 move `test-cross-project-release.py` sang
`release_packaging/test_cross_project_release.py`, đổi duy nhất anchor `ROOT` từ
`parents[1]` sang `parents[2]`, thêm topology entry riêng và retarget eval trong
cùng transaction. Dependency proof đi một chiều từ integration shard tới facade,
lifecycle và Context Memory; không đổi packaging runtime, fixture, stdout, exit code
hoặc case ID. Root cardinality mục tiêu là `64`.

Architecture challenge verdict **PASS_AFTER_DECOMPOSITION**: exact scope có năm
non-generated path và một generated manifest. Đây là relocation tương thích trong
domain hiện hữu, không mở product/UX/API hay topology index mới. Capacity Gate chạy
trước mutation trên exact base với ceiling `150` source-test, `120` docs và đạt
`ADMITTED`.

### NAV-DOM-A6 Final Review

Working manifest được rebuild sau relocation; lần kiểm tra trước rebuild fail-closed
do manifest cũ không tạo package destination và không được retry tự động. Hai shard
mới sau state change đạt cross-project integration `3/3` và package owner `1/1`,
attempt 1, zero automatic retry.

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12`, provenance `10/10` và Core `384/384` đều PASS. Ruff parity giữ nguyên đúng
một `I001` có sẵn của root baseline; JSON, AST và compile validation sạch. Capacity
replay đạt `138/150` source-test, `35/120` docs và zero data; root cardinality đạt
`64`. A7 tiếp tục blocked cho đến durable A6 handoff.

## NAV-DOM-A7 — publication readiness integration placement

A7 mở trên base `d151693` từ handoff
`handoff-cdb634342cac846008d43e0e`. Inventory xác nhận eval case
`publication-readiness-gates` là caller trực tiếp duy nhất của root test; facade
thật là `agent_os_publication.py` và domain topology chưa tồn tại. Baseline độc lập
đạt publication readiness `4/4` và one-hop index consumer `8/8`, attempt 1, zero
automatic retry.

A7 move `test-publication-readiness.py` sang
`publication/test_publication_readiness.py`, đổi project-root anchor từ
`parents[2]` sang `parents[3]` và thêm bootstrap một chiều tới `_tools` để
direct invocation vẫn import facade. Transaction đồng thời bootstrap publication
topology/index, mở rộng one-hop consumer và retarget eval. Không đổi audit runtime,
fixture, stdout, exit code hoặc case ID. Root cardinality mục tiêu là `63`.

Architecture challenge verdict **PASS_AFTER_DECOMPOSITION**: exact scope có bảy
non-generated path và một generated manifest. Publication giữ owner riêng thay vì
nhập vào lifecycle; import dùng `importlib` sau path bootstrap để không tạo reverse
dependency hoặc lint debt `E402`. Capacity Gate chạy trước mutation trên exact base
với ceiling `160` source-test, `120` docs và đạt `ADMITTED`.

### NAV-DOM-A7 Final Review

Final implementation đạt publication readiness `4/4`, one-hop index consumer `8/8`
và bounded Final Review `12/12`, attempt 1, zero automatic retry. Direct invocation,
facade import, JSON, AST, compile, Ruff và whitespace validation đều sạch.

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12`, provenance `10/10` và Core `385/385` đều PASS. Capacity replay đạt
`147/160` source-test, `34/120` docs và zero data; manifest tăng một publication
topology entry và root cardinality đạt `63`. DOM-A đã hoàn tất đủ A1–A7; transition
tiếp theo chỉ được mở sau durable A7 handoff và parent closeout review.

## DOM-A parent closeout — VERIFIED

Parent closeout mở trên base `85a42eb` từ handoff
`handoff-2a666e45e6d527575de91fbd`. Read-only terminal replay chạy 15 supervisor độc
lập, timeout 120 giây, attempt 1, zero automatic retry. Bảy integration shard đạt
`27/27`; tám unique lifecycle focused shard đạt `64/64`, tổng `91/91`.

| Eval authority | Nested owner shard | Case |
| --- | --- | ---: |
| `update-planner-preservation` | `lifecycle/test_update_planner_integration.py` | 4 |
| `update-transaction-recovery` | `lifecycle/test_update_transaction_integration.py` | 2 |
| `release-manifest-provenance` | `lifecycle/test_release_manifest_provenance.py` | 10 |
| `v8-v9-migration-transactions` | `migration/test_agent_os_migrations.py` | 3 |
| `release-package-purity` | `release_packaging/test_release_package.py` | 1 |
| `cross-project-release-recovery` | `release_packaging/test_cross_project_release.py` | 3 |
| `publication-readiness-gates` | `publication/test_publication_readiness.py` | 4 |

Structural audit xác nhận cả bảy retired root path không còn file hoặc current eval
reference; root cardinality là `63`. Lifecycle, migration, release-packaging và
publication đều được root index route một hop tới topology owner; Core working
manifest có `385/385` entry và không có missing, extra hoặc changed path.

Verdict **VERIFIED**: A1–A7 giữ nguyên 27 integration case và 64 focused case, đồng
thời loại bảy root integration test khỏi `_tools`. DOM-A đóng mà không đổi product,
UX, CLI, API hoặc runtime behavior. DOM-B inventory được phép mở chỉ sau durable
parent handoff và refresh; DOM-C–DOM-G, NAV-X và P2a2b vẫn blocked theo thứ tự hiện
hành. Cumulative Phase Review Gate vẫn chưa đến trigger `P3c`.

Closeout persistence dùng exact scope một documentation path cộng generated manifest;
Capacity Gate chạy trước mutation với ceiling `100` docs và đạt `ADMITTED`.

## NAV-DOM-B — capability, routing, research và telemetry/privacy inventory

DOM-B inventory mở trên base `6cdef30` từ handoff
`handoff-8fda885356f666b2c4150cce`. Re-inventory current HEAD xác nhận năm root
test vẫn giữ đúng `1.212` dòng và `72` case như ảnh chụp NAV-DOM ban đầu, nhưng
đường dẫn authority thật là `.agents/_tools/**`, không phải `.agents/evals/**`.
Cả năm đều được eval registry gọi trực tiếp; skill research còn có human-facing
caller trong `.agents/README.md`. Không có caller current nào khác ngoài release
manifest bookkeeping và Context Memory evidence lịch sử.

| Root test | Dòng | Case | Eval authority | Runtime/tool boundary |
| --- | ---: | ---: | --- | --- |
| `test-capability-lifecycle.py` | 506 | 23 | `capability-lifecycle-transactions` | public capability-lifecycle facade + research receipt hash |
| `test-notebooklm-behavioral-contract.py` | 155 | 7 | `notebooklm-behavioral-contract` | NotebookLM skill, trace schema, registry và fixture corpus |
| `test-router-v2.py` | 100 | 18 | `capability-router-v2` | `agent_os_capabilities.py` catalog/router facade |
| `test-skill-research-lab.py` | 131 | 14 | `skill-research-adversarial-gates` | `agent_os_research.py` static candidate research facade |
| `test-telemetry-privacy.py` | 320 | 10 | `activation-telemetry-privacy` | capability lifecycle telemetry + domain read surface |
| **Tổng** | **1.212** | **72** | **5 current eval caller** |  |

Năm supervisor độc lập, timeout 120 giây, heartbeat 5 giây, attempt 1 và zero
automatic retry đạt root baseline `72/72`: capability lifecycle `23/23`,
NotebookLM `7/7`, router `18/18`, skill research `14/14` và telemetry privacy
`10/10`. Runtime root behavior vì vậy đang xanh; inventory không cấp quyền sửa
facade, output, case ID hoặc fixture corpus.

### Current owner topology và focused-baseline finding

Capability lifecycle đã là durable owner được root
`module-topology-index.json` route một hop tới
`capability_lifecycle/topology.json`. Tám unique focused shard hiện có tổng `906`
dòng và `64` case. Router, candidate research và NotebookLM chưa có topology owner
riêng trong root index; telemetry owner đã tồn tại bên trong capability lifecycle.

Focused replay trên cùng HEAD đạt `59/64`. Platform privacy, shared foundation và
transaction engine đạt `24/24`; candidate validation, integration builder,
manifest builder, state planning và telemetry mỗi shard fail đúng một structural
case, tổng `35/40`. Static diagnosis xác nhận method identity, exact AST family và
mọi behavior case đều pass; năm assertion lỗi vẫn yêu cầu mixin đang kiểm tra phải
đứng đầu MRO như tại commit extraction trung gian. Facade hoàn chỉnh hiện hợp lệ bắt
đầu bằng `TransactionEngineMixin`, rồi mới đi qua state planning, integration,
manifest, candidate và telemetry. Đây là **focused contract drift**, không phải
runtime regression, nhưng là blocker thật vì terminal owner baseline không xanh.

### NAV-DOM-B architecture challenge và decomposition

Challenge phân loại finding MRO là **blocker**; root size/case, owner bootstrap,
relative import và eval retarget là **material risk**; source modularity của
`agent_os_research.py` (`484` dòng) là follow-up ngoài scope root-test placement.
Verdict cho source implementation hiện tại là **REMEDIATION_REQUIRED**. Sau khi B0
khôi phục `64/64`, parent chuyển thành **PASS_AFTER_DECOMPOSITION**; không leaf nào
được vượt tám non-generated path, 420 dòng hoặc 10 case.

| Leaf | Một concern review độc lập | Case ceiling | Intended durable owner |
| --- | --- | ---: | --- |
| DOM-B0 | sửa năm focused MRO assertion theo full facade, giữ method identity/signature | 5 structural | `capability_lifecycle` |
| DOM-B1 | tách shared disposable-repository fixture khỏi root capability acceptance | 0 behavior mới | `capability_lifecycle` |
| DOM-B2 | reshard capability plan/apply/rollback group | 5 | `capability_lifecycle` |
| DOM-B3 | reshard capability concurrency, stale-state và recovery group | 9 | `capability_lifecycle` |
| DOM-B4 | reshard activation gates, snapshot/path và vendor integration group | 6 | `capability_lifecycle` |
| DOM-B5 | reshard usage, deprecation và update group; retire capability root caller | 3 | `capability_lifecycle` |
| DOM-B6 | relocate telemetry privacy integration without changing ten privacy cases | 10 | `capability_lifecycle` |
| DOM-B7 | split router catalog/positive routes into first shard | 8 | new `capability-routing` topology |
| DOM-B8 | split remaining routes, fallback/cards và override policies; retire router root | 10 | `capability-routing` |
| DOM-B9 | split ten candidate corpus cases from research root | 10 | new `capability-research` topology |
| DOM-B10 | move remaining candidate case plus connector/transition/receipt contracts; retire research root | 4 | `capability-research` |
| DOM-B11 | relocate seven NotebookLM behavioral cases atomically with schema/skill dependencies | 7 | new `notebooklm-research` contract topology |

B1 chỉ được claim sau durable B0 handoff. B2–B5 phải inventory exact helper/line
ownership sau B1 thay vì chép fixture hoặc import ngược root compatibility file.
B7/B8 và B9/B10 phải retarget eval bằng bounded entries để không giữ aggregate
wrapper trên mười case. B11 không được gộp vào generic candidate research vì
NotebookLM có owner, precedence và source-scope contract riêng.

Product/UX được khóa bằng zero runtime/CLI/API mutation. Architecture được khóa
bằng dependency một chiều integration shard → public facade/contract và root-index
one-hop discovery. Operations khóa nested `ROOT` anchor, direct invocation, exact
stdout/exit code và clean-clone import. Scale/cost dùng supervisor độc lập chạy song
song thay vì một aggregate 72-case retry. Compliance giữ raw-free telemetry,
license/prompt-integrity gates, NotebookLM source scope và historical evidence
immutable. Black-swan partial migration bị chặn bằng atomic eval/topology/manifest
retarget, root-cardinality proof và terminal registry parity ở từng leaf.

Inventory persistence có zero source/data mutation ngoài generated Context Memory;
Capacity Gate trên exact base đạt `ADMITTED` với ceiling `220` documentation lines,
zero source-test growth và generated manifest/projection được khai riêng. Exact next
sau durable inventory handoff chỉ là **NAV-DOM-B0 focused MRO contract remediation**.
DOM-B1–B11, DOM-C–DOM-G, NAV-X và P2a2b vẫn blocked; Cumulative Phase Review Gate
chưa đến trigger `P3c`.

### NAV-DOM-B inventory Final Review

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths
`12/12`, provenance `10/10` và Core working manifest `385/385` đều PASS tại
attempt 1, zero automatic retry. Bounded reviewer đầu đạt `11/12` và fail-closed vì
inventory dùng eval ID rút gọn `skill-research-adversarial`; registry authority thật
là `skill-research-adversarial-gates`. Tài liệu và reviewer được sửa theo authority;
supervisor độc lập sau state change đạt `12/12`.

Capacity replay đạt zero source-test, `89/220` documentation trước final evidence
append và `949/8192` data bytes cho active-task claim; root cardinality giữ `63`.
Final Review: **PASS cho inventory, REMEDIATION_REQUIRED cho implementation**. Năm
focused contract case phải được DOM-B0 sửa và khôi phục `64/64` trước mọi placement.

## NAV-DOM-B0 — focused MRO contract remediation

B0 mở trên base `7bc069c` sau terminal inventory handoff
`handoff-155271fb74673c457e3bcd37`. Capacity Gate đạt `ADMITTED` trước mutation với
ceiling `80` source-test, `120` documentation, `8.192` data bytes; exact scope chỉ
gồm năm focused shard, authority inventory và generated working manifest.

Remediation không đổi facade hoặc runtime. Năm assertion vẫn giữ method identity,
constructor signature và exact lower-layer order, nhưng neo owner chain vào phần
đuôi MRO ngay trước `object` thay vì giả định owner của shard luôn ở index `1`.
Cách neo này phản ánh full facade hiện hành: các mixin tầng cao hơn có thể đứng trước
owner đang kiểm tra, trong khi owner-to-base chain vẫn phải liên tục và đúng thứ tự.

Acceptance bắt buộc là tám focused shard đạt `64/64`, năm root DOM-B đạt `72/72`,
Ruff/compile sạch, Core và governance gates xanh, capacity replay nằm trong envelope.
B1 và mọi placement successor vẫn blocked cho đến content commit, durable B0 handoff
và Context Memory refresh riêng.

### NAV-DOM-B0 Final Review

Tám focused shard đạt `64/64` và năm root contract đạt `72/72`, tất cả dưới
supervisor timeout 120 giây, heartbeat 5 giây, attempt 1, zero automatic retry.
Năm case từng fail nay pass; exact AST family và mọi behavior case tiếp tục xanh.

Ruff scoped, compile và diff check sạch. Documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, portable paths `12/12`, provenance `10/10` và Core
working manifest `385/385` đều PASS. Capacity replay trước final evidence append đạt
zero source-test growth, `18/120` documentation, zero data; root cardinality giữ
`63`. Final Review verdict: **PASS**. DOM-B1 chỉ được mở sau durable B0 handoff và
Context Memory refresh; mọi successor khác vẫn blocked theo decomposition.

## NAV-DOM-B1 — shared capability acceptance support

B1 mở trên base `b07a789` từ handoff
`handoff-0c80e08750c41b702b3a9176`. Baseline độc lập đạt root capability `23/23`
và capability topology focused `8/8`, attempt 1, zero automatic retry.

Inventory xác nhận root acceptance đang sở hữu đồng thời disposable Git repository,
working manifest, protected application/project fixtures và 23 behavior case. B1 chỉ
chuyển `NOW`, Git/JSON helpers và repository builder sang
`capability_lifecycle/test_support.py`; candidate/assembly payload, assertions và
case IDs vẫn ở root để B2–B5 reshard theo nhóm behavior. Topology đăng ký support
owner với dependency một chiều tới public facade và research receipt hash, theo mẫu
shared fixture hiện hành của continuity portability.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `220` source-test, `120`
documentation, zero data và năm non-generated path. B2 vẫn blocked cho đến root
giữ `23/23`, topology/focused baseline xanh, Final Review, durable handoff và refresh.

### NAV-DOM-B1 Final Review

Root capability giữ `23/23`; tám focused capability shard giữ `64/64`, tổng cộng
`87/87` case dưới chín supervisor độc lập, attempt 1, zero automatic retry. Root
acceptance giảm từ `506` xuống `397` dòng; support mới có `134` dòng và không có
reverse dependency về root.

Ruff scoped, compile, topology JSON và diff check sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `386/386` đều PASS. Capacity replay trước final
evidence append đạt `141/220` source-test, `18/120` documentation, zero data; root
cardinality giữ `63`. Final Review verdict: **PASS**. DOM-B2 chỉ được mở sau content
commit, durable B1 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B2 — plan/apply/rollback acceptance reshard

B2 mở trên base `a7910b7` từ handoff
`handoff-46e70cf0f810703e3308dfc3`. Root baseline độc lập đạt `23/23`, attempt 1,
zero automatic retry. AST inventory khóa đúng năm case đầu, từ `plan-is-read-only`
đến `explicit-rollback-restores-functional-state`; boundary nguồn ở dòng `163–194`
trước mutation.

Architecture challenge không có blocker. Rủi ro material là import ngược root,
fixture/payload duplication, case-set drift, direct-invocation drift và partial
topology migration. Thiết kế khóa chúng bằng cách chuyển `candidate`, `assembly`,
`reason` và `snapshot` sang shared support một chiều, tạo focused shard tự chạy với
chính năm case ID, giữ 18 case còn lại trong root và đăng ký topology atomically.
Facade, runtime, CLI, payload bytes và assertion semantics không được đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `220` source-test, `120`
documentation, zero data và sáu non-generated path. DOM-B3 cùng mọi successor khác
vẫn blocked đến khi focused `5/5`, root `18/18`, union `23/23`, Final Review,
durable handoff và Context Memory refresh đều hoàn tất.

### NAV-DOM-B2 Final Review

Focused plan/apply/rollback đạt `5/5`, root còn lại đạt `18/18` và tám owner-focused
shard đạt `64/64`, tổng `87/87` case. Lần gọi focused đầu fail trước case vì nested
entrypoint thiếu tools-root bootstrap; một invocation mới sau correction đạt `5/5`,
không retry suite cũ. Bốn shared helper giữ exact AST và case-set được phân hoạch
đúng `5+18=23`, không import ngược root.

Ruff check, compile, topology JSON và diff check sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `387/387` đều PASS. Formatter từng làm capacity
replay fail-closed ở `245/220`; compact layout không đổi AST đưa replay về
`209/220` source-test, documentation trong `120`, zero data và cardinality `63`.
Final Review verdict: **PASS_AFTER_REMEDIATION**. DOM-B3 chỉ được mở sau content
commit, durable B2 handoff và Context Memory refresh.

## NAV-DOM-B3 — concurrency, stale-state và recovery acceptance reshard

B3 mở trên base `e5da870` từ handoff
`handoff-2446b71d9c01cc9ae4bb8693`. Root baseline độc lập đạt `18/18`, attempt 1,
zero automatic retry. AST inventory khóa đúng chín case liên tiếp từ
`dirty-git-blocked` đến `interrupted-transaction-recovery`, boundary nguồn ở dòng
`131–263` trước mutation; chín case còn lại thuộc B4/B5.

Architecture challenge không có blocker. Lock, dirty tree, expiry, stale head/policy,
plan tamper, write-boundary failure và crash recovery đều chạy trong disposable
repository. Rủi ro material là env cleanup, direct nested invocation, case-set drift
và partial topology migration; chúng được khóa bằng exact `9+9=18` partition,
tools-root bootstrap, không chuyển helper/runtime và topology atomic với shard.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `220` source-test, `120`
documentation, zero data và bốn non-generated path. DOM-B4 cùng mọi successor khác
vẫn blocked đến focused `9/9`, root `9/9`, owner regressions, Final Review, durable
handoff và Context Memory refresh.

### NAV-DOM-B3 Final Review

Focused concurrency/recovery đạt `9/9`, root còn lại đạt `9/9`, focused
plan/apply/rollback giữ `5/5` và tám owner-focused shard giữ `64/64`, tổng cộng
`87/87` case dưới các supervisor độc lập, attempt 1, zero automatic retry. Exact
case partition giữ `9+9=18`, nested shard tự bootstrap tools root và không import
ngược facade acceptance.

Ruff scoped, compile, topology JSON và diff check sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `388/388` đều PASS. Final capacity replay đạt
`146/220` source-test, `34/120` documentation, zero data; root
cardinality giữ `63`. Final Review verdict: **PASS**. DOM-B4 chỉ được mở sau content
commit, durable B3 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B4 — activation, snapshot/path và vendor acceptance reshard

B4 mở trên base `a80b11a` từ handoff
`handoff-4e8ff31d8baac654a5b429ab`. Root baseline độc lập đạt `9/9`, attempt 1,
zero automatic retry. AST inventory khóa đúng sáu case liên tiếp từ
`blocking-gate-cannot-activate` đến `competing-framework-is-principles-only`,
boundary nguồn ở dòng `118–195` trước mutation; ba case còn lại thuộc B5.

Architecture challenge không có blocker. Rủi ro material là bỏ lại vendor fixture
helper ở root, direct nested invocation, case-set drift và partial topology migration.
Thiết kế chuyển `vendor_candidate` cùng `vendor_assembly` với sáu consumer case,
khóa exact `6+3=9` partition, tools-root bootstrap và topology atomic; runtime,
payload bytes, public facade cùng assertion semantics không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `220` source-test, `120`
documentation, zero data và bốn non-generated path. DOM-B5 cùng mọi successor khác
vẫn blocked đến focused `6/6`, root `3/3`, owner regressions, Final Review, durable
handoff và Context Memory refresh.

### NAV-DOM-B4 Final Review

Focused activation/snapshot/path/vendor đạt `6/6`, root còn lại đạt `3/3`, focused
concurrency/recovery giữ `9/9`, focused plan/apply/rollback giữ `5/5` và tám
owner-focused shard giữ `64/64`, tổng cộng `87/87` case dưới các supervisor độc lập,
attempt 1, zero automatic retry. Hai vendor fixture helper đi cùng toàn bộ consumer;
exact case partition giữ `6+3=9` và nested shard không import ngược root acceptance.

Ruff scoped, compile, topology JSON và diff check sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `389/389` đều PASS. Final Capacity Gate giữ
`212/220` source-test, `34/120` documentation, zero data và root cardinality `63`.
Final Review verdict: **PASS**. DOM-B5 chỉ được mở sau content commit, durable B4
handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B5 — usage, deprecation và update acceptance reshard

B5 mở trên base `6d81f50` từ handoff
`handoff-8d9aea22d084dbd7e8e874b9`. Root baseline độc lập đạt `3/3`, attempt 1,
zero automatic retry. Inventory khóa toàn bộ ba case còn lại ở dòng `29–86`:
`usage-is-redacted-and-reviewable`, `deprecation-preserves-card-and-excludes-auto-state`
và `passing-update-supersedes-old-decision`.

Architecture challenge không có blocker. Material risk là aggregate eval và shared
support topology tiếp tục trỏ tới root caller sau retirement; historical handoff và
ledger references là evidence bất biến, không phải executable dependency. Thiết kế
retarget eval/topology atomically sang focused shard, giữ exact main AST và yêu cầu
zero remaining executable reference tới root; runtime và assertion semantics không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `180` source-test, `120`
documentation, zero data và năm non-generated path. DOM-B6 cùng mọi successor khác
vẫn blocked đến focused `3/3`, aggregate eval parity, full owner regressions, root
retirement proof, Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-B5 Final Review

Focused usage/state/update đạt `3/3`, activation/snapshot/vendor giữ `6/6`,
concurrency/recovery giữ `9/9`, plan/apply/rollback giữ `5/5` và tám owner-focused
shard giữ `64/64`, tổng cộng `87/87` case dưới các supervisor độc lập, attempt 1,
zero automatic retry. Aggregate eval argv và shared support topology đều trỏ tới
focused shard đã PASS; executable scope không còn reference tới root caller đã xóa.

Một full aggregate invocation kết thúc trong timeout nhưng output cuối bị detached
khỏi tool session; kết quả đó không được dùng làm PASS evidence và suite không bị
retry mù. Ruff scoped, compile, topology/eval JSON và diff check sạch. Documentation
`6/6`, phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`,
provenance `10/10` và Core working manifest `389/389` đều PASS. Final Capacity Gate
đạt `103/180` source-test, `36/120` documentation, zero data; root cardinality giảm
có chủ đích `63→62`. Final Review verdict: **PASS**. DOM-B6 chỉ được mở sau content
commit, durable B5 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B6 — telemetry privacy integration acceptance relocation

B6 mở trên base `c871f40` từ handoff
`handoff-e9f3b6fc1166eb6f18375b51`. Root baseline độc lập đạt `10/10`, attempt 1,
zero automatic retry trên host hiện tại. Inventory khóa đúng mười privacy case; nhánh
`windows-dpapi-roundtrip` có điều kiện theo platform tiếp tục được bảo toàn nguyên vẹn.

Architecture challenge không có blocker. Material risk là nested shard không còn nhìn
thấy tools-root imports, read-surface vẫn coupling với `agent_os_domain`, platform case
count thay đổi trên Windows, hoặc aggregate eval tiếp tục trỏ tới root caller. Thiết kế
relocate exact helper/main AST, bootstrap tools root trước domain import, retarget eval và
topology atomically, đồng thời giữ historical evidence bất biến; runtime, UX và assertion
semantics không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `360` source-test, `120`
documentation, zero data và sáu non-generated path. DOM-B7 cùng mọi successor khác vẫn
blocked đến focused privacy parity, capability regressions, root retirement proof,
governance/Core gates, Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-B6 Final Review

Focused telemetry privacy đạt `10/10`; usage/state/update giữ `3/3`,
activation/snapshot/vendor `6/6`, concurrency/recovery `9/9`, plan/apply/rollback
`5/5` và tám owner-focused shard `64/64`, tổng capability regression `87/87`.
Mọi shard chạy dưới supervisor độc lập, attempt 1, zero automatic retry. Exact năm
helper/main AST được giữ nguyên; nhánh Windows có điều kiện không đổi; aggregate eval
và topology đều trỏ tới nested shard đã PASS, không còn executable reference tới root
caller đã xóa.

Ruff scoped, compile, topology/eval JSON và diff checks sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `389/389` đều PASS. Final Capacity Gate đạt
`331/360` source-test, `36/120` documentation, zero data; root cardinality giảm có
chủ đích `62→61`. Final Review verdict: **PASS**. DOM-B7 chỉ được mở sau content
commit, durable B6 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B7 — router catalog và positive-route first shard

B7 mở trên base `2926c69` từ handoff
`handoff-04d94e0a637379463d27586e`. Root baseline độc lập đạt `18/18`, attempt 1,
zero automatic retry. Inventory khóa exact boundary tám case: hai catalog case và
`positive-route-1` đến `positive-route-6`; root giữ mười case còn lại cho B8.

Architecture challenge không có blocker. Material risk là thay đổi numbering/prompt
semantics, giữ aggregate eval, hoặc topology mới import ngược root. Thiết kế giữ exact
prompt/expected và case IDs, đăng ký hai eval bounded `8/8` và `10/10`, nested shard
chỉ import public facade, đồng thời tạo one-way `capability-routing` topology; runtime,
CLI, API và UX không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `220` source-test, `120`
documentation, zero data và sáu non-generated path. DOM-B8 cùng mọi successor khác
vẫn blocked đến shard parity `18/18`, topology/eval proof, governance/Core gates,
Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-B7 Final Review

Catalog/first-positive shard đạt `8/8`; root remaining shard đạt `10/10`, giữ tổng
router behavior `18/18` dưới hai supervisor độc lập, attempt 1, zero automatic retry.
Exact 12 prompt/expected được partition `6+6`, case IDs giữ `1–12`; eval đăng ký hai
bounded caller và topology mới chỉ phụ thuộc public facade/routing authority.

Routing sync lần đầu fail-closed đúng thiết kế vì manifest chưa rebuild và không được
tính PASS; sau manifest state change, supervisor mới đạt PASS với Core `391/391`.
Ruff scoped, compile, topology/eval JSON và diff checks sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12` và provenance
`10/10` đều PASS.

Final Capacity Gate đạt `88/220` source-test, `35/120` documentation, zero data và
root cardinality giữ `61`. Final Review verdict: **PASS**. DOM-B8 chỉ được mở sau
content commit, durable B7 handoff và Context Memory refresh; successor khác blocked.

## NAV-DOM-B8 — router remaining acceptance relocation và root retirement

B8 mở trên base `3e16cdf` từ handoff
`handoff-6e5f0ac0863bb1af1a745bdc`. Hai baseline độc lập đạt `8/8` cho catalog/first
positive routes và `10/10` cho sáu positive route còn lại cùng bốn fallback, card,
disabled/manual-only policy case; cả hai chạy attempt 1, zero automatic retry.

Architecture challenge không có blocker. Material risk là nested invocation mất
tools-root import, case ID hoặc assertion semantics bị drift, eval/topology migration
không nguyên tử, hoặc root caller vẫn còn executable reference. Thiết kế relocate exact
`CASES` và `main` AST, chỉ thêm bootstrap trước public-facade import, giữ eval ID
`capability-router-v2`, retarget topology/eval cùng mutation và yêu cầu zero live
reference tới root; runtime, CLI, API và UX không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `180` source-test, `120`
documentation, zero data và sáu non-generated path; root cardinality baseline `61`.
DOM-B9 cùng mọi successor khác vẫn blocked đến focused parity `18/18`, exact AST và
root retirement proof, governance/Core gates, Final Review, durable handoff và
Context Memory refresh.

### NAV-DOM-B8 Final Review

Catalog/first-positive shard giữ `8/8`; remaining positive/fallback/card/policy shard
đạt `10/10`, bảo toàn tổng router behavior `18/18` dưới hai supervisor độc lập,
attempt 1, zero automatic retry. `CASES` và `main` AST của mười case giữ nguyên;
nested shard bootstrap tools root trước public-facade import. Eval ID hiện hữu được
retarget, topology chỉ còn nested owner và executable scope không còn reference tới
root caller đã xóa.

Ruff scoped, compile bằng isolated bytecode cache, JSON và diff checks sạch. Routing
sync PASS sau manifest rebuild; documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, portable paths `12/12`, provenance `10/10` và Core working
manifest `391/391` đều PASS. Final Capacity Gate đạt `93/180` source-test,
`38/120` documentation, zero data và root cardinality giảm có chủ đích `61→60`.

Final Review verdict: **PASS**. DOM-B9 chỉ được mở sau content commit, durable B8
handoff và Context Memory refresh; DOM-B10, DOM-B11 cùng successor khác vẫn blocked.

## NAV-DOM-B9 — research candidate-corpus first shard

B9 mở trên base `a9f3682` từ handoff
`handoff-237544c4afbf96bc85bf440a`. Root baseline độc lập đạt `14/14`, attempt 1,
zero automatic retry. Corpus có đúng mười một candidate case; inventory khóa case
1–10 từ `safe-markdown-skill` đến `git-automation` cho B9. Root giữ
`duplicate-notebook-research` cùng connector, transition và receipt contract, tổng
bốn case cho B10.

Architecture challenge không có blocker. Material risk là copy fixture, nested anchor
sai, corpus partition drift và aggregate eval che khuất shard. Thiết kế extract exact
`namespace`/`materialize` helper sang shared support, khóa boundary bằng
`CANDIDATE_SHARD_SIZE = 10`, bootstrap tools root cho direct nested invocation và
đăng ký hai eval bounded `10/10` cùng `4/4`; facade, corpus, runtime, CLI, API và UX
không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `260` source-test, `120`
documentation, zero data và bảy non-generated path; root cardinality baseline `60`.
DOM-B10 cùng mọi successor khác vẫn blocked đến exact `10+4=14` parity, topology/eval
proof, governance/Core gates, Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-B9 Final Review

Candidate-corpus shard đạt `10/10`; root remainder đạt `4/4`, bảo toàn exact
`10+4=14` behavior dưới hai supervisor độc lập, attempt 1, zero automatic retry.
Exact `namespace`/`materialize` helper AST được chuyển sang shared support; corpus
partition giữ case 1–10 ở nested shard và duy nhất `duplicate-notebook-research` cùng
ba connector/transition/receipt contract ở root. Nested invocation bootstrap tools
root và topology chỉ phụ thuộc public facade, shared support cùng corpus authority.

Ruff scoped, isolated-cache compile, topology/eval JSON và diff checks sạch. Routing
sync PASS sau manifest rebuild; documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, portable paths `12/12`, provenance `10/10` và Core working
manifest `394/394` đều PASS. Final Capacity Gate đạt `153/260` source-test,
`39/120` documentation, zero data; root cardinality giữ `60` vì root caller chỉ
được retire tại B10.

Final Review verdict: **PASS**. DOM-B10 chỉ được mở sau content commit, durable B9
handoff và Context Memory refresh; DOM-B11 cùng successor khác vẫn blocked.

## NAV-DOM-B10 — research remaining contracts relocation và root retirement

B10 mở trên base `0211f30` từ handoff
`handoff-5371f52870e938f097bc85f0`. Hai baseline độc lập đạt `10/10` cho candidate
corpus shard và `4/4` cho `duplicate-notebook-research`, optional connector,
invalid-transition cùng receipt-tamper contract; cả hai chạy attempt 1, zero automatic
retry.

Architecture challenge không có blocker. Material risk là nested invocation mất
tools-root import, eval/topology/README migration không nguyên tử, hoặc executable
caller cũ còn sót lại. Thiết kế relocate exact `main` AST, chỉ thêm bootstrap tools
root trước public-facade import, retarget mọi caller sống cùng mutation và giữ handoff,
task-ledger lịch sử bất biến; facade, corpus, runtime, CLI, API và UX không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `180` source-test, `120`
documentation, zero data và sáu non-generated path; root cardinality baseline `60`.
DOM-B11 cùng mọi successor khác vẫn blocked đến focused parity `10+4=14`, exact AST,
zero-live-reference và root-retirement proof, governance/Core gates, Final Review,
durable handoff cùng Context Memory refresh.

### NAV-DOM-B10 Final Review

Remaining-contract shard đạt `4/4`; candidate-corpus shard giữ `10/10`, bảo toàn tổng
research acceptance `14/14` dưới hai supervisor độc lập, attempt 1, zero automatic
retry. `main` AST của bốn contract giữ nguyên; nested shard chỉ thêm tools-root
bootstrap trước public-facade import. Eval ID hiện hữu, topology và README command đều
trỏ tới nested owner; executable scope và manifest không còn caller root đã xóa.

Ruff scoped, isolated-cache compile, topology/eval/manifest JSON và diff checks sạch.
Routing sync, documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
portable paths `12/12`, provenance `10/10` và Core working manifest `394/394` đều
PASS. Final Capacity Gate nằm trong ceiling `180` source-test, `120` documentation,
zero data; root cardinality giảm có chủ đích `60→59`.

Final Review verdict: **PASS**. DOM-B11 chỉ được mở sau content commit, durable B10
handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-B11 — NotebookLM behavioral contract relocation

B11 mở trên base `af5bf0b` từ handoff
`handoff-c98e9bd3c9e9a0968b06317f`. Root baseline đạt `7/7`, precedence và schema
cùng PASS, attempt 1, zero automatic retry. Inventory khóa đúng hai positive case
`direct-research-studio-follow-up`, `targeted-visual-inspection-export` và năm
expected-failure case cho source scope, conversation continuity, interface choice,
bulk download cùng read-only mutation.

Architecture challenge không có blocker. Material risk là nested `ROOT` anchor sai,
eval migration không nguyên tử, hoặc topology làm mất quan hệ với skill, capability
registry/descriptor, trace schema và fixture corpus. Thiết kế relocate exact bốn
function AST, chỉ đổi `ROOT` từ `parents[1]` sang `parents[2]`, retarget eval hiện hữu
và khai báo dedicated `notebooklm-research` topology; external MCP/runtime, skill,
schema, registry, corpus, CLI, API và UX đều read-only.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `260` source-test, `120`
documentation, zero data và năm non-generated path; root cardinality baseline `59`.
Mọi successor vẫn blocked đến focused `7/7`, exact AST, zero-live-reference và root
retirement proof, governance/Core gates, Final Review, durable handoff cùng Context
Memory refresh.

### NAV-DOM-B11 Final Review

Dedicated behavioral shard đạt `7/7`, precedence và schema cùng PASS dưới supervisor
độc lập, attempt 1, zero automatic retry. Exact bốn function AST được giữ nguyên;
placement chỉ đổi `ROOT` anchor sang `parents[2]` và loại import `sys` không dùng đã
tồn tại ở root. Fixture, schema, registry, descriptor và skill bytes không đổi.

Eval ID hiện hữu trỏ tới nested owner; topology mới bind skill public facade với đầy
đủ registry/descriptor/schema/corpus dependency. Catalog routes giữ `8/8`; executable
scope và manifest không còn caller root đã xóa. Ruff scoped, isolated-cache compile,
topology/eval/manifest JSON và diff checks sạch. Routing sync, documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, portable paths `12/12`, provenance
`10/10` và Core working manifest `395/395` đều PASS.

Final Capacity Gate nằm trong ceiling `260` source-test, `120` documentation, zero
data; root cardinality giảm có chủ đích `59→58`. Final Review verdict: **PASS**.
Successor tiếp theo chỉ được mở sau content commit, durable B11 handoff và Context
Memory refresh.

## DOM-B parent closeout — VERIFIED

Parent closeout mở trên base `8c2de28` từ handoff
`handoff-cb9679576cb6cc1c392b1385`. Read-only terminal replay chạy 18 supervisor độc
lập, timeout 120 giây, attempt 1 và zero automatic retry. Mười integration shard đạt
`72/72`; tám unique capability-focused shard đạt `64/64`, tổng `136/136`.

| Contract family | Nested owner shard | Case |
| --- | --- | ---: |
| capability plan/apply/rollback | `capability_lifecycle/test_plan_apply_rollback.py` | 5 |
| capability concurrency/recovery | `capability_lifecycle/test_concurrency_recovery.py` | 9 |
| capability activation/snapshot/vendor | `capability_lifecycle/test_activation_snapshot_vendor.py` | 6 |
| capability usage/deprecation/update | `capability_lifecycle/test_usage_state_update.py` | 3 |
| telemetry/privacy integration | `capability_lifecycle/test_telemetry_privacy_integration.py` | 10 |
| router catalog/positive routes | `capability_routing/test_catalog_positive_routes.py` | 8 |
| router remaining routes/policies | `capability_routing/test_remaining_routes_policies.py` | 10 |
| research candidate corpus | `capability_research/test_candidate_corpus.py` | 10 |
| research remaining contracts | `capability_research/test_remaining_contracts.py` | 4 |
| NotebookLM behavioral contract | `notebooklm_research/test_behavioral_contract.py` | 7 |

Structural audit xác nhận cả năm retired root path không còn file, current eval hoặc
working manifest reference. Bảy current eval caller của các family đã đăng ký đều trỏ
thẳng tới entry được topology owner tương ứng khai báo; capability lifecycle public
facade tiếp tục được root topology index route một hop. Root cardinality là `58`.

Architecture challenge không có blocker: closeout không thay đổi source, test, eval,
topology hay runtime. Rủi ro stale caller inventory, mất contract khi reshard và
topology không discoverable được khóa bằng replay độc lập, exact retired-path audit
và đối chiếu eval-to-entry. Không có thay đổi product, UX, CLI hoặc API.

Verdict **VERIFIED**: B0–B11 giữ nguyên 72 integration case và 64 unique focused case,
đồng thời loại năm root integration test khỏi `_tools`. DOM-B đóng; DOM-C inventory
chỉ được phép mở sau content commit, durable parent handoff và Context Memory refresh.
DOM-D–DOM-G, NAV-X và P2a2b vẫn blocked theo thứ tự hiện hành. Cumulative Phase Review
Gate vẫn chưa đến trigger `P3c`.

Closeout persistence dùng exact scope một documentation path cộng generated manifest;
Capacity Gate chạy trước mutation với ceiling `120` docs và đạt `ADMITTED`.

Bounded Final Review đạt `13/13`. Documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, portable paths `12/12`, provenance `10/10`, routing sync
và Core working manifest `395/395` đều PASS. Final Capacity Gate đạt `44/120`
documentation, zero source-test và zero data growth.

## NAV-DOM-C — continuity core, transaction và lock inventory

DOM-C inventory mở trên base `d8c8d70` từ handoff
`handoff-dc472ad0c9cbbac2ad075bbb`. Current tree vẫn có đúng ba root test, tổng
`1.329` dòng và `58` executable case:

| Root test | Dòng | Executable case | SHA-256 | Current caller |
| --- | ---: | ---: | --- | --- |
| `test-continuity.py` | 736 | 36 | `093e2b25ff6dffd29623ed19325e507dae3983ddc0845d0396be012d5cf79a74` | eval + transaction fixture |
| `test-continuity-transactions.py` | 423 | 16 | `d15c9adc631a17d8f330732af0a280a497a6a3252b91a051e4541701b581dc81` | eval + lock/portability fixture |
| `test-continuity-transaction-lock.py` | 170 | 6 | `e5154d8068abb3dcd8238e445bdcc00ec2bdc20ade1e678361d3c214e0c194ec` | portability stale-lock proof |

Ba independent supervisor đạt `36/36`, `16/16` và `6/6`, attempt 1, zero automatic
retry. Transaction output giữ đúng hai non-executable case C23/C26; chúng không được
tính vào 58 executable case. Tám existing `continuity_transactions` owner-focused
shard đạt thêm `64/64`, nên baseline toàn inventory là `122/122` nhưng acceptance
parity của DOM-C vẫn được khóa riêng ở `58/58`.

Caller graph có coupling thật, không phải dead code: transaction test load fixture
từ continuity core; lock test load transaction fixture; portability `test_support`
load transaction fixture; portability `test_stale_lock` chạy lock proof bằng tên
path. Eval registry có hai caller root cho catalog lifecycle và transaction recovery.
Vì vậy xóa hoặc mass-move bất kỳ root nào trước khi tách support sẽ phá consumer.

### NAV-DOM-C architecture challenge và decomposition

Challenge verdict: **PASS_AFTER_DECOMPOSITION**. Rủi ro chính là circular test
ownership, stale string-path caller, mất thứ tự reason-code/failure injection và vô
tình biến C23/C26 thành executable. Thiết kế khóa support-first, một chiều import,
exact case ID/order, byte-equivalent fixture, direct caller retarget và independent
replay. Không leaf nào được đổi product, UX, CLI, API hoặc runtime behavior.

| Leaf | Scope atom | Case | Owner boundary |
| --- | --- | ---: | --- |
| DOM-C0 | inventory, caller graph, hashes, baseline và decomposition | 0 mới | documentation-only |
| DOM-C1 | extract core fixture/support; retarget core và transaction fixture anchor | 0 mới | new `continuity-core` topology |
| DOM-C2 | baseline, schema, template và doctor read-only contracts | 4 | `continuity_core` |
| DOM-C3 | identity, project, path, required và state-aware contracts C01–C05 | 9 | `continuity_core` |
| DOM-C4 | payload, source/revision drift, type và future-generation C06–C10 | 6 | `continuity_core` |
| DOM-C5 | dependency, supersession và handoff/completion C11–C17 | 7 | `continuity_core` |
| DOM-C6 | privacy, budgets, provider, registry và terminal failures C18–C29 | 10 | `continuity_core`; retire core root |
| DOM-C7 | extract transaction acceptance support; retarget lock và portability fixtures | 0 mới | `continuity-transactions` support |
| DOM-C8 | initialize, confirmation, containment, list và rollback contracts | 6 | `continuity_transactions` |
| DOM-C9 | migration, partial-write, stale-source và receipt-window failures | 5 | `continuity_transactions` |
| DOM-C10 | repair, backup/receipt tamper và schema boundary contracts | 5 | `continuity_transactions`; retire transaction root |
| DOM-C11 | stable/shared lock adoption, corrupt metadata và rollback release | 6 | `continuity_transactions`; retire lock root |
| DOM-C12 | parent closeout replay của 58 acceptance + 64 focused case | 0 mới | documentation-only |

Mỗi implementation leaf bị khóa ở tối đa tám non-generated path, `420` dòng
source-test growth, `120` documentation, zero data và tối đa 10 acceptance case.
DOM-C1 phải đi trước mọi split; DOM-C7 chỉ mở sau durable DOM-C6 handoff. Retired
root chỉ được xóa trong leaf ghi rõ khi mọi current eval, runpy/importlib và string
path caller đã retarget nguyên tử. DOM-C12 là parent closeout độc lập trước DOM-D.

Capacity Gate của inventory đạt `ADMITTED` trước mutation với ceiling `180`
documentation, zero source-test/data và exact scope một documentation path cộng
generated manifest. DOM-C1 cùng mọi successor vẫn blocked đến inventory Final Review,
content commit, durable handoff và Context Memory refresh; Cumulative Phase Review
Gate vẫn chưa đến trigger `P3c`.

### NAV-DOM-C inventory Final Review

Bounded Final Review đạt `12/12`, replay sealed giữ `58/58` acceptance và `64/64`
focused case. Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
portable paths `12/12`, provenance `10/10`, routing sync và Core `395/395` đều PASS.
Final Capacity Gate đạt `69/180` documentation, zero source-test/data; root cardinality
giữ `58`. Verdict: **PASS_AFTER_DECOMPOSITION**. Chỉ DOM-C1 được mở sau durable
inventory handoff và refresh; DOM-C2–C12 cùng mọi successor khác vẫn blocked.

## NAV-DOM-C1 — continuity core acceptance support

DOM-C1 mở trên base `c4dba90` từ handoff
`handoff-b163a2da653504ce1d518a90`. Baseline độc lập đạt `36/36` core acceptance,
`16/16` transaction acceptance và `64/64` tám transaction-focused shard, attempt 1,
zero automatic retry. Support prefix được khóa ở chín callable `write_json`, `git`,
`commit_all`, `source`, `make_fixture`, `derive`, `reference`, `has_code` và
`file_snapshot`; transaction consumer chỉ dùng `make_fixture`, `PROJECT_ID` cùng
`commit_all` qua W3 loader.

Architecture challenge không có blocker. Material risk là đổi callable AST hoặc đặt
sai `SOURCE_ROOT`/dynamic-loader anchor. Thiết kế tách exact support AST sang
`continuity_core/test_support.py`, giữ root runner làm public facade tạm thời đến
DOM-C6, retarget transaction W3 loader cùng mutation và đăng ký dedicated topology
một chiều. Product, UX, CLI, API, case ID/order và runtime contract không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và sáu non-generated path; root cardinality baseline `58`.
DOM-C2 cùng mọi successor khác vẫn blocked đến exact support/main proof, full parity,
governance/Core gates, Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-C1 Final Review

Core acceptance đạt `36/36`; transaction acceptance đạt `16/16` executable và giữ
nguyên hai deferred case C23/C26; tám existing transaction-focused shard đạt `64/64`.
Mọi successful supervisor đều attempt 1, zero automatic retry. Pre-final parity đã
bắt một anchor dùng nhầm `.agents` thay vì `_tools` trước khi case transaction chạy;
anchor được sửa về directory của runner và independent replay sau sửa đạt `16/16`.

Exact AST proof giữ nguyên chín support callable, core `main` và toàn bộ transaction
function; root không còn duplicate support owner. Transaction loader trỏ trực tiếp
tới nested support, topology index route một hop và root runner vẫn là stable facade
đến DOM-C6. Ruff, Pyright, compile, JSON, diff và purity checks sạch.

Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet
`12/12`, portable paths `12/12`, provenance `10/10`, routing sync và Core working
manifest `397/397` đều PASS. Final Capacity Gate đạt `398/420` source-test, nằm trong
`120` documentation, zero data và root cardinality giữ `58`. Final Review verdict:
**PASS**. Chỉ DOM-C2 được mở sau content commit, durable DOM-C1 handoff và Context
Memory refresh; DOM-C3–C12 cùng mọi successor khác vẫn blocked.

## NAV-DOM-C2 — continuity core baseline contracts

DOM-C2 mở trên refreshed base `0692244` từ handoff
`handoff-c8891d6fb46176f8155f3f71`. Aggregate baseline đạt `36/36`, attempt 1 và
zero automatic retry. Inventory khóa tám statement đầu của `main` thành đúng bốn
case baseline, schema, template và byte-preserving doctor; object `baseline` còn là
input sống của C05 nên aggregate phải dùng cùng một lần `derive`, không được replay
hoặc nhân đôi case.

Architecture challenge không có blocker. Material risk là focused shard tạo baseline
thứ hai bên trong aggregate, đổi thứ tự/ID, hoặc import ngược root runner. Thiết kế
cho shard trả `(baseline, cases)` bằng direct function call một chiều; CLI focused chỉ
serialize bốn case khi được chạy độc lập. Product, UX, API, runtime và 36-case
aggregate contract không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và năm non-generated path; root cardinality baseline `58`.
DOM-C3 cùng mọi successor khác vẫn blocked đến focused `4/4`, aggregate `36/36`,
exact ID/order, governance/Core gates, Final Review, durable handoff và refresh.

### NAV-DOM-C2 Final Review

Focused baseline shard đạt `4/4`; aggregate giữ `36/36`, exact bốn ID đầu và toàn bộ
thứ tự case, attempt 1, zero automatic retry. AST proof xác nhận tám statement
baseline/schema/template/read-only được chuyển nguyên vẹn; mọi statement C01 đến
terminal còn lại giữ nguyên. Aggregate chỉ gọi `evaluate_baseline_contracts` một lần
và tái sử dụng đúng `baseline` cho C05, không nhân đôi executable case.

Eval mới trỏ trực tiếp nested owner; topology route root tới shard và support theo
một chiều. Ruff, Pyright, compile, JSON và diff checks sạch. Documentation `6/6`,
phase-review `6/6`, capacity-contract `10/10`, growth-ratchet `12/12`, portable paths
`12/12` và provenance `10/10` đều PASS.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và root cardinality `58`. Final Review verdict: **PASS**. Chỉ DOM-C3 được mở sau
content commit, durable DOM-C2 handoff và Context Memory refresh; DOM-C4–C12 cùng
mọi successor khác vẫn blocked.

## NAV-DOM-F4 — eval-diagnostics shared scenario/support extraction

DOM-F4 mở trên claim commit `feaf84d` từ handoff
`handoff-23a533f540da26e6f1529663` sau Context Memory refresh `FRESH`. Root baseline
có 286 dòng, 9.391 byte, SHA-256
`22f8e0048fbe11195b16575e445f9c591b3987398e92353e297ed465a516204f`, mode
`100644`; aggregate đạt `15/15`, ID-order SHA-256
`d6e2a4afd2f3d4faadd501f6ad26762acfe20c5651a4d37d8a7fc1418603e336`, attempt 1
và zero automatic retry. Canonical eval row là caller sống duy nhất.

Architecture challenge không có blocker. Domain `eval_diagnostics` chỉ sở hữu
acceptance support và aggregate; dependency một chiều đến `run-agent-os-evals.py`,
không trở thành runtime/API authority và không đổi product, UX, CLI hoặc diagnostic
behavior. Hai builder tách structured/timeout setup khỏi sensitive/false-positive
setup để F5 và F6 không phụ thuộc chéo. Material risk là runner path sai trong nested
module, scenario statement drift, result AST/ID order drift, secret leak, eval/root bị
retire sớm hoặc topology tạo reverse import.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu declared path, ceiling
`420` source-test, `120` documentation, zero data, zero case mới và tools-root
baseline `47`. Controls là exact fixture/setup/results/output-tail AST hash, direct
runner identity, aggregate `15/15`, eval byte parity, topology one-way dependency,
root cardinality bất biến, timeout `120` giây, heartbeat `5` giây, process-tree kill,
zero automatic retry và clean-clone replay. DOM-F5 cùng mọi successor vẫn blocked
đến bounded Final Review, durable handoff và Context refresh; Cumulative Phase Review
Gate chưa đến trigger `P3c`.

### NAV-DOM-F4 bounded Final Review

Self-review xác nhận thay đổi chỉ extract shared acceptance setup thành hai builder
structured và sensitive; root aggregate, canonical eval, runner, product, UX, API,
CLI và diagnostic behavior không đổi. `SENSITIVE_FIXTURES`, structured setup và
sensitive setup giữ exact baseline AST hash lần lượt
`77c2d0b2f111cf6816a13c226f116055747bb3fafa82d9aab6e322e772d4384e`,
`a7e2c4a509b38c7cd4fb8d6e53ee75f25ae149499b42dc062e12f9262b8e7e79` và
`a87fede77cb95b77ddbb2a213c46423e7a1feac0193a2d39553e71fd38540038`.
Root giữ exact results/output-tail AST hash, 15 ID order hash và mode `100644`;
support trỏ direct đến canonical runner, eval registry byte-identical và tools-root
cardinality giữ `47`.

First runtime replay phát hiện root results còn cần hai runner constants sau
extraction và fail-fast bằng `NameError`; remediation tối thiểu import chính shared
`runner` identity, không đổi results AST. Rerun đạt aggregate `15/15`, canonical eval
`1/1`; Ruff, Pyright và compile sạch. Release tree `8/8`, phase-review `6/6`,
documentation `6/6`, capacity `10/10`, growth `12/12`, portable paths `12/12`,
provenance `10/10`, root-cardinality `12/12` và Core `420/420` đều pass. Final
Capacity Gate giữ `ADMITTED` tại `228/420` source-test, `55/120`
documentation, zero data, zero case mới, không offending path; generated manifest
tách riêng. Exact staged-patch clean clone lặp lại aggregate `15/15`,
root-cardinality `12/12`, Core `420/420`, exact moved/unmoved AST hashes, direct
runner identity, 15-ID order, eval byte parity, topology và mode proof. Bounded Final
Review verdict: **PASS_AFTER_REMEDIATION** do missing shared runner import ở first
replay đã được sửa và regression pass. Chỉ DOM-F5 được phép mở sau content commit,
durable DOM-F4 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-F5 — structured eval diagnostics focused shard

DOM-F5 mở trên claim commit `39b24f6` từ handoff
`handoff-44f8eabab404d770ee9269be` sau Context Memory refresh `FRESH`. Root hiện có
131 dòng, 4.536 byte, SHA-256
`bee59085815e867a6878cad918f661373afadd3398987f80e1b562b280e2d88f`; aggregate
đạt `15/15`, canonical eval `1/1`, attempt 1 và zero automatic retry. Bảy case
structured/bounded/fallback/evaluate/timeout giữ ID-order SHA-256
`bc225ecf492a5c9e8e4216ac6481f88a73f567ce1b6775c38857cd776b8d6959`.

Architecture challenge không có blocker. Focused shard là owner duy nhất của bảy
result expression và gọi shared structured scenario builder; root chỉ ghép kết quả
focused trước tám case sensitive/false-positive. Dependency một chiều là root đến
focused shard đến shared support đến canonical runner. Product, UX, API, CLI,
diagnostic behavior, 15-case aggregate và canonical eval/root entrypoint không đổi;
DOM-F6 và root retirement đều ngoài scope.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa bảy focused case
và tools-root baseline `47`. Controls là exact seven-result AST/ID order, unchanged
sensitive setup/result và output-tail AST, focused `7/7`, aggregate `15/15`, eval
registry/topology parity, root cardinality bất biến, timeout `120` giây, heartbeat
`5` giây, process-tree kill, zero automatic retry và clean-clone replay. DOM-F6 cùng
mọi successor vẫn blocked đến bounded Final Review, durable handoff và Context
refresh; Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F5 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate đúng bảy structured result expression
vào focused owner và thêm focused eval; root vẫn là canonical 15-case aggregate,
không retire entrypoint, không mở DOM-F6 và không đổi product, UX, API, CLI hay
diagnostic behavior. Moved-result AST giữ exact hash
`972d3f18425ab8a86c2359e7915398338affcc508858ca160adb5250592ee7a8`;
sensitive assignment, sensitive result tail và output tail giữ exact baseline AST.
Bảy focused ID giữ exact order hash, aggregate giữ 15-ID order, topology không có
reverse import và tools-root cardinality giữ `47`.

Focused shard đạt `7/7`, aggregate `15/15` và focused eval pair `2/2`, đều attempt 1
và zero automatic retry. Ruff, format, Pyright và compile sạch. Release tree `8/8`,
phase-review `6/6`, documentation `6/6`, capacity `10/10`, growth `12/12`, portable
paths `12/12`, provenance `10/10`, root-cardinality `12/12` và Core `421/421` đều
pass. Capacity giữ `ADMITTED` tại `130/420` source-test, trong `120` documentation,
zero data và không offending path. Clean clone của exact staged patch lặp lại focused
`7/7`, aggregate `15/15`, root-cardinality `12/12` và Core `421/421`. Bounded Final
Review verdict: **PASS**. Chỉ DOM-F6 được phép mở sau content commit, durable DOM-F5
handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-F6 — sensitive eval diagnostics focused shard

DOM-F6 mở trên claim commit `c34da31` từ handoff
`handoff-b31f36a8076308f0f255b556` sau Context Memory refresh `FRESH`. Root baseline
có 52 dòng, 1.529 byte, SHA-256
`3bf51a71f006f57641a07592389d561d73873d1491d442d5a3decaff3d31e954`;
aggregate đạt `15/15`, structured shard đạt `7/7` và focused eval pair đạt `2/2`,
attempt 1 và zero automatic retry. Tám case credential-redaction/false-positive giữ
ID-order SHA-256
`4a814cddddc0ddaa63a2f6383c1c4ee4fb669e503974dffdf1ad16ee8d61073e`;
aggregate 15 ID giữ SHA-256
`d6e2a4afd2f3d4faadd501f6ad26762acfe20c5651a4d37d8a7fc1418603e336`.

Architecture challenge không có blocker. Focused shard là owner duy nhất của bảy
credential-redaction result sinh từ shared `SENSITIVE_FIXTURES` và một
false-positive boundary; root chỉ ghép structured results trước sensitive results.
Dependency một chiều là root đến hai focused shard, mỗi shard đến shared support và
shared support đến canonical runner. Product, UX, API, CLI, diagnostic behavior,
15-case aggregate và canonical eval/root entrypoint không đổi; DOM-F7 và root
retirement đều ngoài scope. Material risk là đổi ID order, mất safe suffix, làm lộ
private value, reverse import hoặc retarget canonical eval sớm.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa tám focused case
và tools-root baseline `47`. Controls là exact sensitive assignment/list AST,
`SENSITIVE_FIXTURES`/scenario builder, output-tail AST, eight-ID và aggregate-ID
order, private-value negative assertions, focused `8/8`, aggregate `15/15`, eval
registry/topology parity, root cardinality bất biến, timeout `120` giây, heartbeat
`5` giây, process-tree kill, zero automatic retry và clean-clone replay. DOM-F7 cùng
mọi successor vẫn blocked đến bounded Final Review, durable handoff và Context
refresh; Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F6 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate đúng bảy credential-redaction result và
một false-positive boundary vào focused owner; root vẫn là canonical 15-case
aggregate, không retire entrypoint, không mở DOM-F7 và không đổi product, UX, API,
CLI hay diagnostic behavior. Moved assignment/list AST giữ exact SHA-256
`a61275202ea4125b9f0bd81a688f073a7c4d8eae9d1846bb814be8d17ee99bfb` và
`1e8ca78710244911a6333643fb1cedd8773b64cf94aed3a6fca2026d59f926f3`;
focused cùng root output-tail giữ
`1e442a7dabbdd304615d135845896c9ca7f715645d5773705642508fb1625f03`.
`SENSITIVE_FIXTURES`, scenario builder, eight-ID order và aggregate 15-ID order giữ
exact baseline; topology không có reverse import và tools-root cardinality giữ `47`.

Focused shard đạt `8/8`, aggregate `15/15` và focused eval trio `3/3`, đều attempt 1
và zero automatic retry. Ruff/format trên changed Python paths, Pyright, compile và
JSON sạch. Release tree `8/8`, phase-review `6/6`, documentation `6/6`, capacity
`10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10`,
root-cardinality `12/12` và Core `422/422` đều pass. Full-tree Ruff còn 161 legacy
finding ngoài declared scope; DOM-F6 không sửa lan các path đó.

Final Capacity giữ `ADMITTED` trong ceiling `420` source-test, `120` documentation,
zero data và không offending path. Exact-final-staged-patch clean clone lặp lại
focused `8/8`, aggregate `15/15`, root-cardinality `12/12`, Core `422/422`, Ruff
changed-path và Pyright. Bounded Final Review verdict: **PASS**. Chỉ DOM-F7 được
phép mở sau content commit, durable DOM-F6 handoff và Context Memory refresh; mọi
successor khác vẫn blocked.

## NAV-DOM-F7 — diagnostics aggregate retarget and root retirement

DOM-F7 mở trên claim commit `79eec20` từ handoff
`handoff-00db5e180f85f051e324f5d4` sau Context Memory refresh `FRESH`. Root baseline
có 36 dòng, 954 byte, mode `100644`, SHA-256
`045e3b4e3bb5a63c8baee4f6c540970062cc45ae98226dfe1b608caa9bcc4cec`;
`main` AST giữ SHA-256
`ac137a603747acc1affd4ecdb9886ac85b7353091c8c71d182e3769c66a8b158`.
Aggregate đạt `15/15`, hai focused shard đạt `7/7 + 8/8`, eval trio đạt `3/3`,
15-ID order giữ
`d6e2a4afd2f3d4faadd501f6ad26762acfe20c5651a4d37d8a7fc1418603e336`,
attempt 1 và zero automatic retry.

Architecture challenge không có blocker. Domain `eval_diagnostics` đã sở hữu hai
focused shard và shared support, nên nested aggregate là terminal owner tự nhiên;
compatibility wrapper ở tools root sẽ trái mục tiêu giảm cardinality. Product, UX,
API, CLI, runner và diagnostic behavior là non-goal. Material risk là nested import
không thấy tools root, `main` hoặc ID order drift, eval/topology retarget không nguyên
tử, historical receipt bị sửa, root caller còn sống hoặc cardinality không giảm.

Capacity Gate đạt `ADMITTED` trước source mutation với năm non-generated path,
ceiling `420` source-test, `120` documentation, zero data, zero case mới và tools-root
baseline `47`. Controls là exact `main` AST/order/mode, nested `TOOLS_ROOT` bootstrap,
atomic eval/topology retarget, historical evidence read-only, zero-live-root-reference
proof, focused `7/7 + 8/8`, aggregate `15/15`, root cardinality `47→46`, timeout
`120` giây, heartbeat `5` giây, process-tree kill, zero automatic retry và
clean-clone replay. DOM-F8 cùng mọi successor vẫn blocked đến bounded Final Review,
durable handoff và Context refresh; Cumulative Phase Review Gate chưa đến trigger
`P3c`.

### NAV-DOM-F7 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate canonical aggregate vào nested owner,
retarget topology/eval và retire root; không đổi product, UX, API, CLI, runner,
diagnostic behavior, không thêm compatibility wrapper và không mở DOM-F8. `main`
giữ exact AST SHA-256
`ac137a603747acc1affd4ecdb9886ac85b7353091c8c71d182e3769c66a8b158`,
15-ID order giữ
`d6e2a4afd2f3d4faadd501f6ad26762acfe20c5651a4d37d8a7fc1418603e336`
và mode giữ `100644`. Nested bootstrap chỉ thêm tools root vào import path.

Aggregate đạt `15/15`, hai focused shard đạt `7/7 + 8/8` và canonical eval trio
đạt `3/3`, attempt 1 và zero automatic retry. Eval row/topology cùng trỏ nested
owner, root file vắng mặt, live root reference bằng zero, historical evidence không
đổi và direct tools cardinality giảm đúng `47→46`. Ruff, format, Pyright, compile và
JSON sạch; release tree `8/8`, phase-review `6/6`, documentation `6/6`, capacity
`10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10`,
root-cardinality `12/12` và Core `422/422` đều pass.

Final Capacity giữ `ADMITTED` trong ceiling `420` source-test, `120` documentation,
zero data và không offending path. Exact-final-staged-patch clean clone lặp lại
aggregate `15/15`, focused `7/7 + 8/8`, eval trio `3/3`, root-cardinality `12/12`,
Core `422/422`, exact AST/order/topology/eval/mode, zero-live-reference, Ruff và
Pyright. Bounded Final Review verdict: **PASS**. Chỉ DOM-F8 được phép mở sau content
commit, durable DOM-F7 handoff và Context Memory refresh; mọi successor khác vẫn
blocked.

## NAV-DOM-F8 — portable lexical and collision policy shard

DOM-F8 mở trên claim commit `cc5acb8` từ handoff
`handoff-10d40d8b0a2eaa65569c3df5` sau Context Memory refresh `FRESH`. Root baseline
có 164 dòng, 5.812 byte, mode `100755`, SHA-256
`9ed4fe357e865de9c4d3a42b8a19fd4d4d806fbfb99a78803fb5273e88f51366`;
aggregate đạt `12/12`, attempt 1 và zero automatic retry. Mười case lexical,
traversal, reserved-name, invalid-character và collision giữ ID-order SHA-256
`2fe79b233fca4b4c742159874739d92435e2b1fc8c99fbd47ab8b0e6ab64968e`;
aggregate 12 ID giữ
`2c2b641e8c547e6be1a3ff6dacd553ce0e9dc3da49188b3939fa1ca58054d77b`.

Architecture challenge không có blocker. Domain `portable_paths` chỉ sở hữu
acceptance proof và phụ thuộc một chiều đến canonical `agent_os_paths`; nó không trở
thành runtime/API authority. Product, UX, CLI và path behavior là non-goal. Hai case
filesystem/vendor được giữ ở root cho DOM-F9. Material risk là helper/chunk AST hoặc
ID order drift, nested import sai, root mode mất executable bit, Windows/Unicode
boundary giảm coverage, topology tạo reverse import hoặc root bị retire sớm.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa mười focused case
và tools-root baseline `46`. Controls là exact `accepted`/`rejected`, moved lexical
chunk, unchanged filesystem/output-tail AST, focused `10/10`, aggregate `12/12`,
eval/topology parity, root mode `100755`, cardinality bất biến, timeout `120` giây,
heartbeat `5` giây, process-tree kill, zero automatic retry và clean-clone replay.
DOM-F9 cùng mọi successor vẫn blocked đến bounded Final Review, durable handoff và
Context refresh; Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F8 bounded Final Review

Self-review xác nhận thay đổi chỉ tách mười lexical/collision acceptance case vào
owner `portable_paths`, thêm topology/eval focused row và giữ root làm canonical
aggregate cho hai case filesystem/vendor của DOM-F9; không đổi product, UX, API,
CLI, runtime path behavior, không thêm compatibility wrapper và không retire root.
Hai helper `accepted`/`rejected` giữ exact AST SHA-256 lần lượt
`556a67a72353fd2c1ed7f6a2beb0280e32b6a9e80ba987f5d8afbf0878c69511` và
`8086ad1affb522af682b24a3b5dc874810c0839929c8072622fd698fc8d7b161`;
moved lexical chunk giữ
`e0e3fe118ba3325954da334c4244a6b3ebc98a23d85f5ae06cf57b4dd51f9480`,
filesystem tail giữ
`5aa664ff55262f701f05838d6631639de8f78ac7e1a96d8a311b25c3081f8c45`
và output tail giữ
`1e442a7dabbdd304615d135845896c9ca7f715645d5773705642508fb1625f03`.
Focused ten-ID và aggregate twelve-ID giữ exact baseline order hash; root giữ mode
`100755`. Dependency topology chỉ đi một chiều đến `agent_os_paths`.

Focused đạt `10/10`, aggregate đạt `12/12` và canonical eval pair đạt `2/2`,
attempt 1 và zero automatic retry. Release tree `8/8`, phase-review `6/6`,
documentation `6/6`, capacity `10/10`, growth `12/12`, portable paths `12/12`,
provenance `10/10`, root-cardinality `12/12` và Core `424/424` đều pass. Ruff,
format, Pyright, compile và JSON sạch; direct tools cardinality giữ đúng `46→46`.
Ruff formatter chỉ chuẩn hóa wrap dòng trong hai Python file sau lần format-check
đầu, và post-format AST/hash/order/mode proof giữ nguyên toàn bộ baseline.

Final Capacity giữ `ADMITTED` tại `186/420` source-test, `62/120`
documentation, zero data và không offending path. Exact-final-staged-patch clean
clone lặp lại focused `10/10`, aggregate `12/12`, eval pair `2/2`,
root-cardinality `12/12`, Core `424/424`, exact AST/order/topology/eval/mode, Ruff
và Pyright. Bounded Final Review verdict: **PASS_AFTER_REMEDIATION**. Chỉ DOM-F9
được phép mở sau content commit, durable DOM-F8 handoff và Context Memory refresh;
DOM-F10–F11 cùng mọi successor khác vẫn blocked.

## NAV-DOM-F9 — portable filesystem containment and checkout shard

DOM-F9 mở trên claim commit \`d811fbb\` từ handoff
\`handoff-890e06426c735377608ff3e1\` sau Context Memory refresh \`FRESH\`. Root baseline
có 88 dòng, 2.989 byte, mode \`100755\`, SHA-256
\`89e1263e428c8fc5b70d03cda9537558b78ac01f08decaabe0a09c5bcc911ca6\`;
aggregate đạt \`12/12\`, attempt 1 và zero automatic retry. Hai case safe-join
containment và vendor Windows checkout giữ ID-order SHA-256
\`04fe6bd5e509dd0d80173fdb3a013d908d634d88543acbcb2170c24ca4af50a6\`;
aggregate 12 ID giữ
\`2c2b641e8c547e6be1a3ff6dacd553ce0e9dc3da49188b3939fa1ca58054d77b\`.

Architecture challenge không có blocker. Shard mới chỉ sở hữu acceptance proof và
phụ thuộc một chiều đến canonical \`agent_os_paths\`; nó không trở thành runtime/API
authority. Product, UX, CLI, path behavior và \`.gitattributes\` policy là non-goal.
Material risk là temporary-root resolve sai khi nested, safe-join semantics hoặc Git
checkout bytes drift, moved block/output-tail AST hay case order đổi, root mất mode
executable, topology/eval lệch nhau hoặc root bị retire sớm.

Capacity Gate đạt \`ADMITTED\` trước source mutation với sáu non-generated path,
ceiling \`420\` source-test, \`120\` documentation, zero data, hai focused case và
tools-root baseline \`46\`. Controls là exact moved filesystem block và unchanged
output-tail AST, exact two/aggregate ID order, focused \`2/2\`, aggregate \`12/12\`,
eval/topology parity, root mode \`100755\`, cardinality bất biến, timeout \`120\` giây,
heartbeat \`5\` giây, process-tree kill, zero automatic retry và clean-clone replay.
DOM-F10 cùng mọi successor vẫn blocked đến bounded Final Review, durable handoff và
Context refresh; Cumulative Phase Review Gate chưa đến trigger \`P3c\`.

### NAV-DOM-F9 bounded Final Review

Self-review xác nhận thay đổi chỉ tách hai filesystem/checkout acceptance case vào
owner \`portable_paths\`, thêm focused eval/topology và giữ root làm canonical
aggregate cho DOM-F10; không đổi product, UX, API, CLI, \`.gitattributes\`, runtime
path behavior, không thêm compatibility wrapper và không retire root. Hai moved
\`with\` block giữ exact AST SHA-256
\`5aa664ff55262f701f05838d6631639de8f78ac7e1a96d8a311b25c3081f8c45\`;
root output tail giữ
\`1e442a7dabbdd304615d135845896c9ca7f715645d5773705642508fb1625f03\`.
Focused two-ID và aggregate twelve-ID giữ exact baseline order hash; nested
\`ROOT\` resolve đúng \`.agents\`, root giữ mode \`100755\`, dependency topology chỉ
đi một chiều đến \`agent_os_paths\`.

Focused đạt \`2/2\`, aggregate đạt \`12/12\` và canonical eval trio đạt \`3/3\`,
attempt 1 và zero automatic retry. Release tree \`8/8\`, phase-review \`6/6\`,
documentation \`6/6\`, capacity \`10/10\`, growth \`12/12\`, portable paths \`12/12\`,
provenance \`10/10\`, root-cardinality \`12/12\` và Core \`425/425\` đều pass. Ruff,
format, Pyright, compile và JSON sạch; direct tools cardinality giữ đúng \`46→46\`.

Final Capacity giữ \`ADMITTED\` tại \`108/420\` source-test, \`56/120\`
documentation, zero data và không offending path. Exact-final-staged-patch clean
clone lặp lại focused \`2/2\`, aggregate \`12/12\`, eval trio \`3/3\`,
root-cardinality \`12/12\`, Core \`425/425\`, exact AST/order/topology/eval/mode,
Ruff, format, Pyright và compile. Bounded Final Review verdict: **PASS**. Chỉ
DOM-F10 được phép mở sau content commit, durable DOM-F9 handoff và Context Memory
refresh; DOM-F11 cùng mọi successor khác vẫn blocked.

## NAV-DOM-F10 — portable aggregate retarget and root retirement

DOM-F10 mở trên claim commit 2be18e4 từ handoff
handoff-5bde1b06cc7ba0779031ea14 sau Context Memory refresh FRESH. Root baseline
có 27 dòng, 791 byte, mode 100755, SHA-256
a1f08009bcb45f3f2d45a43e23234e5c9cd71307d1d5458a9456e389191e2ae1;
main AST giữ
42e072a57552dc26dde4fb343024c373dd5f149f358c0fc449a0b7381878fe19,
aggregate 12 ID giữ
2c2b641e8c547e6be1a3ff6dacd553ce0e9dc3da49188b3939fa1ca58054d77b
và baseline đạt 12/12, attempt 1, zero automatic retry.

Architecture challenge không có blocker. Đây là relocation/retarget nguyên tử của
canonical acceptance aggregate, không đổi product, UX, API, CLI, runtime path
behavior hoặc focused owners. Material risk là nested bootstrap sai, main AST hoặc
ID order drift, executable mode mất, eval/topology retarget không nguyên tử, root
caller còn sống hay root bị giữ bằng compatibility wrapper.

Capacity Gate đạt ADMITTED trước source mutation với sáu non-generated path,
ceiling 420 source-test, 120 documentation, zero data, zero case mới và tools-root
baseline 46. Controls là exact main AST/order/mode, focused 10/10 + 2/2, aggregate
12/12, eval/topology parity, zero-live-reference, root cardinality 46→45, timeout
120 giây, heartbeat 5 giây, process-tree kill, zero automatic retry và clean-clone
replay. DOM-F11 cùng mọi successor vẫn blocked đến bounded Final Review, durable
handoff và Context refresh; Cumulative Phase Review Gate chưa đến trigger P3c.

### NAV-DOM-F10 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate canonical aggregate vào nested owner,
retarget topology/eval và retire root; không đổi product, UX, API, CLI, runtime
path behavior hoặc focused owners, không thêm compatibility wrapper và không mở
DOM-F11. main giữ exact AST SHA-256
42e072a57552dc26dde4fb343024c373dd5f149f358c0fc449a0b7381878fe19,
12-ID order giữ
2c2b641e8c547e6be1a3ff6dacd553ce0e9dc3da49188b3939fa1ca58054d77b
và nested aggregate giữ mode 100755. Eval row và topology cùng trỏ nested owner,
root file vắng mặt, live root reference bằng zero, historical evidence không đổi và
direct tools cardinality giảm đúng 46→45.

Aggregate đạt 12/12, focused shards đạt 10/10 + 2/2 và canonical eval trio đạt 3/3,
attempt 1 và zero automatic retry. Release tree 8/8, phase-review 6/6,
documentation 6/6, capacity 10/10, growth 12/12, portable paths 12/12, provenance
10/10, root-cardinality 12/12 và Core 425/425 đều pass. Ruff, format, Pyright,
compile và JSON sạch.

Final Capacity giữ ADMITTED tại 32/420 source-test, 53/120 documentation, zero data
và không offending path. Exact-final-staged-patch clean clone lặp lại aggregate
12/12, focused 10/10 + 2/2, eval trio 3/3, root-cardinality 12/12, Core 425/425,
exact AST/order/topology/eval/mode, zero-live-reference, Ruff, format, Pyright và
compile. Bounded Final Review verdict: **PASS**. Chỉ DOM-F11 được phép mở sau
content commit, durable DOM-F10 handoff và Context Memory refresh; mọi successor
khác vẫn blocked.

## NAV-DOM-F3 — cumulative-phase-review relocation/root retirement

DOM-F3 mở trên claim commit `838067c` từ handoff
`handoff-a245ae985c43d83d31b97a95` sau Context Memory refresh `FRESH`. Root baseline
có 154 dòng, 4.539 byte, SHA-256
`c4b9e34c9c736e14da4eeb1ddf2993ac20d15eaf5886ce8ee21bfc7a0a986d50`; output
order sáu case có SHA-256
`0473dfe42eb9e959423aa52fd5cfdda4a0953d975670a5ef174283a252ded66c` và đạt
`6/6`, attempt 1, zero automatic retry.

Architecture challenge không có blocker. Domain riêng `phase_review` chỉ sở hữu
regression proof và giữ dependency một chiều đến release-owned governance/reviewer/
resolver projections; nó không trở thành authority thứ hai, không thay
`docs/work-governance-contract.md` và không kích hoạt Cumulative Phase Review Gate.
Project, product, UX, API, CLI, governance text và routing behavior là non-goal.
Material risk là nested root resolve sai, helper/main AST hoặc case order drift,
eval/topology retarget không nguyên tử, project evidence bị ghi sai thành release
ownership, root caller còn sống và root cardinality không giảm.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa sáu case và tools
root baseline `48`. Controls là exact AST/order hash, atomic eval/topology retarget,
release-only dependency inventory, zero-live-reference proof, root cardinality
`48→47`, timeout `120` giây, heartbeat `5` giây, process-tree kill, zero automatic
retry và clean-clone replay. DOM-F4 cùng mọi successor vẫn blocked đến bounded Final
Review, durable handoff và Context refresh. Cumulative Phase Review Gate vẫn chưa đến
trigger `P3c`.

### NAV-DOM-F3 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate fixture vào owner regression riêng,
retarget topology/eval và retire root; không đổi governance authority, product, UX,
API, CLI hoặc routing behavior, không thêm compatibility wrapper và không mở
successor. Bốn function AST `read`, `contains_all`, `resolve`, `main` giữ exact
baseline hash; sáu case giữ exact order hash
`0473dfe42eb9e959423aa52fd5cfdda4a0953d975670a5ef174283a252ded66c`.
Eval row và topology cùng trỏ đến nested path, root caller bằng zero, mode `100644`
được giữ và direct tools cardinality giảm đúng `48→47`. Một dòng trống legacy giữa
import và hằng module được bỏ để Ruff sạch; function AST và runtime parity không đổi.

Focused đạt `6/6`, canonical eval row `1/1`; Ruff, Pyright và compile sạch. Release
tree `8/8`, phase-review `6/6`, documentation `6/6`, capacity `10/10`, growth
`12/12`, portable paths `12/12`, provenance `10/10`, root-cardinality `12/12` và
Core `418/418` đều pass, attempt 1 và zero automatic retry cho các shard JSON-native.
Final Capacity Gate giữ `ADMITTED` tại `175/420` source-test, `52/120`
documentation, zero data, tối đa sáu case, không offending path; generated manifest
tách riêng. Exact staged-patch clean clone lặp lại focused `6/6`, root-cardinality
`12/12`, Core `418/418`, exact AST/order/eval/topology/mode và
zero-live-root-reference proof. Bounded Final Review verdict: **PASS**. Chỉ DOM-F4
được phép mở sau content commit, durable DOM-F3 handoff và Context Memory refresh;
mọi successor khác vẫn blocked.

## NAV-DOM-F2 — documentation-governance relocation/root retirement

DOM-F2 mở trên claim commit `4ba8e55` từ handoff
`handoff-de6f1e2b52790424a7f3dc8d` sau Context Memory refresh `FRESH`. Root baseline
có 170 dòng, 5.652 byte, SHA-256
`0ff57ac0179a89466297729c8b4e0c0a73cea07e41cf4baea713ceb6c12835b5`; output
order sáu case có SHA-256
`58c5dd9e400a6463c69fa9aeee15ef44c9bb551b9503f356f70153fb08933e55` và đạt
`6/6`, attempt 1, zero automatic retry.

Architecture challenge không có blocker. Ghép fixture vào `publication` sẽ trộn
release-readiness với policy tài liệu nội bộ; ghép vào `capability_routing` sẽ đảo
ownership vì chỉ một trong sáu case gọi resolver. Domain riêng
`documentation_governance` chỉ sở hữu regression proof và giữ dependency một chiều
đến authority documents cùng resolver; nó không tự nhận ownership của `AGENTS.md`,
planner, reviewer hay NotebookLM skill. Product, UX, API, CLI, nội dung policy và
routing behavior là non-goal. Material risk là nested root resolve sai, helper/main
AST hoặc case order drift, eval/topology retarget không nguyên tử, root caller còn
sống và root cardinality không giảm.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa sáu case và tools
root baseline `49`. Controls là exact AST/order hash, atomic eval/topology retarget,
zero-live-reference proof, root cardinality `49→48`, timeout `120` giây, heartbeat
`5` giây, process-tree kill, zero automatic retry và clean-clone replay. DOM-F3 cùng
mọi successor vẫn blocked đến bounded Final Review, durable handoff và Context
refresh. Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F2 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate fixture vào owner regression riêng,
retarget topology/eval và retire root; không đổi policy document, product, UX, API,
CLI hoặc routing behavior, không thêm compatibility wrapper và không mở successor.
Bốn function AST `read`, `contains_all`, `resolve`, `main` giữ exact baseline hash;
sáu case giữ exact order hash
`58c5dd9e400a6463c69fa9aeee15ef44c9bb551b9503f356f70153fb08933e55`.
Eval row và topology cùng trỏ đến nested path, root caller bằng zero, mode `100644`
được giữ và direct tools cardinality giảm đúng `49→48`. Một dòng trống legacy giữa
import và hằng module được bỏ để Ruff sạch; function AST và runtime parity không đổi.

Focused đạt `6/6`, canonical eval row `1/1`; Ruff, Pyright và compile sạch. Release
tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity `10/10`, growth
`12/12`, portable paths `12/12`, provenance `10/10`, root-cardinality `12/12` và
Core `417/417` đều pass, attempt 1 và zero automatic retry cho các shard JSON-native.
Final Capacity Gate giữ `ADMITTED` tại `194/420` source-test, `52/120`
documentation, zero data, tối đa sáu case, không offending path; generated manifest
tách riêng. Exact staged-patch clean clone lặp lại focused `6/6`, root-cardinality
`12/12`, Core `417/417`, exact AST/order/eval/topology/mode và
zero-live-root-reference proof. Bounded Final Review verdict: **PASS**. Chỉ DOM-F3
được phép mở sau content commit, durable DOM-F2 handoff và Context Memory refresh;
mọi successor khác vẫn blocked.

## NAV-DOM-C3 — continuity identity và path contracts

DOM-C3 mở trên refreshed base `14ed2ea` từ handoff
`handoff-ab5cb325c54ea01beffcd2e2`. Aggregate baseline đạt `36/36`, attempt 1 và
zero automatic retry. Inventory khóa exact 11 statement tạo chín case C01–C05:
duplicate identity, wrong project, bốn unsafe path, symlink escape, missing required
và state-aware missing; chunk AST SHA-256 là
`bec18db2c728757e3460077dcf006da7f6c515779c7e4f5782d912f1470a3699`.

Architecture challenge không có blocker. Material risk là mất default binding
`value=unsafe` trong loop, đổi symlink semantics hoặc derive baseline lần hai trong
aggregate. Thiết kế chuyển nguyên 11 statement vào focused owner, truyền baseline
hiện hữu bằng direct call và chỉ standalone CLI mới chạy baseline prerequisite.
Product, UX, API, runtime và aggregate case order không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và năm non-generated path; root cardinality baseline `58`.
DOM-C4 cùng mọi successor khác vẫn blocked đến focused `9/9`, aggregate `36/36`,
exact AST/order, governance/Core gates, Final Review, durable handoff và refresh.

### NAV-DOM-C3 Final Review

Focused identity/path shard đạt `9/9` với baseline prerequisite PASS; aggregate giữ
`36/36`, exact case ID/order, attempt 1 và zero automatic retry. AST proof xác nhận
11 statement C01–C05 được chuyển nguyên vẹn, default binding `value=unsafe` vẫn là
AST `Name(unsafe)`, direct aggregate call chỉ chạy một lần và mọi statement
C06–terminal còn lại giữ nguyên.

Eval mới trỏ trực tiếp nested owner; topology route root qua baseline, identity/path
và support theo một chiều. Ruff, Pyright, compile, JSON và diff checks sạch.
Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet
`12/12`, portable paths `12/12` và provenance `10/10` đều PASS.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và root cardinality `58`. Final Review verdict: **PASS**. Chỉ DOM-C4 được mở sau
content commit, durable DOM-C3 handoff và Context Memory refresh; DOM-C5–C12 cùng
mọi successor khác vẫn blocked.

### NAV-DOM-C4 opening và challenge

Durable DOM-C3 handoff `handoff-62f29cf75811fdb02b0ca957` cùng Context Memory
`FRESH` mở duy nhất DOM-C4. Baseline aggregate ở commit
`8d023573bd25664ef429f7edf4a598d37cc53891` đạt `36/36`, attempt 1 và zero
automatic retry. Exact inventory khóa 13 statement liên tiếp C06–C10, sáu case,
AST SHA-256 `371d6b70320d11a2c6052de78e68a1c2c5ecba6c76785e0968aba783e54172f8`;
remainder C11–terminal có AST SHA-256
`4620d9544757da2315b6267a9a8aa1d65a0c6cfc74e1fb23bad3f20fd973069a`.

Architecture challenge không có blocker. Material risk là đổi phép tính source
drift từ `root.parent`, làm yếu future-generation `UNSUPPORTED` + preserved hash,
hoặc derive baseline lần hai trong aggregate. Thiết kế chuyển nguyên 13 statement
vào focused owner, nhận baseline hiện hữu bằng direct call; chỉ standalone CLI chạy
baseline prerequisite. Product, UX, API, runtime và aggregate case order không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và năm non-generated path; root cardinality baseline `58`.
DOM-C5 cùng mọi successor khác vẫn blocked đến focused `6/6`, aggregate `36/36`,
exact AST/order, governance/Core gates, Final Review, durable handoff và refresh.

### NAV-DOM-C4 Final Review

Focused payload/drift shard đạt `6/6` với baseline prerequisite PASS; aggregate giữ
`36/36`, exact case ID/order, attempt 1 và zero automatic retry. AST proof xác nhận
13 statement C06–C10 được chuyển nguyên vẹn, source-drift và future-generation
semantics không đổi, direct aggregate call chỉ chạy một lần với baseline hiện hữu,
và mọi statement C11–terminal còn lại giữ nguyên.

Eval mới trỏ trực tiếp nested owner; topology route root qua baseline, identity/path,
payload/drift và support theo một chiều. Ruff, Pyright, compile, JSON và diff checks
sạch. Documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing sync và
release-package purity đều PASS; Core manifest đạt `400/400`.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và root cardinality `58`. Final Review verdict: **PASS**. Chỉ DOM-C5 được mở sau
content commit, durable DOM-C4 handoff và Context Memory refresh; DOM-C6–C12 cùng
mọi successor khác vẫn blocked.

### NAV-DOM-C5 opening và challenge

Durable DOM-C4 handoff `handoff-6a10617a8834e2fa26bbf726` cùng Context Memory
`FRESH` mở duy nhất DOM-C5. Baseline aggregate ở commit
`63ef30dfaf25e82bcff86cd5ab85e2df8ac1f880` đạt `36/36`, attempt 1 và zero
automatic retry. Exact inventory khóa 15 statement liên tiếp C11–C17, bảy case,
AST SHA-256 `1c7590b6150245da24a48c8bcca48570ebd77e94b2dbe0d9993236d107fbeae5`;
remainder C18–terminal có AST SHA-256
`0bd9caca0a1b5d647d2f53d99dbf760164ecca590e0885cead22454b86c30d0d`.

Architecture challenge không có blocker. Material risk là mất shared
`invalid_handoff_result` giữa C16/C17, đổi conflict-readiness của C14 hoặc tách Git
fixture khỏi handoff validation boundary. Thiết kế chuyển nguyên 15 statement vào
focused owner, nhận baseline hiện hữu bằng direct call; chỉ standalone CLI chạy
baseline prerequisite. Product, UX, API, runtime và aggregate case order không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và năm non-generated path; root cardinality baseline `58`.
DOM-C6 cùng mọi successor khác vẫn blocked đến focused `7/7`, aggregate `36/36`,
exact AST/order, governance/Core gates, Final Review, durable handoff và refresh.

### NAV-DOM-C5 Final Review

Focused dependency/handoff shard đạt `7/7` với baseline prerequisite PASS; aggregate
giữ `36/36`, exact case ID/order, attempt 1 và zero automatic retry. AST proof xác
nhận 15 statement C11–C17 được chuyển nguyên vẹn, `invalid_handoff` chỉ derive một
lần cho shared C16/C17 result, direct aggregate call chỉ chạy một lần với baseline
hiện hữu và mọi statement C18–terminal còn lại giữ nguyên.

Eval mới trỏ trực tiếp nested owner; topology route root qua baseline, identity/path,
payload/drift, dependency/handoff và support theo một chiều. Ruff, Pyright, compile,
JSON và diff checks sạch. Documentation `6/6`, phase-review `6/6`, capacity-contract
`10/10`, growth-ratchet `12/12`, portable paths `12/12` và provenance `10/10` đều
PASS.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và root cardinality `58`. Final Review verdict: **PASS**. Chỉ DOM-C6 được mở sau
content commit, durable DOM-C5 handoff và Context Memory refresh; DOM-C7–C12 cùng
mọi successor khác vẫn blocked.

### NAV-DOM-C6 opening và challenge

Durable DOM-C5 handoff `handoff-51a5a42039e41134bd574b15` cùng Context Memory
`FRESH` mở duy nhất DOM-C6 trên base
`714c5d685bef701ba0d198a75985af9e5938129e`. Baseline aggregate đạt `36/36`, attempt
1 và zero automatic retry. Exact inventory khóa 24 statement C18–C29 cùng hai
terminal failure thành đúng 10 case, AST SHA-256
`fa1b46a935cc5fefed75057ab690f1afabcad329364480408a5370f1aa522512`;
bốn statement serializer terminal có AST SHA-256
`dba06f25883bfcf5d7c68ddaec27e0bb314f223b2d612e70e43140734fcd065b`.

Current caller audit xác nhận root cũ chỉ còn ba caller sống cần retarget nguyên tử:
eval aggregate, `continuity_core/topology.json` và `module-topology-index.json`;
transaction fixture đã load trực tiếp `continuity_core/test_support.py`. Reference
trong evidence, handoff và task ledger là lịch sử bất biến, không phải runtime caller.

Architecture challenge không có blocker. Material risk là đổi default aggregate
schema/thứ tự, bỏ sót string-path caller hoặc gom 36 case vào một owner mới. Thiết kế
giữ evaluator đúng 10 case, dùng replacement entrypoint mặc định chỉ orchestration
năm focused owner thành aggregate `36/36`, còn `--focused` chạy riêng 10 case với
baseline prerequisite. Rollback là revert checkpoint content; product, UX, API và
runtime contract không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và sáu non-generated path cộng generated manifest; root
cardinality baseline `58`. DOM-C7 cùng mọi successor khác vẫn blocked đến focused
`10/10`, replacement aggregate `36/36`, exact AST/order, zero current root caller,
governance/Core gates, Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-C6 Final Review

Focused privacy/terminal shard đạt `10/10` với baseline prerequisite PASS;
replacement aggregate giữ đúng `36/36`, case ID/order và output schema mặc định.
Transaction regression đạt `16/16` executable, giữ nguyên hai deferred case C23/C26;
mọi supervisor thành công ở attempt 1, zero automatic retry.

AST proof xác nhận 24 statement contract được chuyển nguyên vẹn, aggregate gọi đúng
năm focused owner một lần theo thứ tự và evaluator cuối chỉ chạy một lần. Root
`test-continuity.py` đã retire; eval aggregate, topology domain và topology index đều
trỏ replacement entrypoint, eval focused dùng `--focused`, transaction fixture tiếp
tục load support trực tiếp và current source/eval/topology không còn caller root cũ.

Ruff, Pyright, compile, JSON và diff checks sạch. Release purity `1/1`, documentation
`6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet `12/12`,
portable paths `12/12`, provenance `10/10`, routing sync và Core manifest `401/401`
đều PASS. Architecture Final Review không còn blocker hay material finding trong
scope; compatibility, privacy, recovery, portability, cost và complexity giữ nguyên.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality giảm có chủ đích từ `58` xuống `57`. Final Review
verdict: **PASS**. Chỉ DOM-C7 được mở sau content commit, durable DOM-C6 handoff và
Context Memory refresh; DOM-C8–C12 cùng mọi successor khác vẫn blocked.

### NAV-DOM-C7 opening và challenge

Durable DOM-C6 handoff `handoff-0ddfd6872afc0cf61a061f38` cùng Context Memory
`FRESH` mở duy nhất DOM-C7 trên base
`e315fc1876ad22ebfb880603a8d91dac9ac0133a`. Baseline độc lập đạt transaction
`16/16` với đúng hai non-executable C23/C26, lock `6/6` và W6 stale-lock `1/1`
gồm bốn proof con. W5 portability aggregate 83 case chạm outer watchdog `120s`, bị
kill-tree và không retry; năm group độc lập sau split đạt đủ
`17 + 9 + 2 + 32 + 23 = 83/83`, attempt 1 và zero automatic retry.

Exact support boundary gồm W3 loader/anchor và sáu callable
`load_w3_fixture_module`, `write_json`, `sha256`, `make_fixture`, `initialize`,
`make_v0`. Caller audit khóa transaction runner dùng toàn bộ boundary, lock root dùng
`make_fixture`/`initialize`, portability support dùng `make_fixture` cùng
`W3.commit_all`, còn W6 stale-lock giữ string-path tới lock root. Eval tiếp tục gọi
stable transaction runner, nên DOM-C7 không đổi entrypoint hoặc case ownership.

Architecture challenge không có blocker. Material risk là duplicate W3 module
identity, import ngược root runner, stale runpy/importlib path và topology thiếu
dependency. Thiết kế giữ một W3 anchor trong nested support, dùng direct import một
chiều cho cả ba consumer, đăng ký transaction support và portability dependency, rồi
khóa exact callable AST, `main` AST, caller absence và independent parity. Rollback
là revert content checkpoint; product, UX, CLI, API và runtime behavior không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và bảy non-generated path cộng generated manifest; tools
root cardinality baseline `57`. DOM-C8 cùng mọi successor khác vẫn blocked đến exact
support/main proof, full transaction/lock/portability parity, governance/Core gates,
Final Review, durable handoff và Context Memory refresh.

### NAV-DOM-C7 Final Review

Nested `continuity_transactions/test_support.py` sở hữu một W3 anchor cùng đúng sáu
callable support; exact AST của cả sáu callable và transaction `main` giữ nguyên.
Stable transaction runner giảm từ `422` xuống `373` dòng, lock root giảm từ `170`
xuống `161`, portability support giảm từ `277` xuống `261`; eval transaction và sáu
case lock không đổi owner hay entrypoint. Hai topology ghi dependency một chiều và
current lock/portability support không còn runpy/importlib/string-path tới transaction
root.

Pre-final portability replay bắt một compatibility import `initialize_w4` của W5 root
cùng hai dependency shard. Remediation giữ callable này ngay tại portability support
nhưng trả về transaction support đã direct-import, nên không mở thêm writable path,
không tạo W3 thứ hai và không phục hồi dynamic loader. Replay sau sửa đạt transaction
`16/16`, lock `6/6`, stale-lock `1/1` với bốn proof, cùng năm W5 portability group
`83/83`; mọi successful supervisor attempt 1, zero automatic retry. C23/C26 tiếp tục
là đúng hai non-executable transaction record.

Ruff, Pyright, compile, JSON và diff checks sạch. Release purity `1/1`, documentation
`6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet `12/12`, portable
paths `12/12`, provenance `10/10`, routing sync và Core manifest `402/402` đều PASS.
Architecture Final Review không còn blocker hoặc material finding trong scope;
compatibility, privacy, recovery, portability, cost và complexity giữ nguyên.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality `57`. Final Review verdict:
**PASS_AFTER_REMEDIATION**. Chỉ DOM-C8 được mở sau content commit, durable DOM-C7
handoff và Context Memory refresh; DOM-C9–C12 cùng mọi successor khác vẫn blocked.

### NAV-DOM-C8 opening và challenge

Durable DOM-C7 handoff `handoff-0db98247016e7e2277ab9130` cùng Context Memory
`FRESH` mở duy nhất DOM-C8 trên base
`7f8a9f810fd09187121bab3f5f493f870db064bf`. Transaction acceptance baseline đạt
`16/16`, giữ đúng hai non-executable C23/C26; W5 retention/archive baseline đạt
`17/17`. Mọi successful supervisor đều attempt 1 và zero automatic retry. Một lệnh
inventory ban đầu dùng nhầm group `retention` nên CLI fail trước execution; lệnh mới
dùng exact group `retention-archive` và không retry invocation sai.

Exact case boundary là sáu statement đầu của aggregate: initialize plan không apply,
bắt buộc explicit confirmation, rehashed plan không thoát continuity targets,
initialize materialize catalog/backup/projection/receipt, durable transaction list và
rollback về unconfigured bằng exact backup. Case ID, thứ tự, fixture prefix, reason
code, privacy flags và byte-preserving rollback đều bất biến.

Architecture challenge không có blocker. Material risk là đổi thứ tự case, làm shard
focused phụ thuộc ngược root aggregate, mất direct support import hoặc vô tình đổi
C23/C26 thành executable. Thiết kế chuyển nguyên block vào một evaluator nested,
aggregate gọi evaluator trước các case DOM-C9/DOM-C10, topology ghi dependency một
chiều và eval registry thêm focused entrypoint. Product, UX, CLI, API và runtime
behavior không đổi; rollback là revert content checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data và sáu claimed path cộng generated Context Memory/manifest;
tools-root cardinality baseline `57`. DOM-C9 cùng mọi successor khác vẫn blocked đến
exact statement/case-order proof, focused `6/6`, aggregate `16/16`, portability
baseline, governance/Core gates, Final Review, durable handoff và Context refresh.

### NAV-DOM-C8 Final Review

Nested `test_initialize_rollback_contracts.py` sở hữu đúng sáu case initialize,
confirmation, containment, durable list và exact-backup rollback. Exact AST của block
được giữ nguyên từ base; case ID/thứ tự không đổi. Stable transaction aggregate gọi
evaluator đúng một lần, không còn duplicate fixture prefix, và eval registry cùng
topology route trực tiếp tới focused shard bằng dependency một chiều qua shared
transaction support.

Independent supervisors đạt focused `6/6`, transaction aggregate `16/16` với đúng
hai non-executable C23/C26, và W5 retention/archive `17/17`; mọi successful execution
đều attempt 1, zero automatic retry. Invocation inventory dùng nhầm group name đã fail
trước test execution, được thay bằng một execution mới với exact group
`retention-archive`; không có behavior remediation hoặc writable-scope expansion.

Exact AST/case/topology/eval proof PASS. Ruff, Pyright, JSON, diff, release purity
`1/1`, documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing sync và
Core manifest `403/403` đều PASS; lifecycle/Adapter giữ `BOUND`. Bounded Final Review
đạt `13/13`, không còn blocker hay material finding trong product, UX, API, recovery,
privacy, portability, operations, cost hoặc complexity envelope.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality `57`. Final Review verdict: **PASS**. Chỉ DOM-C9 được
mở sau content commit, durable DOM-C8 handoff và Context Memory refresh; DOM-C10–C12
cùng mọi successor khác vẫn blocked.

### NAV-DOM-C9 opening và challenge

Durable DOM-C8 handoff `handoff-271f128c9c52818e48af460b` cùng Context Memory
`FRESH` mở duy nhất DOM-C9 trên base
`83e755a3e527cfc4681eae297dd06e4c3ccd70fa`. Transaction baseline đạt `16/16`,
focused DOM-C8 đạt `6/6`, W5 retention/archive đạt `17/17`; mọi successful
supervisor đều attempt 1 và zero automatic retry. Một invocation inventory dùng
đường dẫn test update-planner đã retire nên fail `ENOENT` trước execution; baseline
đúng được resolve qua portability aggregate và không retry command sai.

Exact boundary là năm statement liên tiếp: C20 reject unknown-field migration trước
write, known v0-to-v1 migration giữ critical set/provenance, C21 rollback partial
write byte-for-byte, C22 reject stale source và post-receipt failure dọn false
receipt. Case ID, thứ tự, fixture prefix, reason code, failure injection và cleanup
semantics đều bất biến.

Architecture challenge không có blocker. Material risk là lệch ranh giới năm AST
block, đổi reason/failure window, tạo dependency ngược aggregate, để lại duplicate
ownership hoặc vô tình thay C23/C26. Thiết kế chuyển nguyên block vào evaluator
nested, direct-import shared support, aggregate gọi đúng một lần, topology/eval route
một chiều; exact-AST và case-order proof cùng focused/aggregate/portability replay sẽ
khóa compatibility. Product, UX, CLI, API, privacy và runtime behavior không đổi;
rollback là revert content checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu claimed path cộng generated Context Memory/manifest
và tools-root cardinality `57`. DOM-C10 cùng mọi successor vẫn blocked đến khi
focused `5/5`, aggregate `16/16`, W5 baseline, governance/Core gates, bounded Final
Review, durable handoff và Context refresh đều hoàn tất.

### NAV-DOM-C9 Final Review

Nested `test_migration_failure_contracts.py` sở hữu đúng năm case C20 unknown-field
migration rejection, known v0-to-v1 migration, C21 partial-write rollback, C22 stale
source rejection và post-receipt failure cleanup. Exact AST của năm block được giữ
nguyên từ base; case ID/thứ tự, reason code, fixture prefix và failure-injection
window không đổi. Stable aggregate gọi evaluator đúng một lần, không còn duplicate
prefix, và eval registry cùng topology route trực tiếp tới focused shard bằng
dependency một chiều qua transaction support.

Independent supervisors đạt focused `5/5`, transaction aggregate `16/16` với đúng
hai non-executable C23/C26, và W5 retention/archive `17/17`; mọi successful execution
đều attempt 1, zero automatic retry. Invocation inventory trỏ tới test update-planner
đã retire fail `ENOENT` trước execution, được thay bằng exact current portability
entrypoint; không có behavior remediation hoặc writable-scope expansion.

Exact AST/case/topology/eval proof PASS. Ruff, Pyright, compile, JSON, diff, release
purity `1/1`, documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing sync và
Core manifest `404/404` đều PASS; lifecycle/Adapter giữ `BOUND`. Bounded Final Review
đạt `13/13`, không còn blocker hay material finding trong product, UX, API, recovery,
privacy, portability, operations, cost hoặc complexity envelope.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality `57`. Final Review verdict: **PASS**. Chỉ DOM-C10 được
mở sau content commit, durable DOM-C9 handoff và Context Memory refresh; DOM-C11–C12
cùng mọi successor khác vẫn blocked.

### NAV-DOM-C10 opening và challenge

Durable DOM-C9 handoff `handoff-0515827e646eaa88c4f72fab` cùng Context Memory
`FRESH` mở duy nhất DOM-C10 trên base
`d43b0e2901a4c096d24f342ad641abf7266297c6`. Transaction aggregate baseline đạt
`16/16`, initialize/rollback đạt `6/6`, migration/failure đạt `5/5` và W5
retention/archive đạt `17/17`; mọi supervisor đều attempt 1, zero automatic retry.

Exact extraction boundary là bốn top-level statement: shared repair fixture chứa
bốn case repair/backup/receipt tamper, hai schema assignment và privacy/schema append
chứa case thứ năm. Terminal serializer cùng exact deferred order C23/C26 là boundary
aggregate riêng. Case ID/thứ tự, shared initialized state, reason code, tamper rehash
và privacy assertions đều bất biến.

Live-caller audit xác nhận ngoài generated manifest chỉ còn eval aggregate và hai
topology fields trỏ root cũ; module topology index đã dùng product service facade.
Architecture challenge không có blocker. Material risk là phá shared repair state,
đổi default JSON/deferred order, bỏ sót string-path caller hoặc để focused mode chạy
16 case. Dual-mode replacement chạy đúng năm case với `--focused`, mặc định
orchestrate ba owner thành `16/16`; atomic eval/topology retarget, root deletion,
exact-AST/case/caller proof và W5 replay khóa compatibility. Product, UX, CLI, API,
privacy và runtime behavior không đổi; rollback là revert content checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu claimed path cộng generated Context Memory/manifest
và tools-root cardinality `57`. DOM-C11 cùng mọi successor vẫn blocked đến focused
`5/5`, replacement aggregate `16/16`, zero live root caller, governance/Core gates,
bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-C10 Final Review

Dual-mode `test_repair_tamper_contracts.py` sở hữu đúng năm case repair, wrong-project
backup, rehashed-backup redirect, rehashed-receipt extra field và privacy/schema
boundary. Exact AST của bốn extraction statement cùng bốn terminal serializer
statement được giữ nguyên từ base; case ID/thứ tự, shared initialized state, reason
code, tamper rehash và exact deferred order C23/C26 không đổi.

Focused mode đạt `5/5`; default replacement orchestrate initialize/rollback,
migration/failure và repair/tamper owner đúng một lần thành aggregate `16/16` với
đúng hai non-executable C23/C26. Root `test-continuity-transactions.py` đã retire;
eval aggregate, eval focused và topology đều trỏ nested replacement, support route
một chiều, module topology index tiếp tục dùng product service facade và current
source/eval/topology không còn live caller root cũ. W5 retention/archive đạt `17/17`;
mọi supervisor thành công ở attempt 1, zero automatic retry.

Exact AST/case/caller/topology/eval proof PASS. Ruff, Pyright, compile, JSON, diff,
release purity `1/1`, documentation `6/6`, phase-review `6/6`, capacity-contract
`10/10`, growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing
sync và Core manifest `404/404` đều PASS; lifecycle/Adapter giữ `BOUND`. Bounded
Final Review đạt `13/13`, không còn blocker hay material finding trong product, UX,
API, recovery, privacy, portability, operations, cost hoặc complexity envelope.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality giảm có chủ đích từ `57` xuống `56`. Final Review
verdict: **PASS**. Chỉ DOM-C11 được mở sau content commit, durable DOM-C10 handoff và
Context Memory refresh; DOM-C12 cùng mọi successor khác vẫn blocked.

### NAV-DOM-C11 opening và challenge

Durable DOM-C10 handoff `handoff-df7a79e75f3793919868f774` cùng Context Memory
`FRESH` mở duy nhất DOM-C11 trên base
`d7b74cbb550649b41a8d8f478689169810e24fd9`. Baseline độc lập đạt lock `6/6`,
transaction aggregate `16/16` với đúng hai non-executable C23/C26, W6 stale-lock
`1/1` gồm bốn proof con và W5 retention/archive `17/17`; mọi supervisor đều attempt
1 và zero automatic retry.

Exact boundary là hai helper fixture, sáu callable case, `CASES` với ID/thứ tự bất
biến và terminal evaluator/serializer của lock root. Live-caller audit xác nhận ngoài
generated manifest/history chỉ có W6 stale-lock proof dùng string-path tới root;
transaction eval và topology chưa sở hữu focused lock entrypoint.

Architecture challenge không có blocker. Material risk là đổi reason-code hoặc lock
owner/liveness, làm rollback không nhả kernel lock, phá W6 dynamic proof path, tạo
dependency ngược hay để lại ownership kép. Thiết kế chuyển nguyên contract AST vào
một nested owner, thêm focused eval/topology, retarget W6 proof rồi retire root trong
cùng transaction; exact-AST/case/caller proof và bốn baseline replay khóa
compatibility. Product, UX, CLI, API, privacy và runtime behavior không đổi; rollback
là revert content checkpoint.

Capacity Gate dùng ceiling `420` source-test, `120` documentation, zero data, bảy
claimed path cộng generated Context Memory/manifest và tools-root cardinality
baseline `56`. DOM-C12 cùng mọi successor vẫn blocked đến focused `6/6`, transaction
aggregate `16/16`, W6/W5 parity, zero live root caller, governance/Core gates,
bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-C11 Final Review

Nested `continuity_transactions/test_lock_contracts.py` sở hữu đúng sáu contract
stable lock, reacquire, live-owner exclusion, legacy/corrupt metadata fail-closed và
rollback-release. Exact AST của hai helper, sáu case, `CASES` và terminal evaluator
được giữ nguyên từ base; case ID/thứ tự, reason code, owner/liveness, rollback và
cleanup semantics không đổi.

Root `test-continuity-transaction-lock.py` đã retire; focused eval và transaction
topology trỏ nested owner, W6 stale-lock proof đã retarget atomically và current
source/eval/topology không còn caller root cũ. Independent supervisor đạt focused
`6/6`, transaction aggregate `16/16` với đúng hai non-executable C23/C26, W6
stale-lock `1/1` gồm bốn proof con và W5 retention/archive `17/17`; mọi execution
thành công ở attempt 1, zero automatic retry.

Exact AST/case/caller/topology/eval proof đạt `17/17`. Ruff, Pyright, compile, JSON,
diff, release purity `1/1`, documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, growth-ratchet `12/12`, portable paths `12/12`,
provenance `10/10`, routing sync và Core manifest `404/404` đều PASS;
lifecycle/Adapter giữ `BOUND`. Bounded Final Review đạt `13/13`, không còn blocker
hay material finding trong product, UX, API, recovery, privacy, portability,
operations, cost hoặc complexity envelope.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality giảm có chủ đích từ `56` xuống `55`. Final Review
verdict: **PASS**. Chỉ DOM-C12 được mở sau content commit, durable DOM-C11 handoff và
Context Memory refresh; mọi successor khác vẫn blocked.

## DOM-C parent closeout — VERIFIED

Parent closeout mở trên base `3fed83b` từ handoff
`handoff-d0ee5705940bbb7939eeb6c1`. Read-only terminal replay chạy 11 supervisor độc
lập, timeout 120 giây, attempt 1 và zero automatic retry. Ba acceptance owner đạt
`36 + 16 + 6 = 58/58`; tám unique transaction-focused owner đạt `64/64`, tổng
`122/122`.

| Contract family | Nested owner shard | Case |
| --- | --- | ---: |
| continuity core acceptance | `continuity_core/test_privacy_terminal_contracts.py` | 36 |
| continuity transaction acceptance | `continuity_transactions/test_repair_tamper_contracts.py` | 16 |
| shared transaction lock acceptance | `continuity_transactions/test_lock_contracts.py` | 6 |

Transaction aggregate tiếp tục giữ đúng hai non-executable record C23/C26 ngoài 16
executable case. Tám focused owner `apply_engine`, `catalog_initialization`,
`catalog_inventory`, `contracts`, `plan_validation`, `receipt_validation`,
`recovery_planning` và `transition_planning` đạt đúng `8/8` mỗi shard.

Structural audit xác nhận ba retired root `test-continuity.py`,
`test-continuity-transactions.py` và `test-continuity-transaction-lock.py` không còn
file hoặc current source/eval/topology caller. Eval registry trỏ nested aggregate và
focused owners; continuity core/transaction topology được root index discover một
hop. Tools-root cardinality là `55`; working manifest giữ `404/404` entry.

Architecture challenge không có blocker: closeout không thay đổi source, test, eval,
topology, product, UX, CLI, API hoặc runtime. Rủi ro stale caller, mất case khi
reshard và sai deferred order được khóa bằng exact retired-path audit, 11 independent
replay và đối chiếu eval/topology owner.

Verdict **VERIFIED**: DOM-C0–DOM-C11 giữ nguyên 58 acceptance và 64 unique focused
case, đồng thời loại ba root acceptance test khỏi `_tools`. DOM-C đóng; DOM-D
inventory chỉ được phép mở sau content commit, durable parent handoff và Context
Memory refresh. DOM-E–DOM-G, NAV-X và P2a2b vẫn blocked theo thứ tự hiện hành;
Cumulative Phase Review Gate vẫn chưa đến trigger `P3c`.

Closeout persistence dùng exact scope một documentation path cộng generated
manifest; Capacity Gate có ceiling `180` documentation, zero source-test/data và
bounded Final Review riêng.

## NAV-DOM-D — Control Center security và transaction inventory

Inventory mở trên base `20a54ab` từ handoff
`handoff-dd6a9c73259ebca89c66c0c2`. Hai root hiện hành có tổng `324` dòng:
`test-control-center-security.py` 167 dòng/14 case, SHA-256
`61dbb6de34eaf2617355022bd32a554beeb50f0050ea1d052e6f6ea7b5c0853a`; và
`test-control-center-transactions.py` 157 dòng/10 case, SHA-256
`267a69bddb564d787fb95bdd9f74cedad1300f4509e8cf16f2331d9315a9ad3d`.
Hai independent supervisor đạt `14/14 + 10/10 = 24/24`, attempt 1, zero automatic
retry.

Caller graph có đúng hai eval command `control-center-security-and-parity` và
`control-center-transactions`; chưa có Control Center domain topology hoặc focused
owner. Security root sở hữu localhost/token/origin/CSP, read parity, two-phase API,
memory plan-only, expiry và bind rejection. Transaction root sở hữu settings plan,
hard safety, dirty/stale/expired/concurrent state, rollback, confirmation và plan
integrity. Hai root cùng dùng settings fixture nhưng repository variant khác nhau:
security cần Context Memory/binding/manifest và HTTP server, transaction chỉ cần Git
settings/protected-memory fixture.

### NAV-DOM-D architecture challenge và decomposition

Challenge verdict: **PASS_AFTER_DECOMPOSITION**. Rủi ro chính là hợp nhất hai
repository variant làm mất security precondition, vượt ceiling 10 case, thay đổi
HTTP/session semantics hoặc retire root trước atomic eval retarget. Thiết kế chỉ
chia sẻ exact stable settings/Git primitives, giữ variant builder tại owner, dùng
import một chiều, exact case ID/order và independent aggregate/focused replay. Không
leaf nào được đổi product, UX, CLI, API hoặc runtime behavior.

| Leaf | Scope atom | Case | Owner boundary |
| --- | --- | ---: | --- |
| DOM-D0 | inventory, caller graph, hashes, baseline và decomposition | 0 mới | documentation-only |
| DOM-D1 | extract stable settings/Git acceptance support; retarget hai roots | 0 mới | new `control_center` topology |
| DOM-D2 | settings plan, safety, stale/concurrent, rollback và integrity contracts | 10 | `control_center`; retire transaction root |
| DOM-D3 | static/read/token/host/origin/malformed-JSON security contracts | 10 | `control_center` focused owner |
| DOM-D4 | two-phase apply, memory plan-only, session expiry và bind rejection | 4 | `control_center`; aggregate 14 và retire security root |
| DOM-D5 | parent closeout replay của 24 acceptance + 24 focused case | 0 mới | documentation-only |

Mỗi implementation leaf bị khóa ở tối đa tám non-generated path, `420` dòng
source-test growth, `120` documentation, zero data và tối đa 10 acceptance case.
DOM-D1 phải đi trước mọi case split. Root chỉ được retire trong leaf ghi rõ sau khi
mọi current eval, direct và string-path caller đã retarget nguyên tử; DOM-D5 là
parent closeout độc lập trước DOM-E.

Inventory Capacity Gate đạt `ADMITTED` trước mutation với ceiling `180`
documentation, zero source-test/data và exact scope một documentation path cộng
generated manifest. Chỉ DOM-D1 được mở sau baseline/governance/Final Review, content
commit, durable handoff và Context Memory refresh; DOM-D2–D5 cùng mọi successor khác
vẫn blocked. Cumulative Phase Review Gate vẫn chưa đến trigger `P3c`.

### NAV-DOM-D inventory Final Review

Bounded Final Review đạt `12/12`. Hai root giữ exact line count và SHA-256; independent
replay đạt security `14/14`, transaction `10/10`, tổng `24/24`, attempt 1 và zero
automatic retry. Caller audit xác nhận đúng hai eval command và không có direct hoặc
string-path caller khác; domain topology/focused owner chưa tồn tại nên DOM-D1 phải
thiết lập support/topology trước case split.

Worktree scope là documentation-only cộng generated manifest/Context Memory; source,
test, eval và topology bất biến. Documentation `6/6`, phase-review `6/6`,
capacity-contract `10/10`, portable paths `12/12`, provenance `10/10`, routing sync,
Core/manifest `404/404` và lifecycle/Adapter `BOUND` đều PASS. Tools-root cardinality
giữ `55`; Capacity nằm trong ceiling `180` documentation, zero source-test/data.

Final Review verdict: **PASS_AFTER_DECOMPOSITION**. Chỉ DOM-D1 được mở sau content
commit, durable inventory handoff và Context Memory refresh; DOM-D2–D5, DOM-E–DOM-G,
NAV-X và P2a2b vẫn blocked.

## NAV-DOM-D1 — Control Center acceptance support

DOM-D1 mở trên base `d0e71b2` từ handoff
`handoff-0e7ebaf7fc93657582f293cd`. Baseline độc lập đạt security `14/14` và
transaction `10/10`, attempt 1, zero automatic retry. Exact shared boundary là
`BASE_SETTINGS` có AST trùng ở hai root và helper `git` hiện do transaction root sở
hữu; hai repository builder vẫn là variant riêng tại consumer.

Architecture challenge không có blocker. Material risk là hợp nhất repository
variant, thay settings bytes, đổi Git timeout/error behavior hoặc tạo import ngược.
Thiết kế chuyển exact constant/helper AST vào `control_center/test_support.py`, thay
hai inline Git calls của security bằng helper tương đương, direct-import một chiều,
đăng ký domain topology và root index một hop. Eval, case ownership, case ID/order,
product, UX, CLI, API và runtime behavior không đổi; rollback là revert content
checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bảy non-generated path cộng generated Context
Memory/manifest và tools-root cardinality baseline `55`. DOM-D2 cùng mọi successor
vẫn blocked đến exact AST/caller proof, parity `14/14 + 10/10`, governance/Core
gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-D1 Final Review

Nested `control_center/test_support.py` sở hữu exact `BASE_SETTINGS` AST từ cả hai
root và exact helper `git` AST từ transaction root. Hai repository builder tiếp tục
ở consumer riêng; security dùng helper cho fixture baseline nhưng vẫn giữ local
`subprocess` cho Context Memory commit. Hai root `main` giữ exact AST, eval entrypoint
không đổi, topology domain có ba owner và root index discover một hop.

Parity đầu tiên bắt security import `subprocess` bị xóa quá rộng và fail trước test
case. Remediation khôi phục import local, không mở scope; invocation mới đạt security
`14/14`, transaction giữ `10/10`, mọi successful supervisor attempt 1 và zero
automatic retry. Exact AST/caller/topology proof đạt `8/8`; bounded Final Review đạt
`13/13`.

Ruff, Pyright, compile, JSON và diff checks sạch. Release purity `1/1`, documentation
`6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet `12/12`, portable
paths `12/12`, provenance `10/10`, routing sync và Core working manifest đều PASS;
lifecycle/Adapter giữ `BOUND`.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data và tools-root cardinality `55`. Final Review verdict:
**PASS_AFTER_REMEDIATION**. Chỉ DOM-D2 được mở sau content commit, durable DOM-D1
handoff và Context Memory refresh; DOM-D3–D5 cùng mọi successor khác vẫn blocked.

## NAV-DOM-D2 — Control Center transaction contracts

DOM-D2 mở trên base `92bc1a0` từ handoff
`handoff-a0fc70cb9bfc6e551aa4569d`. Baseline độc lập đạt transaction `10/10` và
security `14/14`, attempt 1, zero automatic retry. Root transaction hiện 135 dòng;
live caller gồm một eval path và ba topology fields, không có direct/runpy caller.

Architecture challenge không có blocker. Material risk là bootstrap nested sai,
bỏ sót support `focused_shard`, đổi reason-code/order hoặc byte-exact rollback.
Thiết kế move nguyên helper/`main` AST vào nested owner, thêm tools-root bootstrap,
retarget bốn caller atomically rồi retire root; security root, case và eval bất biến.
Product, UX, CLI, API và runtime behavior không đổi; rollback là revert content
checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu claimed path cộng generated Context Memory/manifest
và tools-root cardinality baseline `55`. DOM-D3 cùng mọi successor vẫn blocked đến
exact AST/caller proof, parity `10/10 + 14/14`, governance/Core gates, bounded Final
Review, durable handoff và Context refresh.

### NAV-DOM-D2 Final Review

Nested `control_center/test_transaction_contracts.py` sở hữu nguyên exact AST của
`repository`, `desired`, `reason` và `main`; phần thêm duy nhất là tools-root
bootstrap cho direct execution. Root `test-control-center-transactions.py` đã retire.
Eval entrypoint cùng cả transaction/support `focused_shard` trong domain topology
đều trỏ tới nested owner; audit không còn live caller của root cũ ngoài durable
documentation và generated/runtime evidence.

Independent replay đạt transaction `10/10` và security regression `14/14`, mọi
successful supervisor attempt 1 và zero automatic retry. Exact AST/caller/bootstrap
proof đạt `7/7`; Ruff, Pyright, compile, JSON và diff checks sạch. Release purity,
documentation, phase-review, capacity-contract, growth-ratchet, portable paths,
provenance, routing sync và Core working manifest đều PASS; lifecycle/Adapter giữ
`BOUND`.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data; source-test growth `139`, tools-root cardinality giảm đúng `55` xuống `54`,
không có unapproved direct file. Working manifest giữ `406` entry. Bounded Final
Review verdict: **PASS**. Chỉ DOM-D3 được mở sau content commit, durable DOM-D2
handoff và Context Memory refresh; DOM-D4–D5 cùng mọi successor khác vẫn blocked.

## NAV-DOM-D3 — Control Center focused security contracts

DOM-D3 mở trên base `8f536ff` từ handoff
`handoff-99c9cc00ab51e5a0640760cd`. Baseline độc lập đạt security aggregate `14/14`
và transaction regression `10/10`, attempt 1, zero automatic retry. Security root
hiện 165 dòng, SHA-256 `faf9c840c0f48a06544098657150e44e2fed69421285a87903babca43f87ea9f`;
10 case đầu nằm ở dòng 92–131 với block SHA-256
`8a9c9ffa3b0c1bf10ca136a4d5401eac85d38de9f02072db3788618d5fb7273b`.
Live caller giữ một eval entrypoint cùng topology `entrypoint`/`focused_shard` tại
root; chưa có nested security owner.

Architecture challenge không có blocker. Material risk là import vòng, nhân đôi
fixture làm drift, đổi case order hoặc vô tình retire aggregate root sớm. Thiết kế
chuyển exact `repository`/`request` helper vào nested owner, dùng một
`run_security_contracts` chung cho focused và aggregate, import một chiều root →
nested, chỉ retarget topology `focused_shard`; eval và aggregate entrypoint vẫn ở
root. Bốn case two-phase/memory/session/bind tiếp tục thuộc root cho DOM-D4; product,
UX, CLI, API và runtime behavior không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, năm claimed path cộng generated Context Memory/manifest
và tools-root cardinality baseline `54`. DOM-D4 cùng mọi successor vẫn blocked đến
focused `10/10`, aggregate `14/14`, transaction `10/10`, exact helper/case/caller
proof, governance/Core gates, bounded Final Review, durable handoff và Context
refresh.

### NAV-DOM-D3 Final Review

Nested `control_center/test_security_contracts.py` sở hữu exact AST của
`repository`/`request` và exact statement AST của 10 case static/read/token/host/
origin/malformed-JSON. `run_security_contracts` là runner chung; root import một
chiều, giữ bốn case còn lại và aggregate order đủ 14 case. Eval cùng aggregate
entrypoint vẫn ở root; chỉ topology `focused_shard` trỏ nested owner mới. Security
root chưa retire và tiếp tục là authority cho DOM-D4.

Independent replay đạt focused `10/10`, aggregate `14/14` và transaction regression
`10/10`, mọi supervisor attempt 1 và zero automatic retry. Exact helper/statement/
case/import proof đạt `9/9`; Ruff, Pyright, compile, JSON và diff checks sạch. Release
purity `1/1`, documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`,
growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing sync và
Core working manifest đều PASS; lifecycle/Adapter giữ `BOUND`.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data; source-test growth `170`, tools-root cardinality giữ `54`, không có unapproved
direct file. Working manifest có `407` entry do thêm đúng một nested owner. Bounded
Final Review verdict: **PASS**. Chỉ DOM-D4 được mở sau content commit, durable DOM-D3
handoff và Context Memory refresh; DOM-D5 cùng mọi successor khác vẫn blocked.

## NAV-DOM-D4 — Control Center security aggregate

DOM-D4 mở trên base `11bca4c` từ handoff
`handoff-284e9e225b3f6b4aef0d2e54`. Baseline độc lập đạt root aggregate `14/14`,
nested focused `10/10` và transaction regression `10/10`, attempt 1, zero automatic
retry. Root hiện 77 dòng, SHA-256
`c49a7d63af4ac8bd1359ff32bdeee80b0dab46065922503d7f342eaa0e075d78`;
nested owner 158 dòng, SHA-256
`387e4de56663bb9ccbb73a359d18a13175efa49e8b026cffbae577f9a88042bd`.
Live root caller còn đúng eval entrypoint và topology aggregate entrypoint.

Architecture challenge không có blocker. Material risk là đổi state sequence giữa
plan/apply, memory/session và bind check, retarget caller không nguyên tử hoặc retire
root trước parity. Thiết kế chuyển exact bốn statement block còn lại vào nested
`main`, giữ `run_security_contracts` làm boundary 10 case đầu, retarget eval/topology
atomically rồi retire root. Case ID/order, product, UX, CLI, API và runtime behavior
không đổi; rollback là revert content checkpoint.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu claimed path cộng generated Context Memory/manifest
và tools-root cardinality baseline `54`. DOM-D5 cùng mọi successor vẫn blocked đến
exact AST/caller proof, parity `14/14 + 10/10`, governance/Core gates, bounded Final
Review, durable handoff và Context refresh.

### NAV-DOM-D4 Final Review

Nested `control_center/test_security_contracts.py` giữ nguyên helper và
`run_security_contracts` AST của 10 case đầu, đồng thời sở hữu exact statement AST
của ba case trong server cùng bind-rejection case cuối. Executable nested nay phát
đúng aggregate order 14 case. Eval và topology đều retarget nguyên tử; root
`test-control-center-security.py` đã retire và audit không còn live source caller.

Independent replay đạt security `14/14` và transaction regression `10/10`, mọi
supervisor attempt 1 và zero automatic retry. Exact AST/caller/order proof đạt
`8/8`; Ruff, Pyright, compile, JSON và diff checks sạch. Release purity `1/1`,
documentation `6/6`, phase-review `6/6`, capacity-contract `10/10`, growth-ratchet
`12/12`, portable paths `12/12`, provenance `10/10`, routing sync và Core working
manifest đều PASS; lifecycle/Adapter giữ `BOUND`.

Final Capacity Gate giữ trong ceiling `420` source-test, `120` documentation, zero
data; source-test growth `22`, tools-root cardinality giảm đúng `54` xuống `53`,
không có unapproved direct file. Working manifest giữ `406` entry. Bounded Final
Review verdict: **PASS**. Chỉ DOM-D5 parent closeout được mở sau content commit,
durable DOM-D4 handoff và Context Memory refresh; mọi successor khác vẫn blocked.

## NAV-DOM-D5 — Control Center parent closeout

DOM-D5 mở trên base `ae2abb2` từ handoff
`handoff-7d4ef9d00ef42d3850ec8c20` dưới freeze documentation-only. Hai acceptance
eval canonical trỏ tới security aggregate 14 case và transaction aggregate 10 case.
Topology có ba owner nhưng chỉ hai `focused_shard` path duy nhất: security 14 và
transaction 10; support owner dùng lại transaction shard nên không được đếm thành
một invocation thứ ba.

Challenge không có blocker. Material risk là đếm trùng support shard, dùng cùng một
invocation làm bằng chứng cho cả acceptance/focused hoặc để verification sinh source
drift. Mitigation là bốn supervisor invocation độc lập, mỗi invocation hard timeout
120 giây, heartbeat 5 giây và zero automatic retry; sau replay phải đối chiếu SHA-256
của security, transaction, topology và eval với base. Product, UX, API, CLI, source,
test, eval và topology đều là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước replay với ceiling `180` documentation, zero
source-test/data, exact scope một documentation path cộng generated manifest/Context
Memory. DOM-E cùng mọi successor vẫn blocked đến đủ acceptance `24/24`, focused
`24/24`, zero-mutation proof, governance/Core gates, bounded Final Review, durable
handoff và Context refresh.

### NAV-DOM-D5 Final Review

Acceptance replay dùng hai eval canonical độc lập: security `14/14` và transaction
`10/10`, tổng `24/24`. Focused replay dùng hai unique topology shard bằng hai
supervisor invocation mới: security `14/14` và transaction `10/10`, tổng `24/24`.
Cả bốn invocation đều attempt 1, zero automatic retry, không timeout, không pending
case và stream đóng sạch. Support owner tái sử dụng transaction shard nên được audit
nhưng không bị đếm trùng.

Zero-mutation proof đạt `8/8`: SHA-256 của security, transaction, topology và eval
trùng base `ae2abb2`; Git content diff của bốn path bằng zero; hai retired root vẫn
không tồn tại; worktree chỉ có documentation cùng generated Context projection.
Release purity `1/1`, documentation `6/6`, phase-review `6/6`, capacity-contract
`10/10`, growth-ratchet `12/12`, portable paths `12/12`, provenance `10/10`, routing
sync và Core working manifest đều PASS; lifecycle/Adapter giữ `BOUND`.

Final Capacity Gate giữ zero source-test/data, documentation trong ceiling `180` và
tools-root cardinality bất biến `53`. Working manifest giữ `406` entry. Bounded Final
Review verdict: **PASS**; không có blocker hoặc material finding, chỉ còn legacy
Genesis missing và 23 historical evidence reference không chặn ngoài scope.

Verdict **VERIFIED**: DOM-D0–DOM-D5 giữ đủ 24 acceptance và 24 focused case, loại hai
root Control Center khỏi `_tools`, giữ eval/topology one-hop ở nested owner và không
đổi behavior. DOM-D đóng; chỉ DOM-E inventory của ba root Project Genesis, 1.089 dòng
và 68 case được phép mở sau content commit, durable parent handoff và Context Memory
refresh. DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked; Cumulative Phase Review Gate chưa
đến trigger `P3c`.

## NAV-DOM-E — Project Genesis inventory và decomposition

DOM-E inventory mở trên base `411494d` từ handoff
`handoff-c67d27e7bb2e29b6ea193ef6` dưới freeze documentation-only. Ba root hiện hành
có tổng `1.089` dòng và `68` case:

| Root | Dòng | Byte | Case | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| `test-project-genesis-adversarial.py` | 590 | 27.361 | 52 | `c3b9904973baa5afa3b86efa53229ac0a4fc3434fa23273c42a187606d8c48ba` |
| `test-project-genesis-transactions.py` | 302 | 12.427 | 7 | `28a1d541bf73bb25ecdcbcacb949dda621c94a983cc96c2caa58f044654dc3e0` |
| `test-project-genesis.py` | 197 | 7.145 | 9 | `bc0e397898233e152ee0010b6fb8703b8d59c7b5373397c06ffe596378b6c4af` |

Mỗi root có đúng một canonical eval command. Caller scan trên `_tools`, eval,
workflow và boot contract không tìm thấy caller khác, ngoại trừ adversarial dùng
`spec_from_file_location` để nạp trực tiếp root W3 `test-project-genesis.py` làm
fixture authority. Corpus adversarial có 49 case, SHA-256
`21e4dd26fc03faecf3ee217dc50b0b9d3e76fbfb9fda74dc8b167820e7c91150`;
ba release-selection case được nối sau corpus. Project Genesis chưa có domain
topology hoặc entry trong module topology index; tools-root cardinality là `53`.

Ba supervisor độc lập đạt adversarial `52/52`, transaction `7/7` và lifecycle
`9/9`, tổng `68/68`, attempt 1, zero automatic retry, không timeout và stream đóng
sạch. Case-order SHA lần lượt là
`8d4865a5cb9b004f7f973f4a5192d84345e0628c22c528f233799cfe2137a245`,
`656e40e55e85e7b3f46b33dfe021b589f7c3ed44d2713d116c94fce0134e9c3d` và
`10c438d40a42d331b09b9aa3a7280e2def1df46e76d5f3bb88b9e95e8d925361`.
Tuple suite/case aggregate giữ order SHA
`bbfa0e35cf75391281376ff4ca36fe496c6a177ebe00b5e37bb27bc8b9dc57bf`;
ID `missing` trùng giữa hai suite là hợp lệ và không được deduplicate toàn cục.

### NAV-DOM-E architecture challenge

Challenge verdict: **PASS_AFTER_DECOMPOSITION**, chưa cấp quyền implementation.
Blocker nếu move wholesale là adversarial vượt cả ceiling 420 dòng và 10 case.
Material coupling gồm dynamic W3 fixture identity, corpus order 49 + ba release
case, `mutate` dispatch 194 dòng, transaction/recovery helper, output JSON schema và
ba eval entrypoint. Product/UX/API/CLI là non-goal bất biến; Genesis lifecycle state,
reason precedence, privacy/path rejection, explicit confirmation, rollback bytes,
projection recovery và release-selection phải giữ nguyên.

Rủi ro chính là import vòng khi thay dynamic loader, shard tự đọc toàn corpus rồi
đếm trùng, đổi order khi ghép kết quả, dùng ID thay vì tuple owner/ID, retire root
trước eval retarget hoặc nested pass nhưng clean-clone entrypoint fail. Controls là
shared fixture một chiều, mỗi focused shard sở hữu explicit ordered ID slice, một
aggregate duy nhất ghép đúng corpus order, exact function/case-order hash, atomic
eval/topology retarget, independent supervisor và aggregate-versus-focused parity.
Transaction, lifecycle và release-selection không được trộn chỉ để giảm số child.

### NAV-DOM-E execution decomposition

| Child | Boundary | Case mới | Terminal condition |
| --- | --- | ---: | --- |
| DOM-E0 | inventory, caller/hash/order, baseline và challenge | 0 | documentation-only |
| DOM-E1 | shared W3/adversarial fixture và Genesis topology | 0 | root eval/case ownership giữ nguyên |
| DOM-E2 | lifecycle derivation owner | 9 | retarget lifecycle eval, retire W3 root |
| DOM-E3 | migration/confirmation/recovery transaction owner | 7 | retarget transaction eval, retire transaction root |
| DOM-E4 | adversarial lifecycle dispatch/support | 0 | one-way support, aggregate vẫn 52 |
| DOM-E5 | input, JSON, secret, path, project/template boundary | 10 | case 1–10 |
| DOM-E6 | manifest, singleton, supersession và drift boundary | 10 | case 11–20 |
| DOM-E7 | evidence, receipt, binding và date attacks | 10 | case 21–30 |
| DOM-E8 | authority, budget, extension và uncertainty policy | 10 | case 31–40 |
| DOM-E9 | confirmed Node/Python/documentation profiles | 3 | case 41–43 |
| DOM-E10 | adversarial migration/projection contracts | 6 | case 44–49 |
| DOM-E11 | release-selection/package boundary | 3 | appended case 50–52 |
| DOM-E12 | adversarial aggregate, eval retarget và root retirement | 0 | aggregate 52, all focused 52 |
| DOM-E13 | parent closeout replay acceptance 68 + focused 68 | 0 | documentation-only |

Mỗi implementation leaf bị khóa ở tối đa tám non-generated path, `420` dòng
source-test growth, `120` documentation, zero data và tối đa 10 acceptance case.
E1 phải đi trước E2; E2 đi trước mọi adversarial case shard vì adversarial hiện nạp
fixture từ root W3. E4 đi trước E5–E11. E12 chỉ mở khi sáu adversarial case shard
đủ 52 case và không còn root-only helper; E13 độc lập trước DOM-F. Mỗi root chỉ được
retire trong child ghi rõ sau atomic caller retarget và direct + clean-clone parity.

Inventory Capacity Gate đạt `ADMITTED` trước write với ceiling `220`
documentation, zero source-test/data, exact scope một documentation path cộng
generated manifest/Context Memory. Chỉ DOM-E1 được mở sau zero-mutation proof,
governance/Core gates, bounded Final Review, content commit, durable handoff và
Context refresh; DOM-E2–E13 cùng DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked. Cumulative
Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-E inventory Final Review

Bounded zero-mutation review đạt `11/11`. Ba root giữ exact line count, SHA-256 và
Git content so với base `411494d`; corpus, eval registry và module topology cũng
byte-identical. Caller/eval mapping giữ đúng ba command, dynamic adversarial → W3
fixture là dependency duy nhất ngoài eval, và chưa có Genesis topology để bị
overclaim. Case count/order giữ adversarial `52`, transaction `7`, lifecycle `9`.

Independent baseline đạt tổng `68/68`, mọi supervisor attempt 1, zero automatic
retry. Release-tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity-contract
`10/10`, growth-ratchet `12/12`, portable paths `12/12` và provenance `10/10` đều
PASS. Capacity giữ zero source-test/data, `81/220` dòng documentation trước Final
Review và tools-root cardinality `53`; worktree đúng documentation-only cộng
generated Context projection.

Final Review verdict: **PASS_AFTER_DECOMPOSITION**. Không có blocker còn lại cho
DOM-E1; architecture challenge buộc giữ thứ tự E1 → E2/E3/E4 → E5–E11 → E12 → E13,
không được move wholesale adversarial hoặc gộp transaction/lifecycle/release owner.
Chỉ DOM-E1 được mở sau content commit, durable DOM-E0 handoff và Context Memory
refresh. DOM-E2–E13, DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked; Genesis missing cùng
23 historical evidence reference tiếp tục là legacy warning ngoài scope.

## NAV-DOM-E1 — Project Genesis shared fixture và topology

DOM-E1 mở trên base `6e8f190` từ handoff
`handoff-8b312416a1f1f5b1ba3890f8`. Baseline độc lập đạt adversarial `52/52`,
transaction `7/7` và lifecycle `9/9`, tổng `68/68`, attempt 1, zero automatic retry.
Ba canonical eval entrypoint cùng toàn bộ case ownership/order tiếp tục nằm ở ba
root hiện hành; E1 không được retarget eval, chuyển case hoặc retire root.

Architecture challenge không có blocker. Material risk là dynamic loader biến root
W3 thành fixture authority ẩn, receipt constant bị nhân đôi, import vòng giữa
adversarial/lifecycle/support hoặc topology đếm support thành focused invocation
riêng. Thiết kế tách exact bốn helper `write_json`, `issue_confirmation`, `fixture`,
`derive` vào `project_genesis/test_support.py`; lifecycle và adversarial chỉ import
một chiều từ support. Topology khai báo bốn owner nhưng ba unique focused shard;
support dùng lại lifecycle shard. Product, UX, API, CLI, case ID/order, eval command
và runtime behavior là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `53`. DOM-E2 cùng mọi successor vẫn blocked đến
exact AST/import/topology proof, direct và clean-clone parity `68/68`, governance/Core
gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E1 Final Review

Shared support giữ exact AST của cả bốn helper từ base; lifecycle root giữ exact AST
của `main`, còn adversarial thay dynamic `spec_from_file_location` bằng direct
one-way import. Eval registry byte-identical với base. Domain topology có đúng bốn
entrypoint, bốn owner và ba unique focused shard; module topology index thêm đúng
một one-hop Project Genesis domain entry. Không case nào đổi owner hoặc order trong
E1.

Replay đầu sau extraction phát hiện residual `W3.RECEIPT_ID` ở adversarial cùng hai
import thiếu ở lifecycle; đây là lỗi triển khai, không phải contract drift. Các ref
được đổi sang shared `RECEIPT_ID`/`confirmation_ref`, rồi toàn bộ replay cuối đạt
adversarial `52/52`, transaction `7/7`, lifecycle `9/9`, attempt 1, zero automatic
retry. Snapshot clean-clone độc lập cũng đạt đủ `68/68`. Exact helper/main/import/
topology/eval/clean-clone proof đạt `9/9` sau khi hiệu chỉnh assertion line-count về
số đo authoritative; Ruff, Pyright, compile, JSON và diff checks sạch.

Final Capacity Gate giữ source-test growth `186/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `53` và không có unapproved direct
file. Lifecycle root giảm từ `197` xuống `82` dòng đo được; adversarial root giảm từ
`590` xuống `581`; shared support có `146` dòng và topology có `35`. Formatter-only
churn đã bị loại trước review, nên diff chỉ còn extraction/import có chủ đích.

Bounded Final Review verdict: **PASS_AFTER_REMEDIATION**. Không còn blocker hoặc
material finding cho E1. Chỉ DOM-E2 lifecycle derivation owner được mở sau content
commit, durable DOM-E1 handoff và Context Memory refresh; DOM-E3–E13, DOM-F–DOM-G,
NAV-X và P2a2b vẫn blocked. Genesis missing cùng 23 historical evidence reference
tiếp tục là legacy warning ngoài scope; Cumulative Phase Review Gate chưa đến trigger
`P3c`.

## NAV-DOM-E2 — Project Genesis lifecycle owner

DOM-E2 mở trên base `b21b8f7` từ handoff
`handoff-940fef0a9dbd4256ee86ea1e`. Baseline độc lập đạt lifecycle `9/9`,
transaction `7/7` và adversarial `52/52`, tổng `68/68`, attempt 1, zero automatic
retry. Lifecycle root có `82` dòng; eval và hai topology field vẫn trỏ root trước
mutation.

Architecture challenge không có blocker. Material risk là đổi AST/order của chín
case, thiếu bootstrap khi chạy nested file trực tiếp, retarget eval/topology không
nguyên tử hoặc retire root trước clean-clone parity. Thiết kế giữ exact `main`, chỉ
thêm `TOOLS_ROOT` bootstrap trước import, retarget canonical eval cùng lifecycle và
support focused shard trong một content transaction, rồi retire đúng root
`test-project-genesis.py`. Transaction/adversarial owner, product, UX, API, CLI và
runtime behavior không đổi.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu non-generated path cộng generated manifest/Context
Memory và tools-root cardinality baseline `53`. DOM-E3 cùng mọi successor vẫn
blocked đến exact AST/caller proof, direct và clean-clone parity `68/68`,
governance/Core gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E2 Final Review

Nested `project_genesis/test_lifecycle_contracts.py` giữ exact AST của `main` cùng
case ID/order đủ chín case. Canonical eval và topology lifecycle entrypoint/focused
shard đều trỏ nested owner; support owner dùng lại nested focused shard. Root cũ đã
retire và live caller scan trên `_tools`/eval không còn tham chiếu root.

Independent replay đạt lifecycle `9/9`, transaction `7/7`, adversarial `52/52`, mọi
supervisor attempt 1 và zero automatic retry. Snapshot clean-clone độc lập cũng đạt
đủ `68/68`. Exact AST/eval/topology/root/caller/clean-clone/capacity/diff proof đạt
`8/8`; Ruff changed-path, Pyright, compile, JSON và diff checks sạch. Hai Ruff
finding ở transaction root là baseline ngoài diff và không bị sửa ngoài claim.

Final Capacity Gate giữ source-test growth `86/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality giảm đúng `53` xuống `52` và không có
unapproved direct file. Bounded Final Review verdict: **PASS**. Chỉ DOM-E3
transaction owner được mở sau content commit, durable DOM-E2 handoff và Context
Memory refresh; DOM-E4–E13, DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked. Genesis missing
cùng 23 historical evidence reference tiếp tục là legacy warning ngoài scope;
Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E3 — Project Genesis transaction owner

DOM-E3 mở trên base `f8c78f7` từ handoff
`handoff-26a0e1dbe659ea9fb93b2e48`. Baseline độc lập đạt transaction `7/7`,
lifecycle `9/9` và adversarial `52/52`, tổng `68/68`, attempt 1, zero automatic
retry. Transaction root có `302` dòng, đúng bảy case theo thứ tự
`initializer-plan`, `migration-remains-draft`, `separate-owner-confirmation`,
`fresh-session-recovery`, `binding-evidence-retained`,
`interrupted-transaction-recovery`, `reviewed-plan-id-integrity`; caller sống chỉ
gồm canonical eval và transaction entry trong Project Genesis topology.

Architecture challenge không có blocker. Material risk là làm đổi helper/main hoặc
case order, sai tools-root bootstrap khi direct nested execution, retarget eval và
topology không nguyên tử, hoặc retire root trước parity. Thiết kế move toàn bộ fixture
sang `project_genesis/test_transaction_contracts.py`, thêm bootstrap một chiều,
giữ nguyên năm helper cùng bảy transaction semantics, retarget đúng hai caller rồi
retire root. Hai Ruff finding baseline được remediate hẹp: bỏ blank line dư trong
import block và đổi biến không dùng thành `_recovery_project`; không thay đổi output,
side effect hoặc case result. Product, UX, API, CLI, Genesis facade và transaction
engine là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, sáu non-generated path cộng generated manifest/Context
Memory và tools-root cardinality baseline `52`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E4 cùng mọi
successor vẫn blocked đến caller/AST proof, direct và clean-clone parity `68/68`,
governance/Core gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E3 Final Review

Nested `project_genesis/test_transaction_contracts.py` giữ exact AST của năm helper,
exact `main` sau normalization duy nhất cho tên biến không dùng, và exact thứ tự đủ
bảy case. `ROOT` tiếp tục trỏ `.agents` qua `TOOLS_ROOT.parent`; canonical eval cùng
transaction topology entrypoint/focused shard đều trỏ nested owner. Root cũ đã retire
và live caller scan trên release tools/eval không còn tham chiếu root.

Independent replay sau manifest đạt transaction `7/7`, lifecycle `9/9`, adversarial
`52/52`; snapshot clean-clone từ exact staged patch cũng đạt đủ `68/68`. Mọi
supervisor dùng attempt 1 và zero automatic retry. Exact helper/main/case/root/eval/
topology proof đạt `10/10`; Ruff, Pyright, compile, JSON và diff checks sạch. Release
tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity contract `10/10`,
growth `12/12`, portable paths `12/12` và provenance `10/10` đều pass.

Final Capacity Gate giữ source-test growth `305/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality giảm đúng `52` xuống `51` và không có
unapproved direct file. Bounded Final Review verdict: **PASS_AFTER_REMEDIATION** do
hai baseline lint finding được sửa hẹp trong owner vừa move; không còn blocker hoặc
material finding. Chỉ DOM-E4 được phép mở sau content commit, durable DOM-E3 handoff
và Context Memory refresh; DOM-E5–E13, DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked.
Genesis missing cùng 23 historical evidence reference tiếp tục là legacy warning
ngoài scope; Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E4 — Project Genesis adversarial lifecycle support

DOM-E4 mở trên base `37b7c78` từ handoff
`handoff-4a3de59dd046abe227e68ea7`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập đạt adversarial `52/52`, transaction `7/7` và lifecycle `9/9`, tổng
`68/68`, attempt 1, zero automatic retry. Root adversarial còn `581` dòng, SHA-256
`1315c43e005922b19cae0ee70705541ef024fa59c7cb47eb8347b716bc940704`; canonical
eval, corpus 49 case và ba release-selection case vẫn là authority hiện hành.

Inventory xác định boundary E4 gồm `DOMAIN_PROFILES`, sáu helper fixture/mutation và
`run_lifecycle_case`; transaction, migration/projection, release-selection và
aggregate `main` không thuộc scope. Architecture challenge không có blocker.
Material risk là import vòng với shared W3 support, thay đổi mutation semantics,
aggregate đếm trùng case hoặc retarget eval sớm. Thiết kế tách exact AST sang
`project_genesis/adversarial_support.py`, giữ import một chiều
root → adversarial support → shared support và để root tiếp tục aggregate đủ 52 case.
Product, UX, API, CLI, corpus ID/order, JSON output và canonical eval là non-goal bất
biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, năm claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E5 cùng mọi
successor vẫn blocked đến exact AST/import/topology proof, local và clean-clone
parity `68/68`, governance/Core gates, bounded Final Review, durable handoff và
Context refresh.

### NAV-DOM-E4 Final Review

Nested `project_genesis/adversarial_support.py` sở hữu exact AST của
`DOMAIN_PROFILES`, `write_json`, `fixture`, `reissue`, `second_claim`,
`apply_domain_profile`, `mutate` và `run_lifecycle_case`. Root giữ exact AST của
`git`, `install_verified_binding`, `transaction_fixture`, `run_transaction_case`,
`release_selection_cases` và aggregate `main`; corpus/eval ownership cùng thứ tự 52
case không đổi. Topology thêm đúng một support owner, root phụ thuộc trực tiếp support
mới và support chỉ phụ thuộc shared fixture cùng Genesis facade.

Independent replay sau manifest đạt adversarial `52/52`, transaction `7/7` và
lifecycle `9/9`; snapshot clean-clone từ exact staged patch cũng đạt đủ `68/68`.
Mọi supervisor dùng attempt 1 và zero automatic retry. Exact constant/function proof
đạt `14/14`; Ruff, Pyright, compile, JSON và diff checks sạch. Release tree `8/8`,
documentation `6/6`, phase-review `6/6`, capacity contract `10/10`, growth `12/12`,
portable paths `12/12`, provenance `10/10` và Core `409/409` đều pass.

Final Capacity Gate giữ source-test growth `321/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Root adversarial giảm từ `581` xuống `286` dòng; support mới có `314` dòng.
Bounded Final Review verdict: **PASS**; không còn blocker hoặc material finding. Chỉ
DOM-E5 case 1–10 được phép mở sau content commit, durable DOM-E4 handoff và Context
Memory refresh; DOM-E6–E13, DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked. Cumulative Phase
Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E5 — Project Genesis adversarial input-boundary owner

DOM-E5 mở trên base `0b09436` từ handoff
`handoff-5a72f888fff92fbd90815360`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập đạt adversarial `52/52`, transaction `7/7` và lifecycle `9/9`, tổng
`68/68`, attempt 1, zero automatic retry. Authority của tranche này chỉ gồm case
1–10 theo đúng thứ tự từ `missing` đến `unbound-placeholder-copied`; SHA-256 của
danh sách ID phân cách newline là
`1e3a259cf7c0a2a8579159921e81b503c762826555a30a4b5d15b54bb9c5239e`.

Architecture challenge không có blocker. Material risk là lookup theo ID làm che
order drift, chạy lặp case ngoài slice, tạo reverse import vào aggregate, hoặc đổi
canonical eval/corpus trước khi các owner kế tiếp được mở. Thiết kế thêm focused
owner `project_genesis/test_adversarial_input_contracts.py`: shard lấy chính xác 10
phần tử đầu, fail closed nếu ID/order/kind/executable lệch và gọi một chiều
`run_lifecycle_case` từ adversarial support. Aggregate root tiếp tục sở hữu đủ 52
case; corpus, eval registry, product, UX, API và CLI là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E6 cùng mọi
successor vẫn blocked đến focused `10/10`, aggregate parity `52/52`, direct và
clean-clone parity `68/68`, topology/order/import proof, governance/Core gates,
bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E5 Final Review

Focused owner giữ tuple đúng 10 ID đầu theo order authoritative và xuất SHA-256
ổn định của slice. Nó chỉ thực thi case khi schema, độ dài, ID/order, lifecycle kind
và executable flag đều hợp lệ; import một chiều tới adversarial support, không có
reverse import hoặc lookup có thể che order drift. Root aggregate, corpus và eval
registry byte-identical với base; topology thêm đúng một owner có focused shard tự
thân và dependency trực tiếp tới support/corpus.

Independent replay đạt focused `10/10` và aggregate `52/52`, attempt 1, zero
automatic retry. Proof tuple/hash/prefix/import/topology/byte-identity đạt `10/10`;
Ruff, Pyright, compile, JSON và diff checks sạch. Release tree `8/8`, documentation
`6/6`, phase-review `6/6`, capacity contract `10/10`, growth `12/12`, portable paths
`12/12`, provenance `10/10` và Core `410/410` đều pass. Snapshot clean-clone từ
exact staged patch giữ focused `10/10` cùng parity đầy đủ `68/68`.

Final Capacity Gate giữ source-test growth `91/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS_AFTER_REMEDIATION** do phép băm proof ban
đầu thêm newline cuối khác inventory; phép băm đã được sửa mà không đổi ID/order hay
corpus và không còn finding. Chỉ DOM-E6 được phép mở sau exact clean-clone proof,
content commit, durable DOM-E5 handoff và Context Memory refresh; DOM-E7–E13,
DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến
trigger `P3c`.

## NAV-DOM-E6 — Project Genesis adversarial manifest/graph/drift owner

DOM-E6 mở trên base `b22c6a4` từ handoff
`handoff-66d9bf75d26c68378aad865d`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập đạt adversarial `52/52`, transaction `7/7`, lifecycle `9/9` và
focused DOM-E5 `10/10`, attempt 1, zero automatic retry. Authority của tranche này
chỉ gồm case 11–20 theo đúng corpus order từ `actual-genesis-in-manifest` đến
`evidence-basis-swapped`; SHA-256 của danh sách ID phân cách newline là
`a11b81beb45d521ce3339c306d5c4d557057c33042e83aa58b03d51a4be7ce24`.

Architecture challenge không có blocker. Material risk là off-by-one slice làm lặp
case 10 hoặc lấy case 21, lookup theo ID che order drift, reverse import, hay sửa
aggregate/corpus/eval trong tranche focused. Thiết kế thêm owner
`project_genesis/test_adversarial_manifest_graph_drift_contracts.py`, khóa explicit
slice `[10:20]`, tuple/hash và fail-closed schema/length/order/kind/executable trước
khi gọi một chiều `run_lifecycle_case`. Owner DOM-E5, aggregate root, corpus, eval
registry, product, UX, API và CLI là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E7 cùng mọi
successor vẫn blocked đến focused `10/10`, aggregate parity `52/52`, exact
slice/hash/import/topology proof, direct và clean-clone parity `68/68`,
governance/Core gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E6 Final Review

Focused owner khóa exact slice `[10:20]`, tuple 10 ID và SHA-256 authoritative;
slice disjoint với DOM-E5 và chỉ chạy sau khi schema, độ dài, ID/order, lifecycle
kind cùng executable flag hợp lệ. Import chỉ đi tới adversarial support; topology
thêm đúng một owner/focused shard có dependency support/corpus. Root aggregate,
corpus, eval registry và focused owner DOM-E5 byte-identical với base.

Independent local replay đạt focused DOM-E6 `10/10`, focused DOM-E5 `10/10` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact
slice/hash/disjoint/import/topology/byte-identity proof đạt `13/13`; Ruff, Pyright,
compile, JSON và diff checks sạch. Release tree `8/8`, documentation `6/6`,
phase-review `6/6`, capacity contract `10/10`, growth `12/12`, portable paths
`12/12`, provenance `10/10` và Core `411/411` đều pass. Snapshot clean-clone từ
exact staged patch giữ hai focused shard `20/20` cùng parity đầy đủ `68/68`.

Final Capacity Gate giữ source-test growth `93/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E7 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E6 handoff và Context Memory refresh; DOM-E8–E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E7 — Project Genesis adversarial evidence/receipt/binding/date owner

DOM-E7 mở trên base `8f0c62f` từ handoff
`handoff-2ae36e629a705ec9feb8002e`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập đạt adversarial `52/52`, transaction `7/7`, lifecycle `9/9` cùng
focused DOM-E5 và DOM-E6 `20/20`, attempt 1, zero automatic retry. Authority của
tranche này chỉ gồm case 21–30 theo đúng corpus order từ
`fabricated-off-repo-evidence` đến `impossible-date`; SHA-256 của danh sách ID phân
cách newline là
`60e320e1d7c9185f2556098b73098097747599f7c6008510a049fcc3d68ae29f`.

Architecture challenge không có blocker. Material risk là off-by-one slice làm lặp
case 20 hoặc lấy case 31, lookup theo ID che order drift, reverse import, hay sửa
aggregate/corpus/eval hoặc focused owner trước trong tranche này. Thiết kế thêm owner
`project_genesis/test_adversarial_evidence_receipt_binding_date_contracts.py`, khóa
explicit slice `[20:30]`, tuple/hash và fail-closed
schema/length/order/kind/executable trước khi gọi một chiều `run_lifecycle_case`.
Owner DOM-E5/DOM-E6, aggregate root, corpus, eval registry, product, UX, API và CLI
là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E8 cùng mọi
successor vẫn blocked đến focused `10/10`, aggregate parity `52/52`, exact
slice/hash/disjoint/import/topology/byte-identity proof, direct và clean-clone parity
`68/68`, governance/Core gates, bounded Final Review, durable handoff và Context
refresh.

### NAV-DOM-E7 Final Review

Focused owner khóa exact slice `[20:30]`, tuple 10 ID và SHA-256 authoritative;
slice disjoint với DOM-E5/DOM-E6 và chỉ chạy sau khi schema, độ dài, ID/order,
lifecycle kind cùng executable flag hợp lệ. Import chỉ đi tới adversarial support;
topology thêm đúng một owner/focused shard có dependency support/corpus. Root
aggregate, corpus, eval registry, support và hai focused owner trước byte-identical
với base.

Independent local replay đạt focused DOM-E7 `10/10`, ba focused shard `30/30` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact
slice/hash/disjoint/import/topology/byte-identity proof đạt `13/13`; Ruff, Pyright,
compile, JSON và diff checks sạch. Release tree `8/8`, documentation `6/6`,
phase-review `6/6`, capacity contract `10/10`, growth `12/12`, portable paths
`12/12`, provenance `10/10` và Core `412/412` đều pass. Snapshot clean-clone từ
exact final staged patch giữ ba focused shard `30/30` cùng parity đầy đủ `68/68`.

Final Capacity Gate giữ source-test growth `93/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E8 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E7 handoff và Context Memory refresh; DOM-E9–E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E8 — Project Genesis adversarial authority/budget/extension/uncertainty owner

DOM-E8 mở trên base `6dc038a` từ handoff
`handoff-3a305573b7d95a94b10ac953`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập đạt adversarial `52/52`, transaction `7/7`, lifecycle `9/9` cùng
focused DOM-E5–DOM-E7 `30/30`, attempt 1, zero automatic retry. Authority của
tranche này chỉ gồm case 31–40 theo đúng corpus order từ
`git-inference-product-truth` đến `empty-uncertainty-history`; SHA-256 của danh sách
ID phân cách newline là
`adc0f37226cab1c716d5ffeaf74603e7cb5e0975369a04988d7f45cccde51d2f`.

Architecture challenge không có blocker. Material risk là off-by-one slice làm lặp
case 30 hoặc lấy case 41, lookup theo ID che order drift, reverse import, hay sửa
aggregate/corpus/eval hoặc focused owner trước trong tranche này. Thiết kế thêm owner
`project_genesis/test_adversarial_authority_budget_extension_uncertainty_contracts.py`,
khóa explicit slice `[30:40]`, tuple/hash và fail-closed
schema/length/order/kind/executable trước khi gọi một chiều `run_lifecycle_case`.
Owner DOM-E5–DOM-E7, aggregate root, corpus, eval registry, product, UX, API và CLI
là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E9 cùng mọi
successor vẫn blocked đến focused `10/10`, aggregate parity `52/52`, exact
slice/hash/disjoint/import/topology/byte-identity proof, direct và clean-clone parity
focused `40/40` cùng canonical aggregate `68/68`, governance/Core gates, bounded
Final Review, durable handoff và Context refresh.

### NAV-DOM-E8 Final Review

Focused owner khóa exact slice `[30:40]`, tuple 10 ID và SHA-256 authoritative;
slice disjoint với DOM-E5–DOM-E7 và chỉ chạy sau khi schema, độ dài, ID/order,
lifecycle kind cùng executable flag hợp lệ. Import chỉ đi tới adversarial support;
topology thêm đúng một owner/focused shard có dependency support/corpus. Root
aggregate, corpus, eval registry, support và ba focused owner trước byte-identical
với base.

Independent local replay đạt focused DOM-E8 `10/10`, bốn focused shard `40/40` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact
slice/hash/disjoint/import/topology/byte-identity proof đạt `13/13`; Ruff, Pyright,
compile, JSON và diff checks sạch. Release tree `8/8`, documentation `6/6`,
phase-review `6/6`, capacity contract `10/10`, growth `12/12`, portable paths
`12/12`, provenance `10/10` và Core `413/413` đều pass. Snapshot clean-clone từ
exact final staged patch giữ bốn focused shard `40/40`, aggregate `52/52`,
transaction `7/7` và lifecycle `9/9`.

Final Capacity Gate giữ source-test growth `93/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E9 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E8 handoff và Context Memory refresh; DOM-E10–E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E9 — Project Genesis adversarial confirmed profile owner

DOM-E9 mở trên base `6285de8` từ handoff
`handoff-164fcaa21d6b32ba4f4bb9a1`. Context Memory ở trạng thái `FRESH`; Genesis
missing và 23 historical evidence reference tiếp tục là legacy warning không chặn.
Baseline độc lập giữ adversarial `52/52`, transaction `7/7`, lifecycle `9/9` cùng
focused DOM-E5–DOM-E8 `40/40`, attempt 1, zero automatic retry. Authority của
tranche này chỉ gồm case 41–43 theo đúng corpus order từ
`confirmed-node-monorepo` đến `confirmed-documentation-site`; SHA-256 của danh sách
ID phân cách newline là
`44d8ade9e333c087198880828dea58e684208ebe1ad09a4bfe060ca26200ceaa`.

Architecture challenge không có blocker. Material risk là off-by-one slice làm lặp
case 40 hoặc lấy case 44, lookup theo ID che order drift, reverse import, hoặc làm
confirmed profile fixture vượt boundary giữa Node, Python và documentation. Thiết kế
thêm owner `project_genesis/test_adversarial_confirmed_profiles_contracts.py`, khóa
explicit slice `[40:43]`, tuple/hash và fail-closed schema/length/order/kind/executable
trước khi gọi một chiều `run_lifecycle_case`. Owner DOM-E5–DOM-E8, aggregate root,
corpus, eval registry, product, UX, API và CLI là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E10 cùng mọi
successor vẫn blocked đến focused `3/3`, aggregate parity `52/52`, exact
slice/hash/disjoint/import/topology/byte-identity proof, direct và clean-clone parity
focused `43/43` cùng canonical aggregate `68/68`, governance/Core gates, bounded
Final Review, durable handoff và Context refresh.

### NAV-DOM-E9 Final Review

Focused owner khóa exact slice `[40:43]`, tuple 3 ID và SHA-256 authoritative; slice
disjoint với DOM-E5–DOM-E8 và chỉ chạy sau khi schema, độ dài, ID/order, lifecycle
kind cùng executable flag hợp lệ. Import chỉ đi tới adversarial support; topology
thêm đúng một owner/focused shard có dependency support/corpus. Root aggregate,
corpus, eval registry, support và bốn focused owner trước byte-identical với base.

Independent local replay đạt focused DOM-E9 `3/3`, năm focused shard `43/43` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact slice/hash/disjoint/import/
topology/byte-identity proof đạt `13/13`; Ruff, Pyright, compile, JSON và diff checks
sạch. Release tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity
`10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10` và Core
`414/414` đều pass. Snapshot clean-clone từ exact final staged patch giữ năm
focused shard `43/43`, aggregate `52/52`, transaction `7/7` và lifecycle `9/9`.

Final Capacity Gate giữ source-test growth `86/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E10 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E9 handoff và Context Memory refresh; DOM-E11–E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E10 — Project Genesis adversarial migration/projection owner

DOM-E10 mở trên base `bcc43b8` sau handoff
`handoff-cdbbe04e0840e0ddbb6508de` và Context Memory refresh ở trạng thái `FRESH`.
Genesis missing và 23 historical evidence reference tiếp tục là legacy warning không
chặn. Baseline độc lập giữ adversarial `52/52`, transaction `7/7`, lifecycle `9/9`
và focused DOM-E5–DOM-E9 `43/43`, attempt 1, zero automatic retry. Authority của
tranche này chỉ gồm case 44–49 theo đúng corpus order từ
`migration-apply-is-not-confirmation` đến `initializer-materializes-binding`; SHA-256
của danh sách ID phân cách newline là
`8fafb7be67b8c0be8eb4579c51a5402b7190d3bcd838f024a7ace8fd74483978`.

Architecture challenge không có blocker. Material risk là off-by-one slice làm lặp
case 43 hoặc lấy case 50, lookup theo ID che order drift, reverse import, và nhầm
apply migration với semantic confirmation hoặc làm lộ projection chưa confirmed.
Thiết kế thêm owner
`project_genesis/test_adversarial_migration_projection_contracts.py`, khóa explicit
slice `[43:49]`, tuple/hash và fail-closed schema/length/order/kind/executable trước
khi gọi transaction dispatch một chiều từ aggregate hiện hữu. Owner DOM-E5–DOM-E9,
aggregate root, corpus, eval registry, product, UX, API và CLI là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E11 cùng mọi
successor vẫn blocked đến focused `6/6`, aggregate parity `52/52`, exact
slice/hash/disjoint/import/topology/byte-identity proof, direct và clean-clone parity
focused `49/49` cùng canonical aggregate `52/52`, governance/Core gates, bounded
Final Review, durable handoff và Context refresh.

### NAV-DOM-E10 Final Review

Focused owner khóa exact slice `[43:49]`, tuple 6 ID và SHA-256 authoritative; slice
disjoint với DOM-E5–DOM-E9 và chỉ chạy sau khi schema, độ dài, ID/order,
migration/projection kind cùng executable flag hợp lệ. Import dùng aggregate
transaction dispatch một chiều; topology thêm đúng một owner/focused shard có
dependency aggregate/corpus. Root aggregate, corpus, eval registry, support và năm
focused owner trước byte-identical với base.

Independent local replay đạt focused DOM-E10 `6/6`, sáu focused shard `49/49` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact slice/hash/disjoint/import/
topology/byte-identity proof đạt `13/13`; Ruff, Pyright, compile, JSON và diff checks
sạch. Release tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity `10/10`,
growth `12/12`, portable paths `12/12`, provenance `10/10` và Core `415/415` đều
pass. Snapshot clean-clone từ exact final staged patch giữ sáu focused shard `49/49`,
aggregate `52/52`, transaction `7/7` và lifecycle `9/9`.

Final Capacity Gate giữ source-test growth `96/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E11 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E10 handoff và Context Memory refresh; DOM-E12–E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E11 — Project Genesis adversarial release-selection/package owner

DOM-E11 mở trên base `c47a9fc` sau handoff
`handoff-77c1cbde3d5fa6b239a52ac0` và Context Memory refresh ở trạng thái `FRESH`.
Genesis missing và 23 historical evidence reference tiếp tục là legacy warning không
chặn. Baseline độc lập giữ adversarial `52/52`, transaction `7/7`, lifecycle `9/9`
và focused DOM-E5–DOM-E10 `49/49`, attempt 1, zero automatic retry. Authority của
tranche này chỉ gồm ba case release-selection append sau corpus theo đúng order:
`actual-genesis-excluded`, `actual-confirmation-ledger-excluded` và
`unbound-template-release-owned-without-private-bytes`; SHA-256 của danh sách ID phân
cách newline là
`246684b9d4f77868c958ae089a849bc0870ce9ee4298401b33db0f9e42b974f5`.

Architecture challenge không có blocker. Material risk là tái hiện fixture khác root
aggregate, đổi order ba case, reverse import, hoặc vô tình đưa actual Genesis hay
confirmation ledger vào release payload. Thiết kế thêm owner
`project_genesis/test_adversarial_release_selection_package_contracts.py`, khóa
tuple/hash/order/length/pass flag rồi gọi một chiều `release_selection_cases()` từ
aggregate hiện hữu. Owner DOM-E5–DOM-E10, aggregate root, corpus, eval registry,
product, UX, API và CLI là non-goal bất biến.

Capacity Gate đạt `ADMITTED` trước mutation với ceiling `420` source-test, `120`
documentation, zero data, bốn claimed path cộng generated manifest/Context Memory
và tools-root cardinality baseline `51`. Watchdog dùng timeout `120` giây,
heartbeat `5` giây, process-tree kill và zero automatic retry. DOM-E12 cùng mọi
successor vẫn blocked đến focused `3/3`, aggregate parity `52/52`, exact
tuple/hash/order/import/topology/byte-identity proof, direct và clean-clone parity
focused `52/52` cùng canonical aggregate `52/52`, governance/Core gates, bounded
Final Review, durable handoff và Context refresh.

### NAV-DOM-E11 Final Review

Focused owner khóa tuple 3 ID append và SHA-256 authoritative; chỉ chạy sau khi
length, ID/order và pass flag hợp lệ. Import dùng aggregate release-selection dispatch
một chiều; topology thêm đúng một owner/focused shard có dependency aggregate và
lifecycle release selection. Root aggregate, corpus, eval registry, support và sáu
focused owner trước byte-identical với base.

Independent local replay đạt focused DOM-E11 `3/3`, bảy focused shard `52/52` và
aggregate `52/52`, attempt 1, zero automatic retry. Exact tuple/hash/order/import/
topology/byte-identity proof đạt `13/13`; Ruff, Pyright, compile, JSON và diff checks
sạch. Release tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity `10/10`,
growth `12/12`, portable paths `12/12`, provenance `10/10` và Core `416/416` đều
pass. Snapshot clean-clone từ exact final staged patch giữ bảy focused shard `52/52`,
aggregate `52/52`, transaction `7/7` và lifecycle `9/9`.

Final Capacity Gate giữ source-test growth `76/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality bất biến `51` và không có unapproved direct
file. Bounded Final Review verdict: **PASS**; không còn blocker hoặc material
finding. Chỉ DOM-E12 được phép mở sau exact clean-clone proof, content commit,
durable DOM-E11 handoff và Context Memory refresh; DOM-E13, DOM-F–DOM-G, NAV-X và
P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E12 — Project Genesis adversarial aggregate retarget/root retirement

DOM-E12 mở trên base `7fd2ada` sau handoff
`handoff-d17aea57f50ec51c5cb581a0` và Context Memory refresh ở trạng thái `FRESH`.
Genesis missing và 23 historical evidence reference tiếp tục là legacy warning không
chặn. Baseline exact clean clone giữ bảy focused owner `52/52`, aggregate `52/52`,
transaction `7/7`, lifecycle `9/9`, Core `416/416`, attempt 1 và zero automatic
retry. Root trước mutation có 286 dòng, 12.661 byte và SHA-256
`5a8f4c195eb83b635f946c9bf4145c66e4b14fdea7ef0c8842b9698403f9a805`;
năm helper transaction/release cùng `main` đã được khóa AST hash.

Architecture challenge không có blocker vì đây là relocation acceptance-only, không
đổi product, UX, API hay CLI. Material risk là helper/main AST drift, import cycle
khi direct nested invocation, eval/topology retarget không nguyên tử, root caller còn
sống, partial deletion hoặc release-selection làm lộ private Genesis bytes. Thiết kế
relocate exact năm helper vào `project_genesis/adversarial_support.py`, exact `main`
vào `project_genesis/test_adversarial_contracts.py`, retarget E10/E11 sang direct
support import, retarget eval/topology trong cùng mutation và xóa root cũ. Corpus,
case order/behavior, lifecycle fixtures và mọi public surface là bất biến.

Capacity Gate đạt `ADMITTED` trước documentation write với 8 non-generated path,
ceiling `420` source-test, `120` documentation, zero data và source-test growth
`287/420`. Direct tools-root cardinality giảm có chủ đích `51→50` do retire root;
không thêm direct file. Watchdog dùng timeout `120` giây, heartbeat `5` giây,
process-tree kill và zero automatic retry. DOM-E13 cùng mọi successor vẫn blocked
đến exact AST/zero-live-reference proof, focused/aggregate parity, governance/Core
gates, bounded Final Review, durable handoff và Context refresh.

### NAV-DOM-E12 Final Review

Năm helper `git`, `install_verified_binding`, `transaction_fixture`,
`run_transaction_case`, `release_selection_cases` và aggregate `main` giữ exact AST
identity với root base. Nested aggregate bootstrap tools root trước support import;
E10/E11 chỉ import one-way shared support. Eval ID hiện hữu và topology trỏ tới nested
aggregate; executable scope không còn reference tới root đã xóa.

Independent local replay đạt bảy focused owner `52/52`, nested aggregate `52/52`,
transaction `7/7` và lifecycle `9/9`, attempt 1, zero automatic retry. Exact
AST/import/eval/topology/zero-live-reference/root-retirement proof đạt `14/14`; Ruff,
Pyright, compile, JSON và diff checks sạch. Release tree `8/8`, documentation `6/6`,
phase-review `6/6`, capacity `10/10`, growth `12/12`, portable paths `12/12`,
provenance `10/10` và Core `416/416` đều pass. Snapshot clean clone từ exact final
staged patch giữ focused `52/52`, aggregate `52/52`, transaction `7/7`, lifecycle
`9/9` cùng Core `416/416`.

Final Capacity Gate giữ source-test growth `287/420`, documentation trong ceiling
`120`, zero data, tools-root cardinality `51→50` và không có unapproved direct file.
Bounded Final Review verdict: **PASS**; không còn blocker hoặc material finding.
Chỉ DOM-E13 được phép mở sau exact clean-clone proof, content commit, durable DOM-E12
handoff và Context Memory refresh; DOM-F–DOM-G, NAV-X và P2a2b vẫn blocked.
Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-E13 — Project Genesis topology parent closeout

DOM-E13 mở trên base `37986a7` từ handoff
`handoff-2de8466143faecc2962065bf` sau Context Memory refresh `FRESH`. Đây là
documentation-only parent closeout: source, eval, topology, corpus và runtime behavior
đều freeze; Genesis missing và 23 historical evidence reference tiếp tục là legacy
warning không chặn. Scope non-generated duy nhất là inventory này, cộng generated
manifest/Context Memory.

Local replay độc lập dưới watchdog timeout `120` giây, heartbeat `5` giây,
process-tree kill và zero automatic retry đạt lifecycle `9/9`, transaction `7/7`,
nested adversarial aggregate `52/52`, tạo canonical acceptance `68/68`. Bảy focused
adversarial owner đạt `10+10+10+10+3+6+3=52/52`; cộng lifecycle/transaction tạo
focused acceptance `68/68`. Mọi shard chạy attempt 1, zero retry.

### NAV-DOM-E13 Final Review

Exact staged-patch clean clone lặp lại canonical `68/68` và focused `68/68`, giữ
đúng ID/order/hash của bảy adversarial shard, nested aggregate `52/52`, transaction
`7/7`, lifecycle `9/9` cùng Core `416/416`. Zero-mutation proof xác nhận toàn bộ
Project Genesis source, eval, topology và corpus byte-identical với base; retired root
vẫn absent và executable scope không có live reference quay lại root.

Ruff/Pyright/compile không phát sinh target source vì transaction documentation-only;
JSON và diff checks sạch. Release tree `8/8`, documentation `6/6`, phase-review
`6/6`, capacity `10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10`
và Core `416/416` đều pass. Final Capacity Gate giữ source-test growth `0/0`,
documentation trong ceiling `120`, zero data và direct tools-root cardinality `50`
bất biến.

Bounded Final Review verdict: **PASS**. DOM-E0–DOM-E13 hoàn tất với canonical và
focused acceptance `68/68`; không còn blocker hoặc material finding trong boundary
Project Genesis. Chỉ DOM-F được phép mở sau content commit, durable DOM-E13 handoff
và Context Memory refresh; DOM-G, NAV-X và P2a2b vẫn blocked. Cumulative Phase Review
Gate chưa đến trigger `P3c`.

## NAV-DOM-F0 — governance/eval diagnostics/portable policy inventory

DOM-F0 mở trên base `7c20419` từ handoff
`handoff-31b35b984d3cc8bb03e04d92` sau Context Memory refresh `FRESH`. Transaction
này documentation-only: năm root source, eval registry và runtime behavior freeze;
Genesis missing cùng 23 historical evidence reference tiếp tục là legacy warning
không chặn.

Inventory hiện tại khóa đúng năm root, tổng 904 dòng và 46 case:

| Root | Dòng | Case | SHA-256 root | SHA-256 ID order | Eval ID |
| --- | ---: | ---: | --- | --- | --- |
| `test-committed-whitespace.py` | 130 | 7 | `1781ad222261e1f6ad25a34c1a76dec973945d55e68025b787d3140f54867fb5` | `9bf1352a40912f8b8a461bb3c73143067730fcf1271645966b49db8ccd417ee5` | `committed-whitespace-assurance` |
| `test-documentation-governance.py` | 170 | 6 | `0ff57ac0179a89466297729c8b4e0c0a73cea07e41cf4baea713ceb6c12835b5` | `58c5dd9e400a6463c69fa9aeee15ef44c9bb551b9503f356f70153fb08933e55` | `portable-documentation-governance` |
| `test-eval-runner-diagnostics.py` | 286 | 15 | `22f8e0048fbe11195b16575e445f9c591b3987398e92353e297ed465a516204f` | `d6e2a4afd2f3d4faadd501f6ad26762acfe20c5651a4d37d8a7fc1418603e336` | `aggregate-failure-diagnostics` |
| `test-phase-review-contract.py` | 154 | 6 | `c4b9e34c9c736e14da4eeb1ddf2993ac20d15eaf5886ce8ee21bfc7a0a986d50` | `0473dfe42eb9e959423aa52fd5cfdda4a0953d975670a5ef174283a252ded66c` | `cumulative-phase-review-enforcement` |
| `test-portable-paths.py` | 164 | 12 | `9ed4fe357e865de9c4d3a42b8a19fd4d4d806fbfb99a78803fb5273e88f51366` | `2c2b641e8c547e6be1a3ff6dacd553ce0e9dc3da49188b3939fa1ca58054d77b` | `portable-path-safety` |

Mỗi root chỉ có một live executable caller trong `evals/agent-os-evals.json`; không
có topology owner hiện hành và không có caller sống khác trong `_tools`, `evals` hay
root README. Baseline dưới năm supervisor độc lập đạt `7+6+15+6+12=46/46`, attempt
1, zero automatic retry. Eval diagnostics có một `main` lớn với bảy structured/
bounded/timeout case, bảy credential-redaction case sinh từ
`SENSITIVE_FIXTURES` và một false-positive case. Portable paths có mười lexical/
collision case cùng hai filesystem/vendor-checkout case. Hai root này vượt ceiling
10 case nên không được relocate nguyên khối trong một implementation leaf.

Architecture challenge không có blocker. Product, UX, API và CLI là non-goal bất
biến. Material risk là tách case làm drift shared setup hoặc ID order, nested
invocation mất tools-root import, eval retarget không nguyên tử, root caller còn sót,
diagnostic làm lộ secret, portable path bỏ sót Windows/Unicode/symlink boundary, hoặc
partial retirement không rollback được. Controls là exact AST/ID hash, one-way shared
support, atomic eval/topology retarget, direct + clean-clone parity, zero-live-reference
proof và private-value negative assertions. Không có cost, scale, license hay external
state blocker mới.

DOM-F được phân rã như sau:

| Child | Boundary | Case mới | Terminal condition |
| --- | --- | ---: | --- |
| DOM-F0 | inventory, hashes, callers, baseline và challenge | 0 | documentation-only |
| DOM-F1 | committed-whitespace relocation và root retirement | 7 | eval retarget, root absent |
| DOM-F2 | documentation-governance relocation và root retirement | 6 | eval retarget, root absent |
| DOM-F3 | cumulative-phase-review relocation và root retirement | 6 | eval retarget, root absent |
| DOM-F4 | eval-diagnostics shared scenario/support extraction | 0 | root aggregate vẫn 15 |
| DOM-F5 | structured, bounded, fallback, evaluate và timeout diagnostics | 7 | focused 7/7 |
| DOM-F6 | credential redaction và false-positive boundary | 8 | focused tổng 15/15 |
| DOM-F7 | diagnostics aggregate/eval retarget và root retirement | 0 | aggregate 15, focused 15 |
| DOM-F8 | portable lexical, traversal, reserved, character và collision policy | 10 | focused 10/10 |
| DOM-F9 | safe-join containment và vendor Windows checkout | 2 | focused tổng 12/12 |
| DOM-F10 | portable aggregate/eval retarget và root retirement | 0 | aggregate 12, focused 12 |
| DOM-F11 | parent closeout replay acceptance 46 + focused 46 | 0 | documentation-only |

Mỗi implementation leaf bị khóa ở tối đa tám non-generated path, `420` dòng
source-test growth, `120` documentation, zero data và tối đa 10 acceptance case.
F1–F3 relocate exact helper/main AST và retarget eval atomically. F4 đi trước F5–F7;
F5 đi trước F6 và F7 chỉ mở khi focused đủ 15, không còn root-only helper. F8 đi
trước F9; F10 chỉ mở khi focused đủ 12. Mỗi root chỉ được retire trong child ghi rõ
sau zero-live-reference và exact clean-clone proof. F11 độc lập trước DOM-G.

Inventory Capacity Gate đạt `ADMITTED` với source-test/data bằng zero, ceiling `220`
documentation và scope duy nhất inventory này cộng generated manifest/Context Memory.
Chỉ DOM-F1 được mở sau zero-mutation proof, governance/Core gates, bounded Final
Review, content commit, durable handoff và Context refresh; DOM-F2–F11, DOM-G, NAV-X
và P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F0 inventory Final Review

Zero-mutation proof xác nhận năm root và `agent-os-evals.json` byte-identical với
base. Năm baseline độc lập giữ 46/46, exact ID order/hashes và attempt 1/zero retry.
Decomposition khóa shared-support/aggregate ordering, atomic caller retarget, root
retirement và capacity envelope cho từng child; không còn blocker hoặc material
finding chưa kiểm soát.

JSON/diff checks sạch; release tree `8/8`, documentation `6/6`, phase-review `6/6`,
capacity `10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10` và Core
`416/416` đều pass. Exact staged-patch clean clone lặp lại năm root `46/46` và Core
`416/416`. Bounded Final Review verdict: **PASS**. Chỉ DOM-F1 được phép mở sau
content commit, durable DOM-F0 handoff và Context Memory refresh; mọi successor khác
vẫn blocked.

## NAV-DOM-F1 — committed-whitespace relocation/root retirement

DOM-F1 mở trên claim commit `331f1de` từ handoff
`handoff-7a65c1457b2f10ae0790b3a7` sau Context Memory refresh `FRESH`. Root baseline
có 130 dòng, 4.800 byte, SHA-256
`1781ad222261e1f6ad25a34c1a76dec973945d55e68025b787d3140f54867fb5`; output
order bảy case có SHA-256
`9bf1352a40912f8b8a461bb3c73143067730fcf1271645966b49db8ccd417ee5` và đạt
`7/7`, attempt 1, zero automatic retry.

Architecture challenge không có blocker. Fixture kiểm manual CI/release range và
`check-committed-whitespace.py`, vì vậy owner hiện hữu `lifecycle` phù hợp hơn việc
tạo domain governance tổng hợp dễ trở thành misc bucket. Product, UX, API, CLI,
checker và workflow behavior là non-goal. Material risk là nested path resolve sai,
function AST hoặc case order drift, eval/topology retarget không nguyên tử, root
caller còn sống và root cardinality không giảm. Controls là exact AST hash của
`run`, `git`, `commit`, `check`, `main`, output-order hash, atomic eval/topology
retarget, zero-live-reference proof và clean-clone replay.

Capacity Gate đạt `ADMITTED` trước source mutation với sáu non-generated path,
ceiling `420` source-test, `120` documentation, zero data, tối đa bảy case và tools
root baseline `50`. Watchdog dùng timeout `120` giây, heartbeat `5` giây,
process-tree kill và zero automatic retry. DOM-F2 cùng mọi successor vẫn blocked đến
focused/eval parity `7/7`, exact AST/order/topology/zero-reference proof, root
cardinality `50→49`, governance/Core gates, bounded Final Review, durable handoff và
Context refresh. Cumulative Phase Review Gate chưa đến trigger `P3c`.

### NAV-DOM-F1 bounded Final Review

Self-review xác nhận thay đổi chỉ relocate fixture vào owner `lifecycle`, retarget
topology/eval và retire root; không đổi product, UX, API, CLI, checker, workflow hay
case behavior, không thêm duplicate owner và không mở successor. Năm function AST
`run`, `git`, `commit`, `check`, `main` giữ exact baseline hash; bảy case giữ exact
order hash `9bf1352a40912f8b8a461bb3c73143067730fcf1271645966b49db8ccd417ee5`.
Eval row và topology cùng trỏ đến nested path, root caller bằng zero và direct tools
cardinality giảm đúng `50→49`.

Focused đạt `7/7`, canonical eval row `1/1`; Ruff, Pyright và compile sạch. Shared
`8/8`, release tree `8/8`, documentation `6/6`, phase-review `6/6`, capacity
`10/10`, growth `12/12`, portable paths `12/12`, provenance `10/10`, root-cardinality
`12/12` và Core `416/416` đều pass, attempt 1 và zero automatic retry cho các shard
JSON-native. Final Capacity Gate giữ `ADMITTED` tại `137/420` source-test,
`49/120` documentation, zero data, tối đa bảy case, không có offending path; generated
manifest tách riêng. Exact staged-patch clean clone lặp lại focused `7/7`, shared
`8/8`, root-cardinality `12/12`, Core `416/416`, exact AST/order/eval/topology và
zero-live-root-reference proof. Bounded Final Review verdict: **PASS**. Chỉ DOM-F2
được phép mở sau content commit, durable DOM-F1 handoff và Context Memory refresh;
mọi successor khác vẫn blocked.

## NAV-DOM-F11 — governance, diagnostics và portable parent closeout

DOM-F11 mở trên claim commit `9c726c0` từ handoff
`handoff-ac65c007669af872bc79bdcc` sau Context Memory refresh `FRESH`. Đây là
documentation-only parent closeout: source, eval, topology, runtime behavior và năm
retired root đều freeze. Scope non-generated duy nhất là inventory này, cộng generated
manifest/Context Memory. Genesis missing cùng đúng 23 historical evidence reference
tiếp tục là legacy warning không chặn.

Architecture challenge không có blocker. Material risk là dùng lại một invocation làm
bằng chứng cho canonical và focused, đếm aggregate diagnostics/portable thay cho shard
owner, hoặc để verification sinh drift. Control là 12 supervisor độc lập, timeout
`120` giây, heartbeat `5` giây, process-tree kill, attempt 1, zero automatic retry và
đối chiếu byte với base `bd11fbf`. Product, UX, API, CLI và behavior là non-goal bất
biến. Capacity Gate đạt `ADMITTED` trước replay với zero source-test/data, ceiling
`120` documentation và tools-root cardinality `45`.

Canonical replay gồm committed whitespace `7/7`, documentation governance `6/6`,
phase review `6/6`, diagnostics aggregate `15/15` và portable aggregate `12/12`, tổng
`46/46`. Focused replay dùng invocation mới cho whitespace `7/7`, documentation
governance `6/6`, phase review `6/6`, structured diagnostics `7/7`, sensitive
diagnostics `8/8`, portable lexical `10/10` và filesystem checkout `2/2`, tổng
`46/46`. Cả 12 invocation không timeout, không pending case, stream đóng sạch và
không retry.

### NAV-DOM-F11 Final Review

Zero-mutation proof xác nhận chín test owner, năm topology và eval registry — tổng 15
artifact — byte-identical với base. Năm retired root vẫn absent, executable scan không
có live reference quay lại root, eval/topology đều one-hop tới nested owner và direct
tools-root cardinality giữ `45`. SHA-256 canonical lần lượt là
`3924a82a`, `879adbea`, `24157d49`, `2dcb4aee`, `f7eda8c1`; topology lifecycle,
documentation, phase, diagnostics, portable và eval lần lượt giữ `a84ca4f3`,
`261ca1a1`, `75d7da61`, `14eb8600`, `8afd3e08`, `8a4cf929`.

Shared và release tree đạt `8/8`; documentation và phase-review `6/6`; capacity
`10/10`; growth, portable paths và root-cardinality `12/12`; provenance `10/10`; Core
`425/425`. JSON/diff checks sạch; Ruff/Pyright/compile không có target source vì
transaction documentation-only. Final Capacity Gate giữ source-test `0/0`,
documentation trong ceiling `120`, zero data và không có offending path.

Exact staged-patch clean clone lặp lại canonical `46/46`, focused `46/46`, toàn bộ
governance gate, Core `425/425`, zero-mutation/zero-live-root proof và cardinality
`45`. Bounded Final Review verdict: **PASS**. DOM-F0–DOM-F11 hoàn tất, không còn
blocker hoặc material finding trong boundary governance/eval diagnostics/portable.
DOM-F đóng; chỉ DOM-G inventory được phép mở sau content commit, durable DOM-F11
handoff và Context Memory refresh. NAV-X và P2a2b vẫn blocked; Cumulative Phase
Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G0 — capacity admission, growth và task-ledger inventory

DOM-G0 mở trên claim commit `c3b7e7c` từ handoff
`handoff-73e7239da261c1dbbf3d60d8` sau Context Memory refresh `FRESH`. Transaction
này documentation-only: bốn root, `preflight.py`, `agent_os_capacity.py`, eval,
topology, Core contracts và runtime behavior freeze. Genesis missing cùng đúng 23
historical evidence reference tiếp tục là legacy warning không chặn.

Inventory hiện hành khóa bốn root, tổng `712` dòng, `25.470` byte và `36` case:

| Root | Dòng | Byte | Case | SHA-256 root | SHA-256 ID order | Caller sống |
| --- | ---: | ---: | ---: | --- | --- | --- |
| `test-preflight-capacity-admission.py` | 151 | 5.339 | 6 | `3517061e` | `a1357424` | none found |
| `test-task-capacity-contract.py` | 213 | 7.169 | 10 | `d3ac1775` | `0673a1e1` | eval |
| `test-task-growth-ratchet.py` | 269 | 9.509 | 12 | `7af55e20` | `8fcd30a8` | eval + topology |
| `test-task-ledger-v2-contract.py` | 79 | 3.453 | 8 | `62a26e64` | `e7e820a4` | none found |

Bốn supervisor độc lập đạt `6+10+12+8=36/36`; tuple root/case giữ aggregate-order
SHA-256 `2cadd93d02576862b15d864bb2d2d082e093b6362968732f844000f5779b597f`.
Mọi invocation dùng timeout `120` giây, heartbeat `5` giây, attempt 1, zero automatic
retry, không pending case và stream đóng sạch. Hai root không caller không được suy là
dead code: preflight chứng minh primitive admission được gắn đúng CLI; ledger chứng
minh ba Core schema v2 và explicit-history boundary.

### NAV-DOM-G architecture challenge và decomposition

Challenge verdict: **PASS_AFTER_DECOMPOSITION**, chưa cấp quyền implementation.
Preflight patch `PROJECT_ROOT`/`sys.argv` và import root module; capacity contract đọc
authority theo `PROJECT_ROOT`; growth dùng Git fixture, CLI subprocess và
`agent_os_capacity`/root-cardinality identity; ledger resolve Core contracts theo vị
trí file. Nested relocation phải bootstrap tools root rõ ràng, giữ exact case/order,
module identity, reason precedence, offending paths, CLI exit/JSON và clean-clone
parity. Product, UX, API, CLI và runtime behavior là non-goal bất biến.

Material risk là retire hai no-caller root mà không có durable owner, tạo topology
trùng cho `agent_os_capacity.py`, tách growth làm đổi fixture restore hoặc đếm lại 12
case, và tự-authorize direct tools-root path qua chính worktree. Controls là owner một
chiều, atomic eval/topology retarget, exact file/function/ID hash, focused-versus-
aggregate parity, Git-base root-cardinality proof và zero-live-reference scan.

| Child | Boundary | Case mới | Terminal condition |
| --- | --- | ---: | --- |
| DOM-G0 | inventory, hashes, callers, baseline và challenge | 0 | documentation-only |
| DOM-G1 | task-ledger v2 contract vào Context Memory owner | 8 | focused `8/8`, root absent |
| DOM-G2 | preflight capacity admission owner | 6 | focused `6/6`, root absent |
| DOM-G3 | task-capacity governance owner và eval retarget | 10 | focused `10/10`, root absent |
| DOM-G4 | growth fixture/support extraction | 0 | root aggregate vẫn `12/12` |
| DOM-G5 | growth/path/budget/byte contracts | 9 | focused `9/9` |
| DOM-G6 | tools-root cardinality integration | 3 | focused tổng `12/12` |
| DOM-G7 | growth aggregate/eval/topology retarget và root retirement | 0 | aggregate/focused `12/12` |
| DOM-G8 | parent closeout replay acceptance `36` + focused `36` | 0 | documentation-only |

Mỗi implementation leaf bị khóa tối đa tám non-generated path, `420` dòng
source-test growth, `120` documentation, zero data và tối đa 10 executable case. G1
và G2 phải chứng minh parity trước retirement dù caller scan bằng zero. G3 thiết lập
một owner capacity duy nhất, không để `agent_os_capacity.py` có topology cạnh tranh.
G4 đi trước G5–G7; G7 chỉ retire root sau focused đủ 12 và zero-live-reference. G8 là
parent closeout độc lập trước NAV-X.

Inventory Capacity Gate đạt `ADMITTED` với zero source-test/data, ceiling `220`
documentation và scope duy nhất inventory này cộng generated manifest/Context Memory.
Zero-mutation proof giữ bốn root, hai implementation owner, eval và tooling topology
byte-identical với base `e28e25f`; direct tools-root cardinality giữ `45`.

### NAV-DOM-G0 inventory Final Review

Local và exact staged-patch clean clone cùng lặp lại bốn root `36/36`, exact root/ID
hash và aggregate order. Shared/release tree `8/8`, documentation/phase-review `6/6`,
capacity `10/10`, growth/portable/root-cardinality `12/12`, provenance `10/10` và Core
`425/425` đều pass. Final Capacity Gate giữ source-test `0/0`, documentation trong
ceiling `220`, zero data và không có offending path. Bounded Final Review verdict:
**PASS_AFTER_DECOMPOSITION**; không còn blocker hoặc material finding chưa kiểm soát.
Chỉ DOM-G1 được phép mở sau content commit, durable G0 handoff và Context Memory
refresh; G2–G8, NAV-X và P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến
trigger `P3c`.

## NAV-DOM-G1 — task-ledger v2 contract relocation

DOM-G1 mở trên claim commit `2634dd3` từ handoff
`handoff-f7b1805d7b973cab5e639fbf` sau Context Memory refresh `FRESH`. Root baseline
có 79 dòng, 3.453 byte, mode `100644`, SHA-256 `62a26e64`; 10 function giữ aggregate
AST SHA-256 `01610448288d8cc4281787c175ff1b30462f4325e8e8142fe79232b1d18f66ae`
và tám case giữ order SHA-256
`e7e820a46576de6689baeb8b0f56f453dd6124c0fc93cf6b0400cf7359c6218b`.

Architecture challenge không có blocker. Root không có executable caller nhưng không
phải dead code: nó xác nhận ba Core schema task-ledger v2, active facade, explicit
history, hash/bounds, terminal status và project-linked rollover. Durable owner hiện
hành là entry `task-ledger` trong `module-topology.json`; vì vậy relocation chỉ thêm
một `contract_shard`, không tạo topology hoặc public facade cạnh tranh. Product, UX,
API, CLI, Core schema và runtime behavior là non-goal bất biến.

Implementation chuyển fixture tới
`context_memory/test_task_ledger_v2_contract.py`, đổi duy nhất root resolution thành
`TOOLS_ROOT.parent`, format cơ học và retire root cũ. Toàn bộ function AST cùng case
order giữ exact baseline; focused đạt `8/8`, Context Memory ledger và transition
regression cùng đạt `10/10`. Mọi shard chạy attempt 1, zero automatic retry, không
timeout, không pending case và stream đóng sạch.

### NAV-DOM-G1 bounded Final Review

Module topology có đúng một `contract_shard` dưới owner `task-ledger`; nested path là
live route duy nhất, root cũ absent và executable scan không còn reference cũ. Mode
giữ `100644`; Ruff, format, Pyright, compile, JSON và diff checks sạch. Shared/release
tree `8/8`, documentation/phase-review `6/6`, capacity `10/10`, growth/portable/
root-cardinality `12/12`, provenance `10/10` và Core `425/425` đều pass.

Final Capacity Gate đạt `ADMITTED` với source-test trong ceiling `420`, documentation
trong ceiling `120`, zero data, không offending path và tools-root cardinality
`45→44`. Exact staged-patch clean clone lặp lại focused `8/8`, ledger/transition
`10/10 + 10/10`, exact AST/order/topology/mode, zero-live-root, governance gates và
Core `425/425`. Bounded Final Review verdict: **PASS**. Chỉ DOM-G2 được phép mở sau
content commit, durable G1 handoff và Context Memory refresh; G3–G8, NAV-X và P2a2b
vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G3 — task-capacity governance owner và canonical eval retarget

DOM-G3 mở trên claim commit `302dd45` từ handoff
`handoff-7bc39b3a39f71b64ab7e3dc0` sau Context Memory refresh `FRESH`. Root baseline có
213 dòng, 7.169 byte, mode `100755`, SHA-256
`d3ac17757215955fa5708a2d4a9acf6b52756d112a999bb1fcba0f4315642434`.
Ba function `read`, `contains_all`, `main` giữ AST SHA-256 lần lượt
`d84bf4ff8f0b5de98cca7d7e557f428e26aa65115ec499aabdf752d2ae858d22`,
`fe6a79c8812cf77349abacc3d504123177773334e3028650780f02ffb5ca91c0` và
`94e1905b2ebc8f5c80afc87fab0abfe8d28fdb68010a6467130202c0040f83f7`;
10 case giữ order SHA-256
`0673a1e19a1a3c10d00f2ba935ce3b42c2a73b411af88f8791344cf74c27d713`.

Architecture challenge không có blocker nhưng xác định self-reference trong case
`aggregate-registers-capacity-fixture` là material coupling: shard kiểm chính path
canonical trong eval registry. Vì vậy relocation phải đổi đúng một literal path trong
`main()` đồng thời với eval retarget; không được tuyên bố toàn bộ `main` AST giữ
byte-identical. Control là giữ exact `read`/`contains_all`, normalize duy nhất literal
nested về root baseline để `main` quay lại đúng SHA cũ, giữ case order và yêu cầu đúng
một eval entry cùng đúng một owner `task-capacity-admission`.

Implementation chuyển fixture tới
`tooling_topology/test_task_capacity_contract.py`, bootstrap nested tools root rõ ràng,
thêm một `governance_shard`, đổi self-reference và canonical eval atomically rồi retire
root. `agent_os_capacity.py`, governance authority, boot/reviewer projection, numeric
threshold, public facade, product, UX, API, CLI và runtime behavior đều không đổi.
Final parity review phát hiện move ban đầu làm mode `100755→100644`; finding material
này đã được remediation về `100755` trước checkpoint.

### NAV-DOM-G3 bounded Final Review

Focused và canonical task-capacity đạt `10/10`; preflight regression `6/6`, growth/
root-cardinality regression `12/12`, attempt 1, zero automatic retry, không timeout,
không pending case và stream đóng sạch. Exact proof giữ `read`/`contains_all`, normalized
`main`, 10-case order, một owner, một governance shard, một canonical eval, mode
`100755`, root cũ absent và zero live reference. Ruff, format, Pyright, compile, JSON,
diff, governance gates và Core đều sạch.

Final Capacity Gate đạt `ADMITTED` trong ceiling source-test `420`, documentation
`120`, zero data, không offending path và tools-root cardinality `43→42`. Exact
staged-patch clean clone lặp lại focused/canonical `10/10`, preflight `6/6`, growth
`12/12`, exact normalized-AST/order/topology/eval/mode, governance gates và Core
`425/425`. Bounded Final Review verdict: **PASS_AFTER_REMEDIATION**. Chỉ DOM-G4 được
phép mở sau content commit, durable G3 handoff và Context Memory refresh; G5–G8,
NAV-X và P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G4 — growth fixture/support extraction

DOM-G4 mở trên claim commit `3dadbf9` từ handoff
`handoff-d5b8c3c730178722d169cea6` sau Context Memory `FRESH`. Transaction chỉ tách
support/fixture, không di chuyển executable case và không đổi canonical eval. Root
baseline có 269 dòng, 9.509 byte, mode `100755`, SHA-256
`7af55e20720db1139dd40517f7a2a2c7303433c88cb8483fde2b6a6bbeda81f4`; 12 ID giữ
order SHA-256 `8fcd30a890a8d9720ed5b817706c66c1795d3e4eb03880c21ebfc0d2aada9571`.
Hai helper `git` và `write` giữ AST SHA-256 lần lượt
`772a7d3a713126fb291952b6c60080de77a5b7d97e36cfeb0ed6aede6558f5fa` và
`c82b563e4681350178adece8486e5dcb1f38edb16dec7fa2760eed8c9a835ae3`.

Architecture challenge xác định material risk nằm ở Git fixture lifecycle: thay thứ
tự init/config/restore/commit, thay closure capture `baseline`, hoặc làm support import
ngược aggregate/`agent_os_capacity.py` có thể đổi base-bound behavior dù 12 ID không
đổi. Control là chuyển nguyên helper AST, gom đúng setup/baseline/restore/envelope vào
`tooling_topology/task_growth_support.py`, giữ `main()` và toàn bộ 12 lời gọi `check`
ở root, import một chiều aggregate → support, không đổi `TOOL`, CLI probe, output/exit,
eval hay capacity implementation. DOM-G5 và DOM-G6 vẫn chưa được mở.

Implementation tạo `build_growth_fixture()` trả về đúng `baseline`, `envelope` và
closure `restore`, đồng thời topology khai báo duy nhất `growth_support` dưới owner
`task-capacity-admission`. Root giảm còn 198 dòng, support có 88 dòng; support SHA-256
`c569cd3ef910bfbded719d439978c972001bb94e47a721ddd2ac16a4b07f0c36`.
Exact proof giữ nguyên AST của `git`, `write` và cả 12 lời gọi case, giữ exact ID order,
mode root `100755`, một eval entry, một topology owner và zero reverse import từ
support về aggregate hoặc capacity implementation.

### NAV-DOM-G4 bounded Final Review

Local supervisors đạt growth `12/12`, capacity `10/10`, preflight `6/6`, shared và
release-tree `8/8 + 8/8`, documentation và phase review `6/6 + 6/6`, portable `12/12`
và provenance `10/10`; tất cả attempt 1, zero automatic retry, không timeout hoặc
pending case. Ruff, Pyright, compile và JSON đều sạch. Capacity Gate ban đầu đạt
`ADMITTED` với source-test `89/420`, zero data, không offending path và direct
`_tools` cardinality giữ `42→42`. Exact staged-patch clean clone lặp lại toàn bộ count,
AST/order/topology/eval/mode và capacity proof; Core đạt
`426/426`. Bounded Final Review verdict: **PASS**. Chỉ DOM-G5 được phép mở sau content
commit, durable G4 handoff và Context Memory refresh; DOM-G6–G8, NAV-X và P2a2b vẫn
blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G5 — growth/path/budget/byte focused contract

DOM-G5 mở trên claim commit `3ffb755` từ handoff
`handoff-c46d9826945b81db837ff02c` sau Context Memory `FRESH`. Boundary chỉ tách chín
case đầu từ `clean-baseline-is-admitted` đến `byte-bound-is-enforced`; ba case
tools-root cardinality cuối vẫn ở canonical root và DOM-G6 chưa mở. Baseline root có
198 dòng, 6.764 byte, mode `100755`; chín ID growth giữ order SHA-256
`99221fada7779570f9a2dade2c4f5ba0ed94c2cdf55c275043542f59d080d7fd`, ba ID root
giữ `084267a7913bc111f45fde4b081380b3705bc900471a5b350ee00d71e0c7a493`, aggregate
giữ `8fcd30a890a8d9720ed5b817706c66c1795d3e4eb03880c21ebfc0d2aada9571`.

Architecture challenge xác định hai coupling material: nested shard phải resolve CLI
`agent_os_capacity.py` từ tools root thay vì sibling directory, và aggregate chạy hai
Git fixture độc lập nhưng vẫn phải giữ exact result order/output. Control là
`TOOLS_ROOT = Path(__file__).resolve().parents[1]`, một nguồn
`evaluate_growth_contract()` trả chín result, root nối chín result đó trước ba case
còn lại, exact check-call AST, exact ID order, một owner và zero reverse import.
Capacity implementation, shared fixture, eval path, product, UX, API và CLI đều không
đổi.

Implementation tạo `tooling_topology/test_task_growth_contract.py`, thêm duy nhất
`growth_contract_shard` dưới owner `task-capacity-admission`, và giữ
`focused_shard` trỏ canonical root. Exact proof xác nhận cả chín moved check AST và ba
root check AST bằng baseline, `TOOL` resolve đúng `.agents/_tools/agent_os_capacity.py`,
root mode `100755`, shard mode `100644`, không import ngược và đúng một owner.

### NAV-DOM-G5 bounded Final Review

Focused đạt `9/9`, aggregate đạt `12/12`; capacity `10/10`, preflight `6/6`, shared
và release-tree `8/8 + 8/8`, documentation và phase review `6/6 + 6/6`, portable
`12/12`, provenance `10/10`. Tất cả supervisor attempt 1, zero automatic retry, không
timeout hoặc pending case; Ruff, Pyright, compile và JSON đều sạch. Capacity Gate ban
đầu đạt `ADMITTED` với source-test `140/420`, zero data, không offending path và
direct `_tools` cardinality giữ `42→42`. Exact staged-patch clean clone lặp lại focused
`9/9`, aggregate `12/12`, toàn bộ regression, AST/order/topology/eval/mode và capacity
proof; Core đạt `427/427`. Bounded Final Review verdict: **PASS**. Chỉ DOM-G6 được
phép mở sau content commit, durable G5 handoff và Context Memory refresh; DOM-G7–G8,
NAV-X và P2a2b vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G6 — tools-root cardinality integration focused contract

DOM-G6 mở trên claim commit `6374c18` từ handoff
`handoff-cee4dcc3d06d64216405810f` sau Context Memory `FRESH`. Boundary chỉ tách ba
case tools-root cuối; growth shard chín case, canonical root, eval và capacity
implementation vẫn giữ nguyên authority. Root baseline có 105 dòng, 3.463 byte, mode
`100755`; ba ID giữ order SHA-256
`084267a7913bc111f45fde4b081380b3705bc900471a5b350ee00d71e0c7a493`, aggregate
9+3 giữ `8fcd30a890a8d9720ed5b817706c66c1795d3e4eb03880c21ebfc0d2aada9571`.

Architecture challenge xác định material risk là làm đổi Git-base exception behavior,
reason precedence hoặc aggregate order khi ba case chạy trong fixture riêng. Control
là chuyển nguyên ba check-call AST vào
`evaluate_tools_root_cardinality_integration()`, dùng chung
`build_growth_fixture()`, compose root theo thứ tự growth 9 rồi root-cardinality 3,
giữ exact output/exit, một owner và zero reverse import. Primitive
`root_cardinality.py`, `agent_os_capacity.py`, topology exception contract, eval path,
product, UX, API và CLI đều không đổi; DOM-G7 chưa mở.

Implementation tạo
`tooling_topology/test_tools_root_cardinality_integration.py`, thêm duy nhất
`root_cardinality_integration_shard` dưới owner `task-capacity-admission`, và giữ
`focused_shard` tại root. Exact proof xác nhận cả ba moved check AST bằng baseline,
focused order bất biến, root không còn assertion ẩn, imports đủ hai evaluator, root
mode `100755`, shard mode `100644`, một owner và zero reverse import.

### NAV-DOM-G6 bounded Final Review

Focused root-cardinality đạt `3/3`, growth đạt `9/9`, aggregate đạt `12/12`; capacity
`10/10`, preflight `6/6`, shared/release-tree `8/8 + 8/8`, documentation/phase review
`6/6 + 6/6`, portable `12/12`, provenance `10/10`. Tất cả supervisor attempt 1,
zero automatic retry, không timeout; Ruff, Pyright, compile và JSON sạch. Capacity
Gate ban đầu đạt `ADMITTED` với source-test `116/420`, zero data, không offending path
và direct `_tools` cardinality giữ `42→42`. Exact staged-patch clean clone lặp lại
focused `3/3 + 9/9`, aggregate `12/12`, toàn bộ regression,
AST/order/topology/eval/mode và capacity proof; Core đạt `428/428`. Bounded Final
Review verdict: **PASS**. Chỉ DOM-G7 được phép mở sau content commit, durable G6
handoff và Context Memory refresh; DOM-G8, NAV-X và P2a2b vẫn blocked. Cumulative
Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G7 — canonical growth aggregate relocation và root retirement

DOM-G7 mở trên claim commit `c132bf9` từ handoff
`handoff-4f10e848c9b7cbb8374ac257` sau Context Memory `FRESH`. Root aggregate baseline
có 32 dòng, 880 byte, mode `100755`, SHA-256
`99572e4c6d0d07c756c4a47fceae8569c4d9e40c85905b0156632964ad6c92c6`; `main` AST
SHA-256 `1c55aabc994102b38be82f009dba6cb26839d98a903d68d1c6abd9f1f8936086`.
Một canonical eval, một topology `focused_shard` và governance case
`aggregate-registers-capacity-fixture` là ba live caller phải retarget atomically.

Architecture challenge xác định material coupling nằm ở governance self-check: chỉ
đổi eval/topology vẫn làm capacity `10/10` fail. Control là relocate aggregate tới
`tooling_topology/test_task_growth_ratchet.py`, bootstrap tools root rõ ràng, đổi đúng
ba live reference, giữ exact aggregate `main`, normalized governance `main`, mode
`100755`, một eval/owner/focused shard, rồi retire root. Hai focused shard, support,
capacity implementation, product, UX, API và CLI đều không đổi; DOM-G8 chưa mở.

Implementation retarget canonical eval, topology `focused_shard` và đúng một literal
trong `test_task_capacity_contract.py`. Exact proof giữ aggregate `main` AST; sau khi
normalize nested literal về root baseline, governance `main` giữ AST SHA-256
`c4fdfe53ab5b7aaa6eb5ff2fc1c6e5c1da9297fd50c14eb75ebfe563a0c61d2d`. Root cũ
absent, zero old live reference ngoài durable history/manifest projection, nested mode
`100755`, một canonical eval và một owner.

### NAV-DOM-G7 bounded Final Review

Focused đạt `3/3 + 9/9`, aggregate và canonical eval đạt `12/12`, capacity `10/10`,
preflight `6/6`, shared/release-tree `8/8 + 8/8`, documentation/phase review
`6/6 + 6/6`, portable `12/12`, provenance `10/10`. Tất cả supervisor attempt 1,
zero automatic retry, không timeout; Ruff, Pyright, compile và JSON sạch. Capacity
Gate ban đầu đạt `ADMITTED` với source-test `37/420`, zero data, không offending path
và direct `_tools` cardinality giảm `42→41`. Exact staged-patch clean clone lặp lại
focused `3/3 + 9/9`, canonical aggregate `12/12`, toàn bộ regression, exact/normalized
AST, zero-live-reference, topology/eval/mode và capacity proof; Core đạt `428/428`.
Bounded Final Review verdict: **PASS**. Chỉ DOM-G8 parent closeout được phép mở sau
content commit, durable G7 handoff và Context Memory refresh; NAV-X và P2a2b vẫn
blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-DOM-G8 — capacity/growth parent closeout replay acceptance

DOM-G8 mở trên claim commit `f9a82d1` từ handoff
`handoff-2a77907c42f698803535dbc5` sau Context Memory `FRESH`. Transaction
documentation-only, không source/eval/topology mutation. Parent aggregate được định
nghĩa đúng một lần là preflight `6` + capacity `10` + canonical growth `12` + ledger
v2 `8` = `36`; focused acceptance là preflight `6` + capacity `10` + growth `9` +
root-cardinality `3` + ledger v2 `8` = `36`.

Durable owner baseline khóa SHA-256: preflight
`6aa2770eca0ac251d2339fe924ff5a8c197a23ddb97a9158518e92196112241d`, capacity
`f4fccb0307e769fd5306b56710bad7e3b97c94ffa1f46550d0bcd7fe4a9ea0be`, growth 9
`a83a9e40c65004be4cb4f018f941230e0b87e3e193f0cc411e30b8391bf165d4`, root 3
`d54c656779a1af931dc8866d7c1f6ef94c2659c488f1c4733d4103c6e96c56d9`, aggregate 12
`04698191dd781f88bc3e2d722b821476922b521cfdbc9ef29aaf4ac0a98914de` và ledger 8
`9cb6b22a0d8da3295f0513426242dfb6b7fa01ab5114d86768f7228e7822965b`.
Tooling topology giữ SHA-256
`3febcbc8c7523cf362a847132745c304768da5d79864674aa8a3feb6da51a25f`; eval registry
giữ `94094d6601e47867807f968cdc11f0d349488afe4b8dd148379d0ccb6308bd00`.

Architecture challenge xác định rủi ro closeout là double-count cùng case như hai bằng
chứng độc lập, hoặc dùng parent documentation để tự-authorize NAV-X. Control là chạy
sáu owner duy nhất một lần rồi tính hai acceptance view từ count thật; byte-lock toàn
bộ source/topology/eval, xác minh retired root absent và giữ NAV-X/P2a2b ngoài scope.
Không có product, UX, API, CLI hoặc runtime behavior mutation.

### NAV-DOM-G8 parent Final Review

Supervisor replay đạt aggregate `36/36` và focused `36/36`: preflight `6/6`, capacity
`10/10`, growth `9/9`, root-cardinality `3/3`, canonical aggregate `12/12`, ledger v2
`8/8`; tất cả attempt 1, zero automatic retry, không timeout hoặc pending case.
Shared/release-tree `8/8 + 8/8`, documentation/phase review `6/6 + 6/6`, portable
`12/12` và provenance `10/10` cũng pass. Zero-mutation, Capacity Gate, exact staged-
patch clean clone và hash proof xác nhận source/topology/eval byte-identical. Capacity
đạt `ADMITTED` với source-test `0/0`, documentation trong ceiling `120`, zero data;
direct `_tools` cardinality giữ `41→41`; Core đạt `428/428`. Parent Final Review
verdict: **PASS**. Tại checkpoint G8, closeout không tự cấp authority cho NAV-X;
terminal handoff và Context Memory refresh vẫn bắt buộc. Hai bước đó đã hoàn tất tại
`c7fe7c1` và `5ebbc6c`. Cumulative Phase Review Gate chưa đến trigger `P3c`.

## NAV-X readiness reconciliation

Reconciliation docs-only trên refreshed base `5ebbc6c` đối chiếu current Git với ba
terminal receipt thay vì tin boot projection cũ:

| Migration parent | Terminal evidence | Kết quả đã verify |
| --- | --- | --- |
| NAV-CM | `handoff-da97947a191c6b5618e56d65`; handoff `9219ab3`; refresh `6b637c7` | B7 đóng parent; root `96` |
| NAV-CP | `handoff-976d361777aaf9191a237af6`; content `f212759`; handoff `f2228af`; refresh `7352b7a` | F7 đóng parent; root `70` |
| NAV-DOM | `handoff-90c01f526477f4553e07eab5`; content `97b64dd`; handoff `c7fe7c1`; refresh `5ebbc6c` | G8 đóng parent; root `41` |

Capacity Gate là **ADMITTED**: một outcome authority-reconciliation, đúng ba path
documentation non-generated và một manifest generated, `0` dòng source/test, budget
`120` dòng documentation, không executable case; verification dùng hard timeout
`120s`, heartbeat `5s`, process-tree kill và zero automatic retry.

Architecture challenge không có blocker. Material risk là projection cũ có thể chặn
vĩnh viễn một dependency đã thỏa hoặc reconciliation tự mở rộng thành quyền source
mutation. Control là khóa đủ ba terminal receipt/commit chain, không sửa roadmap,
source, topology, eval hay historical receipt, và chỉ chuyển NAV-X sang
**inventory eligible**. P2a2b vẫn frozen đến NAV-X terminal handoff; P3c vẫn là
Cumulative Phase Review trigger. Exact next là NAV-X inventory/decomposition hữu hạn;
mọi implementation leaf cần claim, Capacity Gate, Final Review và handoff riêng.

Final Review: **PASS**. Exact scope, terminal commit ancestry, ba receipt identity và
direct-root cardinality `41` đều khớp current Git; không có authority duplication,
implementation claim hoặc roadmap mutation. Supervisor attempt 1/zero retry đạt
documentation `6/6`, phase review `6/6`, portable paths `12/12`, provenance `10/10`
và Core `428/428`; không còn blocker hoặc material finding trong scope.

## NAV-X inventory và bounded decomposition

Inventory read-only trên claim base `ccc3b5c` xác nhận authority trong bloat plan
khóa ceiling tối đa `40` direct `_tools` file trước P2a2b, trong khi current tree có
đúng `41`; root-set SHA-256 là
`599b0d2cecb56308f5c2408e64d232382a3d3dccf0d849fd620198e8262d5c5d`.
Residual duy nhất phù hợp cả ownership và ceiling là Context Memory topology 69 dòng
`_tools/module-topology.json`: 12 domain khác trong root index đã dùng nested
`<domain>/topology.json`. Topology này có SHA-256
`f3de3033e489775e5b42fd2a95ff7c26b9e1fc991b009bc6c2969f2d3be6c498`; index có
SHA-256 `f519d7c14407ebe15d936e3c0de43e49d9cef5d8e56f7bada1b35eb12a1941c0`.

Index hiện có `13` domain. Recursive existence audit qua index và từng domain
topology duyệt `575` path reference, `202` path duy nhất và không có path thiếu.
Current literal caller/disposition của root topology được khóa như sau; task-ledger
segment, terminal handoff và manifest history chỉ là evidence bất biến, không rewrite:

| Current caller | Vai trò | Disposition |
| --- | --- | --- |
| `_tools/module-topology-index.json` | one-hop route của `context-memory` | NAV-X2 đổi sang `_tools/context_memory/topology.json` |
| `_tools/context_memory/test_task_ledger.py` | đọc topology để khóa facade một chiều | NAV-X2 retarget path, giữ `10/10` |
| `_tools/context_memory/test_task_ledger_v2_migration.py` | đọc topology và chứa debt `cli-schema-topology` | NAV-X1 sửa selector semantic; NAV-X2 chỉ retarget path |
| `_tools/continuity_portability_restore/test_target_analysis.py` | khóa root-index routing | NAV-X2 đổi expected path, giữ `8/8` |
| capability-lifecycle, lifecycle và transaction shared tests | đọc generic root index | không mutation; regression consumer |
| release manifest | release inventory generated | rebuild sau mỗi content transaction |

Eval registry có `62` case nhưng zero case gọi trực tiếp migration shard. Baseline
local và clean clone đều tái lập đúng `9/10`: chỉ `cli-schema-topology` fail; chín
case migration/rollback/privacy/capacity khác pass. Nguyên nhân là assertion lịch sử
vừa dùng `all(item.get("migration_shard", "")...)` khi topology chỉ có facade entry,
vừa giữ suffix root cũ `v2-migration.py`; sau extraction, ba owner không tham gia
migration được thêm hợp lệ và canonical nested shard đã đổi sang underscore. Thêm
`migration_shard` giả cho owner không liên quan sẽ tạo coupling sai. Correct contract
là yêu cầu tập declaration bằng đúng canonical
`_tools/context_memory/test_task_ledger_v2_migration.py`. Task-ledger baseline `10/10`, target-analysis
`8/8` và portable paths `12/12` pass. Context aggregate attempt 1 đã đóng process
nhưng orchestration stream tách trước terminal result; không retry và không dùng run
đó làm PASS evidence.

### NAV-X architecture challenge

Không có product, UX, API hoặc CLI change. Blocker kiến trúc là eval registry hiện
không chạy contract đang fail; NAV-X1 sở hữu correction và activation trước placement.
Material risk của NAV-X2 là partial move làm index/test hoặc clean clone trỏ path cũ;
control là exact caller inventory, byte-identical topology move, recursive existence
audit, focused/local plus clean-clone proof và root-set decrement đúng một. Operational
cost của full 62-case eval không vừa bounded leaf; control là temporary one-case eval
projection từ canonical entry cùng direct 10-case driver, còn full eval thuộc release
gate. Historical receipt giữ immutable. Black-swan Windows/case path được khóa bởi
portable-path suite và canonical lowercase nested path.

Alternative gộp correction, eval activation, move và terminal closeout bị bác vì
trộn test semantic với placement/cardinality. Chỉ move file bị bác vì giữ `9/10` và
eval gap; thêm `migration_shard` vào mọi topology entry bị bác vì khai báo dependency
không có thật; giữ compatibility copy ở root bị bác vì không đạt ceiling `40`.

### NAV-X execution graph

| Node | Outcome duy nhất | Exact non-generated scope và capacity | Acceptance |
| --- | --- | --- | --- |
| NAV-X1 | sửa migration topology selector và activate canonical eval | migration shard, eval registry, inventory doc; manifest generated riêng; tối đa `80` source/test + `120` docs, `10` case, root giữ `41` | exact canonical underscore path, focused `10/10`, temporary canonical eval projection `1/1`, registry/JSON và clean clone |
| NAV-X2 | canonical nested topology placement, root `41→40` | old/new topology, root index, task-ledger shard, migration shard, target-analysis shard, inventory doc; manifest generated riêng; tối đa `220` source/test/config + `120` docs, zero new case | topology bytes giữ nguyên, focused `10/10 + 10/10 + 8/8`, `13` domain/zero missing path, portable/clean clone và exact root set |
| NAV-X3 | terminal integration closeout | inventory doc; manifest generated riêng; zero source/test, tối đa `120` docs | root ceiling `40`, NAV-X1/X2 hash replay, isolated eval, clean clone/path, capacity/growth, Core và terminal handoff |

Graph có ba node tuần tự, không executable parent. Exact next sau durable inventory
handoff và Context Memory refresh chỉ là **NAV-X1**; NAV-X2/X3 và P2a2b tiếp tục
blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.

Inventory Final Review: **PASS**. Exact scope giữ zero source/test/runtime mutation;
root count/hash, ceiling authority, caller/eval inventory, topology existence và
baseline failure đều tái lập được. Documentation/phase review `6/6 + 6/6`, portable
paths/growth `12/12 + 12/12`, provenance `10/10` và Core `428/428` pass ở attempt
1/zero retry; không còn blocker hoặc material finding chưa có owner trong graph.

## NAV-X1 — migration topology contract và canonical eval activation

NAV-X1 mở từ inventory handoff `handoff-ec06f4ca225f25a416f1e5fe` trên claim base
`7b6817b`. Primitive Capacity Gate đạt `ADMITTED` trước mutation với budget `80`
source/test, `120` documentation, zero data, exact bốn path và root cardinality
`41→41`. Source inspection bổ sung finding inventory: assertion cũ còn giữ cả suffix
hyphen của root shard trước extraction. Correction vì vậy khóa tập declaration hiện
có bằng đúng `_tools/context_memory/test_task_ledger_v2_migration.py`; owner không có
migration dependency tiếp tục được phép bỏ field, không thêm topology edge giả.

Eval registry thêm duy nhất case `context-memory-task-ledger-v2-migration`, dùng
existing 10-case driver, timeout `120s` và `expected_ok: true`; registry tăng `62→63`
case, không đổi runner. Focused driver đạt `10/10` và temporary one-case projection
từ canonical entry đạt `1/1`, attempt 1/zero retry. Ruff lint sạch, Pyright
`0/0/0`, py_compile pass qua JSON adapter; adapter cần thiết vì supervisor đúng chủ
đích xem command không phát JSON là protocol failure dù subprocess exit `0`.

Formatter probe phát hiện whole-file legacy format drift và một invocation mutation
đã chạm nhiều dòng ngoài envelope. Mutation đó được khôi phục ngay bằng `apply_patch`
rồi chỉ exact ba dòng contract được áp lại; không tăng capacity, không claim formatter
clean và không đưa bulk normalization vào NAV-X1. Final growth trước manifest là `8`
source/test line, documentation `1`, root `41→41`, không offending path.

NAV-X1 Final Review: **PASS_AFTER_REMEDIATION**. Formatter overrun đã được loại khỏi
diff; exact scope còn migration shard, eval registry, document và generated manifest.
Task-ledger regression `10/10`, documentation/phase `6/6 + 6/6`, portable/growth
`12/12 + 12/12`, provenance `10/10` và Core `428/428` đều pass attempt 1/zero retry.
Không có API/runtime behavior change hoặc blocker/material finding mở. Chỉ NAV-X2
được phép claim sau content commit, durable NAV-X1 handoff và Context refresh.

## NAV-X2 — canonical Context Memory topology placement

NAV-X2 được claim trên base `22fb3ac` từ handoff
`handoff-640506a4bd245882711c5359`. Capacity Gate trước mutation là **ADMITTED** với
exact old/new topology, root index, ba literal caller, document và manifest generated;
budget `220` source/test/config, `120` documentation, zero data và zero case mới.
Sau placement, measured growth là `69/220` dòng do file destination mới được đếm
riêng; không có undeclared hoặc offending path.

Topology Context Memory được chuyển từ `_tools/module-topology.json` sang
`_tools/context_memory/topology.json` với byte và SHA-256 giữ nguyên
`f3de3033e489775e5b42fd2a95ff7c26b9e1fc991b009bc6c2969f2d3be6c498`.
Root index cùng đúng ba caller inventory được retarget; không sửa entry, dependency,
eval hoặc behavior. Recursive audit giữ `13` domain, `202` unique `_tools` path và
zero missing reference. Direct `_tools` file giảm đúng `41→40`, không có direct name
mới hoặc exception.

Focused supervisor attempt 1/zero retry đạt task-ledger `10/10`, migration `10/10`,
target-analysis `8/8` và portable paths `12/12`; Ruff, Pyright và `py_compile` sạch.
Documentation/phase review đạt `6/6 + 6/6`, manifest provenance `10/10`; working
manifest giữ `428` entry. Exact working-patch clean clone đạt cùng focused/portable
proof, Core `428/428`, topology byte lock và root `40` dưới timeout `120s`, heartbeat
`5s`, process-tree kill và zero automatic retry.

NAV-X2 Final Review: **PASS_AFTER_REMEDIATION**. Clean-clone probe đầu dừng fail
closed vì harness runtime bỏ sót untracked destination khỏi patch; không retry trên
input cũ. Harness được sửa để đưa explicit new-file diff vào exact patch và replay
sau remediation đã pass. Không còn blocker/material finding trong task diff. NAV-X3
và P2a2b vẫn blocked đến content checkpoint, durable NAV-X2 handoff và Context Memory
refresh; exact next chỉ là NAV-X3 terminal integration closeout.

## NAV-X3 — terminal integration closeout

NAV-X3 được claim trên base `711adad` từ handoff
`handoff-1222ed0ca310fd99d30205c6`, sau NAV-X2 terminal handoff và Context Memory
refresh `FRESH`. Primitive Capacity Gate trước mutation là **ADMITTED** trên commit
claim `6a200c0`: exact non-generated scope chỉ có inventory document, manifest được
phân loại generated; budget giữ zero source/test, tối đa `120` documentation và zero
data. Không sửa topology, eval registry, source, test, API, CLI hay runtime behavior.

Adversarial replay xác minh cả receipt NAV-X1 và NAV-X2 có canonical content hash hợp
lệ; từng evidence blob khớp SHA-256 tại content commit tương ứng `b2cfce6` và
`4934c62`, đồng thời cả hai commit là ancestor của current HEAD. Context Memory
topology hiện hành vẫn có SHA-256
`f3de3033e489775e5b42fd2a95ff7c26b9e1fc991b009bc6c2969f2d3be6c498`;
retired root path absent và direct `_tools` cardinality giữ đúng ceiling `40`.
Recursive audit tái lập `13` domain, `575` path reference, `202` path duy nhất, zero
missing và one-hop route `context-memory` đúng `_tools/context_memory/topology.json`.

Canonical eval registry giữ `63` case và đúng một entry
`context-memory-task-ledger-v2-migration`; temporary projection trực tiếp từ entry
đó đạt `1/1`. Bounded supervisor sau remediation đạt task-ledger `10/10`, migration
`10/10`, target-analysis `8/8`, portable paths `12/12`, documentation và phase review
`6/6 + 6/6`, provenance `10/10`, Capacity, lifecycle, Core và diff check ở attempt
1/zero automatic retry. Probe đầu trước remediation đã fail-closed chỉ vì proof JSON
nhiều dòng chưa qua NDJSON adapter; proof nội dung trong probe đó pass toàn bộ và
harness được sửa đúng lớp adapter trước lần chạy mới.

Architecture challenge không tìm thấy product, UX, compatibility, scale, cost,
privacy, license hoặc supply-chain change. Material risk duy nhất là partial/stale
integration evidence; control là immutable receipt replay, recursive path audit,
isolated canonical eval, exact diff/clean-clone và terminal handoff. Hosted CI không
được dispatch hoặc claim; Genesis missing và 23 historical evidence warning vẫn là
known non-blocking risk ngoài scope. P2a2b tiếp tục frozen cho đến khi NAV-X3 content
checkpoint, terminal handoff và Context Memory refresh đều durable.

Exact two-path working patch clean clone đã replay cùng content-hash/path/eval proof,
focused regressions, documentation/phase, provenance, Capacity và lifecycle/Core
`428/428` dưới timeout `120s`, heartbeat `5s`, process-tree kill và zero automatic
retry. NAV-X3 Final Review: **PASS_AFTER_REMEDIATION**; remediation duy nhất là đưa
multi-line proof JSON qua adapter NDJSON, không đổi release content hoặc acceptance.
Không còn blocker/material finding trong task diff. Sau terminal handoff và refresh,
P2a2b mới trở thành eligible để inventory/claim riêng, không tự động được mở trong
NAV-X3.

## NAV-DOM-G2 — preflight capacity admission contract relocation

DOM-G2 mở trên claim commit `9afa0ab` từ handoff
`handoff-b42c12f30f365916250b95d4` sau Context Memory refresh `FRESH`. Root baseline
có 151 dòng, 5.339 byte, mode `100644`, SHA-256
`3517061e2fef9ed167cb35bc89109da85330c5d6dd9f06491b3f8da6ea800017`.
Sáu function giữ aggregate AST SHA-256
`877ec74b8b8a5d1bcc99554a038ea5e2863055717afa2b209db4d5d8bab5fb15`;
sáu case giữ order SHA-256
`a1357424faa4b6581f8a2246e95c6b91ebda4d7a31558013197dbbf0a9e3d420`.

Architecture challenge không có blocker trong bounded boundary. Root không có caller
sống nhưng không phải dead code: nó khóa binding giữa `preflight.py` và capacity
primitive cho explicit envelope, normal-mode compatibility, missing/invalid base,
undeclared path, budget reason precedence, offending paths, CLI exit và JSON output.
Durable owner đã tồn tại là entry `task-capacity-admission` trong
`tooling_topology/topology.json`; transaction chỉ thêm một `preflight_shard`, không
tạo public facade, domain topology hoặc numeric authority cạnh tranh.

Implementation chuyển fixture tới
`tooling_topology/test_preflight_capacity_admission.py`, bootstrap tools root rõ ràng
qua `Path(__file__).resolve().parents[1]`, giữ import một chiều tới `preflight.py` và
retire root cũ. `preflight.py`, `agent_os_capacity.py`, eval registry, Core contracts,
product, UX, API, CLI và runtime behavior đều không đổi. Exact function AST và case
order giữ baseline; focused đạt `6/6`, task-capacity regression `10/10` và growth/
root-cardinality regression `12/12`, attempt 1, zero automatic retry, không timeout,
không pending case và stream đóng sạch.

### NAV-DOM-G2 bounded Final Review

Topology có đúng một entry `task-capacity-admission` và đúng một `preflight_shard`;
nested path là route sống duy nhất, root cũ absent và executable scan không còn
reference cũ. Mode giữ `100644`; Ruff, format, Pyright, compile, JSON và diff checks
sạch. Shared và release-tree cùng `8/8`; documentation và phase-review cùng `6/6`;
capacity `10/10`, growth và portable cùng `12/12`, provenance `10/10`, Core
`425/425` đều pass.

Final Capacity Gate đạt `ADMITTED` với source-test `153/420`, documentation trong
ceiling `120`, zero data, không offending path và tools-root cardinality `44→43`.
Exact staged-patch clean clone lặp lại focused `6/6`, capacity `10/10`, growth
`12/12`, exact AST/order/topology/mode, zero-live-root, governance gates và Core
`425/425`. Bounded Final Review verdict: **PASS**. Chỉ DOM-G3 được phép mở sau
content commit, durable G2 handoff và Context Memory refresh; G4–G8, NAV-X và P2a2b
vẫn blocked. Cumulative Phase Review Gate chưa đến trigger `P3c`.
