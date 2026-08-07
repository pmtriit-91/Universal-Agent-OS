# W6 BR5-CL capability lifecycle decomposition plan

Trạng thái: authority phân rã bounded cho node `CL` trong BR5. Parent graph, phase
boundary và resume gate vẫn thuộc
[W6 bloat containment plan](w6-bloat-containment-plan.md).

## Boundary và checkpoint

CL0 là inventory/documentation-only tại base
`b2116a021e093d80949a77843d60dc6eae5cfbc0`, sau LC terminal receipt
`handoff-574b5a0340e072d4e67e87e2`. CL0 không sửa source, test, schema, manifest
payload, telemetry hoặc release state. X, legacy migration, P2a2b và hosted CI tiếp
tục blocked.

Architecture challenge trả `STOP_AND_SPLIT`. Năm nhãn concern ban đầu không phải
năm claim executable: CL1 trộn foundation, platform privacy và telemetry; CL3 trộn
release-manifest ownership với integration assembly. Chuyển nguyên hai family này
sẽ vượt một concern boundary và không để đủ proof trong ceiling `480`. Graph hữu
hạn vì vậy dùng đúng tám leaf tuần tự:

`CL1F -> CL1P -> CL1T -> CL2 -> CL3M -> CL3B -> CL4 -> CL5`.

Mỗi leaf chỉ mở sau terminal handoff và Context Memory refresh của predecessor.

## Inventory tái lập

| Surface | Baseline đã đo |
| --- | --- |
| Public owner | `_tools/agent_os_capability_lifecycle.py`, `1.710` physical line, `64` callable unit, `1.531` function-line |
| Existing drivers | capability lifecycle `23/23`; telemetry privacy `10/10` |
| Public imports | CLI, domain và control-center import `CapabilityLifecycleService`; tests/domain import constants và helper công khai |
| Runtime callers | CLI gọi plan/apply/state/rollback/usage/recover; MCP và control-center đi qua CLI/domain/service hiện hữu |
| Monkeypatch | Không có facade-level patch; method nội bộ gọi qua `self` nên instance patchability vẫn là compatibility contract |
| Topology | Chưa có `capability_lifecycle/`; root index có năm domain |
| Root cardinality | Direct `_tools` giữ `110`; module/shard mới phải nested một tầng |

Family và ordered AST dưới đây ổn định tại 12 checkpoint từ BR5a refresh
`24d68d9` qua RS/TX/toàn bộ LC đến CL0 base. Hash dùng newline-joined
`ast.dump(..., include_attributes=False)` theo đúng thứ tự khai báo trong row.

## Graph hữu hạn và Capacity Gate

| Leaf | Exact function/method family | Baseline | Ordered AST SHA256 | Module đích | Envelope |
| --- | --- | ---: | --- | --- | --- |
| CL1F | generic time/hash/JSON/path/receipt helpers; service init/path/Git/read/document/protected digest/budget/runtime candidate-decision persistence/base documents/ownership | 143 | `110120d7b35e4811390cdf7a1cfe98178821ac4037545721659207cef40973d4` | `capability_lifecycle/shared.py` | max 7 path; growth 420; module 270; shard 138; topology +12; 8 case |
| CL1P | `windows_dpapi`, `usage_receipt_errors`, `recent_jsonl_lines` | 173 | `ae23684562bb53ac7723b79aaadb4050bf8bc296b5824165f8d0e85a04976a65` | `capability_lifecycle/platform_privacy.py` | max 6 path; growth 420; module 230; shard 178; topology +12; 8 case |
| CL1T | telemetry key/HMAC/append/record/review và `queue` | 205 | `ff53f1703fb48fd16248118c6bd0c16db0e7ffd6a346d709f467e9cd3d1c3dae` | `capability_lifecycle/telemetry.py` | max 6 path; growth 440; module 260; shard 168; topology +12; 8 case |
| CL2 | candidate activation/descriptor/snapshot validation, inventory, assembly preparation và shadow routing | 246 | `09bb74c8846d87461006a3fe4b26b52c857bea9472fe792c2738f1cadef58caa` | `capability_lifecycle/candidate_validation.py` | max 6 path; growth 480; module 310; shard 158; topology +12; 8 case |
| CL3M | release overlay, working-manifest render và verification | 74 | `b494ade9e5844ec1716b82bc892bdd22e12a17031a9c5265443beeb328680072` | `capability_lifecycle/manifest_builder.py` | max 6 path; growth 300; module 120; shard 168; topology +12; 8 case |
| CL3B | `build_integration` | 203 | `b3073a11430c22d7c0d76e3ba7fd33b9afcbe5316fae12c8f32001dd07d1e8da` | `capability_lifecycle/integration_builder.py` | max 6 path; growth 440; module 260; shard 168; topology +12; 8 case |
| CL4 | diff/create plan, integration/update comparison và state-change planning | 157 | `0f1387b550544a635a85e7bcc30690b8bd862126082e7185639eba48d438386b` | `capability_lifecycle/state_planning.py` | max 6 path; growth 400; module 220; shard 168; topology +12; 8 case |
| CL5 | lock, restore/write/verify, apply, recover và rollback planning | 274 | `aeb5b0077cb5f2b594cc0fba4039e1f77f751be7c732ba73358b6b9ff98901b1` | `capability_lifecycle/transaction_engine.py` | max 6 path; growth 480; module 335; shard 133; topology +12; 8 case |

