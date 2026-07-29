# AOS-15 W6 — Opening và decomposition plan

Trạng thái: **P0a–P0c2 HANDED_OFF; P1a SPLIT; P1a1 SUPERSEDED; P1a1r ACCEPTED/AWAITING HANDOFF**

Base mở plan: `e9c386b96d63d7f2fd0edb87379d79d0fbc911de`  
Task hiện tại: `aos15-w6-p1a1r-scope-path-separation`
Decision: [`AOS15-D-W6-BOUNDED-001`](../decisions/w6-bounded-execution-strategy.md)

## Outcome và boundary

W6 phải đóng đúng sáu gate còn lại của AOS-15:

1. Windows reserved-name, case-fold và Unicode path collision;
2. dependency-ordered restore;
3. stale-lock recovery;
4. multi-generation portability;
5. partial-loss recovery;
6. clean-clone release proof.

Non-goal: không mở AOS-16/AOS-17, không tạo actual Genesis, không refactor W5 ngoài
nhu cầu trực tiếp của một gate, không xây generic backup product và không claim
hosted/cross-platform result từ local simulation.

## Capacity envelope của parent plan

Parent plan này chỉ là index điều phối. Nó không được dùng làm một implementation
claim. Normative threshold nằm trong `docs/work-governance-contract.md`.

- Mỗi task có đúng một behavior concern và tối đa 12 non-generated writable path.
- Dự kiến non-generated diff tối đa 500 dòng; chưa ước lượng được thì inventory-only.
- Test driver tối đa 20 case; driver trên 1.000 dòng phải được shard trước khi thêm
  case.
- Mỗi child command hard timeout tối đa 120 giây, heartbeat tối đa 15 giây,
  process-tree kill và zero automatic retry.
- Verification dự kiến quá 10 phút phải được tách shard; full integration không chạy
  trong từng implementation task.
- Mỗi task có Final Review, commit và durable handoff độc lập.

Vượt một ngưỡng là `STOP_AND_SPLIT`, không phải lý do tăng ceiling.

## Dependency graph

```text
SP0 Control plane
  P0a governance + decision + parent index
    -> P0b capacity enforcement projection
      -> P0c bounded harness index
           P0c1 shared supervisor extraction
             -> P0c2 six-shard deferred registry
               -> SP1 Safety contracts
                    P1a Windows path collision parent
                      -> P1a1 portable-path primitive
                        -> P1a1r scope/path semantic separation
                          -> P1a2 consumer admission + shard activation
                          -> P1b dependency-ordered restore
                    P1c stale-lock recovery
               -> SP2 Recovery proofs
                    P2a multi-generation portability
                    P2b partial-loss recovery
                    P2c clean-clone proof
               -> SP3 Release
                    P3a local integration + source freeze
                    P3b authorized hosted/cross-platform evidence
                    P3c cumulative review + AOS-15 closeout
```

SP1 task có thể chạy tuần tự sau P0c2. SP2 phải dùng contract ổn định từ SP1; P2c phụ
thuộc P2a và P2b. SP3 chỉ mở khi cả SP1 và SP2 đã handoff.

## Sub-plan registry

