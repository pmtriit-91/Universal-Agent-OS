# AOS-15 W6 — Opening và decomposition plan

Trạng thái: **P0a–P0c2/P1a1r/P1a2 planning/P1a2a–P1a2d HANDED_OFF; P1b CAPACITY_SPLIT/P1b1–P1b4 HANDED_OFF; P1c planning/P1c1–P1c4 HANDED_OFF; P2a CAPACITY_SPLIT/P2a1/P2a2 planning/P2a2a HANDED_OFF; P2a2b frozen bởi BR remediation lane**

Base mở plan: `e9c386b96d63d7f2fd0edb87379d79d0fbc911de`  
Task hiện tại: `aos15-w6-p2a2a-generation-contract`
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

Từ 2026-07-29 đến hết 2026-07-31, GitHub-hosted Actions không còn minutes trong chu
kỳ tài khoản và dự kiến reset ngày 2026-08-01. Không task W6 nào được kích hoạt run
hosted trong cửa sổ này; failure chỉ do exhausted minutes không phải product
finding. Local watchdog evidence vẫn bắt buộc và không được diễn giải thành hosted
CI claim; failure tái lập cục bộ vẫn là finding thực.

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
                          -> P1a2 bounded parent index
                               P1a2-A consumer admission
                                 P1a2a export -> P1a2b archive -> P1a2c restore
                               P1a2-I integration
                                 -> P1a2d activate windows-path shard
                                   -> P1b bounded parent index
                                        P1b-A dependency-order contract
                                          P1b1 primitive -> P1b2 plan -> P1b3 apply/rollback
                                        P1b-I integration
                                          -> P1b4 activate dependency-order shard
                                            -> P1c stale-lock recovery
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
| SP1 Safety | P1a1r | Tách file-path semantics khỏi task-scope-pattern semantics, rồi phục hồi primitive | Handed off at `304ca50` |
| SP1 Safety | P1a2 | Parent index cho hai bounded sub-plan admission/integration; không claim nguyên khối | Planning checkpoint handed off at `b0a2dd8` |
| SP1 Safety / P1a2-A | P1a2a | Export producer và manifest collision admission | Handed off at `9b27351` |
| SP1 Safety / P1a2-A | P1a2b | Retention/archive builder và manifest collision admission | Handed off at `8ee9259` |
| SP1 Safety / P1a2-A | P1a2c | Restore plan/backup/receipt collision admission | Handed off at `c30cc55` |
| SP1 Safety / P1a2-I | P1a2d | Activate đúng `windows-path`, giữ năm shard còn lại deferred | Handed off at `3d821f0` |
| SP1 Safety | P1b | Parent index cho dependency-ordered restore; không claim nguyên khối | Capacity split handed off at `f74474d` |
| SP1 Safety / P1b-A | P1b1 | Pure stable dependency-order primitive, missing/cycle/ambiguous fail closed | Handed off at `82117fb` |
| SP1 Safety / P1b-A | P1b2 | Bind staged-catalog order vào restore-plan contract, giữ target inventory canonical | Handed off at `b11d983` |
| SP1 Safety / P1b-A | P1b3 | Apply theo validated order, receipt/rollback giữ bằng chứng và fail closed | Handed off at `1696542` |
| SP1 Safety / P1b-I | P1b4 | Activate đúng `dependency-order`, giữ bốn shard còn lại deferred | Handed off at `db4f624` |
| SP1 Safety | P1c | Parent index cho stale-lock detection/recovery; không claim nguyên khối | Split by Capacity Gate |
| SP1 Safety / P1c-L | P1c1 | Kernel-backed transaction-lock primitive và owner evidence | Handed off at `7a1d7e4` |
| SP1 Safety / P1c-L | P1c2a | Context Memory dùng primitive mới, giữ live-owner exclusion | Handed off at `0ad9b44` |
| SP1 Safety / P1c-L | P1c2b | Continuity transaction dùng primitive mới, giữ rollback boundary | Handed off at `44d1aea` |
| SP1 Safety / P1c-P | P1c3 | Portability coordinator thu hồi stale lock của ba domain bằng kernel evidence | Handed off at `8293ed6` |
| SP1 Safety / P1c-P | P1c4 | Activate đúng `stale-lock`, giữ ba recovery shard còn lại deferred | Handed off at `9f562ee` |
| SP2 Recovery | P2a | Parent index cho multi-generation portability; không claim nguyên khối | Handed off at `7c46830` |
| SP2 Recovery / P2a-G | P2a1 | Pure bounded migration-chain primitive và focused test | Handed off at `2c388a0` |
| SP2 Recovery / P2a-G | P2a2 | Parent index cho generation-2 contract và doctor admission; không claim nguyên khối | Planning handed off at `c899bef` |
| SP2 Recovery / P2a-G | P2a2a | Generation-2 schema, bounded extension envelope và project template | Handed off at `6bff064`; refreshed at `b6473c9` |
| SP2 Recovery / P2a-G | P2a2b | Doctor admission/migration-required semantics và focused regression | Frozen by BR0–BR5 after P2a2a |
| SP2 Recovery / P2a-T | P2a3a | Bind registered chain vào transaction planning, chưa apply | Blocked by P2a2b |
| SP2 Recovery / P2a-T | P2a3b | Atomic multi-hop apply/rollback và ordered receipt evidence | Blocked by P2a3a |
| SP2 Recovery / P2a-T | P2a3c | Migrate canonical application-owned catalog bằng reviewed plan/apply | Blocked by P2a3b |
| SP2 Recovery / P2a-P | P2a4a | Export admission bảo toàn catalog generation/extension | Blocked by P2a2b+P2a3b |
| SP2 Recovery / P2a-P | P2a4b | Restore validation cho generation/path/extension | Blocked by P2a4a |
| SP2 Recovery / P2a-I | P2a5 | Activate đúng `multi-generation`, giữ hai recovery shard còn lại deferred | Blocked by P2a3c+P2a4b |
| SP2 Recovery | P2b | Phục hồi partial loss theo criticality, không nâng incomplete state thành authority | Blocked by P2a |
| SP2 Recovery | P2c | Clean clone khôi phục exact critical set không cần chat | Blocked by P2b |
| SP3 Release | P3a | Local integration, exact source freeze và bounded aggregate | Blocked by SP1+SP2 |
| SP3 Release | P3b | Hosted evidence trên platform được roadmap yêu cầu | Blocked by P3a + external authority |
| SP3 Release | P3c | Cumulative Phase Review Gate, release/closeout/handoff | Blocked by P3b |

Mỗi bounded executable sequence tối đa ba node; P1a2 và P1b vì vậy đều dùng một
sub-plan implementation ba node cùng một integration node dưới parent index không
executable. Trước khi claim từng node,
agent phải bổ sung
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

## P1a2 Capacity Gate và sub-plan bắt buộc

P1a1r đã content-checkpoint tại `1769623`, handoff tại `304ca50` bằng receipt
`handoff-42f0d7b2bca30dd931111408`, rồi refresh Context Memory `FRESH` tại `07f1085`.
Blocker trước P1a2 vì vậy đã đóng, nhưng read-only inventory tại base `07f1085` trả
về **STOP_AND_SPLIT** trước mọi production/test mutation:

- export consumer dài 1.493 dòng, retention/archive consumer 1.020 dòng và restore
  consumer 1.604 dòng; riêng ba writable behavior owner đã là 4.117 dòng;
- kể cả facade 1.423 dòng, path primitive 75 dòng và deferred shard 37 dòng, vùng đọc
  liên quan là 5.652 dòng;
- P1a2 nguyên khối đi qua ba behavior/ownership boundary độc lập rồi gộp integration,
  shard activation và closeout. Điều này vi phạm Capacity Gate dù diff dự kiến có
  thể vẫn dưới 500 dòng;
- export manifest admission bảo vệ producer/bundle ingress; archive manifest có
  schema và provenance riêng; restore plan/backup/receipt là artifact admission độc
  lập. Restore bundle ingress kế thừa `validate_export_manifest()` qua service MRO,
  nhưng không thay thế validation cho các path list do restore sở hữu;
- không source hoặc test byte nào được đổi trong inventory checkpoint.

P1a2 từ đây chỉ là parent index, không được claim làm một implementation task. Nó
điều phối sub-plan P1a2-A gồm ba consumer-admission node và sub-plan P1a2-I gồm một
integration/activation node. Bốn node tuần tự dưới đây là authority thực thi; node
sau chỉ mở sau content commit, Final Review, continuation và handoff của node trước.

### P1a2a — export collision admission

