# AOS-15 W6 — Parent registry và current boot card

Trạng thái: **P0–P3c HANDED_OFF; BR5/NAV HANDED_OFF; P3b VERIFIED;
P3c PASS_AFTER_REMEDIATION; AOS-15 RELEASED/HANDED_OFF**

Task authority hiện tại: Context Memory active task hoặc terminal handoff mới nhất

Exact source freeze P3a: `72d5eabb7004ea6dbeac4b4057cf68bc270b8146`

Decision: [`AOS15-D-W6-BOUNDED-001`](../decisions/w6-bounded-execution-strategy.md)

## Vai trò của tài liệu

Đây là parent registry và current boot card của W6, không phải execution diary hay
implementation claim. Chi tiết BR remediation, capacity và resume thuộc
[`w6-bloat-containment-plan.md`](w6-bloat-containment-plan.md); task/handoff state
thuộc Context Memory; phase boundary thuộc `../phase-charter.md`.

Projection 1.530 dòng trước compaction vẫn truy xuất chính xác tại commit
`b6201e0c2343a717ef89da6d8f07501ef758dca0`, Git blob
`91e14e5bc16f89a441b917e35a9f4fa9ff24eb7a`, SHA-256
`d9d9a72a6430ec9b1509ac2cf6b51cd971315bb46cd8992aa35826f167c77558`.
Không tạo bản archive Markdown song song và không xóa receipt/evidence.

## Outcome và boundary W6

W6 phải đóng đúng sáu gate còn lại của AOS-15:

1. Windows reserved-name, case-fold và Unicode path collision;
2. dependency-ordered restore;
3. stale-lock recovery;
4. multi-generation portability;
5. partial-loss recovery;
6. clean-clone release proof.

Non-goal: không mở AOS-16/AOS-17, không tạo actual Genesis, không xây generic backup
product, không refactor owner ngoài nhu cầu trực tiếp của gate và không claim hosted
hoặc cross-platform result từ local simulation.

GitHub Actions CI dùng `workflow_dispatch` thủ công theo quyết định của owner. Không
task W6 nào tự kích hoạt hosted run; local watchdog evidence vẫn bắt buộc và không
được diễn giải thành hosted CI claim.

## Execution contract

- Parent node chỉ làm registry; implementation phải claim child hữu hạn.
- Mỗi task có đúng một behavior concern, tối đa `12` non-generated writable path và
  dự kiến tối đa `500` dòng non-generated diff; chưa ước lượng được thì
  inventory-only.
- Test driver tối đa `20` case; owner trên `1.000` dòng phải shard trước khi thêm
  case.
- Mỗi command có hard timeout tối đa `120s`, heartbeat tối đa `15s`, process-tree
  kill và zero automatic retry.
- Verification dự kiến quá `10` phút phải tách shard; full integration chỉ chạy ở
  release gate phù hợp.
- Mỗi child có capacity envelope, Final Review, content commit và durable handoff
  riêng.
- Vượt một ngưỡng là `STOP_AND_SPLIT`; không tăng ceiling để hấp thụ phát sinh.

## Dependency graph còn hiệu lực

```text
SP0 control plane [done]
  -> SP1 safety contracts [done]
       -> SP2 recovery proofs [done]
            P2a multi-generation [done]
              -> P2b partial-loss [done]
                -> P2c clean-clone [done]
                  -> SP3 release
                       P3a local integration + source freeze [handed off]
                         -> P3b0 hosted authority inventory [handed off]
                           -> P3b run #107 [failed; zero rerun]
                             -> P3b1 hosted timeout sharding [handed off]
                               -> P3b2 compact CI observation plan [handed off]
                                 -> P3b2a compact result producer [STOP_AND_SPLIT]
                                   -> P3b2a1 primitive isolation [handed off]
                                   -> P3b2a2 eval binding [STOP_AND_SPLIT]
                                      -> P3b2a2a runner binding [handed off]
                                      -> P3b2a2b integration acceptance [handed off]
                                   -> P3b2a3 portability binding [handed off]
                                 -> P3b2b workflow summary binding [handed off]
                                 -> P3b authorized hosted evidence [verified by run #116]
                           -> P3c cumulative review + AOS-15 closeout [handed off]
```

SP2 dùng contract ổn định từ SP1. P2c phụ thuộc P2a và P2b. SP3 đã đóng sau P3c;
AOS-16 đủ dependency nhưng chỉ được mở bằng task claim riêng theo governance.

## Parent registry

### SP0 — Control plane

| Node | Outcome | Trạng thái bền vững |
| --- | --- | --- |
| P0a | Governance, decision và parent index | Handed off `e27fb87` |
| P0b | Capacity enforcement projection | Handed off `398e6f9` |
| P0c1 | Shared bounded supervisor, giữ W5 parity | Handed off `dbb1c21` |
| P0c2 | Sáu W6 shard ở trạng thái deferred | Handed off `8fdce61` |

### SP1 — Safety contracts

| Nhóm | Nodes | Outcome | Trạng thái bền vững |
| --- | --- | --- | --- |
| Windows path | P1a1r, P1a2a–P1a2d | Portable-path primitive, producer/consumer admission và shard activation | Handed off; cuối `3d821f0` |
| Dependency order | P1b1–P1b4 | Stable order, plan/apply/rollback và shard activation | Handed off; cuối `db4f624` |
| Stale lock | P1c1, P1c2a, P1c2b, P1c3, P1c4 | Kernel lock, consumer binding, recovery và shard activation | Handed off; cuối `9f562ee` |

### SP2 — Recovery proofs

| Node | Outcome | Trạng thái/Dependency |
| --- | --- | --- |
| P2a | Parent index multi-generation | Handed off `7c46830` |
| P2a1 | Pure bounded migration-chain primitive | Handed off `2c388a0` |
| P2a2 | Parent split generation contract/doctor admission | Handed off `c899bef` |
| P2a2a | Generation-2 schema, extension envelope và template | Handed off `6bff064`; refresh `b6473c9` |
| P2a2b | Doctor admission và `MIGRATION_REQUIRED` semantics | Handed off `d138381`; refresh `b6ae6d7` |
| P2a3a | Parent split cho registered chain và transaction planning | Handed off `0937daf`; refresh `eef415b` |
| P2a3a1 | Register generation 1→2 provider và expose bounded chain inventory | Handed off `ee74c62`; refresh `ca766c4` |
| P2a3a2 | Parent split cho ordered plan validation và generation-2 target planning | Handed off `28950cd`; refresh `1135f4a` |
| P2a3a2a | Admit + validate ordered migration-path evidence cho target generation 2 | Handed off `f0aa21e`; refresh `0b725ea` |
| P2a3a2b | Compute full chain in memory và create generation-2 transaction target/plan | Handed off `8943c2d`; refresh `33f84f9` |
| P2a3a3 | Admit generation 2 trong transaction catalog initialization | Handed off `dbfa14e`; refresh `0e4ea66` |
| P2a3b | Parent atomic multi-hop apply/rollback và ordered receipt | Handed off `339ac33`; refresh `de3a2ab` |
| P2a3b1a | Admit ordered migration fields trong receipt contract | Handed off `1206b98`; refresh `caf72e7` |
| P2a3b1b | Validate ordered generation-2 migration receipt | Handed off `99e1c66`; refresh `65e82c1` |
| P2a3b1c | Admit additive ordered fields trong Core receipt JSON Schema | Handed off `53d3617`; refresh `97f2991` |
| P2a3b2 | Emit ordered path/hash trong apply receipt | Handed off `1d1184f`; refresh `d7c9a5d` |
| P2a3b3a | Reconcile generation-2 initialize/apply/rollback acceptance | Handed off `874e2d7`; refresh `34ad3d0` |
| P2a3b3b | Prove atomic multi-hop apply/rollback và ordered receipt end-to-end | Handed off `c739c7e`; refresh `1be8173` |
| P2a3c | Parent split cho repair, rollback và canonical state transition | Handed off `98d1df3`; refresh `4d012c7` |
| P2a3c1 | Admit generation-2 refresh/repair compatibility | Handed off `2f75f3b`; refresh `aa85819` |
| P2a3c2 | Admit rollback về predecessor `MIGRATION_REQUIRED` | Handed off `30bc1e3`; refresh `315bfb1` |
| P2a3c3a | Apply reviewed canonical generation 1→2 migration | Handed off `974e452`; refresh `da97d58` |
| P2a3c3b | Parent refresh canonical generation-2 authority metadata | `STOP_AND_SPLIT` on claim/self-reference ordering |
| P2a3c3b0 | Admit exact claim-only Git edge trong active-task freshness | Handed off at `90468d6`; refresh `d83b537` |
| P2a3c3b1 | Apply generation-2 canonical authority refresh | Handed off `dc661e9`; refresh `58b072e` |
| P2a4a | Export generation/extension admission | Handed off `ad4a1cd`; refresh `4bc7836` |
| P2a4b | Restore generation/path/extension validation | Split handed off `1764669`; refresh `cc5257d` |
| P2a4b0 | Strict restore evidence + generation-2 dependency fixture | Handed off `adb5713`; refresh `19ddf9d` |
| P2a5 | Activate riêng `multi-generation` shard | Handed off `ade26a5`; refresh `947334c` |
| P2b | Partial-loss recovery | Handed off `12fefca`; refresh `d2521ee` |
| P2c | Clean-clone recovery proof | Handed off `3516339`; refresh `dd9d426` |

P2a3a1, P2a3a2a, P2a3a2b và P2a3a3 là các child tuần tự, mỗi child có tối đa `8`
non-generated path, đúng một concern, một focused shard tối đa `10` case, watchdog
`120s`, heartbeat `5s`, kill toàn process tree và zero retry. Chúng không apply,
không sửa receipt và không materialize canonical catalog.

### SP3 — Release và closeout

| Node | Outcome | Trạng thái/Dependency |
| --- | --- | --- |
| P3a | Local integration, exact source freeze và bounded aggregate | Handed off `a4a85e7`; refresh `7000232` |
| P3b0 | Inventory authority, terminal dispatch contract và evidence schema | Handed off `2528f5e`; refresh `c7a2db5` |
| P3b | Authorized hosted evidence trên platform bắt buộc | Verified by exact three-platform run #116 |
| P3b1 | Shard hosted eval scheduling/time budget without dropping coverage | Handed off `6905bb4`; refresh `baef727` |
| P3b2 | Plan compact hosted CI observation and staged diagnostics | Handed off `5869efd`; refresh `8dbe334` |
| P3b2a | Compact result producer | `STOP_AND_SPLIT`; claim `f87bb3a`; actual Capacity `526/480` |
| P3b2a1 | Isolate and complete compact-summary primitive | Handed off `eca2df6`; refresh `f2ca488` |
| P3b2a2 | Bind compact summary to eval runner | `STOP_AND_SPLIT`; missing recoverable Capacity admission after mutation |
| P3b2a2a | Isolate eval-runner binding from acceptance expansion | Handed off `3642801`; refresh `aa5378d` |
| P3b2a2b | Add focused CLI integration acceptance and topology edge | Handed off/refreshed; Final Review `PASS` |
| P3b2a3 | Bind compact summary to portability runner | Handed off/refreshed; Final Review `PASS` |
| P3b2b | Bind summaries into hosted workflow | Handed off/refreshed; Final Review `PASS_AFTER_REMEDIATION` |
| P3c | Cumulative Phase Review, release và AOS-15 handoff | `PASS_AFTER_REMEDIATION`; release `2ce2084`/`38a2679`; receipt `handoff-37f6c7033294fc0a38972d41`; handoff `877382b` |

## BR remediation lane

BR lane là interruption có chủ đích, không thay semantic hoặc writable scope của
P2a2b.

| Node | Outcome | Trạng thái bền vững/Dependency |
| --- | --- | --- |
| BR0 | Audit, challenge và freeze/resume authority | Handed off; refresh `d5d5b65` |
| BR1 | File-growth ratchet và capacity admission | Handed off; refresh `1649a86` |
| BR2 | Task Ledger v2, migration và clean-clone proof | Handed off; refresh `ab700c3` |
| BR3 | Bounded load, deep doctor và fail-closed cache | Handed off; refresh `9b08e81` |
| BR4a | Governance inventory và decomposition | Content `018b55a`; handoff `9b77d3d`; refresh `b6201e0` |
| BR4b | Compact W6 plan thành registry/boot card hiện tại | Content `96a3f95`; handoff `5dd431b`; refresh `a19b63d` |
| BR4c | Compact AOS-15 phase charter | Content `5610c7a`; handoff `d9b0fe7`; refresh `04cc5ff` |
| BR4d | Compact riêng section AOS-15 của roadmap | Content `9268060`; handoff `e8c5159`; refresh `556537b` |
| BR4e | Compact current status | Content `c4dcbd9`; handoff `36244a7`; refresh `260dcb5` |
| BR4f | Reconcile authority/link/duplication | Content `07daf98`; handoff `d371d85`; refresh `5ab0b8a` |
| BR5 | Oversized owner decomposition | Handed off qua X1 aggregate closeout; refresh `5b8c5be` |
| NAV | `_tools` topology/cardinality containment | NAV0/NAV1 và ba migration parent NAV-CM/NAV-CP/NAV-DOM đã handoff; NAV-X chỉ mới đủ điều kiện inventory |
| Resume | Inventory/claim lại P2a2b | Blocked by BR5 handoff + NAV-X handoff |