| Sub-plan | Executable node | Outcome hữu hạn | Trạng thái |
| --- | --- | --- | --- |
| SP0 Control plane | P0a | Capacity Gate, challenge decision, parent index | Handed off at `e27fb87` |
| SP0 Control plane | P0b | Boot/planner/reviewer projection và focused drift fixture | Handed off at `398e6f9` |
| SP0 Control plane | P0c | Parent index cho bounded harness; không được claim nguyên khối | Split by Capacity Gate |
| SP0 Control plane | P0c1 | Tách shared process supervisor, giữ W5 83-case parity | Handed off at `dbb1c21` |
| SP0 Control plane | P0c2 | Registry và sáu shard W6 ở trạng thái non-executable | Handed off at `8fdce61` |
| SP1 Safety | P1a | Parent index cho Windows portable-path contract; không claim nguyên khối | Split by Capacity Gate |
| SP1 Safety | P1a1 | Shared primitive cho reserved/invalid/trailing và collision key | Superseded after continuation regression |
| SP1 Safety | P1a1r | Tách file-path semantics khỏi task-scope-pattern semantics, rồi phục hồi primitive | Accepted; awaiting handoff |
| SP1 Safety | P1a2 | Consumer admission cho export/archive/restore và activate `windows-path` | Blocked by P1a1r handoff |
| SP1 Safety | P1b | Restore plan/apply theo dependency DAG, cycle/missing edge fail closed | Blocked by P1a2 |
| SP1 Safety | P1c | Stale-lock detection/recovery không phá live owner | Blocked by P1b |
| SP2 Recovery | P2a | Migrate nhiều generation mà không mất semantic/unknown field | Blocked by SP1 |
| SP2 Recovery | P2b | Phục hồi partial loss theo criticality, không nâng incomplete state thành authority | Blocked by P2a |
| SP2 Recovery | P2c | Clean clone khôi phục exact critical set không cần chat | Blocked by P2b |
| SP3 Release | P3a | Local integration, exact source freeze và bounded aggregate | Blocked by SP1+SP2 |
| SP3 Release | P3b | Hosted evidence trên platform được roadmap yêu cầu | Blocked by P3a + external authority |
| SP3 Release | P3c | Cumulative Phase Review Gate, release/closeout/handoff | Blocked by P3b |

Mỗi sub-plan tối đa ba executable node. Trước khi claim từng node, agent phải bổ sung
exact path scope, LOC estimate, case budget, timeout budget và acceptance matrix.
Nếu một node cần hơn một behavior domain, nó phải tách tiếp thành `a`, `b`, `c`;
không sửa parent scope để hấp thụ phần phát sinh.

## Acceptance theo sub-plan

### SP0 — Control plane

- P0a: governance có threshold bắt buộc; decision ghi alternative/challenge; roadmap,
  phase charter và current status không mâu thuẫn.
- P0b: release-owned projection nhắc và enforce inventory/stop-and-split; focused
  behavioral fixture chặn mega-claim giả lập; manifest parity sạch.
- P0c1: shared supervisor giữ nguyên W5 selector/progress, timeout, descendant kill,
  zero retry và exact `83/83` parity; không thêm W6 case hoặc production behavior.
- P0c2: đúng sáu W6 case được đăng ký mà chưa đánh dấu pass; từng shard có selector,
  progress, timeout và kill descendant; baseline cũ không regress.

### SP1 — Safety contracts

- P1a1: shared path primitive reject Windows reserved/invalid/trailing component và
  sinh NFC + case-fold collision key độc lập host; chưa claim end-to-end gate.
- P1a2: export/archive/restore admission dùng collision key trước mọi write; chỉ
  `windows-path` shard được activate, không làm yếu POSIX containment.
- P1b: restore order xuất phát từ dependency graph; missing/cycle/ambiguous edge fail
  closed trước apply; rollback boundary giữ nguyên.
- P1c: lock live không bị chiếm; stale lock chỉ recover bằng evidence bounded; crash
  giữa recovery không để state giả-complete.

### SP2 — Recovery proofs

- P2a: ít nhất hai migration hop qua registered generation, preserve unknown field và
  fail closed generation không hỗ trợ.
- P2b: synthetic critical-record loss trả reason code đúng; repair không tự tạo owner
  truth hoặc raw conversation.
- P2c: fresh clone từ reachable Git evidence khôi phục critical set và xác định đúng
  state-aware Genesis `missing`.

### SP3 — Release và closeout

- P3a: focused suite + Context Memory + Continuity + lifecycle/aggregate pass trên
  exact frozen source; zero timeout/retry.
- P3b: evidence phân biệt local simulation với hosted Windows/macOS/Linux; không có
  platform claim thiếu run authority.