`growth` chỉ tính source/test addition; facade deletion không che addition. Mỗi leaf
có documentation ceiling `100`, data `0`, max file `2 MiB`. Module + shard +
topology không được vượt growth ceiling. Nếu exact transfer không vừa envelope thì
`STOP_AND_SPLIT` trước mutation; graph đã ở giới hạn tám leaf nên không được tăng
ceiling, giảm case hoặc gộp concern để đi tiếp.

CL1F là leaf duy nhất tạo domain navigation. Exact non-generated scope tối đa gồm:

1. public facade;
2. module owner mới;
3. focused shard mới;
4. `capability_lifecycle/topology.json`;
5. `_tools/module-topology-index.json` chỉ tại CL1F;
6. plan hiện tại;
7. working manifest khi Core refresh yêu cầu.

CL1P–CL5 không sửa root index. Generated task/context/projection/receipt và working
manifest được kê riêng theo class, không dùng để mở rộng source scope. Hai driver
hiện hữu là regression `NO_APPEND`; focused parity mới nằm trong nested shard có
selector, progress và case ID ổn định.

## Dependency và compatibility contract

Facade tiếp tục sở hữu stable entrypoint, `CapabilityLifecycleService` composition
và `main`. Public constants/helper được direct re-export để import identity,
signature và default giữ nguyên. Internal owner không import ngược facade và không
duplicate contract. Mixin tiếp tục dispatch qua `self`, giữ instance monkeypatch.

Dependency direction cố định:

```text
shared <- platform_privacy <- telemetry
shared <- candidate_validation
shared <- manifest_builder
candidate_validation + manifest_builder <- integration_builder
shared + candidate_validation + manifest_builder + integration_builder <- state_planning
shared + manifest_builder + state_planning <- transaction_engine
agent_os_capability_lifecycle facade -> mọi owner đã mở
```

Class composition cuối giữ higher-level transaction/planning trước lower-level
owners và shared base trong MRO. Không module sâu hơn một tầng, wildcard re-export,
reverse import hoặc package requirement mới.

## Risk controls và acceptance

| Risk | Control bắt buộc |
| --- | --- |
| DPAPI/key handling đổi platform semantics | exact AST/signature, Windows-mode fixture, fail-closed key và binary receipt proof |
| Telemetry lộ prompt/evidence | exact schema, HMAC domain separation, bounded input/tail và raw-free persistence |
| Candidate gate/order đổi | blocked gate, license, snapshot, path traversal và descriptor reason parity |
| Manifest ownership sai | release/application/runtime classification, symlink safety và byte-exact working manifest |
| Integration/state plan tự mutation | zero-write proof, exact diff/hash/expiry/head/policy checks |
| Apply/recovery mất bytes | write-ahead journal, injected failure after every write, byte-exact rollback và protected digest |
| Facade/CLI/MCP lệch | direct import identity, class signature, CLI flag/exit/JSON và domain/control-center parity |
| Discoverability/cardinality xấu | one-hop root index, domain topology và direct `_tools` `110/110` |

Verification tối thiểu của mỗi leaf gồm focused shard, capability lifecycle `23/23`,
telemetry privacy `10/10` khi concern liên quan, direct consumers, CLI/domain/MCP
parity, Ruff, Pyright, compile, lifecycle/Core/Adapter và manifest cardinality.
Mọi executable suite chạy dưới timeout `120s`, heartbeat `5s`, process-tree kill và
zero automatic retry. Hosted CI vẫn manual và không được dispatch trong CL.

## Exit và exact next