Exact BR child scope, capacity, challenge và resume conditions thuộc bloat plan;
không sao chép checkpoint detail vào đây.

## Current boot card

- W5 final seal: content `e9c386b`; transaction
  `continuity-tx-9f8da7710427d9eb42e65569`; topology complete, `6/6` required
  available, Genesis state-aware `missing`.
- P2a2a đã đóng bền vững: content `da3349a`, handoff `6bff064`, refresh `b6473c9`,
  receipt `handoff-33089512f004989c8ba8ef41`.
- BR4 đã đóng bền vững. BR5 đã hoàn tất tuần tự RS, TX, LC và CL; CL terminal
  handoff là `handoff-50fe06496375783fe29a2f4f`, refresh `ed25d86`.
- X1 aggregate closeout đạt Context Memory `55/55`, restore `23/23`, transaction
  `16/16`, lifecycle `64/64`, capability lifecycle `23/23`; năm topology/facade
  domain đều reachable. Evidence canonical nằm tại
  [X1 aggregate verification](../evidence/aos15-w6-br5-x1-aggregate-verification.json).
- Facade ratchet hiện là Context Memory `1886/1886`, restore `50/1772`, transaction
  `194/1710`, lifecycle `91/1790`, capability lifecycle `149/1710`; X1 không sửa
  source/test và không dispatch hosted CI.
- NAV-CM đã đóng tại `handoff-da97947a191c6b5618e56d65`, handoff commit
  `9219ab3`, refresh `6b637c7`; direct root kết thúc ở `96`.
- NAV-CP đã đóng tại `handoff-976d361777aaf9191a237af6`, content `f212759`,
  handoff `f2228af`, refresh `7352b7a`; direct root kết thúc ở `70`.
- NAV-DOM đã đóng qua G8 tại `handoff-90c01f526477f4553e07eab5`, content
  `97b64dd`, handoff `c7fe7c1`, refresh `5ebbc6c`; direct root hiện là `41`.
- NAV-X đã terminal handoff tại `handoff-14100cd8449d02db6340f7bd`, refresh
  `d4a2987`; direct `_tools` root giữ trần `40` và mở dependency P2a2b.
- P2a2b hoàn tất tại content `c347408`, handoff `d138381`, refresh `b6ae6d7`, receipt
  `handoff-510e76de19042a2069c80b83`.
- Inventory P2a3a tại base `b6ae6d7` thấy tám implementation path/`1.307` dòng nền;
  cộng bốn authority doc thành tối thiểu `12` non-generated path, vượt trần `8`.
  Planning content `ba83283`, handoff `0937daf`, refresh `eef415b`, receipt
  `handoff-a0dae390ae3389d1df1c2480`; P2a3a1 được claim tại `19b61d9`.
- Ba deferred recovery shard giữ blob hash:
  `fc31207bd2d1ffff9b5bda7f98b1f0e0cb90907f`,
  `627c3e939cc0345f60dc6edcd3e3d00d993ae90b`,
  `be6c60431f2ebf6d635a872c92b9fcca0a392ba5`.
- Context Memory task/handoff receipt là runtime authority cho trạng thái task;
  current Git và durable evidence override projection stale.

## P2a2b implementation checkpoint

Final Review: **PASS_AFTER_REMEDIATION**. Doctor nhận generation `2`, kiểm exact
extension shape, SHA-256 của canonical UTF-8 JSON `fields`, recursive forbidden
payload và catalog/profile byte budget; canonical generation `1` trả đúng
`MIGRATION_REQUIRED`, authority unavailable, giữ exact source hash và không ghi byte.
Future generation tiếp tục `UNSUPPORTED` cùng preserved hash.

Focused admission đạt `10/10`, Continuity aggregate `40/40`, generation contract
`8/8` và canonical doctor proof `5/5`. Compile, Ruff, Pyright, documentation/phase
`6/6` + `6/6`, portable paths `12/12`, provenance `10/10`, Capacity `ADMITTED`,
lifecycle/Core `428/428` và diff check đều pass dưới timeout `120s`, heartbeat `5s`;
mỗi invocation một attempt, zero automatic retry. Remediation làm rõ canonical hash
rule và chứng minh key-order independence; không sửa transaction, portability, canonical catalog
hoặc deferred shard. Content `c347408`, handoff `d138381`, refresh `b6ae6d7` đã mở
inventory P2a3a.

## P2a3a capacity checkpoint

Post-BR5 transaction owner đã tách thành catalog inventory, transition planning,
shared contracts, plan validation, hai focused shard và topology; cùng migration
registry tạo tám implementation path. Giữ bốn authority projection khiến claim cũ
thành `12` path nên Final Review inventory kết luận **STOP_AND_SPLIT** trước behavior
mutation.

P2a3a hiện được phân rã thành các node sau:

1. `P2a3a1` — register provider generation `1→2`, bind pure bounded chain primitive
   vào catalog inventory và focused inventory shard; exact bốn implementation path
   cộng bốn authority doc, source/test growth tối đa `220` dòng, data growth tối đa
   `4.096` byte, docs growth tối đa `160` dòng, focused case tối đa `10`.
2. `P2a3a2` — parent scope checkpoint cho ordered plan evidence; initial claim chưa
   mutate source và phải tách tiếp khi inventory thấy `plan_validation.py` có owner
   shard riêng không nằm trong exact scope.
3. `P2a3a2a` — admit metadata contract và validate ordered migration path cho target
   generation `2`; exact `contracts.py`, `plan_validation.py`,
   `test_plan_validation.py` cộng ba authority projection (W6 registry, phase charter,
   current status), source/test churn tối đa `220`, docs churn tối đa `140`, focused
   case tối đa `10`.
4. `P2a3a2b` — compute full provider chain trong memory, tạo target generation `2`
   và bind ordered evidence vào plan; exact `transition_planning.py`,
   `test_transition_planning.py` cộng cùng ba authority projection, source/test churn
   tối đa `260`, docs churn tối đa `140`, focused case tối đa `10`.
5. `P2a3a3` — đổi transaction catalog initialization sang generation `2` và focused
   initializer shard; tối đa hai implementation path cộng bốn authority doc,
   source/test churn tối đa `260`, docs churn tối đa `160`, focused case tối đa `10`.

Constitution First không suy diễn mission hoặc user truth mới khi Project Genesis
vẫn `missing`; boundary kỹ thuật tiếp tục lấy từ roadmap/phase contract đã xác nhận.
Architecture challenge loại ba alternative: giữ claim 12 path vi phạm capacity, bỏ
topology/validation tạo dependency hoặc plan evidence không có owner, và kéo apply
vào planner phá no-write boundary. Risk cần khóa ở child là registry/provider lệch,
path missing/ambiguous/cycle, intermediate generation bị ghi và ordered evidence
không khớp target; mọi lỗi phải fail closed trước write.

Initial verification P2a3a1 phát hiện W4 aggregate dừng trước apply vì initializer
vẫn dựng generation `1`, bị generation-2 shape gate trả
`CONTINUITY_GENERATION_UNSUPPORTED`. Call path này không đi qua registry mới và tồn
tại từ P2a2a/P2a2b; P2a3a1 giữ exact fail-closed/no-write. Finding material được
remediate bằng P2a3a3 thay vì kéo initializer vào current child hoặc bỏ aggregate.

Pre-mutation inventory P2a3a2 phát hiện validator owner có focused shard
`test_plan_validation.py`, trong khi initial exact scope chỉ chứa
`test_transition_planning.py`. Sửa validator mà bỏ shard làm parity proof stale; thêm
shard vào claim phá exact scope và một-shard budget. Final Review vì vậy trả
**STOP_AND_SPLIT** trước source mutation. P2a3a2a sở hữu contract/validator trước;
P2a3a2b chỉ mở sau handoff đó và sở hữu target/plan producer. Roadmap không đổi vì đã
đúng abstraction `chain → plan → initializer`; task detail chỉ thuộc W6 registry,
phase/current projection và Context Memory.

Final Review P2a3a2 scope checkpoint: **STOP_AND_SPLIT**. Whole diff chỉ đổi ba
authority projection và working manifest, zero source/test/data mutation. Documentation
`6/6`, phase review `6/6`, portable paths `12/12`, manifest provenance `10/10`,
Capacity `ADMITTED`, lifecycle/Core `428/428` và diff check pass dưới watchdog
`120s`, heartbeat `5s`, attempt một và zero automatic retry.

Scope split đã đóng tại content `242f73a`, handoff `28950cd`, refresh `1135f4a`,
receipt `handoff-8aaa863fde0fa0b45be207e8`. P2a3a2a đã đóng tại content `456bddd`,
handoff `f0aa21e`, refresh `0b725ea`, receipt
`handoff-623c19f65fecd06b30742cdd`; P2a3a2b được claim tại `02aeca3` trên đúng hai
implementation owner và ba authority projection.

Mỗi child có Final Review, content commit, terminal handoff và Context Memory refresh
riêng. P2a3b+, export/restore, canonical catalog và deferred shard tiếp tục blocked.

Final Review planning diff: **PASS**. Exact scope là bốn authority doc và working
manifest sinh lại; growth `0` source/test, `44/160` documentation, `0` data.
Documentation `6/6`, phase review `6/6`, portable paths `12/12`, manifest provenance
`10/10`, capacity `ADMITTED`, lifecycle/Core `428/428` và diff check đều pass ở
attempt một, zero automatic retry.

## P2a3a1 implementation checkpoint

Final Review: **PASS_AFTER_REMEDIATION**. Migration registry version `2` đăng ký đúng
hai hop `0→1→2`; catalog inventory chỉ nhận provider built-in khớp generation pair và
expose pure `migration_chain()` qua primitive bounded đã handoff. Invalid provider,
missing path và registry error đều fail closed; P2a3a1 không lập plan, apply, sửa
receipt hoặc đổi byte canonical generation `1`.

Focused inventory đạt `10/10`, pure chain `10/10`, canonical/no-write boundary `6/6`,
transition owner `8/8` và initializer owner `8/8`. Compile, Ruff, Pyright, JSON,
documentation/phase `6/6` + `6/6`, portable paths `12/12`, provenance `10/10`,
lifecycle/Core `428/428` và diff check pass dưới watchdog. Capacity `ADMITTED` tại
`48/220` source/test line, `37/160` docs line và `604/4096` data byte. W4 aggregate
diagnostic không được claim pass: nó dừng ở legacy initializer
generation `1`; finding được route sang P2a3a3 và clean suite chạy attempt một, zero
automatic retry.

## P2a3a2a implementation checkpoint

Ordered migration-path contract giữ từ một đến tám hop, generation tăng và liền kề,
ID không lặp, provider thuộc namespace `builtin:` và từng unknown-field hash là
SHA-256 hợp lệ. Generation-2 migrate plan bắt buộc bind canonical path hash, source/
target generation, ordered target extensions và aggregate unknown-field hash; path
trên operation hoặc target khác bị từ chối. Child này không resolve provider chain,
không tạo target/plan, không apply, không sửa receipt và không materialize canonical
catalog; producer P2a3a2b mới sở hữu `migration_chain()` và plan creation.

Final Review: **PASS_AFTER_REMEDIATION**. Focused owner đạt `10/10`; contracts,
transition, inventory, apply, receipt, recovery và initializer owner regressions lần
lượt đạt `8/8`, `8/8`, `10/10`, `8/8`, `8/8`, `8/8`, `8/8`; pure chain `10/10`
và canonical/known-initializer boundary `6/6`. Compile, Ruff, Pyright,
documentation/phase `6/6` + `6/6`, portable paths `12/12`, provenance `10/10`,
lifecycle/Core `428/428`, capacity và diff check pass dưới watchdog.