- P3c: Cumulative Phase Review Gate trả `PASS` hoặc `PASS_AFTER_REMEDIATION`, không
  còn blocker/material finding chưa có owner; AOS-15 handoff hoàn chỉnh trước AOS-16.

## Verification và terminal safety

Mọi command có khả năng chạy test dùng supervisor đã chứng minh:

- heartbeat định kỳ;
- timeout kill cả process group và descendant giữ pipe;
- bounded stdout/stderr tail có redaction;
- zero automatic retry;
- stop-on-first-failure trong focused task;
- aggregate chỉ chạy ở P3a/P3c, không lặp ở mỗi edit.

Failure không kích hoạt “thử thêm một full run”. Agent ghi shard/case, elapsed time,
source hash và next bounded diagnostic trước khi tiếp tục.

## Current boot card

- W5 final seal: commit `e9c386b`, transaction
  `continuity-tx-9f8da7710427d9eb42e65569`; topology complete, 6/6 required
  available, Genesis state-aware missing.
- P0a content: `6bada65`; handoff commit `e27fb87`, receipt
  `handoff-f6cb726d0b03135331e38769`.
- P0b content: `f72641d`; handoff commit `398e6f9`, receipt
  `handoff-68a7d58ac8c842b71b3429fe`.
- P0c1 content: `7f5dd8e`; handoff commit `dbb1c21`, receipt
  `handoff-3219b23ea6fb9fc8125677e7`.
- P0c2 content: `869a1d7`; handoff commit `8fdce61`, receipt
  `handoff-fde52094e412f5b3e4d11206`.
- P1a1 strict content được bảo toàn tại `fa10f89`; compatibility checkpoint
  `ca1d507`, handoff commit `3cea11f`, receipt
  `handoff-9e057eb97a64bceae71df0e0`.
- Active task: `aos15-w6-p1a1r-scope-path-separation`; acceptance đã PASS, đang chờ
  content commit, Context Memory continuation và durable handoff.
- Exact next action sau handoff P1a1r: inventory/claim riêng P1a2; chưa claim P1b–P3
  hoặc implementation bundle nào.

## P0c Capacity split

Inventory trước mutation cho thấy P0c nguyên khối cần shared supervisor, W6 registry,
sáu physical shard và bốn state document, vượt ceiling 12 non-generated path. P0c vì
vậy trở thành parent index, không có task claim. `STOP_AND_SPLIT` tạo:

- P0c1: chỉ extract supervisor đã chứng minh từ W5, tối đa hai test-source path;
- P0c2: chỉ tạo registry/six shard non-executable và state update sau P0c1 handoff.

Không byte code nào của P0c bị sửa trước quyết định phân rã này.

## P0b Final Review checkpoint

Capacity envelope thực tế giữ đúng một concern, 12 non-generated writable path và
dưới 500 dòng source/test diff; focused driver có 10 case. Generated task projection
và working manifest được liệt kê riêng.

Final Review tìm thấy một material off-by-one: projection ban đầu dùng “met or
exceeded”, chặt hơn normative rule chỉ dừng khi vượt trần. Wording đã đổi thành
“crossed” và fixture thêm case chống tái diễn. Kết quả sau remediation:

- Capacity enforcement `10/10`;
- phase-review contract `6/6`;
- documentation governance `6/6`;
- Ruff và Pyright sạch trên focused fixture;
- skill validation `12/12`;
- working manifest `251/251`, lifecycle/Adapter `BOUND`.

Một aggregate run có watchdog đã kết thúc trước outer timeout và không để process con,
nhưng tool channel detach trước khi trả JSON/exit code. P0b không dùng run đó làm
evidence PASS và không auto-retry. Focused acceptance ở trên vẫn đủ cho concern P0b;
aggregate bounded đầy đủ tiếp tục thuộc integration checkpoint P3a.

Verdict pre-checkpoint: **PASS_AFTER_REMEDIATION**. Context Memory sẽ được refresh từ
content commit trước durable handoff.

## P0c1 Final Review checkpoint