Outcome duy nhất: export producer và forged export manifest đều reject hai canonical
path khác chuỗi nhưng có cùng `portable_collision_key`; exact-path duplicate,
ordering, bounds, hash, privacy và provenance contract hiện hữu không đổi.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/agent_os_continuity_portability_export.py`;
2. `.agents/_tools/test-continuity-portability-w6-windows-path-export.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Conservative source/test churn tối đa 250 dòng, focused case tối đa 8. W6
`windows-path` shard phải vẫn `deferred`, `executable_cases=0`, `passed_cases=0`.
Mỗi command có hard timeout tối đa `120s`, heartbeat tối đa `10s`, kill process tree
và zero automatic retry. Task có content commit, Final Review và handoff riêng.

### P1a2b — retention/archive collision admission

Outcome duy nhất: archive builder và forged archive manifest reject collision-key
duplicate mà không đổi retention hold, predecessor/successor, privacy, provenance
hoặc source-deletion contract.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/agent_os_continuity_portability_retention_archive.py`;
2. `.agents/_tools/test-continuity-portability-w6-windows-path-archive.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Conservative source/test churn tối đa 250 dòng, focused case tối đa 8, cùng watchdog
budget `120s`/heartbeat `10s`/process-tree kill/zero retry. W6 shard vẫn deferred;
task có content commit, Final Review và handoff riêng.

### P1a2c — restore artifact collision admission

Outcome duy nhất: restore-owned target lists trong plan, backup index và receipt
reject collision-key duplicate; bundle ingress tiếp tục dùng export manifest
admission đã handoff, còn transaction, drift, rollback và dependency ordering không
đổi trong node này.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/agent_os_continuity_portability_restore.py`;
2. `.agents/_tools/test-continuity-portability-w6-windows-path-restore.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Conservative source/test churn tối đa 300 dòng, focused case tối đa 10, cùng
watchdog budget `120s`/heartbeat `10s`/process-tree kill/zero retry. Nếu ba artifact
validator không còn review được trong envelope này, P1a2c phải `STOP_AND_SPLIT` tiếp;
không được nâng trần. W6 shard vẫn deferred; task có checkpoint/handoff riêng.

### P1a2d — Windows-path shard activation và integration

Outcome duy nhất: tổng hợp ba focused proof đã handoff, activate đúng một W6 case
`windows-portable-path-collisions`, và chứng minh năm case còn lại vẫn fail closed
`W6_CASE_DEFERRED`.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/test-continuity-portability-w6.py`;
2. `.agents/_tools/test-continuity-portability-w6-windows-path.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Ba focused consumer shard là read-only evidence ở node này. Conservative test churn
tối đa 300 dòng và tổng executable case/assertion budget tối đa 20. Selector
`windows-path` phải kết thúc thành công với đúng một registered/executable/passed
W6 case; aggregate sáu shard vẫn báo blocked vì năm deferred case, không biến chúng
thành pass. Mỗi worker tối đa `120s`, heartbeat tối đa `10s`, process-tree kill và
zero retry. Node có Final Review, content commit và handoff riêng; verdict của nó mới
được tính là behavior gate Windows-path PASS.

Generated/application scope chung cho từng node gồm working manifest, active-task
ledger, context manifest, hot/warm store, Project Memory projection và handoff
receipt. Generated path luôn được liệt kê trong task claim nhưng không dùng để che
source/test churn. Planning checkpoint `aos15-w6-p1a2-capacity-split` chỉ ghi
inventory/sub-plan này: bốn durable doc path, 0 source/test churn, 0 executable case,
documentation/phase-review timeout tối đa `60s`, Context Memory timeout `120s`, và
handoff độc lập trước P1a2a.

## P1a2 capacity-split Final Review checkpoint

Task planning-only giữ đúng bốn non-generated writable doc path, `0` source/test
churn và `0` executable case. Read-only inventory bind exact base `07f1085`; không
production hoặc test byte nào bị sửa. Review xác nhận:

- P1a2 nguyên khối bị thay bằng parent index không executable; P1a2-A có đúng ba
  consumer-admission node và P1a2-I có đúng một activation/integration node;
- mỗi node có một outcome, tối đa sáu non-generated writable path, churn ceiling
  250/250/300/300, case ceiling 8/8/10/20 và watchdog độc lập;
- restore bundle ingress kế thừa export admission được ghi rõ, nhưng restore-owned
  plan/backup/receipt vẫn có owner và gate riêng; không có hidden cross-owner scope;
- W6 registry/shard không đổi và vẫn deferred; không behavior gate nào được tính
  PASS trong planning checkpoint;
- documentation-governance `6/6`, phase-review contract `6/6`, cả hai hoàn tất
  `1.008s` dưới supervisor `60s`, không timeout và zero retry;
- working manifest `aos15-w6-p1a2-capacity-split-working` có `260/260` entry;
  lifecycle và Adapter đều `BOUND`; actual Genesis vẫn state-aware `missing` đúng
  boundary và đây không phải verified release;
- `git diff --check` sạch.

Verdict: **PASS** cho capacity split planning-only. P1a2a vẫn bị chặn cho đến content
commit, Context Memory continuation và durable handoff của task
`aos15-w6-p1a2-capacity-split`.

## P1a2a Final Review checkpoint

P1a2 planning content đã checkpoint tại `5540c33`, handoff tại `b0a2dd8` bằng receipt
`handoff-7566eb056ff99df796494fb3`, rồi refresh Context Memory `FRESH` tại `9103095`.
P1a2a được claim trên đúng base này và giữ exact sáu non-generated writable path:
một export consumer, một focused shard và bốn durable authority doc.

Implementation chỉ đổi export ownership boundary:

- producer tính `portable_collision_key` trên toàn inventory sau closure và trước
  manifest construction; case-only hoặc NFC/NFD pair trả
  `PORTABILITY_SOURCE_PATH_COLLISION` kèm hai path, nên không có write plan;
- `validate_export_manifest()` giữ exact-string duplicate guard rồi reject path khác
  chuỗi có cùng collision key bằng
  `PORTABILITY_MANIFEST_ENTRY_PATH_COLLISION`; forged bundle không thể tự rehash để
  vượt admission;
- exact ordering, entry/storage ID, bounds, privacy, provenance và distinct path
  behavior không đổi; archive/restore source và W6 registry/shard không bị sửa.

Capacity/verification bind source hiện tại:

- production diff 26 conservative line và focused shard 206 dòng, tổng source/test
  churn `232/250`; focused executable case `7/8`;
- focused P1a2a `7/7`, gồm producer/manifest case-only, NFC/NFD và distinct controls;
- existing W5 export shard `32/32` trong `28.108s`, một attempt, không timeout và
  zero retry; không chạy aggregate W5/W6;
- W6 registry vẫn đúng sáu deferred case, `0 executable`, `0 pass`, case-set hash
  `711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`;
- Pyright `0 errors`, `py_compile` sạch, Ruff rule check sạch khi chỉ loại debt
  lịch sử `EXE001`; focused shard mới format sạch;
- default Ruff format cho export mixin vẫn đề nghị reformat nhiều vùng cũ không thuộc
  hunk P1a2a. Auto-format toàn file 1.493 dòng bị từ chối vì sẽ tạo unrelated churn;
  ba mixin export/archive/restore đều có cùng shebang/non-executable debt lịch sử;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a2a-export-collision-admission-working` có `261/261`
  entry; lifecycle và Adapter đều `BOUND`; đây không phải verified release;
- mọi test/static command dùng hard timeout tối đa `120s`, heartbeat, process-tree
  kill và zero automatic retry;
- `git diff --check` sạch.

Verdict: **PASS** cho export collision admission. W6 Windows-path behavior gate vẫn
deferred; P1a2b chỉ mở sau content commit, Context Memory continuation và durable
handoff P1a2a.

## P1a2b Final Review checkpoint

P1a2a đã content-checkpoint tại `857c05c`, handoff tại `9b27351` bằng receipt
`handoff-15aa7c7d2ef4d68926ba55b0`, rồi refresh Context Memory `FRESH` tại `632c1ca`.
P1a2b được claim trên đúng base này và chỉ mở retention/archive consumer, focused
archive shard cùng bốn durable authority doc.

Implementation giữ nguyên retention ownership boundary:

- archive builder tính `portable_collision_key` sau source/privacy/hash admission và
  trước entry construction; case-only hoặc NFC/NFD pair trả
  `RETENTION_ARCHIVE_PATH_COLLISION` kèm hai path, không tạo archive plan;
- `validate_archive_manifest()` giữ exact-string duplicate guard rồi reject hai path
  khác chuỗi có cùng collision key bằng
  `RETENTION_ARCHIVE_ENTRY_PATH_COLLISION`; forged manifest không thể tự rehash để
  vượt admission;
- hold, predecessor/successor, ordering, privacy, provenance, source-preservation và
  distinct-path behavior không đổi; restore source và W6 registry/shard không bị sửa.

Capacity/verification bind source hiện tại:

- production diff 22 conservative line và focused shard 227 dòng, tổng source/test
  churn `249/250`; focused executable case `8/8`;
- focused P1a2b `8/8`, gồm builder/manifest case-only, NFC/NFD, distinct controls và
  proof exact-path duplicate vẫn dùng mã invalid hiện hữu;
- existing W5 retention/archive shard `17/17` trong `6.030s` outer supervisor, một
  attempt, không timeout và zero retry; không chạy aggregate W5/W6;
- W6 registry vẫn đúng sáu deferred case, `0 executable`, `0 pass`, case-set hash
  `711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`;
- Pyright `0 errors`, `py_compile` sạch, Ruff behavior check sạch khi chỉ loại debt
  lịch sử `EXE001` và `C401`; focused shard mới format sạch;
- archive mixin giữ shebang/non-executable, hai `C401` và whole-file formatting debt
  lịch sử. Không auto-format hoặc sửa unrelated hunk trong file 1.020+ dòng;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a2b-archive-collision-admission-working` có `262/262`
  entry; lifecycle và Adapter đều `BOUND`; actual Genesis vẫn state-aware `missing`
  đúng boundary và đây không phải verified release;