Remediation chỉ sửa verification scope: W4 migration behavior aggregate phụ thuộc
legacy initializer generation `1`, nên dừng ở exact
`CONTINUITY_GENERATION_UNSUPPORTED` và zero write như finding P2a3a1 đã route sang
P2a3a3; không sửa shard ngoài claim hoặc diễn giải nó thành regression P2a3a2a.
Final supervised suite chạy attempt một, zero automatic retry. Capacity giữ
`ADMITTED` tại `159/220` source/test line, `37/140` documentation line, `0` data và
đúng sáu non-generated path. Context Memory pre-content dự kiến `STALE` vì active
task base/projection chỉ được continue, handoff và refresh sau content commit.

## P2a3a2b implementation checkpoint

Planner resolve toàn bộ registered chain đến generation `2` trước khi tạo plan,
chạy từng built-in provider trong memory và tạo một bounded `migration_extensions`
entry cho mỗi hop. Plan bind exact path/hash, per-hop unknown-field hash và aggregate
hash; reference list cùng critical set phải bất biến. Missing chain, malformed source,
unsupported provider và unknown top-level field đều fail closed trước plan write.
Canonical catalog, apply/rollback, receipt và initializer không thuộc child này.

Final Review: **PASS_AFTER_REMEDIATION**. Focused producer đạt `10/10`; plan
validation, contracts, inventory, pure chain, apply, receipt, recovery và initializer
owner lần lượt đạt `10/10`, `8/8`, `10/10`, `10/10`, `8/8`, `8/8`, `8/8`, `8/8`.
Draft generation `0` đi đúng `0→1→2`, generation `1` đi đúng `1→2`; target hợp lệ,
canonical source không đổi và unknown field không tạo thêm plan. Boundary proof đạt
`6/6`; compile, Ruff, Pyright, documentation/phase `6/6` + `6/6`, portable paths
`12/12`, provenance `10/10`, lifecycle/Core `428/428`, capacity và diff đều pass.

Remediation chỉ thay P2a3a1 proof đã hết hiệu lực—assertion cũ cố định planner chưa
được mở—bằng proof P2a3a2b chứng minh canonical generation `1` tạo valid one-hop plan,
initializer cũ vẫn fail closed và canonical bytes không đổi. Không sửa shard ngoài
claim. Suite chạy attempt một cho mỗi invocation, timeout `120s`, heartbeat `5s` và
zero automatic retry. Capacity `ADMITTED` tại `125/260` source-test line, `30/140`
documentation line, zero data, đúng năm non-generated path và root cardinality `40`.
P2a3a3 đã được mở sau terminal handoff và Context Memory refresh của checkpoint này.

## P2a3a3 implementation checkpoint

Transaction initializer dựng catalog generation `2` với `migration_extensions` rỗng,
giữ bảy reference, revision đầu tiên và Core/profile hash. `plan_initialize()` tạo
target/plan hợp lệ nhưng không ghi catalog hoặc projection trước apply; application-
owned canonical catalog vẫn generation `1` và byte-stable. Apply/rollback, ordered
receipt và canonical migration tiếp tục thuộc P2a3b+.

Final Review: **PASS_AFTER_REMEDIATION**. Focused initializer đạt `9/9`, boundary
proof `6/6`; transition, plan validation, contracts, inventory, pure chain, apply,
receipt và recovery owner regressions đều pass. Hai W4 aggregate lịch sử chỉ dừng ở
assertion generation `1` đã hết hiệu lực (`5/6` và `4/5`); không sửa shard ngoài
claim, và route việc đồng bộ apply/receipt expectation sang P2a3b. Compile, Ruff,
Pyright, documentation/phase, portable paths, provenance, lifecycle/Core, capacity,
canonical no-write và diff check đều pass dưới watchdog `120s`, heartbeat `5s`, một
attempt và zero retry. Capacity giữ `ADMITTED` tại `20/260` source-test line,
`21/160` documentation line, zero data, sáu non-generated path và cardinality `40`.
Content `7b946f3`, handoff `dbfa14e`, refresh `0e4ea66` và receipt
`handoff-bfce54c00610a292fd048377` đã mở inventory P2a3b.

## P2a3b decomposition checkpoint

Inventory post-P2a3a3 xác nhận tám implementation/test path thuộc năm focused shard:
contract, receipt validator, apply engine, initialize/rollback acceptance và migration
failure/atomic acceptance. Cộng bốn authority doc tạo `12` non-generated path, vượt
trần `8`; gộp chúng cũng vi phạm một focused shard/child. Final Review vì vậy trả
**STOP_AND_SPLIT** trước mọi source/test/data mutation.

P2a3b được tách tuần tự như sau:

1. `P2a3b1a` — `contracts.py` + `test_contracts.py`; khai báo receipt migration-path
   fields nhưng chưa validate/emit; tối đa `140` source-test và `100` docs line.
2. `P2a3b1b` — `receipt_validation.py` + owner shard; nhận legacy receipt không có
   path nhưng bắt generation-2 migrate receipt có valid ordered path/hash; tối đa
   `220` source-test và `120` docs line.
3. `P2a3b2` — `apply_engine.py` + owner shard; copy exact reviewed path/hash từ plan
   sang receipt, giữ rollback/cleanup; tối đa `240` source-test và `120` docs line.
4. `P2a3b3a` — riêng `test_initialize_rollback_contracts.py`; reconcile initializer
   target generation `2`, confirmation và rollback-to-unconfigured; tối đa `100`
   source-test và `100` docs line.
5. `P2a3b3b` — riêng `test_migration_failure_contracts.py`; prove `0→1→2` apply,
   ordered receipt, critical-set invariance và byte-exact rollback; tối đa `180`
   source-test và `120` docs line.

Mỗi child giữ đúng một focused shard tối đa `10` case, zero data, watchdog `120s`,
heartbeat `5s`, zero automatic retry, Final Review, content commit, terminal handoff
và refresh riêng. P2a3c+, export/restore, canonical catalog và deferred W6 shard tiếp
tục blocked đến predecessor handoff.

Decomposition verification đạt documentation/phase `6/6` + `6/6`, portable paths
`12/12`, manifest provenance `10/10`, lifecycle/Core `428/428`, zero source/data
mutation và diff sạch. Capacity `ADMITTED` tại `0` source-test, `44/160` docs và `0`
data; supervised suite chạy attempt một, zero retry và không timeout.

## P2a3b1a receipt migration-field contract

P2a3b1a được claim tại `6776620` trên đúng `contracts.py`, focused
`test_contracts.py` và ba authority projection. Contract khai báo riêng tập additive
`TRANSACTION_RECEIPT_MIGRATION_FIELDS` gồm `migration_path` và
`migration_path_sha256`; hai field thuộc plan metadata optional nhưng tách khỏi
`TRANSACTION_RECEIPT_FIELDS`, nên chưa đổi legacy receipt validation hoặc apply
producer trước các owner child kế tiếp. Focused shard đạt `9/9`; child đóng tại
content `87273e9`, handoff `1206b98`, refresh `caf72e7`, receipt
`handoff-714db3b96d69cecc75a9d3e5`.

Final Review cũng tái hiện trên clean archive của base `de3a2ab` một baseline finding
ngoài claim: focused repair/tamper aggregate dừng vì generation-2 initializer đi vào
`plan_refresh("repair")` nhưng `refresh_catalog()` còn chỉ nhận generation `1`, trả
`CONTINUITY_GENERATION_UNSUPPORTED`. P2a3b1a không sửa owner/shard đó; inventory
P2a3c phải nhận hoặc tách generation-2 refresh/repair compatibility trước khi claim
canonical migration hoàn tất.

Final Review P2a3b1a: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng đúng tại
baseline finding ngoài scope; clean-base reproduction và boundary proof thay aggregate
không thuộc owner. Exact final suite đạt focused `9/9`, plan/transition `10/10` +
`10/10`, receipt/apply `8/8` + `8/8`, boundary `4/4`, compile/Ruff/Pyright,
documentation/phase `6/6` + `6/6`, portable `12/12`, provenance `10/10`, canonical
no-write, lifecycle/Core `428/428` và diff. Capacity giữ `ADMITTED` tại `14/140`
source-test line, `39/100` docs line, zero data và cardinality `40`; mọi invocation
dùng watchdog `120s`, heartbeat `5s`, zero automatic retry.

## P2a3b1b ordered receipt validation

P2a3b1b được claim tại `e2f17b7`. Inventory bổ sung
`continuity_transactions/topology.json` vào exact scope vì validator gọi dependency
`valid_migration_path` qua facade MRO; đây là dependency projection của chính owner,
không phải mở rộng behavior. Validator tiếp tục nhận exact legacy receipt không có
additive field. Riêng receipt `migrate` đến generation `2` phải có đúng ordered
`migration_path` và `migration_path_sha256`; path/hash, hai endpoint và aggregate
unknown-field hash đều phải bind chính xác. Additive field trên operation khác hoặc
mọi tamper đã rehash đều fail closed. Focused shard đạt `10/10`.

Final Review P2a3b1b: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng tại aggregate
initialize/rollback `5/6`, đúng baseline generation-2 materialization đã route sang
P2a3b3a/P2a3c; validator boundary `4/4` thay aggregate ngoài exact owner. Final suite
đạt focused `10/10`, contract/plan/transition `9/9` + `10/10` + `10/10`,
apply/recovery `8/8` + `8/8`, compile/Ruff/Pyright, documentation/phase `6/6` +
`6/6`, portable `12/12`, provenance `10/10`, canonical no-write, lifecycle/Core
`428/428` và diff. Capacity giữ `ADMITTED` tại `85/220` source-test line, `37/120`
docs line, zero data và cardinality `40`; exact final invocation dùng watchdog
`120s`, heartbeat `5s`, zero automatic retry.

Core receipt JSON Schema chưa được sửa trong child validator này. P2a3b2 inventory
phải kiểm tra và route schema/producer ownership trước khi emit ordered fields; không
được diễn giải validator admission thành producer hoặc persisted-receipt proof.

P2a3b1b đóng tại content `7043f9d`, handoff `99e1c66`, refresh `65e82c1`, receipt
`handoff-64293ca805e2b1e7c3e7b23d`.

## P2a3b2 schema/producer inventory split

Post-handoff inventory xác nhận `apply_engine.py` và focused `test_apply_engine.py`
là producer owner, nhưng Core
`continuity-transaction-receipt.schema.json` vẫn đặt `additionalProperties: false`
trên exact legacy property set. Aggregate `test_repair_tamper_contracts.py` đồng thời
pin schema properties về `TRANSACTION_RECEIPT_FIELDS`. Gộp schema admission và
producer emission vì vậy chạm hai owner/test boundary; Final Review trả
**STOP_AND_SPLIT** trước source/test/Core mutation. Split checkpoint được claim tại
`c491f11` với zero source/test/data growth; checkpoint đóng tại content `16f8c6b`,
handoff `80453ce`, refresh `198997c`, receipt
`handoff-a931bf082b316504993514d4`.

Execution order mới là `P2a3b1c` schema admission trước `P2a3b2` producer. P2a3b1c
sở hữu Core schema, exact schema-focused proof và assertion schema liên quan trong
repair/tamper aggregate; phải giữ legacy receipt hợp lệ, chỉ yêu cầu hai additive
field cho migrate target generation `2`, và cấm chúng trên receipt khác. P2a3b2 sau
đó chỉ copy exact reviewed `migration_path`/hash từ plan metadata sang receipt và
giữ atomic rollback/cleanup. P2a3b3a+ tiếp tục blocked tuần tự.

## P2a3b1c Core receipt schema admission

P2a3b1c được claim tại `d27b3fa` trên Core receipt schema, schema-owning
repair/tamper shard và ba authority projection. Legacy required set giữ nguyên;
`migration_path` và `migration_path_sha256` chỉ là additive properties. Draft 2020-12
conditional bắt buộc cả hai field cho `migrate` target generation `2` và cấm một
hoặc cả hai field trên mọi receipt khác. Path có `1..8` hop, exact item fields,
`additionalProperties: false`, bounded identifier/provider và lowercase SHA-256.

Vì repair-focused flow còn baseline generation-2 compatibility ngoài child này,
owner shard bổ sung selector `--schema-focused` riêng thay vì che failure đó. Schema
focused đạt `4/4`; official `jsonschema 4.26.0` meta-schema và instance contract đạt
`8/8`, gồm legacy refresh/migrate pass, generation-2 missing/partial evidence fail,
exact evidence pass, evidence trên refresh fail và malformed hop fail.

Final Review P2a3b1c: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng vì `json.tool`
trả schema JSON thay vì worker envelope dù exit code `0`; runtime supervisor wrapper
được sửa và exact suite chạy lại từ đầu, zero automatic retry. Final suite đạt schema
focused/boundary `4/4` + `4/4`, contract/receipt/plan/transition/apply `9/9` + `10/10`
+ `10/10` + `10/10` + `8/8`, JSON/compile/Ruff/Pyright, documentation/phase
`6/6` + `6/6`, portable `12/12`, provenance `10/10`, lifecycle/Core `428/428` và
diff. Official schema validation riêng đạt `8/8`. Capacity giữ `ADMITTED` tại
`160/220` source-test line, `38/120` docs line, zero data và cardinality `40`.