P0c1 giữ đúng một concern: tách supervisor đã chứng minh khỏi W5 driver mà không đổi
case hoặc behavior. Exact scope thực tế gồm sáu non-generated writable path, trong đó
chỉ có hai test-source path; ba generated task/projection path được liệt kê riêng.
Driver W5 giảm từ 880 xuống 648 dòng và shared module có 246 dòng.

Final Review phát hiện cách đếm ban đầu chỉ nhìn dòng thêm và che mất deletion churn:
hai test-source path khi đó có 527 dòng thêm/xóa, vượt Capacity Gate 500 dòng. Module
đã được compact về hình thức mà không đổi control flow; conservative churn cuối là
đúng 500 dòng. Source sau remediation mới được dùng cho acceptance cuối:

- Ruff sạch trên driver và shared supervisor; Pyright `0 errors`;
- shard registry giữ nguyên năm shard, `83` case, heartbeat `5s`, timeout tối đa
  `120s`, zero automatic retry;
- dual timeout self-test PASS cho cả leader còn sống và leader đã thoát nhưng
  descendant giữ pipe; process tree bị dừng trong tối đa `1.164s`, stream đóng sạch;
- W5 exact parity `83/83`, case-set SHA-256
  `a1348e12a9e7777c20bcc857a6f4ec7eea69d9675e822976a9391d0948e837be`,
  năm shard đều một attempt, không timeout và không retry; shard lâu nhất
  `restore=105.843s/120s`;
- working manifest `aos15-w6-p0c1-shared-supervisor-working` có `252/252` entry;
  lifecycle và Adapter đều `BOUND`; đây không phải verified release;
- `git diff --check` sạch.

Verdict: **PASS_AFTER_REMEDIATION**. P0c2 vẫn bị chặn cho đến khi P0c1 có content
commit, working manifest, Context Memory refresh và durable handoff độc lập.

## P0c2 Capacity envelope

Inventory tại base `dbb1c212a425c6cca342b6d378cc4b3c264294a1` cho phép
`PROCEED` với đúng một concern: tạo control-plane scaffold cho sáu W6 case ở trạng
thái deferred/non-executable. P0c2 không sửa production behavior, không thêm case
PASS và không thay W5 source.

Exact non-generated writable scope gồm 11 path:

1. `.agents/_tools/test-continuity-portability-w6.py`;
2. `.agents/_tools/test-continuity-portability-w6-windows-path.py`;
3. `.agents/_tools/test-continuity-portability-w6-dependency-order.py`;
4. `.agents/_tools/test-continuity-portability-w6-stale-lock.py`;
5. `.agents/_tools/test-continuity-portability-w6-multi-generation.py`;
6. `.agents/_tools/test-continuity-portability-w6-partial-loss.py`;
7. `.agents/_tools/test-continuity-portability-w6-clean-clone.py`;
8. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
9. `docs/evolution/aos-15/phase-charter.md`;
10. `docs/roadmap.md`;
11. `docs/context/current-status.md`.

Generated/application state được liệt kê riêng: working manifest, active task ledger,
context manifest, hot/warm store, Project Memory projection và handoff receipt.
Ước lượng bảy test-source path tối đa 440 dòng; driver đăng ký đúng sáu deferred case,
mỗi physical shard chỉ giữ một case và không có executable assertion. Mỗi selected
shard đi qua shared supervisor với heartbeat `5s`, hard timeout không quá `120s`,
process-tree kill và zero automatic retry.

Acceptance hữu hạn:

- `--list-shards` trả đúng sáu ID/path/case, tất cả `executable=false` và không case
  nào có trạng thái PASS;
- chọn một hoặc sáu shard đều chạy qua shared supervisor, trả fail-closed exit `2`
  với reason `W6_CASE_DEFERRED`, không timeout/retry;
- Ruff/Pyright sạch trên bảy path mới;
- committed W5 driver/blob và registry `83` case không đổi so với `7f5dd8e`; không
  lặp full aggregate trong control-plane task;