- mọi test/static command dùng hard timeout tối đa `120s`, heartbeat, process-tree
  kill và zero automatic retry;
- `git diff --check` sạch.

Verdict: **PASS** cho retention/archive collision admission. W6 Windows-path behavior
gate vẫn deferred; P1a2c chỉ mở sau content commit, Context Memory continuation và
durable handoff P1a2b.

Sau verdict, P1a2b đã content-checkpoint tại `0e250ce`, handoff tại `8ee9259` bằng
receipt `handoff-80d7d7dc9b2988b5a0833864`, rồi refresh Context Memory `FRESH` tại
`97d3ec6`.

## P1a2c Final Review checkpoint

P1a2c được claim trên base `97d3ec6` và chỉ mở restore consumer, một focused restore
shard cùng bốn durable authority doc. Inventory giữ ba admission point trong cùng
một behavior concern và trả về 213 dòng conservative source/test churn, dưới envelope
`300`; vì vậy không cần tách validator, nhưng trần vẫn là stop condition bắt buộc.

Implementation giữ nguyên restore ownership và fail-closed boundary:

- một pre-scan dùng `portable_collision_key(..., canonical=True)` chặn hai path khác
  chuỗi nhưng cùng collision key trong restore plan, backup index và receipt;
- ba artifact trả mã riêng
  `PORTABILITY_RESTORE_TARGET_PATH_COLLISION`,
  `PORTABILITY_RESTORE_BACKUP_PATH_COLLISION` và
  `PORTABILITY_RESTORE_RECEIPT_TARGET_PATH_COLLISION` trước khi generic per-item
  validation che khuất collision;
- malformed item và exact-string duplicate vẫn đi qua guard invalid hiện hữu; export
  bundle ingress, apply/rollback, provenance, bounded IO và W6 registry không đổi.

Capacity/verification bind source hiện tại:

- production diff 31 conservative line và focused shard 182 dòng, tổng source/test
  churn `213/300`; focused executable case `10/10`;
- focused P1a2c `10/10`, gồm current plan/backup/receipt validity, case-only và
  NFC/NFD collision cho cả ba artifact, cùng distinct-path control;
- final recorded W5 restore regression `23/23` trong `53.229s` outer supervisor,
  harness attempt `1`, không timeout và zero automatic retry; không chạy aggregate
  W5/W6;
- W6 registry vẫn đúng sáu deferred case, `0 executable`, `0 pass`, case-set hash
  `711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`;