P2a3b1c đóng tại content `903a4ab`, handoff `53d3617`, refresh `97f2991`, receipt
`handoff-7591f599795fe32281128601`.

## P2a3b2 ordered receipt producer

P2a3b2 được claim tại `22bba2b` trên đúng `apply_engine.py`, owner shard và ba
authority projection. Sau khi toàn plan đã qua `validate_plan`, apply chỉ copy exact
`migration_path` và `migration_path_sha256` từ metadata vào receipt khi operation là
`migrate` và target generation là `2`; legacy/non-migrate receipt shape không đổi.
Focused shard đạt `10/10`: persisted generation-2 receipt bind đúng path/hash cùng
aggregate unknown-field hash, còn injected failure ngay sau receipt write vẫn rollback
catalog byte-exact và xóa receipt. Producer không sửa Core schema, validator hoặc
canonical application data.

Final Review P2a3b2: **PASS**. Exact 19-shard suite đạt ngay invocation đầu, zero
automatic retry và không cần remediation: focused producer `10/10`, schema/receipt/
plan/transition/contracts/recovery `4/4` + `10/10` + `10/10` + `10/10` + `9/9` +
`8/8`, producer boundary `4/4`, compile/Ruff/Pyright, documentation/phase `6/6` +
`6/6`, portable paths `12/12`, provenance `10/10`, lifecycle/Core `428/428` và diff.
Capacity giữ `ADMITTED` tại `60/220` source-test line, `36/120` docs line, zero data
và direct `_tools` cardinality `40`.

P2a3b2 đóng tại content `58a4d18`, handoff `1d1184f`, refresh `d7c9a5d`, receipt
`handoff-f198e3aceb5902881870680c`.

## P2a3b3a generation-2 initialize/rollback acceptance

P2a3b3a được claim tại `080e0ab` trên riêng owner shard
`test_initialize_rollback_contracts.py` và ba authority projection. Baseline tái
hiện đúng `5/6`: runtime đã review/materialize initialize target generation `2`, còn
owner assertion vẫn ghim generation `1`. Child chỉ reconcile reviewable plan, durable
catalog/receipt generation `2`, non-migration receipt shape và rollback-to-unconfigured;
không sửa production code, migration-failure shard hoặc repair/tamper aggregate.

Final Review P2a3b3a: **PASS**. Exact 22-shard suite đạt ngay invocation đầu, zero
automatic retry/remediation: focused initialize/rollback `6/6`, catalog initializer/
inventory `9/9` + `10/10`, schema/receipt/plan/transition/contracts/recovery/apply
`4/4` + `10/10` + `10/10` + `10/10` + `9/9` + `8/8` + `10/10`, boundary `4/4`,
compile/Ruff/Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core `428/428` và diff. Capacity giữ `ADMITTED` tại `6/100`
source-test line, `32/100` docs line, zero data và cardinality `40`.

P2a3b3a đóng tại content `8801427`, handoff `874e2d7`, refresh `34ad3d0`, receipt
`handoff-24d12e8093edcdedc4de11c7`.

## P2a3b3b multi-hop apply/rollback acceptance

P2a3b3b được claim tại `d3d1460` trên riêng `test_migration_failure_contracts.py`
và ba authority projection. Owner shard bỏ legacy expectation `0→1`, dựng clean
generation-0 source không mang generation-2 extension, rồi chứng minh apply `0→1→2`
bind exact ordered path/hash và giữ critical set/provenance. Một fixture riêng inject
failure giữa apply chứng minh source bytes được khôi phục và false receipt bị xóa;
focused shard hiện đạt `6/6` từ baseline `4/5`, không sửa production hoặc canonical
catalog.

Final Review P2a3b3b: **PASS_AFTER_REMEDIATION**. Exact 23-shard suite đạt mỗi
invocation với zero automatic retry: owner và regressions cùng boundary đạt `96/96`;
compile/Ruff/Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core `428/428`, capacity và diff đều pass. Capacity giữ `ADMITTED`
tại `35/180` source-test line, `38/120` docs line, zero data và cardinality `40`.
Review chỉ sửa số liệu docs tạm `24` thành exact `38`; không remediation behavior.
Explicit post-success rollback về generation `0` còn bị doctor từ chối vì source cần
migration; P2a3c inventory phải định owner riêng, không thuộc atomic failure proof này.

P2a3b3b đóng tại content `689353e`, handoff `c739c7e`, refresh `1be8173`, receipt
`handoff-f7ebbf2094c7f07fdf61a9a2`.

## P2a3c canonical migration inventory và decomposition

Inventory được claim tại `a8d8494`, chỉ sở hữu ba authority projection và không sửa
source/test/data. Baseline canonical doctor trả `MIGRATION_REQUIRED` generation `1→2`;
reviewed plan giữ exact critical set `7/7`. Apply trên clone tạm đạt generation `2`
và `topology_state=complete`, nhưng chỉ `1/6` required reference available vì metadata
canonical cũ. `plan_repair()` sau migrate vẫn trả `CONTINUITY_GENERATION_UNSUPPORTED`.
Rollback transaction migrate đã thành công cũng trả
`CONTINUITY_APPLY_FAILED_ROLLED_BACK`: post-apply doctor từ chối predecessor
`MIGRATION_REQUIRED`, rồi outer recovery khôi phục generation `2`. Focused repair
aggregate hiện crash `KeyError: backup` sau cùng nguyên nhân generation-2 refresh.

Capacity Gate trả **STOP_AND_SPLIT** vì ba owner boundary và hai canonical state
transition không thể có một checkpoint/recovery path coherent. P2a3c tách tuần tự:

1. `P2a3c1` — `transition_planning.py`, focused `test_transition_planning.py`, repair
   aggregate regression và ba authority docs; nhận generation `2` trong refresh mà
   vẫn reject generation tương lai, tối đa `180` source-test, `120` docs, zero data.
2. `P2a3c2` — apply/receipt-validation owners, hai focused shard tương ứng và ba
   authority docs; cho rollback exact backup về predecessor migration-required nhưng
   không nới doctor cho operation khác, tối đa `180` source-test, `120` docs, zero
   data. Receipt-validation dependency được admit trước mutation của owner này sau
   focused proof phát hiện enum semantic-completeness chưa nhận `migration-required`.
3. `P2a3c3a` — một reviewed canonical migrate transaction với exact plan/backup/
   receipt paths được freeze sau planning; zero source-test, `120` docs, tối đa
   `65536` data bytes. Authority còn stale và P2a4 vẫn blocked.
4. `P2a3c3b` — một generation-2 refresh transaction riêng để cập nhật source
   descriptors và đạt available authority; zero source-test, `120` docs, tối đa
   `65536` data bytes.

Mỗi child có claim, exact writable scope, một focused shard tối đa `10` case hoặc một
canonical transaction, watchdog `120s`, heartbeat `5s`, zero automatic retry, Final
Review, content commit, terminal handoff và refresh riêng. Không child nào kích hoạt
P2a4/P2a5 hoặc hosted CI.

Final Review P2a3c inventory: **PASS**. Exact planning suite đạt documentation/phase
`6/6` + `6/6`, portable paths `12/12`, provenance `10/10`, boundary `5/5`, lifecycle/
Core `428/428`, capacity và diff; watchdog `120s`, heartbeat `5s`, một invocation và
zero automatic retry. Capacity `ADMITTED` tại zero source-test/data,
`61/160` docs và cardinality `40`.

P2a3c inventory đóng tại content `32e7d07`, handoff `98d1df3`, refresh `4d012c7`,
receipt `handoff-b6b1575aac0992238e3cbf64`.

## P2a3c1 generation-2 refresh/repair compatibility

P2a3c1 được claim tại `3c331a8` trên transition-planning owner, focused owner shard,
repair aggregate regression và ba authority projection. `refresh_catalog()` nhận
generation `1` hoặc `2` nhưng vẫn fail closed generation tương lai. Focused shard giữ
đúng `10/10`, thay legacy generation-2 rejection bằng proof refresh metadata thực và
future-generation rejection; repair aggregate từ crash `KeyError: backup` lên `5/5`.
Không sửa repair/apply owner, canonical catalog, projection, backup hoặc receipt.

Final Review P2a3c1: **PASS_AFTER_REMEDIATION**. Exact 24-shard suite đạt mỗi
invocation với zero automatic retry; owner + regressions + boundary `102/102`, compile/Ruff/
Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance `10/10`,
lifecycle/Core `428/428`, capacity và diff đều pass. Capacity `ADMITTED` tại
`17/180` source-test, `37/120` docs, zero data và
cardinality `40`.
Review chỉ sửa current-status lịch sử còn route finding đã được P2a3c1 resolve.

P2a3c1 đóng tại content `3f40bb0`, handoff `2f75f3b`, refresh `aa85819`, receipt
`handoff-c706ec379611c0fcc98ba08b`.

## P2a3c2 rollback về migration-required predecessor

P2a3c2 được claim tại `6a5df88`. Apply owner chỉ nhận post-apply doctor tuple
`MIGRATION_REQUIRED` khi operation là rollback exact generation `2→1`, metadata plan
khớp hai endpoint và doctor trả đúng source `1`, target `2`; rollback về generation
`0`, operation khác hoặc health tuple khác vẫn fail closed. Receipt validator nhận
thêm đúng semantic topology `migration-required` để durable receipt phản ánh trung
thực health đã kiểm chứng. Focused apply và receipt-validation shards đều giữ
`10/10`; proof khôi phục generation-1 bytes exact và xác nhận generation-0 rollback
bị từ chối rồi outer recovery giữ generation `2`. Canonical catalog, projection,
backup và transaction receipt không bị ghi trong child này.

Final Review P2a3c2: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng đúng tại
lifecycle sau `21` shard pass vì generated Core manifest chưa phản ánh bốn source/
test owner đã đổi; manifest được regenerate với đúng `428` entry. Exact 24-shard
suite sau remediation đạt owner + regressions + boundary `102/102`, compile/Ruff/
Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance `10/10`,
lifecycle/Core `428/428`, capacity và diff; watchdog `120s`, heartbeat `5s`, zero
automatic retry. Capacity `ADMITTED` tại `77/180` source-test,
`47/120` docs, zero data và cardinality `40`.

P2a3c2 đóng tại content `f6dcc36`, handoff `30bc1e3`, refresh `315bfb1`, receipt
`handoff-fd17abb72d923cf1758c89d2`.

## P2a3c3a canonical migration planning/freeze checkpoint

Planning được claim tại `f90dbeb` với zero source-test/data mutation. Canonical doctor
vẫn trả exact `MIGRATION_REQUIRED` generation `1→2`, catalog SHA-256
`da383cfc532c78004ecda38ce718775f768108763f149c72b15e53b08ae19bdd`.
Reviewed runtime specimen `c43e58437b6f53b3c6298758` bind HEAD `f90dbeb`, source
inventory `5e542a6674100f03340fd9b44abfd630c505177f6f4d8574e38264dac51c2121`,
critical set `7/7`, migration-path hash
`2f6c1925cc0d2bc96f6348f5c23ea57e4c55d78ae906f6c6e57ca04500c73a9b`
và đúng hai target `continuity.json`/`continuity-projection.json`. Specimen dự kiến
backup `continuity-backup-d697d51987cf9798882a99fc`, transaction receipt
`continuity-tx-9fc77965180bc2167a327e35`; nó không được apply.

Plan có TTL `15` phút và bind exact Git HEAD/core/source inventory, nên specimen sẽ
stale ngay khi checkpoint này commit/handoff. Apply child bắt buộc claim trước, giữ
working tree sạch, regenerate plan tại HEAD mới rồi review lại trước confirm. Stable
freeze phải giữ source generation `1`, target `2`, critical set trước/sau bằng nhau,
same registered migration path, exact hai target và hai before hashes
`da383cfc532c78004ecda38ce718775f768108763f149c72b15e53b08ae19bdd` /
`c2bca6fd6944b832732aeb63609e6a83fffacee8679b8138607740cda9f41c28`.
Contract/source hashes, plan/backup/transaction IDs, timestamps và after hashes phải
được freeze lại từ regenerated plan; bất kỳ drift ngoài các volatile field này là
stop condition, không apply.