CL0 hoàn tất khi Final Review xác nhận plan khớp current Git, inventory/hash tái lập,
baseline local pass và chỉ documentation/context mutation; sau đó content commit,
terminal handoff và refresh riêng. Exact next chỉ là inventory replay rồi claim CL1F
trên refreshed base. CL1P–CL5, X, legacy migration và P2a2b tiếp tục blocked.

## CL0 Final Review

Kết quả: **PASS**. Exact base/HEAD là `b2116a021e093d80949a77843d60dc6eae5cfbc0`;
63/64 callable unit được phân vào đúng tám leaf, còn `main` ở facade. Hai baseline
pass `23/23` và `10/10`; documentation governance và phase-review contract cùng
pass `6/6`. Diff CL0 chỉ gồm plan này và generated Context Memory task projection;
không có source/test/schema/manifest/telemetry mutation. Không dispatch hosted CI.

## CL1F inventory checkpoint

Base đã refresh là `2743ca1b58b38fa6aaed47523d2a059b72682ade`; exact family
replay giữ 143 function-lines và SHA-256
`110120d7b35e4811390cdf7a1cfe98178821ac4037545721659207cef40973d4`.
Admission **ADMITTED** với 7 non-generated path, direct-root cardinality `110/110`,
growth ceiling `420`, module `270`, shard `138`, documentation `100`, data `0`.
CL1F chỉ mở shared foundation, domain topology và direct facade re-export; các leaf
CL1P–CL5 vẫn blocked. Hosted CI không được dispatch.

## CL1F Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Lần capacity replay đầu đã chặn formatter
auto-wrap facade thành 2.106 dòng; byte layout legacy được khôi phục từ exact base,
không tăng budget. Final admission đạt source/test `395/420`, documentation
`23/100`, data `0`, owner `232/270`, shard `137/138`, direct root `110/110`.

Exact family giữ 30 unit, 143 function-lines và SHA-256 `110120d7b35e4811390cdf7a1cfe98178821ac4037545721659207cef40973d4`.
Focused pass `8/8`, capability regression `23/23`, telemetry privacy `10/10`,
direct consumers `4/4`; Pyright, Ruff, compile và diff check sạch. Core khớp
`361/361`, lifecycle và Adapter đều `BOUND`. Genesis vẫn `missing` nhưng không
block; CL1P–CL5 và hosted CI không mở trong leaf này.

## CL1P inventory checkpoint

Base đã refresh là `457979dbc5dd06272eba13ee520119809d5aeb02`; exact family
replay giữ 3 unit, 173 function-lines và SHA-256
`ae23684562bb53ac7723b79aaadb4050bf8bc296b5824165f8d0e85a04976a65`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `420`, module `230`, shard `178`, documentation `100`, data `0`.
CL1P chỉ mở DPAPI, exact receipt validation và bounded JSONL tail; CL1T–CL5 vẫn
blocked. Hosted CI không được dispatch.

## CL1P Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Formatter từng giữ nguyên AST nhưng đổi exact
family thành 181 physical function-lines; layout 173 dòng được khôi phục và khóa
bằng formatter fence, không tăng budget. Final admission đạt source/test `381/420`,
documentation `25/100`, data `0`, owner `217/230`, shard `154/178`, direct root
`110/110`.

Exact family giữ hash đã inventory; focused pass `8/8`, capability regression
`23/23`, telemetry privacy `10/10`, direct consumers `4/4`; Pyright, Ruff scoped,
format check, compile và diff check sạch. Public facade direct re-export toàn bộ
identity/signature; owner không reverse-import. Core khớp `363/363`, lifecycle và
Adapter đều `BOUND`; Genesis vẫn `missing` nhưng không block. CL1T–CL5 và hosted CI
không mở trong leaf này.

## CL1T inventory checkpoint

Base đã refresh là `a579a4d354ff1a1c20face2fb77dd65a4269f5b0`; exact family
replay giữ 6 method, 205 function-lines và SHA-256
`ff53f1703fb48fd16248118c6bd0c16db0e7ffd6a346d709f467e9cd3d1c3dae`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `440`, module `260`, shard `168`, documentation `100`, data `0`.
CL1T chỉ mở local keyed raw-free telemetry và queue; CL2–CL5 vẫn blocked. Hosted CI
không được dispatch.

## CL1T Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Formatter từng làm focused shard tăng từ 123
lên 220 dòng; fixture/assert được khóa bằng formatter fence và shard cuối giữ
`126/168`, không tăng budget. Pyright direct-path từng trả zero-file pass; gate cuối
dùng exact-target config, bắt buộc `filesAnalyzed == 3`, đạt 0 diagnostic theo static
contract của repo.