- Pyright `0 errors`, `py_compile` sạch; focused shard Ruff/format sạch. Restore mixin
  giữ shebang/non-executable, broad-exception/SIM/unused-local và whole-file format
  debt lịch sử; scoped Ruff sạch khi loại đúng các rule ngoài hunk
  `EXE001,C401,BLE001,SIM102,F841,SIM114`, không auto-format file 1.604+ dòng;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a2c-restore-collision-admission-working` có `263/263`
  entry; lifecycle và Adapter đều `BOUND`; actual Genesis vẫn state-aware `missing`
  đúng boundary và đây không phải verified release;
- mọi test/static command dùng hard timeout tối đa `120s`, heartbeat, process-tree
  kill và zero automatic retry;
- `git diff --check` sạch.

Verdict: **PASS** cho restore artifact collision admission. W6 Windows-path behavior
gate vẫn deferred; P1a2d chỉ mở sau content commit, Context Memory continuation và
durable handoff P1a2c.

Sau verdict, P1a2c đã content-checkpoint tại `778b692`, handoff tại `c30cc55` bằng
receipt `handoff-0a7d485ffab3c1af4d89eb01`, rồi refresh Context Memory `FRESH` tại
`9f7be7e`.

## P1a2d Final Review checkpoint

P1a2d được inventory/claim trên base `9f7be7e` với đúng hai test-owner file và bốn
durable authority doc. Ba focused consumer shard đã handoff chỉ là read-only proof;
không production mixin hoặc deferred shard nào bị mở lại.

Implementation chuyển registry từ all-deferred sang mixed-state có kiểm soát:

- `windows-path` là case executable duy nhất và replay tuần tự export `7/7`, archive
  `8/8`, restore `10/10` trong một worker được supervisor bảo vệ;
- registry chỉ công nhận PASS khi worker trả đúng một executable/passed case, đủ ba
  proof, exact case metadata, closed streams, một attempt, zero retry và không có
  protocol error;
- năm shard còn lại giữ metadata deferred và tiếp tục trả `W6_CASE_DEFERRED`;
  selector riêng có thể PASS nhưng aggregate sáu shard bắt buộc vẫn blocked.

Capacity/verification bind source hiện tại:

- hai test-owner diff có tổng conservative churn `215/300`; không có production
  churn hoặc consumer-shard churn;
- P1a2d thêm 15 executable validation predicate, dưới budget `20`. Ba read-only
  shard replay 25 case đã được budget/Final Review/handoff riêng ở P1a2a–P1a2c;
  chúng không bị đếm lại thành assertion mới, nhưng vẫn chịu chung worker timeout;
- registry list đúng `6 registered / 1 executable / 5 deferred`, giữ case-set hash
  `711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`;
- selector `windows-path` PASS `1/1`, đủ ba proof và 25/25 handed-off case trong
  `12.056s` outer supervisor, không timeout, streams đóng sạch và zero retry;
- mixed aggregate kết thúc expected exit `2` trong `12.051s`, báo đúng
  `1 executable / 1 passed / 5 deferred` với reason `W6_CASE_DEFERRED`; không shard
  deferred nào bị nâng thành pass;
- Pyright `0 errors`, `py_compile`, Ruff rule và Ruff format đều sạch trên exact hai
  test-owner file;
- documentation-governance và phase-review contract đều `6/6`;
- working manifest `aos15-w6-p1a2d-windows-path-activation-working` có `263/263`
  entry; lifecycle và Adapter đều `BOUND`; actual Genesis vẫn state-aware `missing`
  đúng boundary và đây không phải verified release;
- mọi command có outer hard timeout tối đa `120s`; worker dùng timeout `110s`,
  heartbeat `5s`, process-tree kill và zero automatic retry;
- `git diff --check` sạch.

Verdict: **PASS** cho Windows-path shard activation/integration. Behavior gate
`windows-portable-path-collisions` được tính PASS; P1b chỉ mở sau content commit,
Context Memory continuation và durable handoff P1a2d. Năm W6 gate còn lại vẫn
deferred.

Sau verdict, P1a2d đã content-checkpoint tại `44bfb2d`, handoff tại `3d821f0` bằng
receipt `handoff-d908ed52f1e4f6afe64bb9e2`, rồi refresh Context Memory `FRESH` tại
`66b9349`.

## P1b Capacity Gate và sub-plan bắt buộc

Read-only inventory tại base `66b9349` trả **STOP_AND_SPLIT** trước mọi
production/test mutation:

- restore behavior owner dài `1.631` dòng, continuity graph doctor `1.364` dòng và
  W5 restore regression `719` dòng; vùng đọc trực tiếp đã `3.714` dòng trước khi
  tính schema, W6 registry và fixture support;
- `plan_restore()` giữ `targets` theo canonical path order, còn backup index,
  receipt và validator đều hash hoặc kiểm thứ tự inventory đó. Đảo trực tiếp
  `targets` sẽ trộn dependency execution với inventory/provenance và mở rộng
  rollback surface;
- dependency truth chỉ tồn tại trong staged payload
  `.agents/project/context/continuity.json`; export manifest chỉ mang
  `reference_ids` và catalog summary hash. Plan admission vì vậy phải đọc, kiểm và
  project graph từ staged catalog trước apply;
- P1b nguyên khối đi qua bốn concern review độc lập: graph primitive, restore-plan
  contract, apply/receipt/rollback transaction và W6 activation. Nó đồng thời chạm
  hai Core schema boundary cùng các test owner, nên vi phạm Capacity Gate dù từng
  diff con có thể dưới 500 dòng;
- không source, schema hoặc test byte P1b nào được đổi trong inventory checkpoint.

P1b từ đây chỉ là parent index, không được claim làm một implementation task. Thiết
kế chọn giữ `targets` sorted theo path làm canonical inventory và tạo một order
projection riêng được plan hash bảo vệ. Alternative đảo `targets` bị loại vì làm
backup/receipt order mang hai semantic; alternative tin order từ export manifest bị
loại vì manifest không sở hữu dependency graph; alternative gọi continuity doctor
trên live tree bị loại vì restore phải quyết định từ staged source trước write.

Sub-plan P1b-A gồm ba node contract tuần tự; P1b-I chỉ activation/integration. Node
sau chỉ mở sau content commit, Final Review, Context Memory continuation và durable
handoff của node trước.

### P1b1 — stable dependency-order primitive

Outcome duy nhất: dựng deterministic topological order cho restore target từ staged
catalog references; chỉ `requires` và `generated-from` tạo ordering edge; dangling
reference, cycle, duplicate/ambiguous reference-to-target mapping hoặc output không
phải exact permutation đều fail closed. Independent node dùng canonical path làm
tie-break ổn định.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/agent_os_continuity_dependency_order.py`;
2. `.agents/_tools/test-continuity-portability-w6-dependency-order-primitive.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Primitive không đọc/ghi filesystem và không sửa restore plan/apply. Conservative
source/test churn tối đa `320` dòng, focused case tối đa `10`; W6
`dependency-order` vẫn deferred. Verification dùng timeout tối đa `120s`, heartbeat
`5s`, process-tree kill và zero retry; task có Final Review, commit và handoff riêng.

### P1b2 — staged catalog và restore-plan order contract

Outcome duy nhất: `plan_restore()` đọc catalog payload đã stage và đã hash-bind,
project order qua primitive P1b1, rồi ghi order projection vào restore plan; validator
recompute exact order và reject forged/missing/cycle/ambiguous state. `targets` và
`target_inventory_sha256` tiếp tục giữ canonical path order; apply behavior chưa đổi
ở node này.

Exact non-generated writable scope tối đa bảy path:

1. `.agents/_tools/agent_os_continuity_portability_restore.py`;
2. `.agents/core/contracts/continuity-restore-plan.schema.json`;
3. `.agents/_tools/test-continuity-portability-w6-dependency-plan.py`;
4. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
5. `docs/evolution/aos-15/phase-charter.md`;
6. `docs/roadmap.md`;
7. `docs/context/current-status.md`.

Conservative source/test/schema churn tối đa `380` dòng, focused case tối đa `10`.
Schema/runtime required-field parity, stale/forged plan rejection và zero-write
preflight là acceptance bắt buộc. W6 gate vẫn deferred; cùng watchdog budget
`120s`/heartbeat `5s`/process-tree kill/zero retry và handoff riêng.

### P1b3 — ordered apply, receipt và rollback boundary

Outcome duy nhất: `apply_restore()` dereference đúng validated order projection;
backup inventory vẫn path-sorted, receipt bind execution order, post-apply verify đủ
target và injected mid-order failure rollback byte-for-byte. Order drift sau plan,
unknown entry hoặc duplicate entry phải fail trước write.

Exact non-generated writable scope tối đa bảy path:

1. `.agents/_tools/agent_os_continuity_portability_restore.py`;
2. `.agents/core/contracts/continuity-restore-receipt.schema.json`;
3. `.agents/_tools/test-continuity-portability-w6-dependency-apply.py`;
4. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
5. `docs/evolution/aos-15/phase-charter.md`;
6. `docs/roadmap.md`;
7. `docs/context/current-status.md`.

Conservative source/test/schema churn tối đa `380` dòng, focused case tối đa `10`.
Existing W5 restore regression phải chạy bằng shard/selector bounded, không được nạp
aggregate W5/W6. W6 dependency case vẫn deferred cho đến P1b4; cùng watchdog và
handoff boundary riêng.

### P1b4 — dependency-order shard activation và integration

Outcome duy nhất: replay ba focused proof đã handoff, activate đúng W6 case
`dependency-ordered-restore`, và chứng minh bốn case còn lại tiếp tục fail closed
`W6_CASE_DEFERRED`.

Exact non-generated writable scope tối đa sáu path:

1. `.agents/_tools/test-continuity-portability-w6.py`;
2. `.agents/_tools/test-continuity-portability-w6-dependency-order.py`;
3. `docs/evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md`;
4. `docs/evolution/aos-15/phase-charter.md`;
5. `docs/roadmap.md`;
6. `docs/context/current-status.md`.

Ba focused proof module P1b1–P1b3 là read-only evidence. Conservative test churn tối
đa `300` dòng và executable integration assertion budget tối đa `20`. Selector phải
PASS đúng `1/1`; mixed aggregate phải báo `2 pass / 4 deferred` và expected exit `2`,
không nâng shard khác. Mỗi worker tối đa `120s`, heartbeat `5s`, process-tree kill,
zero retry; node có Final Review, content commit và handoff riêng. Chỉ P1b4 được tính
là behavior gate dependency-order PASS và mới mở P1c.

Generated/application scope chung của từng node gồm working manifest, active-task
ledger, context manifest, hot/warm store, Project Memory projection và handoff
receipt. Planning task `aos15-w6-p1b-capacity-split` chỉ ghi bốn durable doc path,
`0` source/test/schema churn và `0` executable case; documentation/phase-review
timeout tối đa `60s`, Context Memory timeout `120s`, rồi handoff độc lập trước P1b1.

Risk còn lại: staged catalog validation phải dùng cùng shape/edge semantic với
continuity doctor mà không chạy doctor trên live tree; P1b1/P1b2 sở hữu mitigation
và parity acceptance này. Black-swan catalog lớn vẫn chịu policy bounds; không node
nào được nâng max entry/byte hoặc timeout. Rollback là quay lại content commit gần
nhất của từng child task; parent index không chứa production byte để rollback.

## P1b capacity-split Final Review checkpoint

Task planning-only giữ đúng bốn non-generated durable doc path, `0` source/test/schema
churn và `0` executable case. Final Review đối chiếu toàn bộ diff với Capacity Gate,
authority boundary và dependency sequence:

- inventory bind base `66b9349`; không production, schema, W5 shard hoặc W6 shard
  byte nào bị sửa;
- contradiction search không còn trạng thái P1a2d “awaiting handoff”, không còn P1b
  blocked bởi P1a2d, và bốn child node có outcome/scope/budget/handoff riêng;
- documentation-governance và phase-review contract đều PASS `6/6`;
- working manifest `aos15-w6-p1b-capacity-split-working` có `263/263` entry, không
  missing/extra/changed/unclassified; lifecycle và Adapter đều `BOUND`;
- mọi verification command dùng hard timeout tối đa `120s`, heartbeat `5s`,
  process-tree kill và zero automatic retry; `git diff --check` sạch.

Verdict: **PASS** cho planning/capacity split. Không behavior gate mới được tính
PASS; dependency-order vẫn deferred. P1b1 chỉ được mở sau content commit, Context
Memory continuation và durable handoff của task planning này.

Planning task đã content/handoff/refresh tại
`471216b`/`f74474d`/`90e21fa`, receipt
`handoff-280cec118675567251b3cfd1`; điều kiện mở P1b1 đã được thỏa.

## P1b1 Final Review checkpoint

Primitive và focused proof giữ đúng hai source/test path, tổng `319/320` dòng và
không đọc/ghi filesystem. Stable Kahn order chỉ nhận `requires`/`generated-from` làm
edge; canonical path + entry ID là tie-break. Dangling reference, cycle toàn graph,
duplicate catalog identity, ambiguous mapping, unknown target reference hoặc output
không phải exact permutation đều fail closed. Focused proof PASS `10/10`;
`py_compile`, Ruff check/format và Pyright trên đúng hai file đều PASS. Restore
plan/apply/schema và W6 registry chưa đổi; `dependency-order` vẫn deferred đến P1b4.
Toàn bộ command dùng watchdog `120s`, heartbeat `5s`, process-tree kill và zero
retry. Working manifest có `265/265` entry, không missing/extra/changed/unclassified;
documentation-governance và phase-review đều PASS `6/6`; lifecycle và Adapter
`BOUND`; `git diff --check` sạch. Final Review toàn diff không có blocking finding:
**PASS**. Tại checkpoint này P1b2 còn bị chặn đến content commit, continuation và
durable handoff P1b1.

P1b1 sau đó đã content/handoff/refresh tại
`f17f484`/`82117fb`/`46703d2`, receipt
`handoff-004a5ef6561428a0d22cb3e4`; điều kiện mở P1b2 đã được thỏa.

## P1b2 local verification checkpoint

Restore plan đã bind projection `target_execution_order` tách khỏi canonical
`targets`/`target_inventory_sha256`. Projection được dựng lại từ exact staged
catalog entry đã hash-bind; catalog malformed/unbound, dangling edge, cycle,
ambiguous reference mapping và forged/missing order đều fail closed trước write.
Apply vẫn chưa đổi và W6 `dependency-order` vẫn deferred đến P1b4.

Actual source/test/schema churn là đúng `380/380` dòng trên ba path; focused proof
PASS `10/10` trong `7.024s` với watchdog `120s`, heartbeat `5s`, process-tree kill
và zero retry. `py_compile`, test-file Ruff check/format, exact-file Pyright và JSON
schema check đều PASS. Restore owner giữ nguyên đúng tám Ruff finding lịch sử của
baseline, không có finding mới. Hosted Actions không được chạy hoặc claim vì minutes
tạm hết đến ngày 2026-08-01. Working manifest có `266/266` entry, không
missing/extra/changed/unclassified; documentation-governance và phase-review đều
PASS `6/6`; Core PASS, Adapter `BOUND`, `git diff --check` sạch. Final Review xác
nhận đúng bảy non-generated path, apply/receipt/rollback và W6 registry không đổi:
**PASS**. P1b3 chỉ mở sau content commit, continuation và durable handoff P1b2.

P1b2 sau đó đã content/handoff/refresh tại
`76f3372`/`b11d983`/`9d0c391`, receipt
`handoff-075c8297164c8ba80c3bb679`; điều kiện mở P1b3 đã được thỏa.

## P1b3 Final Review checkpoint

Apply dereference `target_execution_order` đã validate thay vì canonical target
inventory. Backup index và receipt target inventory vẫn path-sorted; receipt bind
order projection riêng, còn rollback đi reverse execution order. Forged reversed,
duplicate hoặc unknown plan order bị chặn trước backup/write; receipt thiếu,
duplicate hoặc unknown order entry fail closed.

Actual source/test/schema churn là `268/380` dòng trên ba path với `8/10` focused
case. Focused proof PASS `8/8` trong `12.055s`; injected failure quan sát đúng chuỗi
forward `roadmap → current-status`, rollback `current-status → roadmap` và phục hồi
byte-for-byte. Receipt malformed object cũng fail closed bằng reason code. Existing
W5 restore shard PASS `23/23` trong `51.209s`, một attempt, zero retry. `py_compile`,
test-file Ruff check/format, Pyright và receipt schema JSON đều PASS; restore owner
giữ đúng tám Ruff finding lịch sử của baseline. Hosted Actions không được chạy hoặc
claim đến reset 2026-08-01. Working manifest và Core PASS `267/267`;
documentation-governance và phase-review PASS `6/6`; Adapter `BOUND`,
`git diff --check` sạch. Final Review toàn diff **PASS**. P1b4 vẫn bị chặn đến khi
P1b3 có content commit, Context Memory continuation và durable handoff; W6
dependency-order vẫn deferred đến P1b4.

P1b3 sau đó đã content/handoff/refresh tại
`37169d0`/`1696542`/`6794ec7`, receipt
`handoff-a5027f2a02a2604855baf4dd`; điều kiện mở P1b4 đã được thỏa.

## P1b4 Final Review checkpoint

P1b4 được inventory/claim tại base `6794ec7` với đúng hai test-owner file và bốn
durable authority doc. Baseline registry còn `1 executable / 5 deferred`; selector
`dependency-order` trả expected exit `2` với `W6_CASE_DEFERRED` trước activation.

Implementation chỉ nâng `dependency-order` thành executable và replay tuần tự ba
proof đã handoff: primitive `10/10`, restore-plan contract `10/10`, ordered
apply/receipt/rollback `8/8`. Bốn shard stale-lock, multi-generation, partial-loss và
clean-clone không đổi byte hoặc metadata deferred.

Hai test-owner diff có conservative churn `137/300` và thêm 8 executable validation
predicate, dưới budget `20`. Registry list đúng `6 registered / 2 executable / 4
deferred`, giữ case-set hash
`711c31ab76f6466e26aeaa2c3955a7c796c951a74a1ab852f1d1f9f05ea67a7a`.
Selector `dependency-order` PASS `1/1` trong `18.137s`, đủ ba proof và `28/28`
handed-off case. Mixed aggregate kết thúc expected exit `2` trong `29.202s`, báo
đúng `2 passed / 4 deferred` với `W6_CASE_DEFERRED`. Mọi worker có một attempt,
zero retry, closed streams, không protocol error hoặc timeout.

`py_compile`, Ruff check/format và Pyright exact-file đều PASS. Hosted Actions không
được chạy hoặc claim đến reset 2026-08-01. Working manifest và Core PASS `267/267`;
documentation-governance và phase-review PASS `6/6`; Adapter `BOUND`,
`git diff --check` sạch. Final Review toàn diff **PASS**. P1c chỉ mở sau content
commit, Context Memory continuation và durable handoff P1b4.

P1b4 sau đó đã content/handoff/refresh tại
`81d2103`/`db4f624`/`d6040c3`, receipt
`handoff-014eaaad9d8d5fd463291993`; điều kiện inventory P1c đã được thỏa.

## P1c Capacity Gate và sub-plan bắt buộc

Read-only inventory tại base `d6040c3` trả **STOP_AND_SPLIT** trước mọi
production/test mutation. Bốn owner trực tiếp dài `2.505` dòng Context Memory,
`1.704` dòng Continuity transaction, `1.423` dòng portability facade và `1.268`
dòng portability foundation. Sáu regression/registry owner liên quan dài thêm
`3.832` dòng, đưa vùng đọc trực tiếp lên `10.732` dòng. Một task chung vừa phải đổi
lock semantics của ba runtime domain, vừa chứng minh crash recovery, vừa activate
integration shard; nó vượt một behavior concern và không thể review trong trần
`500` dòng.

Finding kiến trúc là các lock hiện tại chỉ dùng empty-file `O_EXCL`: file tồn tại
không chứng minh owner còn sống, còn file stale không thể phân biệt an toàn với live
legacy owner. TTL hoặc PID-only takeover bị loại vì có thể cướp live owner hoặc sai
khi PID reuse/clock drift. P1c chọn stable lock file với kernel advisory exclusion
(`fcntl` trên POSIX, `msvcrt` trên Windows) và bounded owner metadata chỉ để chẩn
đoán. Kernel lock là liveness authority: file còn nhưng kernel lock đã rơi sau crash
được acquire rồi overwrite metadata; live owner không thể bị takeover. Legacy empty
lock không có kernel/owner evidence phải fail closed thay vì đoán stale. Transaction
receipt/status vẫn là authority riêng; lock metadata không bao giờ được diễn giải
thành apply complete.

P1c trở thành parent index không executable, chia thành hai sub-plan ngắn:

### P1c-L — lock contract, tối đa ba node

1. `P1c1` tạo shared kernel-backed primitive và focused primitive shard. Exact
   non-generated scope tối đa sáu path, conservative source/test churn tối đa `320`,
   focused case tối đa `10`.
2. `P1c2a` chỉ migrate Context Memory acquire/release và một focused shard mới;
   không thêm case vào `test-context-memory.py` dài `1.640` dòng. Scope tối đa sáu
   path, churn tối đa `260`, focused case tối đa `8`.
3. `P1c2b` chỉ migrate Continuity transaction acquire/release và một focused shard
   mới. Scope tối đa sáu path, churn tối đa `260`, focused case tối đa `8`.

### P1c-P — portability integration, tối đa hai node

1. `P1c3` bind portability coordinator vào ba kernel-backed domain lock theo fixed
   order, release reverse order, fail closed path/link/runtime unsafe và chứng minh
   crash-after-acquire không tạo receipt giả-complete. Scope tối đa bảy path, churn
   tối đa `340`, focused case tối đa `10`.
2. `P1c4` chỉ activate `stale-lock`, replay read-only proof từ P1c1/P1c2a/P1c2b/P1c3
   và giữ `multi-generation`, `partial-loss`, `clean-clone` deferred. Conservative
   test churn tối đa `300`, integration assertion tối đa `20`.

Mỗi node dùng watchdog `120s`, heartbeat `5s`, process-tree kill và zero retry; có
Final Review, content commit, durable handoff và Context Memory refresh riêng. Ba
lock engine Control Center, Genesis và Capability Lifecycle không thuộc portability
lock set của gate này nên không được hấp thụ vào P1c; adoption rộng hơn cần task khác
thay vì nới scope. Planning checkpoint chỉ được sửa bốn durable authority doc, có
`0` source/test/schema churn và `0` executable case; P1c1 chỉ mở sau planning
handoff.

Claim planning đầu tiên đã fail closed trước doc commit vì thiếu working-manifest
path; receipt `handoff-91a306885de229d5a0790263` xác nhận không source/test/schema
hoặc durable doc byte nào bị đổi. Corrected claim `aos15-w6-p1c-capacity-split-r1`
trên base `b558a7d` bao gồm exact working manifest và generated lifecycle scope.

P1c planning sau đó đã content/handoff/refresh tại
`a0e872e`/`3756cfd`/`d4dc025`, receipt
`handoff-ada524619129329a5aee6bbc`. P1c1 được claim tại base `d4dc025` với đúng hai
code/test owner mới và bốn durable authority doc, không chạm consumer Context
Memory, Continuity hoặc portability coordinator.

## P1c1 Final Review checkpoint

Primitive mới giữ stable lock file, dùng kernel advisory exclusion làm liveness
authority (`flock` trên POSIX, `msvcrt` trên Windows) và ghi metadata tối đa `1.024`
byte chỉ để chẩn đoán. Live owner trả `TRANSACTION_LOCK_BUSY`; kernel lock tự rơi
sau process crash nên valid stable file được reacquire và metadata được overwrite.
Legacy empty/corrupt lock thiếu evidence trả
`TRANSACTION_LOCK_LEGACY_UNVERIFIED`; không TTL/PID takeover và release không unlink
stable file.

Hai code/test owner có conservative churn `318/320` và focused shard PASS `10/10`
trong một attempt, zero retry, không timeout. `py_compile`, Ruff format/check và
Pyright exact-file PASS. W6 registry vẫn đúng `6 registered / 2 executable / 4
deferred`; selector `stale-lock` kết thúc expected exit `2` với
`W6_CASE_DEFERRED`, closed streams và không protocol error. Working manifest/Core
PASS `269/269`, documentation/phase-review PASS `6/6`, Adapter `BOUND`, diff check
sạch; Final Review toàn diff **PASS**. P1c1 đã content/handoff/refresh tại
`65aa806`/`7a1d7e4`/`9667ff4`, receipt
`handoff-f616322327fb46f33f234b13`; không hosted Actions nào được chạy hoặc claim.

## P1c2a Final Review checkpoint

P1c2a được claim trên base `9667ff4` với đúng hai code/test owner và bốn durable
authority doc. Context Memory `apply` dùng shared primitive với owner
`context-memory-apply`, giữ stable `apply.lock`, release chỉ nhả kernel lock và không
unlink file. Live owner giữ reason tương thích `TRANSACTION_BUSY` đồng thời trả
kernel evidence `TRANSACTION_LOCK_BUSY`; legacy empty/corrupt metadata fail closed
với `TRANSACTION_LOCK_LEGACY_UNVERIFIED` trước mọi target write hoặc receipt.

Conservative source/test churn là `199/260`, focused shard `6/6`, Context Memory
acceptance `55/55`; mọi invocation có watchdog `120s`, heartbeat `5s`, process-tree
kill và zero retry. `py_compile`, Ruff lint và Pyright exact-file PASS; shard mới
PASS Ruff format check. Whole-file format check của monolith phản ánh baseline cũ
chưa được formatter hiện tại chuẩn hóa, nên auto-format gây scope explosion đã bị
dừng và byte ngoài patch được khôi phục trước test. Supplemental task-scope suite
trả `7/8` vì fixture cố continue task P1a1r đã `handed-off` ngay tại `HEAD`; đây là
fixture lịch sử out-of-scope, không phải lock regression. W6 registry giữ `6/2/4`,
selector `stale-lock` vẫn expected exit `2`/`W6_CASE_DEFERRED`, one attempt, closed
streams và không timeout. Working manifest/Core `270/270`,
documentation/phase-review `6/6`, Adapter `BOUND`, diff check sạch; Final Review
toàn diff **PASS**. P1c2a đã content/handoff/refresh tại
`09df4e2`/`0ad9b44`/`ced55fb`, receipt
`handoff-a80baac58276abca14c21a04`; không hosted Actions nào được chạy hoặc claim.

## P1c2b Final Review checkpoint

P1c2b được claim trên base `ced55fb` với đúng hai code/test owner và bốn durable
authority doc. Continuity `apply` dùng shared primitive với owner
`continuity-apply`, giữ stable `apply.lock`, release chỉ nhả kernel lock và không
unlink file. Live owner giữ reason tương thích `CONTINUITY_TRANSACTION_BUSY` đồng
thời trả kernel evidence `TRANSACTION_LOCK_BUSY`; legacy empty/corrupt metadata fail
closed với `TRANSACTION_LOCK_LEGACY_UNVERIFIED` trước mọi target write hoặc receipt.
Rollback vẫn xóa catalog/projection/receipt chưa hoàn tất, giữ verified backup
evidence và nhả kernel lock để lần apply kế tiếp có thể acquire.

Conservative source/test churn là `204/260`. Focused shard lần đầu `5/6` do assertion
test hiểu sai contract giữ verified backup; chỉ test được sửa, production không bị
nới, và lượt sạch sau remediation PASS `6/6`. Continuity regression giữ baseline và
post-change `16/16`; `py_compile`, Ruff import lint, Pyright `0 errors` và shard mới
Ruff check/format đều PASS. Hai debt whole-file production `F401`/`BLE001` có sẵn
không bị hấp thụ. Mọi invocation có watchdog `120s`, heartbeat `5s`, process-tree
kill và zero retry. W6 registry giữ `6/2/4`; selector `stale-lock` expected exit
`2`/`W6_CASE_DEFERRED`, one attempt, closed streams và không timeout. Working
manifest/Core `271/271`, documentation/phase-review `6/6`, Adapter `BOUND`, diff
check sạch; Final Review toàn diff **PASS**. P1c3 chỉ mở sau content commit,
continuation và durable handoff P1c2b; không hosted Actions nào được chạy hoặc claim.

## P1c3 Final Review checkpoint

P1c3 được claim trên base `5922e12` với đúng hai code/test owner và bốn durable
authority doc. Portability coordinator preflight đủ ba owned lock root rồi acquire
kernel-backed stable lock theo thứ tự portability → Context Memory → Continuity và
release theo chiều ngược lại. Owner metadata giữ đúng domain; live owner vẫn trả
compatibility reason `PORTABILITY_TRANSACTION_BUSY`, legacy empty/corrupt fail closed
với `TRANSACTION_LOCK_LEGACY_UNVERIFIED`, còn path/link/runtime unsafe giữ
`PORTABILITY_RUNTIME_UNSAFE`. Stable lock file không bị unlink và process crash giải
phóng kernel ownership mà không tạo receipt giả-complete.

Conservative source/test churn là `304/340`; focused shard PASS `7/7`. Path-security
lần đầu `8/9` vì portability stable file được tạo trước khi phát hiện downstream
Context Memory root là symlink. Production được siết bằng preflight cả ba parent
trước lock write; không nới test, lượt remediation PASS `9/9`. Export regression
PASS `32/32`, retention/archive PASS `17/17`; `py_compile`, Ruff import lint, Pyright
`0 errors` và shard mới Ruff check/format đều PASS. Mọi invocation có watchdog
`120s`, heartbeat `5s`, process-tree kill và zero retry. W6 registry giữ
`6 registered / 2 executable / 4 deferred`; selector `stale-lock` trả đúng exit `2`
với `W6_CASE_DEFERRED`, one attempt, closed streams và không timeout. Working
manifest/Core PASS `272/272`, documentation/phase-review PASS `6/6`, lifecycle và
Adapter `BOUND`, diff check sạch; Final Review toàn diff
**PASS_AFTER_REMEDIATION**. P1c4 vẫn bị chặn đến content commit, continuation và
durable handoff P1c3; không hosted Actions nào được chạy hoặc claim.

P1c3 đã content/handoff/refresh tại `167f5fa`/`8293ed6`/`712b311`, receipt
`handoff-ae3e82d44d07d7228d531666`. P1c4 được claim trên base `712b311` với đúng hai
test-owner file và bốn durable authority doc; không sửa production. Shard
`stale-lock` replay bốn proof đã handoff: kernel primitive `10/10`, Context Memory
adoption `6/6`, Continuity adoption `6/6` và portability coordination `7/7`.
Selector PASS `1/1` với `4/4` proof; registry giữ đúng sáu case và chuyển duy nhất
stale-lock thành executable, thành `3 executable / 3 deferred`. Mixed aggregate trả
expected exit `2` với `3 passed / 3 deferred` và reason `W6_CASE_DEFERRED`; mọi
worker một attempt, zero retry, closed streams, không protocol error và không
timeout. Conservative test churn `147/300`; `py_compile`, Ruff check/format và
Pyright exact-file đều PASS. Ba deferred shard multi-generation, partial-loss và
clean-clone giữ nguyên byte hash. Working manifest/Core PASS `272/272`,
documentation/phase-review PASS `6/6`, lifecycle và Adapter `BOUND`, diff check
sạch; Final Review toàn diff **PASS**; không hosted Actions nào được chạy hoặc
claim.

P1c4 đã content/handoff/refresh tại `320e47b`/`9f562ee`/`cf7cbce`, receipt
`handoff-9c82e04e243a13453fccddff`. Stale-lock gate vì vậy đã đóng; ba shard
`multi-generation`, `partial-loss` và `clean-clone` vẫn deferred đúng byte hash.

## P2a Capacity Gate và sub-plan bắt buộc

### Inventory và quyết định

P2a được mở inventory-only tại base
`cf7cbce2659cf4ec0f7a9ed2b5a0ab6133bdd611`. Direct owner/regression surface gồm
`14` path với `9.631` dòng: Continuity doctor `1.364`, transaction service `1.710`,
export `1.517`, restore `1.772`, bốn regression owner `736/423/776/719`, catalog
schema `198`, transaction receipt schema `116`, migration registry `26`, project
template `19`, application-owned catalog `218` và deferred integration shard `37`.
Phạm vi này vượt cả ceiling `12` writable path lẫn `500` non-generated diff line;
quyết định bắt buộc là **STOP_AND_SPLIT**, trước mọi source/test/schema mutation.

Contract hiện tại chỉ có provider
`builtin:continuity-catalog-draft-v0-to-v1`, current catalog generation là `1` và
transaction lookup trực tiếp hop `(source_generation, 1)`. Vì generation phải tăng
đơn điệu, không thể chứng minh trung thực “ít nhất hai registered hop” khi target vẫn
là generation `1`. Export còn pin catalog generation `1`; receipt chỉ giữ một
`migration_id`, còn `unknown_fields_sha256` chưa được tạo từ payload thực. Do đó P2a
phải có explicit generation-2 contract; không được fake hop, relabel generation
hoặc nới assertion để làm shard xanh.

Constitution First giữ owner/maintainer dài hạn làm primary user. Observable success
là một registered two-hop path bảo toàn exact critical set, provenance và bounded
unknown extension; future generation không hỗ trợ phải fail closed mà giữ nguyên
source bytes; rollback phải phục hồi exact pre-apply state. W4 one-hop là capability
nền, chưa đạt gate này. Generic migration framework, payload database hoặc duplicate
authority là mission drift và nằm ngoài P2a.

Architecture challenge khóa các guard sau:

- generation `2` phải là contract explicit, không suy diễn ngầm từ registry;
- provider là pure, deterministic; path phải unique, acyclic, tối đa `8` hop và
  ambiguous/missing/cycle/unsupported đều fail closed;
- toàn chain được tính trong memory trước write; apply dùng một verified backup, một
  atomic catalog+projection transaction và một receipt, không ghi intermediate
  generation;
- plan/receipt giữ ordered migration path và evidence cho bounded unknown extension;
- unknown field chỉ được bảo toàn trong non-authoritative migration extension
  envelope có catalog byte budget và recursive secret/forbidden-payload scan; field
  tùy ý unsafe hoặc over-budget fail closed, source bytes vẫn còn trong backup;
- future unsupported generation không bị downgrade hoặc rewrite.

Planning checkpoint `aos15-w6-p2a-capacity-split` chỉ được sửa bốn durable authority
doc cùng working manifest/generated Context Memory; source/test/schema churn là `0`,
executable case là `0`. P2a1 chỉ được claim sau content commit, continuation,
durable handoff và Context Memory refresh của planning checkpoint.

### P2a-G — generation contract, tối đa hai node

1. `P2a1` tạo pure migration-chain primitive và focused test riêng; chỉ dùng
   registry fixture, chưa đổi current schema hoặc apply. Unique acyclic path,
   deterministic selection/fail-closed và max `8` hop. Scope tối đa `8`
   non-generated path, conservative source/test churn `300`, focused case tối đa
   `10`.
2. `P2a2` là parent index không executable cho explicit generation-2 contract và
   doctor compatibility. Inventory sau P2a1 phải áp dụng Capacity Gate riêng; parent
   này không được dùng để sở hữu đồng thời schema, doctor, template và mọi regression
   owner.

### P2a-T — transaction path, tối đa ba node

1. `P2a3a` bind registered multi-hop chain/provider planning vào transaction service
   và focused planner shard; chưa apply, chưa sửa receipt và chưa materialize
   canonical catalog. Scope tối đa `8` path, churn tối đa `340`, focused case tối đa
   `10`.
2. `P2a3b` thực thi atomic multi-hop apply/rollback và mở rộng receipt schema cho
   ordered path cùng unknown-extension evidence. Full chain phải được compute trước
   write; đúng một backup, một transaction, không intermediate state. Scope tối đa
   `8` path, churn tối đa `380`, focused case tối đa `10`.
3. `P2a3c` dùng reviewed plan/apply từ hai node trước để migrate riêng
   application-owned canonical catalog. Đây là project/context mutation task; không
   sửa source code và không giấu materialization trong implementation commit.

### P2a-P — portability consumers, tối đa hai node

1. `P2a4a` bỏ pin generation `1` ở export bằng generation-aware admission, giữ exact
   manifest/catalog generation và bounded extension evidence. Chỉ một source owner
   cùng focused test; scope tối đa `8` path, churn tối đa `300`, focused case tối đa
   `10`.
2. `P2a4b` validate restore generation/path/extension trước write và giữ unsupported
   source fail closed. Chỉ một source owner cùng focused test; scope tối đa `8` path,
   churn tối đa `320`, focused case tối đa `10`.

### P2a-I — integration activation, một node

`P2a5` chỉ activate shard `multi-generation` bằng replay các proof đã handoff, giữ
`partial-loss` và `clean-clone` deferred. Scope implementation chỉ gồm hai test-owner
file, test churn tối đa `300`, integration assertion tối đa `20`. P2b vẫn bị chặn
đến handoff P2a5; P2c vẫn bị chặn bởi P2b.

Mọi node P2a dùng watchdog `120s`, heartbeat `5s`, process-tree kill, zero retry;
có Final Review, content commit và durable handoff độc lập. Vượt bất kỳ ceiling nào
phải `STOP_AND_SPLIT` tiếp; parent P2a không bao giờ trở thành mega-claim. Không chạy
hoặc claim GitHub-hosted Actions trong cửa sổ exhausted-minutes.

Planning diff giữ đúng `8` path đã claim: bốn durable authority doc, working
manifest và ba generated Context Memory projection; không có source/test/schema
path. `git diff --check` và JSON parse PASS; working manifest/Core `272/272`,
documentation-governance `6/6`, phase-review `6/6`, lifecycle/Adapter `BOUND`.
Mọi gate một attempt, watchdog không timeout và không retry. Final Review toàn
planning diff **PASS**. Planning đã content/handoff/refresh tại
`5eb6c46`/`7c46830`/`2ef68cc`, receipt
`handoff-c9b9fd61c604d7c239b1b9bc`.

## P2a1 implementation checkpoint

P2a1 được claim trên clean base `2ef68cc` với đúng hai code/test owner mới và bốn
durable authority doc; migration registry, current schema, transaction service,
export, restore và W6 deferred shard đều read-only. Pure resolver nhận registry
fixture, trả unique source-to-target path theo stable hop order và giữ nguyên field
của entry. Toàn registry fail closed khi input/entry/ID invalid, cycle hoặc
non-monotonic; requested path fail closed khi missing, ambiguous hoặc dài hơn hard
cap `8` hop. Node này chưa bind resolver vào production consumer và không claim
generation-2 support.

Conservative source/test churn hiện `276/300`; focused shard PASS `10/10`.
`py_compile`, Ruff check/format và Pyright exact-file đều PASS sau remediation cơ
học executable bit + một format line. Final Review sau đó thay path enumeration có
nguy cơ tổ hợp bằng bounded dynamic path counting tuyến tính theo graph; clean
focused/static rerun tiếp tục PASS. Mọi invocation có watchdog `120s`, heartbeat
`5s`, process-tree kill và zero retry.

Whole diff giữ đúng `10` path đã claim, tương ứng `6` non-generated path; không có
unexpected path và registry/schema/consumer/deferred shard đều giữ nguyên. Ba shard
deferred còn lại giữ byte hash
`fc31207bd2d1ffff9b5bda7f98b1f0e0cb90907f`,
`627c3e939cc0345f60dc6edcd3e3d00d993ae90b` và
`be6c60431f2ebf6d635a872c92b9fcca0a392ba5`. Working manifest/Core PASS `274/274`,
documentation/phase-review PASS `6/6`, lifecycle/Adapter `BOUND`, diff/JSON check
sạch; Final Review toàn diff **PASS_AFTER_REMEDIATION**. P2a1 đã
content/handoff/refresh tại `bae458d`/`2c388a0`/`d6f8088`, receipt
`handoff-ce7df590c599a6d0209f2ce9`; không hosted Actions nào được chạy hoặc claim.

## P2a2 Capacity Gate và subtask bắt buộc

P2a2 được mở inventory-only trên clean base `d6f8088`. Direct
writable/regression surface tối thiểu gồm catalog schema `198` dòng, Continuity
doctor `1.364`, project template `19`, legacy doctor regression `736`, một focused
generation-contract shard mới và bốn durable authority doc. Tổng cộng là `9`
non-generated path, vượt ceiling riêng `8` path của P2a2; đồng thời schema/template
contract và doctor runtime admission là hai ownership boundary có thể review độc
lập. Quyết định là **STOP_AND_SPLIT** trước mọi
source/test/schema/template mutation.

Read-only caller inventory còn cho thấy `validate_catalog_shape()` được dùng bởi
transaction, portability, export, restore và retention/archive. Nếu đổi generation
admission mà không khóa regression doctor riêng, known generation `1` có thể bị hiểu
sai thành current authority hoặc future generation có thể bị rewrite. Planning
checkpoint `aos15-w6-p2a2-capacity-split` vì vậy chỉ sở hữu bốn durable authority doc
cùng working manifest/generated Context Memory; source/test/schema/template churn
và executable case đều bằng `0`.

P2a2 được thay bằng hai node tuần tự:

1. `P2a2a` — **generation contract**: đổi catalog schema thành explicit generation
   `2`, đặc tả optional `migration_extensions` non-authoritative envelope có tối đa
   `8` hop envelope, bounded key/value shape và SHA-256 evidence field; cập nhật project
   template cùng focused schema-contract shard. Runtime doctor, transaction,
   portability, canonical application catalog và deferred W6 shard đều read-only.
   Exact non-generated scope tối đa `7` path (schema, template, focused shard, bốn
   authority doc), conservative contract/test churn tối đa `320`, focused case tối
   đa `8`.
2. `P2a2b` — **doctor admission**: bind generation `2` và extension envelope vào
   read-only doctor, giữ recursive secret/forbidden-payload scan và byte budget;
   known generation `1` trả migration-required/authority unavailable, future
   generation trả unsupported cùng exact preserved source hash. Node cập nhật legacy
   doctor fixture và một focused admission shard, nhưng không sửa transaction,
   export, restore, retention/archive, canonical catalog hoặc deferred W6 shard.
   Exact non-generated scope tối đa `7` path (doctor, legacy regression, focused
   shard, bốn authority doc), conservative source/test churn tối đa `380`, focused
   case tối đa `10`.

Mỗi node dùng watchdog `120s`, heartbeat `5s`, kill toàn process tree, zero retry;
`py_compile`, Ruff check/format, Pyright exact-file và focused shard độc lập. Mỗi node
có Final Review, content commit và durable handoff riêng. P2a3a/P2a4a chỉ mở sau
handoff P2a2b; transaction/portability fail-closed do canonical generation `1` trong
khoảng chuyển tiếp là dependency đã biết, không được nới doctor assertion hoặc sửa
consumer sớm trong P2a2b. Không chạy hoặc claim GitHub-hosted Actions trước reset
minutes ngày 2026-08-01.

Planning diff giữ đúng `8` claimed path: bốn durable authority doc, working manifest
và ba generated Context Memory projection; tương ứng `4` non-generated path và
`0` source/test/schema/template churn. `git diff --check`, JSON parse và exact path
gate PASS; working manifest/Core `274/274`, documentation-governance `6/6`,
phase-review `6/6`, lifecycle/Adapter `BOUND`. Mọi invocation một attempt, không
timeout, không retry; Final Review toàn planning diff **PASS**. Planning đã
content/handoff/refresh tại `d9526ce`/`c899bef`/`d3bfff0`, receipt
`handoff-b4ebb42a5fd7d4de3a3fc032`.

## P2a2a generation-contract implementation checkpoint

P2a2a được claim trên clean base `d3bfff0` với đúng ba contract/test owner và bốn
durable authority doc. Catalog schema nay explicit generation `2`; optional
`migration_extensions` không vào required authority set, có tối đa `8` envelope.
Mỗi envelope strict-field giữ source generation `0..1`, migration ID, SHA-256 của
unknown field map và tối đa `32` field. Value chỉ là scalar bounded hoặc
array/object scalar tối đa `32` item/property; nested payload sâu và unsafe key bị
schema từ chối. Project template chuyển generation `2` với envelope rỗng. Doctor,
legacy regression, transaction, portability, canonical catalog và deferred W6 shard
giữ nguyên.

Conservative contract/test churn `181/320`; focused shard PASS `8/8`. Official JSON
Schema Draft 2020-12 meta-validation PASS; hai valid instance được nhận và bốn invalid
instance (generation `1`, hơn `8` envelope, unsafe key, nested payload sâu) bị từ
chối. Legacy Continuity regression giữ PASS `36/36`. `py_compile` và Pyright
exact-file PASS; Ruff lần đầu phát hiện một import-order finding, remediation chỉ
organize import/format đúng shard mới, clean rerun check/format PASS. Mọi invocation
dùng watchdog `120s`, heartbeat `5s`, kill-tree, zero retry; implementation
verification hiện **PASS_AFTER_REMEDIATION**, chờ Final Review toàn diff.

Final Review remediated hai overclaim tài liệu/test: đổi “self-hashed” thành
“mang SHA-256 evidence” vì content-hash matching thuộc runtime P2a2b, và đổi nhãn
planning task cũ từ “hiện tại” thành historical. Whole diff giữ đúng `11` claimed
path, tương ứng `7` non-generated path; không có unexpected path. Doctor, legacy
test owner, transaction, portability, canonical catalog và deferred shard giữ
nguyên; ba deferred blob hash vẫn
`fc31207bd2d1ffff9b5bda7f98b1f0e0cb90907f`,
`627c3e939cc0345f60dc6edcd3e3d00d993ae90b` và
`be6c60431f2ebf6d635a872c92b9fcca0a392ba5`. Clean final rerun giữ focused
`8/8`, schema/instance gate PASS, legacy `36/36`, static exact-file PASS,
documentation/phase `6/6`, working manifest/Core `275/275`, lifecycle/Adapter
`BOUND`, diff/JSON/scope gate sạch. Final Review toàn diff
**PASS_AFTER_REMEDIATION**. P2a2a đã content/handoff/refresh tại
`da3349a`/`6bff064`/`b6473c9`, receipt
`handoff-33089512f004989c8ba8ef41`.

## BR bloat-containment interruption

Owner đã ngắt W6 có chủ đích tại exact refresh `b6473c9` vì task ledger, W6 plan,
roadmap, current status và phase charter đang tăng append-only; `load hot` còn trả
toàn bộ terminal task và full doctor lặp Git validation theo evidence reference.
P2a2b chưa được claim và bị freeze đến khi BR0–BR5 handoff.

Audit, challenge, sub-plan registry và exact resume contract thuộc
[`w6-bloat-containment-plan.md`](w6-bloat-containment-plan.md). Lane này không đổi
semantic hoặc writable scope P2a2b; mỗi node có claim, capacity envelope, Final
Review, content commit và handoff riêng.

## Stop conditions

Dừng và tạo handoff thay vì tiếp tục nếu base drift, scope overlap, source vượt
capacity envelope, watchdog không kill được descendant, authority mâu thuẫn hoặc
verification không thể bind exact source. Quyền “full” của owner cho phép thực thi
trong scope, không cho phép bỏ các stop condition này.