Exact confirmed-apply write set được giới hạn ở sáu data path: hai target; backup
`index.json`, `catalog.bin`, `projection.bin` dưới đúng planned backup ID; và một
receipt dưới đúng planned transaction ID. Clean-clone proof `8/8` xác nhận write set,
generation-2 receipt/health, byte-exact backup và explicit rollback về predecessor;
post-migrate authority vẫn chỉ `1/6` required available, nên P2a3c3b/P2a4/P2a5 tiếp
tục blocked. Canonical workspace không có apply/backup/receipt write tại checkpoint
planning này.

Final Review P2a3c3a planning/freeze: **PASS**. Exact 13-shard suite đạt invocation
đầu với zero retry/remediation; clean-clone proof + boundary `14/14`, helper compile/
Ruff/Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core `428/428`, capacity và diff đều pass. Watchdog `120s`,
heartbeat `5s`, zero automatic retry. Capacity `ADMITTED` tại zero source-test/data,
`65/120` docs; direct `_tools` cardinality giữ `40`.

Planning checkpoint đóng tại content `f159a28`, handoff `a417c22`, refresh `6a536b7`,
receipt `handoff-f07e17a78eb7935ab58092ac`. Apply child được claim và push tại
`541197d` trước khi tạo plan mới. Regenerated plan `6a45e66abfafe784cfcd4380`
đạt pre-apply admission `8/8`: clean exact HEAD, valid TTL, source inventory `7/7`
clean, registered generation `1→2` path, invariant critical set `7/7`, hai frozen
before hash và fresh backup/transaction IDs.

Plan được confirm đúng một lần. Canonical catalog/projection đạt planned after hashes
`0f20560c83e06203fb3f007f185bf5692b56244beed242fbbc2f19b6824df4dd` /
`1c4aeefac8d39fdf196974d1c04295d1d5e93245bc868735328b2408aef62268`.
Backup `continuity-backup-ee3fdfb20c590c9c72675ad5` giữ exact predecessor bytes
trong `catalog.bin`/`projection.bin` và verified index; durable receipt
`continuity-tx-5098339bf3bf5e70ddeb447a` bind source `1`, target `2`, ordered path,
backup và `rollback_verified=true`. Filesystem-expanded checkpoint có đúng sáu data
path, data growth `12871/65536` bytes, zero source-test.

Post-apply doctor trả `COMPLETE`, `topology_state=complete`, nhưng đúng expected chỉ
`1/6` active required available; năm reference còn stale và actual Genesis vẫn
state-aware missing. Rollback specimen `379caff46316df08cd58b605` đã plan source
`2→1` từ durable receipt nhưng không apply; P2a3c2 và clean-clone proof đã chứng minh
đường rollback byte-exact. P2a3c3b refresh authority vẫn blocked đến apply checkpoint
handoff/refresh.

Final Review P2a3c3a apply: **PASS_AFTER_REMEDIATION**. Post-apply verification đầu
đạt target/backup/receipt/doctor `5/6` nhưng assertion write-set đọc `git status` đã
coi backup directory untracked là một path; filesystem expansion sửa evidence counter
và trả exact `6/6`, canonical bytes không cần remediation. Exact 18-shard suite sau
đó đạt invocation đầu với zero automatic retry: behavior + checkpoint `55/55`, helper
compile/Ruff/Pyright, documentation/phase `6/6` + `6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core `428/428`, capacity và diff. Capacity `ADMITTED` tại zero
source-test, `57/120` docs, `12871/65536` data bytes và direct
`_tools` cardinality `40`.

Apply checkpoint đóng tại content `7c84519`, handoff `974e452`, refresh `da97d58`,
receipt `handoff-92f48142e18aac01a959b32c`. P2a3c3b được claim tại `ec580c8` rồi
fresh plan `3a8b56ee836289cc6557a13a` freeze generation `2→2`, critical set `7/7`,
source inventory `7/7` clean và đúng hai canonical target. Pre-apply semantic review
đã chặn confirm vì target chỉ `4/6` required available: claim commit làm task
`base_commit` lùi một edge, Context Memory trả `TASK_BASE_COMMIT_STALE`; do đó
`context-manifest` và `active-task-ledger` không available dù source descriptors mới.

Clean-clone control tại no-active-task base `da97d58` tạo refresh target đạt `6/6`
required available và `authority_state=partial` đúng expected vì actual Genesis
state-aware missing. Alternatives bị loại: apply target `4/6` vi phạm acceptance;
bỏ claim/handoff vi phạm governance; gộp task-ledger source fix với canonical data
vượt owner/recovery boundary. Quyết định: **STOP_AND_SPLIT** P2a3c3b thành:

1. `P2a3c3b0` — task-ledger freshness owner và focused shard; admit duy nhất active
   task có base là exact immediate parent khi current HEAD chứng minh claim-only
   single-parent transition, exact generated path set, new-task-only ledger delta và
   valid manifest/projection. Arbitrary ancestor, content commit và merge vẫn stale.
2. `P2a3c3b1` — regenerate generation-2 refresh plan sau P2a3c3b0 handoff, confirm
   một lần, exact six data path, zero source-test, và receipt checkpoint phải đạt
   `6/6` required available. Plan `3a8b56ee836289cc6557a13a` không được apply.

Final Review split checkpoint: **PASS_AFTER_REMEDIATION**. Verifier invocation đầu
dừng `7/8` vì semantic counter đọc working docs/manifest dirty thay vì exact claim
commit; remediation bind exact commit/projection và giữ canonical bytes nguyên vẹn.
Exact 12-shard suite sau đó đạt ordering `8/8`, compile/Ruff/Pyright,
documentation/phase `6/6 + 6/6`, portable `12/12`, provenance `10/10`, lifecycle/
Core `428/428`, capacity và diff; zero source-test/data, `61/120` docs, watchdog
`120s`, heartbeat `5s`, zero automatic retry.

P2a3c3b0 được claim tại `92a101b` trên exact edge từ `b76f491`. Admission mới chỉ
coi task v2 còn current tại chính claim checkpoint khi Git chứng minh single parent,
exact ba generated path, generated tree sạch, ledger delta chỉ append task mới và
manifest/projection khớp byte canonical; mọi ancestor tùy ý, merge, unrelated path,
post-claim mutation hoặc tamper tiếp tục fail closed. Nhánh validator v2 giữ nguyên
checkpoint ledger thay vì dùng facade v1 normalized, nên Context Memory doctor tại
claim commit đã chuyển từ false `TASK_BASE_COMMIT_STALE` sang `FRESH`. Focused và
owner regression hiện đạt `64/64`; canonical continuity data chưa bị ghi.

Final Review P2a3c3b0: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng sau behavior
`64/64` vì full doctor đọc historical evidence đang dirty trong pre-commit working
tree; authority-boundary proof thay thế giữ hash/task/projection và exact claim edge
nhưng tắt handoff-evidence ngoài scope. Exact 19-shard invocation sau remediation đạt
authority, compile/Ruff/Pyright, docs/phase `6/6 + 6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core, capacity và diff; zero automatic retry. Capacity đạt
`257/260` source-test, `16/120` docs, zero data và cardinality `40`.

P2a3c3b0 đóng tại content `06b5d39`, handoff `90468d6`, refresh `d83b537`, receipt
`handoff-c4a8a1990f5f06f3b4474ab9`. P2a3c3b1 claim `bb64402` giữ Context Memory
`FRESH`; fresh plan `f43eb730547838776f25187e` đạt pre-apply `8/8`, generation
`2→2`, critical set `7/7`, target `6/6` required available và được confirm đúng một
lần. Transaction `continuity-tx-599a47fcea167fa76f77fa52` cùng backup
`continuity-backup-8a0a7ca99ff00eca9dab078c` ghi exact sáu data path. Post-apply
`8/8` xác nhận receipt/backup byte-exact, authority `6/6`, Genesis là state-aware
missing duy nhất; data growth `12369/65536`, zero source-test.

Final Review P2a3c3b1: **PASS_AFTER_REMEDIATION**. Invocation đầu dừng `5/8` vì
working docs/manifest làm nhiễu live counter/doctor; exact applied plan/receipt proof
thay thế bind đủ sáu data path cùng ba docs/manifest và semantic checkpoint. Exact
20-shard invocation sau remediation đạt canonical/owner behavior `55/55`, helper
compile/Ruff/Pyright, workspace compile + Pyright trên `375` Python file, docs/phase
`6/6 + 6/6`, portable `12/12`, provenance `10/10`, lifecycle/Core `429/429`,
capacity và diff; zero retry. Capacity là zero source-test, `39/120` docs,
`12369/65536` data bytes và cardinality `40`.

P2a3c3b1 đóng tại content `bcb4d2f`, handoff `dc661e9`, refresh `58b072e`, receipt
`handoff-b2cc3151a5654a2e28b45833`. P2a4a claim `10a7169` giữ Context Memory
`FRESH`. Export manifest generation `2` hiện bind exact catalog generation/revision,
catalog byte hash và canonical hash của bounded `migration_extensions`; provenance
đối chiếu cả bốn giá trị với catalog tại `source_git_head`. Descriptor generation
`1`, thiếu/thừa/malformed extension binding và extension hash tự rehash nhưng khác
source authority đều fail closed. Focused shard đạt `10/10`; bốn W5 export shard
đạt `32/32` với watchdog `120s`, heartbeat `5s`, zero retry. Restore-side generation,
path và extension validation vẫn chưa thay đổi và tiếp tục thuộc P2a4b.

Final Review P2a4a: **PASS**. Exact 14-step suite đạt ngay invocation review đầu:
focused `10/10`, generation contract `8/8`, W5 export regression `32/32`, scoped
compile/Ruff/Pyright, documentation/phase `6/6 + 6/6`, portable `12/12`, provenance
`10/10`, lifecycle/Core `430/430`, capacity và diff. Watchdog `120s`, heartbeat `5s`,
zero automatic retry; capacity `145/280` source-test, `37/120` docs, zero data và
direct `_tools` cardinality giữ `40`.

P2a4a đóng tại content `cec1277`, handoff `ad4a1cd`, refresh `4bc7836`, receipt
`handoff-d1d2241e136f7bc2b428a6d1`. P2a4b claim `d6beb7e` inventory đúng restore
target-analysis owner, một focused shard và ba authority doc. Candidate strict
generation/extension/path validation đạt focused `10/10`, nhưng dependency-plan
owner regression chỉ `5/10`: fixture `test_dependency_plan.py` vẫn dựng descriptor
ba field của generation `1` và thiếu `migration_extensions_sha256` đã thành required
từ P2a4a. File fixture nằm ngoài exact claim scope, nên candidate source/test đã được
hoàn nguyên trước commit; baseline dependency-plan trở lại `10/10`.

Quyết định **STOP_AND_SPLIT**: P2a4b0 được claim sau terminal handoff với đúng bảy
non-generated path—target analysis, focused generation/path/extension shard,
dependency-plan fixture, restore topology và ba authority doc. Child phải cập nhật
fixture lên descriptor generation `2`, giữ dependency-order assertions nguyên vẹn,
bind extension envelope hash, chứng minh registered contiguous path đến target
generation và fail closed với hop/registry sai. P2a5 tiếp tục blocked; checkpoint
split này có zero source-test/data mutation.

Final Review split P2a4b: **PASS**. Exact 13-step suite đạt invocation đầu với
boundary `2/2`, dependency plan `10/10`, target-analysis `8/8`, export generation
`10/10`, generation contract `8/8`, documentation/phase `6/6 + 6/6`, portable
`12/12`, provenance `10/10`, lifecycle/Core `430/430`, capacity và diff. Capacity
zero source-test/data, `43/120` docs, cardinality `40`, watchdog `120s`, heartbeat
`5s` và zero automatic retry.

P2a4b đóng tại split content `e94a96c`, handoff `1764669`, refresh `cc5257d`, receipt
`handoff-44edaace7083b32a5eb8e30f`. P2a4b0 claim `49c64af` cập nhật fixture
dependency-plan lên descriptor bốn field generation `2` mà không đổi assertion
dependency order. Restore target analysis nay kiểm generation payload khớp descriptor,
canonical `migration_extensions` hash khớp envelope và từng hop tạo đúng một chuỗi
liền kề đã đăng ký đến generation đích; registry, hop, source hoặc thứ tự sai đều
fail closed bằng reason code riêng. Focused generation/path/extension đạt `10/10`,
dependency plan `10/10`, target-analysis `8/8` và W5 restore regression `23/23`.

Final Review P2a4b0: **PASS**. Exact 17-step invocation gồm focused/owner/restore,
generation proofs, compile, Ruff, Pyright, documentation/phase, portable paths,
provenance, capacity, lifecycle, Core và diff đều pass với watchdog `120s`, heartbeat
`5s`, attempt một và zero automatic retry. Capacity được admit tại `261/320`
source-test line, không data mutation, documentation dưới `120` line và direct
`_tools` cardinality giữ `40`; working manifest có `431/431` entry. P2a5 chỉ được
claim sau content commit, terminal handoff và final Context Memory refresh.