- Final Review, working manifest, lifecycle/Adapter, content commit và durable
  handoff độc lập trước khi mở P1a.

Nếu source/test vượt 500 dòng, tổng scope cần path non-generated thứ 13, hoặc
scaffold bắt đầu chứa behavior assertion, P0c2 phải `STOP_AND_SPLIT` trước mutation
phát sinh.

## P0c2 Final Review checkpoint

P0c2 giữ đúng control-plane concern: một driver registry và sáu physical shard chỉ
phát deferred metadata. Actual scope là 11 non-generated path và 427 dòng
test-source; không production path nào đổi, không executable case hoặc PASS assertion
nào được thêm.

Final Review tìm thấy worker admission ban đầu mới kiểm reason/counter mà chưa bind
worker `shard_id` và exact case metadata. Driver đã được harden để buộc cả hai giá
trị khớp registry trước khi công nhận trạng thái deferred. Kết quả sau remediation:

- Ruff sạch trên bảy W6 path; Pyright `0 errors`;
- registry-only trả đúng sáu shard/sáu case, `executable_cases=0`,
  `passed_cases=0`, case-set SHA-256
  `711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`;
- selector một shard và mặc định cả sáu shard đều fail closed exit `2` với
  `W6_CASE_DEFERRED`; mỗi shard một attempt, không timeout/retry, stream đóng sạch,
  protocol error rỗng;
- tập case W6 bằng exact legacy W5 deferred set
  (`C26`, dependency order, multi-generation, partial-loss, stale-lock, Windows
  collision);
- W5 driver blob giữ nguyên
  `184b85b5e9e552bccee244cf8cdd48c38364b108` so với content `7f5dd8e`;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p0c2-deferred-registry-working` có `259/259` entry;
  lifecycle và Adapter đều `BOUND`; đây không phải verified release;
- `git diff --check` sạch.

Verdict: **PASS_AFTER_REMEDIATION**. P1a vẫn bị chặn cho đến khi P0c2 có working
manifest, lifecycle/Adapter proof, content commit, Context Memory refresh và durable
handoff độc lập.

## P1a Capacity split và P1a1 envelope

Inventory tại base `8fdce61a733b526e4ed0e875595041ba2c337174` cho thấy P1a
nguyên khối sẽ gộp shared path primitive, ba portability consumer, end-to-end shard
activation và closeout trong một checkpoint; conservative diff có thể sát trần 500
dòng. Không production byte P1a nào được sửa trước quyết định `STOP_AND_SPLIT`:

- P1a1 chỉ sở hữu primitive host-independent và pure contract cases;
- P1a2 chỉ áp primitive vào export/archive/restore admission rồi activate đúng một
  shard sau handoff P1a1.

Nguồn semantics: Microsoft yêu cầu không giả định case sensitivity, cấm các ký tự và
device name reserved, không kết thúc component bằng period/space; Windows mặc định
coi tên khác casing là tương đương. Unicode NFC tạo một representation ổn định cho
canonical-equivalent string; contract dùng NFC rồi case-fold làm conservative
cross-platform collision key, không claim mô phỏng byte-for-byte NTFS internals.

P1a1 có đúng một outcome và sáu non-generated writable path:

1. `.agents/_tools/agent_os_paths.py`;
2. `.agents/_tools/test-portable-paths.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Generated/application state gồm working manifest, active task ledger, context
manifest, hot/warm store, Project Memory projection và handoff receipt. Conservative
source/test churn tối đa 250 dòng; focused driver tối đa 12 case. Verification command
có outer timeout `60s`, heartbeat tối đa `10s`, process-tree kill và zero retry.
Acceptance:

- `portable_relative` vẫn giữ POSIX containment/backslash-canonical behavior;
- mọi component reject Win32 invalid/control character, reserved device name kể cả
  extension, space-before-extension và superscript COM/LPT digit, cùng boundary
  ASCII space/trailing dot;
- collision key bằng nhau cho case-only và NFC/NFD equivalent path, khác nhau cho
  path thực sự khác;