Final admission đạt source/test `386/440`, documentation dưới `100`, data `0`, owner
`249/260`, shard `126/168`, topology `11/12`, direct root `110/110`. Exact family giữ
hash inventory; focused pass `8/8`, telemetry privacy `10/10`, capability regression
`23/23`, direct consumers `4/4`; Ruff scoped, format check, compile và diff check
sạch. Public facade re-export identity/MRO/constructor; owner không reverse-import.
Working manifest khớp `365/365`; lifecycle và Adapter đều trở lại `BOUND`. Genesis
vẫn `missing` nhưng không block. CL2–CL5 và hosted CI chưa mở.

## CL2 inventory checkpoint

Base đã refresh là `da5e28e5a5dee94be636c9654eb354d79bac05c6`; exact family
replay giữ 7 method, 246 function-lines và SHA-256
`09bb74c8846d87461006a3fe4b26b52c857bea9472fe792c2738f1cadef58caa`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `480`, module `310`, shard `158`, documentation `100`, data `0`.
CL2 chỉ mở candidate/descriptor/assembly/routing/snapshot validation; CL3M–CL5 vẫn
blocked. Hosted CI không được dispatch.

## CL2 Final Review

Kết quả: **PASS**. Exact transfer giữ nguyên AST, signature, instance dispatch và
reason-code behavior; facade direct re-export constants/method identity, composition
đặt candidate validation trước telemetry/shared, owner không reverse-import.

Final admission đạt source/test `420/480`, documentation dưới `100`, data `0`, owner
`305/310`, shard `106/158`, topology `9/12`, direct root `110/110`. Focused pass
`8/8`, capability regression `23/23`, telemetry privacy `10/10`, direct consumers
`4/4`; Ruff scoped, format check, compile và Pyright exact-target `3/3` đều sạch.
Working manifest/Core, lifecycle và Adapter phải được refresh/verify trước content
commit. Genesis `missing` và 23 historical handoff reference vẫn nonblocking. Exact
next sau terminal handoff/refresh chỉ là CL3M; CL3B–CL5 và hosted CI chưa mở.

## CL3M inventory checkpoint

Base đã refresh là `41bc1635215b1f9af5e89b314ca79f13823e17c9`; exact family
replay giữ 3 method, 74 function-lines và SHA-256
`b494ade9e5844ec1716b82bc892bdd22e12a17031a9c5265443beeb328680072`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `300`, module `120`, shard `168`, documentation `100`, data `0`.
CL3M chỉ mở release overlay và working-manifest render/verification; CL3B–CL5 vẫn
blocked. Hosted CI không được dispatch.

## CL3M Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Exact transfer giữ nguyên AST, signature,
instance dispatch và byte/hash/classification behavior; facade giữ public method
identity, constructor và composition manifest trước candidate/telemetry/shared.
Owner chỉ phụ thuộc shared foundation và không reverse-import facade.

Ruff lần đầu bị mở rộng nhầm sang facade nên chỉ tái phát debt lịch sử ngoài scope;
gate được sửa về đúng owner/shard scoped contract và sạch, không sửa debt ngoài
CL3M. Final admission đạt source/test `205/300`, documentation dưới `100`, data `0`,
owner `96/120`, shard `101/168`, topology `8/12`, direct root `110/110`. Focused pass
`8/8`, capability regression `23/23`, telemetry privacy `10/10`, direct consumers
`4/4`; format check, compile, diff check và Pyright exact-target `3/3` đều sạch.
Working manifest/Core, lifecycle và Adapter phải được refresh/verify trước content
commit. Genesis `missing` và 23 historical handoff reference vẫn nonblocking. Exact
next sau terminal handoff/refresh chỉ là CL3B; CL4–CL5 và hosted CI chưa mở.

## CL3B inventory checkpoint

Base đã refresh là `80605f4e26ba9eee7fd86bf8da0ea2836bdcecf1`; exact family
replay giữ 1 method, 203 function-lines và SHA-256
`b3073a11430c22d7c0d76e3ba7fd33b9afcbe5316fae12c8f32001dd07d1e8da`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `440`, module `260`, shard `168`, documentation `100`, data `0`.
CL3B chỉ mở validated integration document construction; CL4–CL5 vẫn blocked.
Hosted CI không được dispatch.