P2a4b0 đóng tại content `ff47cce`, handoff `adb5713`, refresh `19ddf9d`, receipt
`handoff-0c71bdf3a13d316c7e2d8cb4`. P2a5 claim `d013dbd` chuyển đúng một W6 case
`multi-generation-portability` từ deferred sang executable, không thay case ID/set
hash và không mở P2b/P2c. Shard tổng hợp bốn handed-off proof: registered migration
chain `10/10`, atomic multi-hop apply/rollback `6/6`, export generation/extension
binding `10/10` và restore generation/path binding `10/10`; direct shard và W6
selected execution đều pass `1/1`, bốn proof `4/4`, attempt một, zero retry.

Final Review P2a5: **PASS**. Exact activation suite pass direct shard, selected W6
case, bốn executable W6 gate regression, compile/Ruff/Pyright, docs/phase, portable,
provenance, capacity, lifecycle, Core `431/431` và diff. Registry giữ sáu case: bốn
executable, hai deferred; Capacity `116/160` source-test, `32/120` docs, zero data và
direct `_tools` cardinality `40`. P2b chỉ được claim sau content commit, terminal
handoff và final Context Memory refresh của P2a5.

P2a5 đóng tại content `d9dfc82`, handoff `ade26a5`, refresh `947334c`, receipt
`handoff-93f05f43f84185d58262e65a`. P2b claim `573d40d` chuyển riêng
`partial-loss-recovery` sang executable và giữ clean-clone deferred. Synthetic loss
của required roadmap làm topology `incomplete`, reference readiness `missing` và trả
`CONTINUITY_REQUIRED_SOURCE_MISSING`; repair có hoặc không có reviewed backup đều
fail trước plan/write, giữ source vắng mặt, catalog/projection byte-stable và
`raw_conversation_stored=false`. Focused proof đạt `9/9`; doctor owner `9/9`, repair
privacy/non-mutation `5/5`; direct và selected W6 case đạt `1/1`, proof `3/3`.

Final Review P2b: **PASS**. Exact suite pass partial-loss focused/direct/selected,
năm executable W6 gate regression, registry, compile/Ruff/Pyright, docs/phase,
portable, provenance, capacity, lifecycle, Core và diff; attempt một, watchdog
`120s`, heartbeat `5s`, zero retry. Registry giữ sáu case: năm executable, một
deferred; Core `432/432`, capacity `296/320` source-test, `32/120` docs, zero data,
cardinality `40`. P2c chỉ được claim sau content commit, terminal handoff và final Context
Memory refresh của P2b.

P2b đóng tại content `90cb899`, handoff `12fefca`, refresh `d2521ee`, receipt
`handoff-df14b56f3ef3ec5dfc6124da`. P2c claim `1dcce9f` chuyển case cuối `C26`
sang executable. Focused clone từ exact reachable Git HEAD tạo generation-2 refresh
target mà không apply canonical data: critical set giữ `7/7`, sáu required source
đều byte-reachable, năm boot reference đều `available`, roadmap vẫn just-in-time và
Project Genesis là state-aware `missing` duy nhất. Canonical catalog/projection giữ
nguyên byte và `raw_conversation_stored=false`. Focused proof đạt `10/10`, Task
Ledger v2 clean-clone `8/8`, lifecycle/Genesis disclosure `8/8`; direct và selected
W6 case đạt `1/1`, proof `3/3`.

Final Review P2c: **PASS**. Exact suite pass clean-clone focused/direct/selected,
năm predecessor W6 gate regression, registry, compile/Ruff/Pyright, docs/phase,
portable, provenance, capacity, lifecycle, Core và diff; attempt một, watchdog
`120s`, heartbeat `5s`, zero retry. Registry giữ sáu case đều executable và không
còn deferred case; Core `433/433`, capacity `390/420` source-test và `41/120` docs,
zero data, cardinality `40`. P3a chỉ được claim sau content commit, terminal handoff
và final Context Memory refresh của P2c.

P2c đóng tại content `1e1ebb0`, handoff `3516339`, refresh `dd9d426`, receipt
`handoff-1e7929de276d47d31cc1c531`. P3a freeze exact repaired source tại `72d5eab`:
manifest `433` entry, source/test inventory `245` entry, zero mismatch và zero
source/test delta. Probe mở rộng phát hiện restore owner-contract drift; remediation
leaf đã đóng tại content `a9eac33`, handoff `fa02e73`, refresh `72d5eab`, receipt
`handoff-e1956c12186a401094525baa`, sau đó restore owner aggregate đạt `81/81`.
Context Memory `55/55`, Continuity Core `40/40`, transaction `94/94`, lifecycle
`64/64`, capability lifecycle `97/97` và W5 portability `83/83` đều pass.

Năm W6 gate pass `17/17` proof tại active checkpoint. C26 negative control giữ
đúng fail-closed `9/10` vì active task làm hai Context Memory boot reference chưa
`available`; không hạ chuẩn assertion. Terminal local fixture giữ nguyên source và
manifest, Context Memory `FRESH`/zero task và C26 pass `10/10`, đủ sáu gate với
`20/20` proof. Lệnh chuẩn bị fixture chạm outer watchdog sau khi terminal commit đã
tạo và không được retry; independent doctor tiếp tục từ checkpoint rồi pass. P3a
Final Review: **PASS_AFTER_REMEDIATION**, zero blocker/material finding mở, zero
hosted claim; evidence tại
[`aos15-w6-p3a-local-integration-verification.json`](../evidence/aos15-w6-p3a-local-integration-verification.json).
P3a đóng tại content `bf86722`, handoff `a4a85e7`, refresh `7000232`, receipt
`handoff-fd74ccfd81473bde23d76d53`.

P3b0 inventory bind workflow blob `bef37a966d50a41801787fcc20dd352d1de264f2`,
SHA-256 `2be95ab67c84aa97ce0edad42b878538defc1f2212e2f350954b3417b3b7bffe`.
Workflow chỉ nhận `workflow_dispatch`, yêu cầu full `base_commit`, dùng
`contents: read`, job timeout `10` phút và matrix `ubuntu-latest`, `macos-latest`,
`windows-latest`. Dispatch phải chạy từ terminal commit trên `main` với zero active
task vì aggregate chứa C26; active-task checkpoint đã được chứng minh fail-closed
`9/10`. Input range base được pin tại P3a source freeze
`72d5eabb7004ea6dbeac4b4057cf68bc270b8146`; dispatch HEAD phải là descendant exact
và trùng `origin/main` khi owner phê duyệt.

Run authority tối thiểu phải là xác nhận riêng của owner cho exact workflow/ref,
dispatch HEAD và `base_commit`; quyền tiếp tục/commit/push chung không được suy diễn
thành quyền tiêu hosted runner. Evidence acceptance phải giữ run ID/URL, event,
workflow digest, input/range base, exact head SHA, timestamps/duration, conclusion và
kết quả từng OS. Không auto-rerun; failure mở remediation task mới. Evidence sau run
phải đọc bằng GitHub UI/API đã được authorize. P3b vẫn waiting owner authority; P3c
vẫn là cumulative review trigger.

Final Review P3b0: **PASS_AFTER_REMEDIATION**. Bản nháp đầu ghi limitation `gh`/API
của riêng phiên vào authority dài hạn; finding material này đã được loại. Sau sửa,
documentation `6/6`, phase-review `6/6`, manual-CI/range contract `7/7`, portable
paths `12/12`, lifecycle `BOUND`, Core `433/433` và exact diff đều pass. Capacity
`ADMITTED` với zero source-test/data, `48/120` documentation line và đúng ba
non-generated path; zero hosted dispatch/platform claim.

Owner đã cấp quyền riêng cho exact terminal `main` head `c7a2db5`, workflow digest
trên và range base P3a. Manual run
[`#107`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31473053274)
được dispatch đúng một lần, event `workflow_dispatch`, bắt đầu
`2026-08-11T08:24:25Z`, kết thúc `2026-08-11T08:34:37Z`, conclusion `failure`, zero
automatic rerun. Ubuntu pass trong `1m44s`; macOS fail sau `5m31s` vì
`continuity-offline-portability` chạm timeout `120s` tại shard
`restore-rollback-and-diff-bounds`/scenario `restore-diff-output-bound`; Windows bị
job timeout `10m` và cancel sau `10m09s`. Bằng chứng bền vững nằm tại
[`aos15-w6-p3b-hosted-verification.json`](../evidence/aos15-w6-p3b-hosted-verification.json).

Failure mở đúng task `aos15-w6-p3b1-hosted-timeout-sharding-remediation` tại claim
commit `aa3a6ec`; không diễn giải thành lỗi Continuity logic và không rerun workflow.
Capacity `ADMITTED` trên `10` non-generated path, budget `260` source-test + `220`
docs, direct `_tools` cardinality `40→40`. Một outcome duy nhất là giữ đủ `63` eval
và ba OS job nhưng tách offline portability ra khỏi aggregate runner thành bước dùng
chính shard-aware harness có heartbeat `5s`, hard timeout `120s` mỗi shard,
process-tree kill và zero retry; job ceiling là `20m`. Chỉ tăng timeout hoặc bỏ case
đều bị loại. Final Review P3b1: **PASS** — aggregate `62/62`, offline `83/83` qua
`11` shard, selector `18/18`, manual-CI `8/8`, docs/phase `6/6 + 6/6`, portable
`12/12`, provenance `10/10`, static sạch, lifecycle/Core `433/433`; Capacity
`143/260` source-test, `216/220` docs, cardinality `40`, zero blocker/material và
zero hosted rerun. Sau handoff/refresh, workflow/ref/head/digest mới phải xin owner
authority mới trước bất kỳ dispatch kế tiếp nào.

P3b1 đã handoff tại receipt `handoff-d0e591271e242b18b1dbb9f0`. P3b2 tạm dừng mọi
hosted rerun để chốt compact summary, observation budget và staged diagnostic trong
[`w6-hosted-ci-observability-plan.md`](w6-hosted-ci-observability-plan.md). Planning
child không sửa workflow và không tạo run authority.

Owner đã duyệt P3b2 architecture; planning handoff là
`handoff-3cc60c9000500354bb459f3a`, refresh `8dbe334`. P3b2a được claim tại
`f87bb3a`, nhưng Capacity Gate sau mutation đo `526/480` source-test nên verdict bắt
buộc là `STOP_AND_SPLIT`. Checkpoint chỉ bảo toàn bytes và inventory, không phải
implementation PASS và không được nới budget hoặc compact dòng để lách gate.

| Path tại điểm dừng | SHA-256 |
| --- | --- |
| `eval_diagnostics/compact_summary.py` | `51b1ec07b60541663f2b549c8901ced8520277b36eacfbe894b5ab0108dd8f94` |
| `eval_diagnostics/test_compact_summary.py` | `50f14868583762256590c43e1b781f7ddace2ff0c2204d40e582f5fda9fdeb64` |
| `eval_diagnostics/topology.json` | `b2b1ad3eae60c0f9b2c12e5d4244e417c9cd59162a4d6e30d1ea9c209c7d2276` |
| `run-agent-os-evals.py` | `1c5294c94be21128f725125b66f560689a74809ff4255f558f9c5222bbf3f897` |
| `test-continuity-portability.py` | `689028b96d4ce8588bedcae4a325785806eff35876ee15e79a611c238c6d331b` |
| `continuity_portability/topology.json` | `5c19fa19d93e2157d29fd48ebaf050322d02f4057b938e4c6b90fb1c9b727e21` |

Read-only audit của exact bytes: compile pass, diagnostics regression `18/18`, compact
summary `10/10`, CLI integration `2/2`, Pyright zero finding và `diff --check` pass.
Ruff còn bốn finding phải route sang child đầu: import `Mapping`, executable mode test
mới, executable mode baseline root runner và compatibility re-export
`DIAGNOSTIC_TEXT_LIMIT`.

Decomposition tuần tự: P3b2a1 cô lập/hoàn tất primitive và gỡ hai binding sớm;
P3b2a2 bind eval runner; P3b2a3 bind portability runner. Mỗi child có claim, capacity
envelope, acceptance, Final Review và handoff riêng. P3b2b chỉ mở sau P3b2a3; không
child nào cấp hosted run authority.