- không W6 shard nào được đổi khỏi deferred trong P1a1;
- Ruff/Pyright, focused path fixture, documentation gate, manifest và
  lifecycle/Adapter đều sạch trước commit/handoff.

Tham chiếu:

- [Microsoft — Naming Files, Paths, and Namespaces](https://learn.microsoft.com/windows/win32/fileio/naming-a-file)
- [Microsoft — Case Sensitivity](https://learn.microsoft.com/windows/wsl/case-sensitivity)
- [Microsoft — Unicode normalization](https://learn.microsoft.com/windows/win32/intl/using-unicode-normalization-to-represent-strings)
- [Unicode Standard Annex #15](https://unicode.org/reports/tr15/)

## P1a1 preliminary review và supersession finding

P1a1 giữ đúng primitive concern với sáu non-generated path và 109 dòng conservative
source/test churn. Shared helper vẫn normalize input separator theo contract cũ,
giữ canonical forward-slash/containment guard, đồng thời reject component không
portable trên Windows và sinh NFC + case-fold collision key độc lập host.

Final Review tìm thấy hai alias edge bị thiếu: Windows Object Manager loại ASCII space
ở đầu component, và device stem có space trước extension như `CON .txt` vẫn cần
fail closed. Primitive cùng fixture đã được mở rộng mà không tăng case budget. Kết
quả sau remediation:

- focused portable-path fixture `12/12`;
- reserved `CON/PRN/AUX/NUL`, `COM1–9`, `LPT1–9`, superscript `¹/²/³`, extension và
  space-before-extension đều bị chặn;
- Win32 invalid/control character, leading/trailing ASCII space và trailing period
  bị chặn;
- case-only và NFC/NFD pair có cùng collision key; distinct path không collision;
- existing POSIX relative, backslash input normalization, canonical rejection,
  traversal/drive/UNC, safe-join và Windows-checkout vendor-byte case vẫn PASS;
- Ruff sạch, Pyright `0 errors`, `py_compile` sạch;
- W6 registry vẫn sáu deferred case, `executable_cases=0`, `passed_cases=0`; không
  shard nào được activate;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a1-portable-path-primitive-working` có `259/259`
  entry; lifecycle và Adapter đều `BOUND`; đây không phải verified release;
- `git diff --check` sạch.

Preliminary verdict từng là **PASS_AFTER_REMEDIATION**, nhưng không được dùng làm
handoff verdict. Sau content commit `fa10f89`, `plan-continue` đã fail closed với
`TASK_CONTINUATION_LEDGER_INVALID`: `ContextMemoryService.validate_tasks()` dùng
`safe_join()` dành cho path thật để kiểm tra cả task scope pattern. Primitive mới
đúng khi reject `*` và `:`, nhưng vì vậy làm các glob lịch sử như `*.py`, `/**` và
một opaque NotebookLM scope bị đánh dấu `TASK_SCOPE_UNSAFE`.

Đây là xung đột hai behavior domain, không phải lý do làm yếu portable-path contract.
Theo Capacity Gate, P1a1 dừng và được supersede. Compatibility checkpoint phục hồi
primitive/test bytes trước P1a1 để Context Memory có thể tiếp tục và handoff finding;
strict implementation vẫn được giữ nguyên trong Git tại `fa10f89`.

### P1a1r remediation envelope

P1a1r có một outcome: tách validation của repository task-scope pattern khỏi
validation của concrete portable file path, sau đó phục hồi strict primitive. Exact
non-generated scope tối đa tám path:

1. `.agents/_tools/agent_os_paths.py`;
2. `.agents/_tools/test-portable-paths.py`;
3. `.agents/_tools/agent_os_context_memory.py`;
4. `.agents/_tools/test-context-memory-task-scopes.py`;
5. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
6. `docs/evolution/aos-15/phase-charter.md`;
7. `docs/roadmap.md`;
8. `docs/context/current-status.md`.

Generated/application state gồm working manifest, active task ledger, context
manifest, hot/warm store, Project Memory projection và handoff receipt. Conservative
source/test churn tối đa 300 dòng. Hai focused driver có tổng tối đa 20 executable
case; không thêm case vào `test-context-memory.py` dài hơn 1.000 dòng. Mỗi command có
hard timeout tối đa `120s`, heartbeat tối đa `10s`, kill toàn bộ process tree và zero
automatic retry.

Acceptance P1a1r:

- concrete path giữ đầy đủ Win32 invalid/reserved/boundary và NFC + case-fold key;
- task scope mới chỉ chấp nhận canonical repository-relative path hoặc terminal
  recursive `/**`; traversal, absolute/home/drive/UNC, control character, filename
  glob và ambiguous glob đều fail closed;
- historical handed-off opaque scope và filename glob được đọc tương thích nhưng
  proposal active mới không thể tạo các dạng legacy này;
- Context Memory doctor/continuation không còn bị historical glob chặn;
- W6 registry vẫn sáu deferred case, không behavior gate nào được tính PASS;
- Final Review, content commit, Context Memory continuation và durable handoff độc lập
  hoàn tất trước P1a2.

Verdict P1a1: **SUPERSEDED_AFTER_REGRESSION**. P1a2 bị chặn bởi P1a1r.

## P1a1r Final Review checkpoint

P1a1r giữ đúng tám non-generated path, bốn source/test path và conservative
source/test churn `290`, dưới envelope `300`. Thay vì thêm case vào
`test-context-memory.py` dài 1.640 dòng, task tạo shard focused riêng 127 dòng.

Implementation tách concrete-path admission khỏi task-scope expression:

- `portable_relative` tiếp tục reject Win32 invalid/control character,
  reserved-device alias và unsafe boundary; `portable_collision_key` dùng NFC +
  case-fold;
- `valid_task_scope` chấp nhận exact repository-relative scope và terminal `/**`
  cho claim mới;
- filename glob và opaque NotebookLM label chỉ có compatibility path cho task lịch
  sử đã đóng; active ledger hoặc proposal mới dùng chúng đều fail closed;
- Context Memory không còn gọi `safe_join()` trên scope expression.

Final Review phát hiện fixture âm tính ban đầu dùng `"Unknown opaque scope"`, vốn là
một relative filename hợp lệ. Fixture được sửa thành label có `:`; production code
không đổi. Review tiếp theo khóa filename glob về historical-only để tránh active
scope conflict không thể chứng minh bằng prefix comparison. Kết quả exact source sau
remediation:

- portable-path `12/12`;
- task-scope shard `8/8`, gồm current-ledger compatibility và continuation proof;
- Ruff sạch, Pyright `0 errors`, `py_compile` sạch trên bốn focused source/test path;
- Context Memory doctor `FRESH`, không error/conflict/stale;
- W6 registry vẫn đúng sáu deferred case, `0 executable`, `0 pass`;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a1r-scope-path-separation-working` có `260/260`
  entry; lifecycle và Adapter đều `BOUND`; đây không phải verified release;
- một bundle state-check `60s` đã timeout và supervisor kill sạch process group,
  zero retry; Context doctor sau đó được tách chạy trong declared `120s` budget và
  hoàn tất `39.169s`;
- chưa chạy aggregate `test-context-memory.py` hoặc W5/W6 integration; các run đó
  thuộc integration checkpoint sau, không được dùng để làm phình P1a1r.
- `git diff --check` sạch.

Verdict: **PASS_AFTER_REMEDIATION**. P1a2 vẫn bị chặn cho đến khi content commit,
continuation và handoff của P1a1r hoàn tất.

## Stop conditions

Dừng và tạo handoff thay vì tiếp tục nếu base drift, scope overlap, source vượt
capacity envelope, watchdog không kill được descendant, authority mâu thuẫn hoặc
verification không thể bind exact source. Quyền “full” của owner cho phép thực thi
trong scope, không cho phép bỏ các stop condition này.