## CL3B Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Exact transfer giữ nguyên AST, signature và
behavior; composition đặt integration builder trước manifest/candidate/telemetry/
shared, public facade giữ method identity và constructor, owner không reverse-import.
Direct-consumer probe ban đầu dùng sai import root rồi sai tên CLI; exact runner đã
được sửa thành bốn consumer thực và pass, không có product mutation từ remediation.

Final admission đạt source/test `362/440`, documentation dưới `100`, data `0`, owner
`235/260`, shard `117/168`, topology `10/12`, direct root `110/110`. Focused pass
`8/8`, capability regression `23/23`, telemetry privacy `10/10`, direct consumers
`4/4`; Ruff scoped, format, compile, diff check và Pyright exact-target `3/3` đều
sạch. Working manifest/Core, lifecycle và Adapter phải được refresh/verify trước
content commit. Genesis `missing` và 23 historical handoff reference vẫn
nonblocking. Exact next sau terminal handoff/refresh chỉ là CL4; CL5 và hosted CI
chưa mở.

## CL4 inventory checkpoint

Base đã refresh là `58556e31b7a00e475f2e5e137a50e58d92eb3a94`; exact family
replay giữ 5 method, 157 function-lines và SHA-256
`0f1387b550544a635a85e7bcc30690b8bd862126082e7185639eba48d438386b`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `400`, module `220`, shard `168`, documentation `100`, data `0`.
CL4 chỉ mở diff/plan, update comparison và state-change planning; CL5 vẫn blocked.

## CL4 Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Claim proposal đầu có field `base_commit`
ngoài exact schema nên planner fail closed trước mutation; field này được bỏ và
claim hợp lệ. Focused shard đầu có 9 case thay vì contract 8; assertion replacement
được gộp mà không giảm coverage, final đạt đúng `8/8`.

Exact transfer giữ nguyên AST, signature và behavior; composition đặt state planning
trước integration/manifest/candidate/telemetry/shared, facade giữ method identity và
constructor, owner không reverse-import. Final admission đạt source/test `299/400`,
documentation dưới `100`, data `0`, owner `189/220`, shard `100/168`, topology
`10/12`, direct root `110/110`. Capability regression `23/23`, telemetry privacy
`10/10`, direct consumers `4/4`; Ruff scoped, format, compile, diff check và Pyright
exact-target `3/3` sạch. Working manifest/Core, lifecycle và Adapter phải được
refresh/verify trước content commit. Genesis `missing` và 23 historical handoff
reference vẫn nonblocking. Exact next sau terminal handoff/refresh chỉ là CL5;
hosted CI chưa mở.

## CL5 inventory checkpoint

Base đã refresh là `443981a50ac457021145f0f4fcb345916c75d399`; exact family
replay giữ 8 method, 274 function-lines và SHA-256
`aeb5b0077cb5f2b594cc0fba4039e1f77f751be7c732ba73358b6b9ff98901b1`.
Admission **ADMITTED** với 6 non-generated path, direct-root cardinality `110/110`,
growth ceiling `480`, module `335`, shard `133`, documentation `100`, data `0`.
CL5 chỉ mở lock/apply/recovery/rollback transaction execution; hosted CI không được
dispatch.

## CL5 Final Review

Kết quả: **PASS_AFTER_REMEDIATION**. Sau exact extraction, facade trở thành empty
class và import probe bắt `IndentationError`; `pass` được thêm ngay, không đổi API
hay behavior. Focused shard đầu có 9 case thay vì contract 8; CLI compatibility
được gộp vào topology case mà không giảm coverage, final đạt đúng `8/8`. Supervisor
compile đầu nhận process thành công nhưng thiếu JSON protocol; exact JSON wrapper
đã được dùng cho gate cuối.

Exact transfer giữ nguyên AST, signature và behavior; composition đặt transaction
engine trước state planning/integration/manifest/candidate/telemetry/shared, facade
giữ method identity và constructor, owner không reverse-import. Final admission đạt
source/test `390/480`, documentation dưới `100`, data `0`, owner `315/335`, shard
`65/133`, topology `10/12`, direct root `110/110`. Capability regression `23/23`,
telemetry privacy `10/10`, direct consumers `4/4`; Ruff scoped, format, compile,
diff check và Pyright exact-target `3/3` sạch. Working manifest/Core, lifecycle và
Adapter phải được refresh/verify trước content commit. Genesis `missing` và 23
historical handoff reference vẫn nonblocking. CL node chỉ đóng sau terminal
handoff/refresh; Cumulative Phase Review Gate phải được resolve trước dependent
major-phase transition. Hosted CI chưa mở.