P3b2a1 được claim tại `068b4b4`. Module/test summary hiện là owner độc lập; eval
runner và portability runner đã trở về exact content trước checkpoint, portability
topology bỏ cross-boundary edge và test summary không còn gọi eval runner. Bốn Ruff
finding của checkpoint đã resolve. Focused primitive `10/10`, diagnostics `18/18`,
portability CLI shard `2/2`, Ruff/Pyright/compile sạch; governance `6/6`, phase
contract `6/6`, portable paths `12/12`, provenance `10/10` và Core `435/435` đều
pass. Capacity `17/40` source-test, `28/90` docs, zero data; cardinality `_tools`
`40→40`. Final Review: **PASS**, zero blocker/material finding mở.

P3b2a1 đã handoff tại `eca2df6`, refresh `f2ca488`; P3b2a2 được claim tại
`c35cf41`. Phiên implementation để lại `104` dòng thêm và `81` dòng xóa trên ba
non-generated source/test path nhưng không có caller-supplied Capacity envelope và
primitive admission có thể recovery. Missing admission là blocker, nên P3b2a2 bắt
buộc `STOP_AND_SPLIT`; không suy diễn hoặc nới budget từ actual diff. Checkpoint chỉ
bảo toàn exact bytes:

| Path tại điểm dừng | SHA-256 |
| --- | --- |
| `eval_diagnostics/test_compact_summary.py` | `60b864fcdd51b505178c333313a813444a2d71fc050143fe760b18592900aa33` |
| `eval_diagnostics/topology.json` | `b2b1ad3eae60c0f9b2c12e5d4244e417c9cd59162a4d6e30d1ea9c209c7d2276` |
| `run-agent-os-evals.py` | `0ed5ed232aa14c5f1a73be2474a5e6f37201c9efd92ac826d06401ca958fa1de` |
| generated `base-release-manifest.json` | `395b6f5557ce538950c6293559bc4e2f2ecdae7b2f2e5ebca19455047ce24d9d` |

Read-only verification của bytes này: focused summary/binding `11/11`, diagnostics
regression `18/18`, Ruff, Pyright, compile, JSON và `diff --check` pass; lifecycle
Core `435/435`, direct `_tools` cardinality `40→40`. Sau manifest repair,
release-package purity, provenance, Capacity/decomposition enforcement,
documentation governance, phase-review enforcement và portable paths replay `6/6`.
Không workflow mutation, hosted dispatch hoặc platform claim nào xảy ra.

P3b2a2a sở hữu việc cô lập runner binding khỏi phần mở rộng acceptance; exact scope
và budget phải được caller cung cấp rồi primitive admit trước mọi source mutation.
P3b2a2b chỉ mở sau handoff P3b2a2a để sở hữu CLI success/selection-failure acceptance
và topology edge với một envelope/admission mới. P3b2a3 và P3b2b tiếp tục blocked.

P3b2a2a được claim tại `9bbf4ab` với caller-supplied envelope và primitive admission
`ADMITTED`: ba source/test path, bốn documentation path, generated manifest tách
riêng; budget `80` source-test, `140` docs, zero data và `_tools` cardinality
`40→40`. Eval runner giữ summary arguments/emission; aggregate topology khai báo
dependency lên summary primitive. Focused summary acceptance đã gỡ subprocess/runner
edge và trở lại đúng `10` primitive contract, dành CLI integration acceptance cho
P3b2a2b. Verification pass: primitive `10/10`, diagnostics `18/18`, direct runner
summary smoke `1/1`, Ruff, Pyright, compile, JSON và diff. Final Review: **PASS**,
zero blocker/material finding, zero workflow mutation/hosted dispatch.

P3b2a2a đã handoff tại `3642801`, refresh `aa5378d`. P3b2a2b claim `f3ecc49` dùng
fresh envelope/admission `ADMITTED`: hai source-test path, bốn documentation path và
generated manifest tách riêng; actual `34/100` source-test growth, documentation trong
budget `140`, zero data, cardinality `_tools` `40→40`. Focused summary shard thêm CLI
success summary/exit `0` và invalid-selection failure summary/exit `2`; topology bind
runner edge trực tiếp. Focused `11/11`, diagnostics `18/18`, Ruff, Pyright, compile,
JSON và diff pass. Final Review: **PASS**, zero blocker/material finding, zero runner
behavior/portability/workflow mutation và zero hosted dispatch.

P3b2a2b đã handoff/refresh; P3b2a3 claim tại `482bc89` với caller-supplied Capacity
envelope `ADMITTED`: ba source-test path, bốn documentation path, generated manifest
tách riêng; budget `260` source-test, `180` docs, zero data và `_tools` cardinality
`40→40`. W5 portability runner dùng shared summary arguments/emission và bảo toàn
source exit `0/2/124`; focused integration acceptance tách riêng khỏi production
fault path, topology khai báo dependency lên summary primitive. Zero workflow
mutation, hosted dispatch hoặc platform claim. Final Review: **PASS** tại actual
`199/260` source-test, `33/180` docs; focused `3/3`, summary `11/11`, diagnostics
`18/18`, full W5 `83/83`, static/governance/Core sạch.

P3b2a3 đã handoff/refresh; P3b2b claim tại `b533327` với caller-supplied Capacity
envelope `ADMITTED`: workflow, focused lifecycle contract, topology, bốn
documentation path và generated manifest tách riêng; budget `220` source-test,
`180` docs, zero data, cardinality `_tools` `40→40`. Workflow truyền release summary
pair vào eval/portability, bind exact range base/workflow digest, publish Markdown
và upload JSON `always()` với retention `5` ngày; test step giữ failure semantics.
Upload action pin exact SHA, focused workflow contract `12/12`, zero hosted dispatch.
Final Review: **PASS_AFTER_REMEDIATION** sau khi workflow digest chuyển sang raw Git
blob để giữ exact bytes xuyên CRLF và artifact paths bỏ dotfile; actual Capacity
`108/220` source-test, `36/180` docs. Summary/portability/diagnostics, static, YAML,
supply-chain và Core sạch.

P3b3 ghi authorized run #108 trên exact head `cc9dba8`, P3a range base `72d5eab`
và workflow digest `ad7dd5e6…`. GitHub nhận đúng một dispatch nhưng trả
`startup_failure` sau `1s`, zero job/check-run, logs endpoint `404` và zero rerun.
UI annotation cùng permissions API xác nhận repository dùng
`allowed_actions=selected`, bắt buộc SHA
pinning và chỉ allow `actions/checkout@*`, `actions/setup-python@*`; pinned
`actions/upload-artifact` vì thế bị chặn trước scheduler. P3b3 giữ nguyên source,
phân loại blocker là selected-actions security-policy mismatch và tách P3b4: chỉ
thay policy khi có owner authority riêng, không bỏ bounded artifact contract để lách
gate; mọi hosted dispatch sau đó cần exact authority mới.

Final Review P3b3: **PASS**. Whole diff chỉ ghi evidence của authorized run và split
P3b4 theo đúng security authority; zero source/workflow mutation, zero secret/raw log,
zero rerun và không còn blocker/material finding nằm trong P3b3 scope.
Capacity `ADMITTED`: actual `0/0` source-test, `54/140` docs, `3114/32768` data.

P3b4 dùng explicit owner security authority để thêm đúng
`actions/upload-artifact@*` vào repository selected-actions patterns. API mutation
trả `204`; read-back giữ selected mode, SHA pinning, `github_owned_allowed=false`,
`verified_allowed=false` và ba exact patterns checkout/setup-python/upload-artifact.
Zero source/workflow mutation, zero dispatch/rerun; exact action SHA, bounded artifact
contract và workflow digest `ad7dd5e6…` không đổi. Sau handoff/refresh phải pin exact
terminal release tuple trước một dispatch mới theo continuing owner authority.
Final Review P3b4: **PASS**. Capacity `ADMITTED`: actual `0/0` source-test,
`35/140` docs, `1375/32768` data; zero blocker/material finding trong task scope.

P3b5 ghi run #109 trên exact head `8e8076d`, P3a base `72d5eab`, workflow digest
`ad7dd5e6…`: Linux/macOS pass aggregate `62/62` và portability `83/83`; Windows
fail aggregate `51/62` sau `709.468s`, portability skip, run attempt `1` và zero
rerun. Ba compact artifact đều redacted, bind exact tuple và upload thành công. Host
evidence tách ba concern: aggregate subprocess supervision/timeout contamination,
Continuity fixture newline-vs-Git-blob parity và Windows mandatory lock ordering.

Architecture challenge bắt buộc parent P3b6 **STOP_AND_SPLIT**:

- P3b6a sở hữu eval process-tree termination, heartbeat và Windows-safe Context
  Memory suite envelope; không đổi case set hoặc thêm retry.
- P3b6b sở hữu canonical LF fixture bytes và committed-blob/source-digest parity;
  không làm yếu evidence comparison.
- P3b6c sở hữu kernel-lock-before-metadata-read trên contender Windows, vẫn validate
  metadata trước successful acquisition và giữ legacy/corrupt fail closed.

Thứ tự bắt buộc P3b6a → P3b6b → P3b6c, mỗi child có claim/Capacity/Final Review/
content/handoff/refresh riêng. Chỉ sau cả ba mới pin tuple và dispatch lại một run;
không rerun #109.
Final Review P3b5: **PASS**. Capacity `ADMITTED`: actual `0/0` source-test,
`66/180` docs, `5494/32768` data; zero blocker/material finding trong evidence scope.

P3b6a claim tại `51d450c` và chỉ sửa eval-diagnostics owner surface. Command eval
hiện chạy trong process group/session riêng, drain hai pipe song song, emit heartbeat
`5s`, timeout thì kill toàn descendant tree; mọi result bind `attempts=1` và
`automatic_retries=0`. Context Memory suite giữ nguyên `55` case và expected result,
chỉ nâng bounded envelope `120s` → `300s`. Focused structured pass `12/12`, aggregate
diagnostics `20/20`, compact summary `11/11`, Ruff/Pyright sạch; actual Context
Memory runner pass `1/1` và bounded aggregate pass `62/62` trong `224.118s`. Manifest
working baseline giữ `436` entry với release ID
`aos15-w6-p3b6a-eval-process-supervision`; direct `_tools` root giữ `40/40`.
P3b6a không đổi workflow, case set, job timeout hoặc retry policy và không dispatch.
Final Review P3b6a: **PASS**. Capacity `ADMITTED`: actual `205/260` source-test,
`39/180` docs, `1331/32768` data; direct `_tools` root `40/40`.

P3b6b claim tại `8799305`. Fixture JSON serialize thành UTF-8 bytes với đúng một
terminal LF; hai initial governance Markdown dùng literal LF bytes. Focused case
đọc từng source tại catalog commit bằng `git cat-file blob`, bắt buộc worktree bytes
bằng blob, SHA-256 bằng catalog digest, không CR và có terminal LF; không nới hoặc
normalize evidence comparison. Baseline pass `5/5` cả default lẫn
`core.autocrlf=true`; identity `9/9`, payload drift `10/10`, dependency/handoff
`7/7`, aggregate privacy/terminal `41/41`; Ruff/Pyright sạch. Manifest giữ `436`
entry với release ID `aos15-w6-p3b6b-continuity-fixture-bytes`, direct `_tools` root
giữ `40/40`. Final Review P3b6b: **PASS**. Capacity `ADMITTED`: actual `46/100`
source-test, `30/140` docs, `820/32768` data; direct `_tools` root `40/40`.

P3b6c claim tại `a74b90c`. Shared transaction lock nay chiếm kernel lock trước khi
đọc metadata của existing stable file, rồi vẫn validate metadata trước mọi successful
acquisition. Không catch rộng `PermissionError`, không bypass lock và legacy/empty/
corrupt metadata tiếp tục fail closed. Focused primitive giữ `10/10`, trong đó trace
case chứng minh đúng `kernel-lock → metadata-read`; Context Memory adoption `6/6`,
Continuity transaction adoption `6/6`, stale-lock aggregate `4/4`; Ruff/Pyright sạch.
Manifest giữ `436` entry với release ID `aos15-w6-p3b6c-windows-lock-ordering`,
direct `_tools` root giữ `40/40`. Final Review P3b6c: **PASS**. Capacity `ADMITTED`:
actual `23/100` source-test, `33/140` documentation, `864/32768` data; zero
workflow/dispatch/retry mutation.

P3b6 terminal head `5e3ef20` local-replay aggregate `62/62` trong `207.079s` và
portability `83/83` trong `152.042s`, zero retry. Exact tuple được dispatch đúng một
lần thành run #110, attempt `1`, zero rerun: Linux/macOS pass đủ `62/62 + 83/83`;
Windows pass `56/62`, rồi đúng sáu non-contiguous command eval timeout ở implicit
default `30s`; portability skip. Ba P3b6 concern không tái xuất hiện, nên các child
được hosted-confirmed nhưng P3b vẫn `REMEDIATION_REQUIRED`.

P3b7 architecture challenge trả **STOP_AND_SPLIT** sang
`aos15-w6-p3b8-exact-windows-eval-envelopes`. P3b8 chỉ được đặt explicit `90s` cho
exact sáu registry entry và thêm focused contract giữ global default `30s`. Không
đổi command, expected result, case set, production source, workflow, job timeout,
heartbeat, process supervisor hoặc zero-retry policy. Global timeout increase, blind
rerun #110 và acceptance `56/62` đều bị loại. P3b8 phải có claim/Capacity/Final
Review/content/handoff/refresh riêng trước một local replay và exact dispatch mới.
Final Review P3b7: **PASS**. Capacity `ADMITTED`: `0/0` source-test, `70/180` docs,
`6240/32768` data; governance/static/Core/lifecycle sạch, zero workflow mutation,
zero dispatch/rerun và blocker P3b còn lại có exact owner P3b8.

P3b8 claim tại `7d13103`. Exact sáu registry entry nhận explicit `90s`; focused
contract khóa argv/expected result, global default `30s`, Context Memory `300s`, một
attempt và zero retry. Focused/aggregate diagnostics pass `13/13 + 21/21`; exact-six
production-runner replay pass `6/6` trong `44.412s`, full aggregate `62/62` trong
`222.709s` và portability `83/83` trong `151.687s`. Không đổi case set, workflow,
job timeout, production source hoặc expected result; zero hosted dispatch.
Final Review P3b8: **PASS**. Capacity `ADMITTED`: `51/100` source-test, `39/140`
documentation, `1396/32768` data; direct `_tools` root `40/40`. Exact-six/full/
portability và toàn bộ governance/static/Core/lifecycle gate sạch; zero production,
workflow, case-set, dispatch hoặc retry mutation.

P3b8 content `ace7687`, handoff `659f5ed`, refresh `2d0fb97`. Exact tuple terminal
được dispatch đúng một lần thành run #111, attempt `1`, zero rerun: Linux/macOS pass
đủ `62/62 + 83/83`; Windows đạt `61/62` trong `867.609s`. Outer explicit `90s`
không bị exhaust và năm command timeout trước đã pass, nên P3b8 được
`HOSTED_REMEDIATION_CONFIRMED`. Failure duy nhất là inner `git add .` hard-coded
`30s` trong migration fixture khi dựng bản sao V9 working baseline; portability skip.

P3b9 architecture challenge trả **STOP_AND_SPLIT** sang
`aos15-w6-p3b10-migration-fixture-git-supervision`. P3b10 chỉ sở hữu exact-call
timeout `90s` cho `git add .` và focused contract giữ các fixture Git command khác ở
default `30s`. Không đổi production migration, eval registry, outer envelope,
workflow/job timeout, command/expected result hoặc retry. Tăng timeout toàn cục,
blind rerun #111 và suppress `TimeoutExpired` đều bị loại.
Final Review P3b9: **PASS**. Capacity `ADMITTED`: `0/0` source-test, `67/180`
documentation, `5415/32768` data; governance, portability, provenance, publication,
capacity/growth, Core và lifecycle sạch. Evidence không chứa raw log/secret; zero
source/workflow/dispatch/rerun và blocker P3b còn lại có exact owner P3b10.

P3b10 claim tại `cd22951`. Fixture Git helper giữ default `30s` và chỉ exact
`git add .` nhận explicit inner `90s`. Focused sequence contract pass `3/3`, migration
integration `3/3`, exact production-runner eval `1/1` trong `3.351s`; full aggregate
`62/62` trong `375.355s` và portability `83/83` trong `265.682s`, zero retry.
Manifest working baseline có `437/437` entry; production migration, eval registry,
outer/global/job timeout, workflow, command/result và retry không đổi. Hosted proof
chỉ được dispatch sau Final Review, content/handoff/refresh và terminal local replay.
Final Review P3b10: **PASS**. Capacity `ADMITTED`: `90/160` source-test, `47/140`
documentation, `2295/32768` data, direct root `40/40`; focused/full/portability,
static, documentation/phase, provenance/publication, capacity/growth, Core `437/437`
và lifecycle `BOUND` sạch. Zero production/eval/workflow/dispatch/retry mutation.

P3b10 content `632f8eb`, handoff `21feb88`, refresh `9522280`. Terminal replay
`1/1 + 62/62 + 83/83` pass trên exact head rồi dispatch đúng một lần thành run
#112, attempt `1`, zero rerun. Linux/macOS pass đủ; Windows đạt `59/62` và migration
eval đã pass, nên P3b10 được hosted-confirmed. Ba continuity eval còn lại timeout ở
exact `90/30/30s`, đều terminate process tree sạch; portability skip.

P3b11 architecture challenge trả **STOP_AND_SPLIT** sang
`aos15-w6-p3b12-exact-continuity-eval-margins`. Run #111 từng pass ba command với
heartbeat cuối `80.9/25.2/25.2s`; run #112 đạt `85.8/25.3/25.1s` rồi timeout, nên
đây là exact per-eval margin dưới một heartbeat, không phải behavior regression hay
descendant contamination. Exact-source diagnostic pass `3/3` trong `31.337s`.
P3b12 chỉ sở hữu `120s` cho catalog aggregate và `60s` cho hai focused entry; giữ
global default, argv/result, workflow/job timeout, supervisor và zero retry. Global
increase, blind rerun #112, bỏ case hoặc đổi production đều bị loại.
Final Review P3b11: **PASS**. Capacity `ADMITTED`: `0/0` source-test, `70/180` docs,
`8705/32768` data; governance/portability/provenance/publication/capacity/growth và
Core `437/437` sạch. Zero source/workflow/dispatch/rerun; blocker có owner P3b12.

P3b12 claim `92b19e1`; exact registry margins hiện là `120/60/60s`. Focused và
aggregate diagnostics pass `13/13 + 21/21`; exact-three replay `3/3` trong
`32.098s`, full aggregate `62/62` trong `210.337s`, portability `83/83` trong
`144.38s`, zero retry. Case set, argv/result, global default, workflow/job timeout
và production source không đổi; manifest giữ `437/437` entry.
Final Review P3b12: **PASS**. Capacity `ADMITTED`: `26/120` source-test, `43/140`
docs, `1548/32768` data; behavior/static/governance/provenance/publication/Core và
lifecycle sạch. Zero production/workflow/dispatch/retry mutation.

P3b12 handoff/refresh xong tại `b2f5069`/`8e5953a`; terminal replay pass
`3/3 + 62/62 + 83/83`. Run #113 được dispatch đúng một lần trên exact head, attempt
`1`, zero rerun. Linux/macOS pass đủ; Windows bounded evals cũng pass `62/62`, nên
P3b12 được hosted-confirmed. Windows portability sau đó fail không-timeout tại
`retention-archive`: apply result thiếu `receipt`, scenario phát `KeyError` và năm
case còn lại chưa chạy. Compact output chưa giữ apply `reason_codes`, nên P3b13 chỉ
ghi evidence và **STOP_AND_SPLIT** sang P3b14; không timeout increase, blind rerun,
exception suppression hoặc behavior change trước focused diagnostic.

P3b14 claim `8740761` xác nhận root cause tại fixture authority byte boundary:
Windows `Path.write_text` tạo CRLF nhưng `core.autocrlf=true` lưu Git blob LF, làm
archive preflight/staged verifier bind hai byte stream khác nhau. Shared fixture giờ
dùng canonical `json_bytes`/`write_bytes`; archive scenario kiểm đầy đủ apply result
và fail closed với outer+nested reason trước receipt dereference. Focused default và
autocrlf-model đều `8/8`, transaction regressions `63/63`, aggregate `62/62`,
portability `83/83`, zero retry; production archive, workflow, case set, timeout và
retention semantics không đổi. Hosted proof vẫn chờ content/handoff/refresh cùng
terminal replay trên exact clean head.

P3b14 content/handoff/refresh là `2526841`/`4e6d6bf`/`72d0b5c`; terminal replay
pass `8/8 + 8/8 + 62/62 + 83/83`. Run #114 dispatch đúng một lần trên exact head,
attempt `1`, zero rerun. Linux/macOS pass toàn job; Windows pass bounded `62/62`,
`retention-policy-bounds 9/9` và `retention-archive 8/8`, nên P3b14 được
hosted-confirmed. Outer job ceiling `20m` sau đó cancel portability ở shard restore
đang chạy `102.6/120s`, không có assertion hoặc inner timeout mới.

P3b15 chỉ đổi workflow timeout sang matrix: Linux/macOS giữ `20m`, Windows `45m`;
giữ per-eval/per-shard supervisor, case/command/result, attempt `1`, zero retry và
production behavior. Không rerun tuple #114; hosted run mới cần content/handoff/
refresh, terminal replay và exact workflow digest mới.

P3b15 content/handoff/refresh `9a4ee13`/`eda3371`/`ac14d9a`; run #115 dispatch đúng
một lần. Linux/macOS pass; Windows chạy `21m48s` và bounded `62/62`, hosted-confirm
P3b15, rồi portability timeout đúng restore-admission shard ở `120s` sau 60/83 case.
P3b16 chỉ gán shard này `180s`, giữ mười shard ở `120s`, CLI diagnostic override,
heartbeat/kill-tree, one attempt, zero retry, case/result và production behavior.
Focused `5/5 + 8/8`, full portability `83/83`; #115 consumed, không rerun.

Run #116 pass cả ba OS trên exact head/base/workflow digest; mỗi OS đạt
`62/62 + 83/83`, source return code `0`, redacted, attempt `1`, zero retry. P3b đã
`VERIFIED`; P3c reviewer gate hiện đến hạn, chưa được coi là pass chỉ từ run này.

## Acceptance theo sub-plan còn mở

- P2a: ít nhất hai registered migration hop, exact critical set/provenance, bounded
  unknown extension; unsupported generation fail closed và giữ source bytes.
- P2b: synthetic critical-record loss trả reason code đúng; repair không tự tạo
  owner truth hoặc raw conversation.
- P2c: fresh clone từ reachable Git evidence khôi phục critical set và nhận đúng
  Genesis `missing`.
- P3a: handed off với focused suite, Context Memory, Continuity và lifecycle pass
  trên exact frozen source với zero timeout/retry.
- P3b0: inventory-only, zero source/test mutation, không dispatch; terminal handoff
  phải pin exact workflow/ref/head/base và authority request.
- P3b: evidence phân biệt local simulation với hosted Windows/macOS/Linux; cả ba job
  pass trên cùng exact head và không có platform claim thiếu run authority. Run #107
  cùng startup-failure run #108 và Windows-failure runs #109–#115 là failure evidence,
  không thỏa acceptance và không được rerun tự động.
- P3c: Cumulative Phase Review Gate `PASS` hoặc `PASS_AFTER_REMEDIATION`, không còn
  blocker/material finding chưa có owner; AOS-15 handoff trước AOS-16.

## Verification và terminal safety

Mọi test command phải dùng supervisor đã chứng minh: heartbeat, hard timeout, kill
process group/descendant, bounded redacted tail, zero retry và stop-on-first-failure.
Failure không kích hoạt thêm một full run; phải ghi shard/case, elapsed time, source
hash và bounded next diagnostic.

BR4b chỉ được handoff khi whole-file Final Review chứng minh:

- phase order, outcome, boundary và dependency không đổi;
- registry còn đủ terminal/current/blocked node để agent sau định tuyến;
- current boot card giữ exact P2a2a freeze và next BR child;
- historical blob/receipt vẫn reachable, không có archive cạnh tranh;
- documentation/phase-review, portable paths, `git diff --check`, capacity replay,
  lifecycle/Core/Adapter và Context Memory đều sạch theo đúng checkpoint.

## Final Review BR4b

Kết quả: **PASS_AFTER_REMEDIATION**. Hai material finding trong scope đã được sửa:
loại trailing whitespace và bỏ nhãn active tĩnh có thể stale, thay bằng Context
Memory task/handoff authority. Không có blocker còn lại. Documentation/phase-review
`6/6`, portable paths `12/12`, invariant/reachability gate và capacity admission
đều sạch; source/test growth là `0`. BR4f vẫn sở hữu reconciliation cuối giữa các
authority, không được kéo vào BR4b.

## Stop conditions

Dừng và tạo handoff thay vì tiếp tục nếu base drift, scope overlap, phase truth bị
đổi, evidence payload bị rewrite, authority mâu thuẫn, watchdog không kill được
descendant hoặc verification không bind exact source. Quyền full của owner cho phép
thực thi trong scope, không cho phép bỏ các stop condition này.
