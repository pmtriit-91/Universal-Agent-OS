# Trạng thái source Universal Agent OS

Cập nhật: 2026-07-30

## Phase hiện tại

Baseline kỹ thuật đã release là **AOS-14 — Project Genesis và Constitution**.
Implementation commit là `78175aa88103cbd8bc29ee1e6360562cb0be9da7`, content
commit canonical là `15858b59c7b9715224aa89e177ac6c3efb93cc9d`, manifest commit
là `5d9389fe118609bb87b75991ba5cdef758846962` và release ID là
`aos14-v9.1.0-canonical`. Core 209/209, lifecycle và Adapter `BOUND`, focused
lifecycle 9/9, transaction/recovery 7/7, adversarial 52/52 executable và aggregate
33/33 đều PASS tại manifest commit. Actual Genesis của canonical workspace vẫn cố ý
ở trạng thái `missing`; không có product truth nào được tự xác nhận từ quyền tiếp tục
roadmap. AOS-15 Context Continuity đã mở investigation W1 tại base `1a2c618`; inventory
và challenge gate đã checkpoint; W2 design hiện đã qua Final Review Gate. CR-F01–
CR-F08 đã checkpoint/handoff. Cumulative rerun trên source hợp nhất phát hiện và
remediate thêm CR-F09/CR-F10; verdict là `PASS_AFTER_REMEDIATION` với Core 217/217
và aggregate 42/42. Content `0b825ce` cùng handoff `eec3a21` đã đóng gate;
AOS15-W3 sau đó được claim tại base `73f63b9`, đạt Final Review
`PASS_AFTER_REMEDIATION` và đã checkpoint content tại `8cb40e4`. Durable handoff
`handoff-7359d25602e5aa0599449819` đóng task W3. W4 được claim tại base `4870f74`,
checkpoint content tại `551e6e8`, đóng bằng
`handoff-b2d23e2ee8d15b230c1297b7` và seal Continuity revision 3 tại `13fe73d`.
W5 rescue đã hoàn tất. Hai task cũ `aos15-w5-retention-portability` và
`aos15-w5-review-remediation` đã được chuyển `cancelled` để loại scope conflict; source
được freeze, không bị reset hoặc xóa. R1 inventory đã trả `SALVAGE_SELECTIVE`; R2
`aos15-w5-r2-test-harness` đã complete với `PASS_AFTER_REMEDIATION`: 83/83
characterization case, static undefined-name gate sạch và hai timeout probe đều
bounded. R3a portability foundation cũng đã complete với `PASS_AFTER_REMEDIATION`:
facade giảm còn 5.234 dòng, foundation 1.268 dòng, dependency một chiều và aggregate
exact parity `83/83`. R3b retention/archive tiếp tục complete với
`PASS_AFTER_REMEDIATION`: facade giảm còn 4.313 dòng, mixin mới 1.020 dòng,
no-delete/holds/provenance giữ nguyên và aggregate exact parity `83/83`. R3c export
cũng complete với `PASS_AFTER_REMEDIATION`: facade giảm còn 2.926 dòng, export
mixin 1.493 dòng và aggregate exact parity `83/83`. R3d restore tiếp tục complete
với `PASS_AFTER_REMEDIATION`: facade giảm còn 1.423 dòng, restore mixin 1.604 dòng,
backup/rollback/receipt guard giữ nguyên và aggregate exact parity `83/83`. R4
integration/remediation tiếp tục complete với `PASS_AFTER_REMEDIATION`: Context
Memory `55/55`, W3 `36/36`, W4 `16/16`, W5 `83/83` và source freeze 32 path đã được
bind exact hash. R5 closeout attempt đã bị cancel vì post-manifest full-source static
gate tìm thấy import hygiene debt trong ba frozen path; manifest attempt đã
supersede trước checkpoint. R4b static convergence đã complete với
`PASS_AFTER_REMEDIATION`: Ruff contract sạch trên 17 frozen Python path, Pyright sạch
trên 7 harness và 3 remediation path, Context Memory `55/55`, W3 `36/36`, W5
`83/83`. Source freeze mới bind 32 path bằng digest
`bab298b31516f6ecaf920f742db19a79b8965ce98943fad8bc2ba958637153a5`.
R5b đã hoàn tất exact 63-path content-closeout/handoff scope sau pre-apply correction.
Final Review trả `PASS_AFTER_REMEDIATION`: replacement working manifest 250/250,
lifecycle/Adapter `BOUND`, Context Memory `FRESH`, aggregate `45/45` và source freeze
replay đúng exact digest. Content checkpoint là `e2c53a2`; durable handoff
`handoff-6bbc34c31e47dc7c5c414d34` được ghi tại commit `52d1d0e`. Task
`aos15-w5-post-checkpoint-seal` sau đó đã handoff bằng
`handoff-90dac2de4a44eb3255e373a5`; final Continuity refresh được commit tại `e9c386b`
bằng transaction `continuity-tx-9f8da7710427d9eb42e65569`. Catalog revision 4 có
topology `complete`, 6/6 required reference `available`, Genesis state-aware
`missing` và rollback verified.
Rescue authority nằm tại
[`w5-rescue-strategy.md`](../evolution/aos-15/decisions/w5-rescue-strategy.md) và
[`w5-rescue-plan.md`](../evolution/aos-15/analysis/w5-rescue-plan.md). Review authority
R2/evidence nằm tại
[`w5-r2-test-harness-review.md`](../evolution/aos-15/analysis/w5-r2-test-harness-review.md)
và
[`aos15-w5-r2-test-harness-verification.json`](../evolution/aos-15/evidence/aos15-w5-r2-test-harness-verification.json);
Current W5 closeout review/evidence nằm tại
[`w5-r5b-closeout-review.md`](../evolution/aos-15/analysis/w5-r5b-closeout-review.md)
và
[`aos15-w5-r5b-closeout-verification.json`](../evolution/aos-15/evidence/aos15-w5-r5b-closeout-verification.json).
W6 đã mở lớp planning/control plane. P0a
`aos15-w6-p0a-bounded-opening-plan` đã checkpoint content tại `6bada65`, handoff
tại `e27fb87` bằng receipt `handoff-f6cb726d0b03135331e38769`. P0b
`aos15-w6-p0b-capacity-enforcement` đã checkpoint tại `f72641d`, handoff tại
`398e6f9` bằng receipt `handoff-68a7d58ac8c842b71b3429fe`. P0c inventory vượt
12-path ceiling nên đã `STOP_AND_SPLIT`; P0c1
`aos15-w6-p0c1-supervisor-extraction` đã PASS_AFTER_REMEDIATION với exact W5 parity
`83/83`, content `7f5dd8e` và handoff `dbb1c21`. P0c2 six-shard deferred registry đã
PASS_AFTER_REMEDIATION ở 11 non-generated path/427 test-source line, đúng sáu case
non-executable, content `869a1d7` và handoff `8fdce61`. P1a inventory đã
`STOP_AND_SPLIT` trước code thành P1a1 portable-path primitive và P1a2 consumer
admission/shard activation. Strict P1a1 bytes được bảo toàn tại `fa10f89`, nhưng
Context Memory continuation phát hiện concrete-path validator đang được dùng sai cho
historical task glob. P1a1 đã supersede; P1a1r đã tách hai semantics, phục hồi strict
primitive và PASS focused `12/12` + `8/8` trong 290 dòng source/test churn; content
`1769623`, handoff `304ca50`, receipt `handoff-42f0d7b2bca30dd931111408` và refresh
`FRESH` `07f1085` đã hoàn tất. P1a2 inventory đo ba consumer 1.493/1.020/1.604 dòng,
trả `STOP_AND_SPLIT` trước code thành P1a2a export, P1a2b archive, P1a2c restore và
P1a2d activation/integration. P1a2 planning đã content/handoff/refresh tại
`5540c33`/`b0a2dd8`/`9103095`. P1a2a export admission giữ 232 dòng source/test churn,
PASS focused `7/7` và existing export `32/32`; content/handoff/refresh tại
`857c05c`/`9b27351`/`632c1ca`. P1a2b archive admission giữ 249 dòng source/test
churn, PASS focused `8/8` và existing retention/archive `17/17`;
content/handoff/refresh tại `0e250ce`/`8ee9259`/`97d3ec6`. P1a2c restore admission
giữ 213 dòng source/test churn, PASS focused `10/10` và existing restore `23/23`;
content/handoff/refresh tại `778b692`/`c30cc55`/`9f7be7e`. P1a2d giữ 215 dòng test
churn; selector Windows-path PASS `1/1`, mixed aggregate giữ đúng `1 pass / 5
deferred`; content/handoff/refresh tại `44bfb2d`/`3d821f0`/`66b9349`, receipt
`handoff-d908ed52f1e4f6afe64bb9e2`. Windows path collision là behavior gate W6 duy
nhất đã PASS.

Read-only P1b inventory trên base `66b9349` trả `STOP_AND_SPLIT` trước mọi
production/schema/test mutation. Owner restore `1.631` dòng, continuity doctor
`1.364` dòng và W5 restore shard `719` dòng; dependency truth nằm trong staged
catalog, còn restore target/backup/receipt đang bind canonical path order. P1b từ
đây chỉ là parent index cho P1b1 pure stable dependency-order primitive, P1b2 staged
catalog + restore-plan order contract, P1b3 ordered apply/receipt/rollback và P1b4
W6 activation. Mỗi node có 6–7 non-generated path, ceiling `300–380` dòng, tối đa
`10` focused case hoặc `20` integration assertion, watchdog `120s`/heartbeat
`5s`/process-tree kill/zero retry, Final Review, commit và handoff riêng. P1c bị
chặn đến P1b4 handoff.
Planning checkpoint đã Final Review PASS với đúng bốn durable doc path, `0`
source/test/schema churn và `0` executable case; documentation/phase-review `6/6`,
working manifest `263/263`, lifecycle/Adapter `BOUND`; content/handoff/refresh tại
`471216b`/`f74474d`/`90e21fa`, receipt
`handoff-280cec118675567251b3cfd1`.
P1b1 giữ đúng hai source/test path, tổng `319/320` dòng. Primitive thuần
không filesystem IO tạo stable dependency-first order, canonical path + entry ID
tie-break và fail closed cho missing/cycle/duplicate/ambiguous/permutation state.
Focused proof PASS `10/10`; exact-file `py_compile`, Ruff check/format và Pyright đều
PASS dưới watchdog `120s`/heartbeat `5s`/process-tree kill/zero retry. Restore
plan/apply/schema/W6 registry chưa đổi; dependency-order vẫn deferred. Working
manifest `265/265`, documentation/phase-review `6/6`, lifecycle/Adapter `BOUND`,
`git diff --check` sạch và Final Review toàn diff PASS. P1b1 đã
content/handoff/refresh tại `f17f484`/`82117fb`/`46703d2`, receipt
`handoff-004a5ef6561428a0d22cb3e4`.

P1b2 hiện đã bind projection `target_execution_order` vào restore plan từ staged
catalog đã hash-bind, trong khi canonical `targets` và inventory digest không đổi.
Focused proof PASS `10/10`; malformed/unbound catalog, dangling/cycle/ambiguous graph
và forged/missing order đều fail closed trước write. Actual source/test/schema churn
đúng `380/380` dòng; compile, test-file Ruff check/format, Pyright và schema JSON
PASS dưới watchdog. Apply và W6 registry chưa đổi, dependency-order gate vẫn
deferred. Working manifest `266/266`, documentation/phase-review `6/6`, Core PASS,
Adapter `BOUND` và diff check sạch; Final Review toàn diff PASS. Tại checkpoint đó
P1b3 còn chờ content/continuation/handoff P1b2. GitHub-hosted Actions tạm không
khả dụng từ 2026-07-29 đến hết 2026-07-31 do monthly minutes đã cạn, dự kiến reset
2026-08-01. Không kích hoạt hoặc claim hosted run trong cửa sổ này; failure chỉ do
exhausted minutes được bỏ qua, còn failure tái lập cục bộ vẫn là product finding.

P1b2 đã content/handoff/refresh tại `76f3372`/`b11d983`/`9d0c391`, receipt
`handoff-075c8297164c8ba80c3bb679`. P1b3 hiện apply theo validated dependency order,
giữ backup/receipt target inventory path-sorted, bind receipt order riêng và rollback
reverse execution order. Actual churn `268/380` dòng; focused PASS `8/8`, W5 restore
shard PASS `23/23`, compile/Ruff/format/Pyright/schema PASS. Forged order fail trước
backup/write, malformed receipt order fail closed; injected mid-order failure
rollback byte-for-byte. Working manifest và Core PASS `267/267`;
documentation-governance/phase-review PASS `6/6`; Adapter `BOUND`, diff check sạch;
Final Review toàn diff PASS. W6 registry và dependency-order gate vẫn deferred; tại
checkpoint đó P1b4 còn chờ content commit, continuation và handoff P1b3.

P1b3 đã content/handoff/refresh tại `37169d0`/`1696542`/`6794ec7`, receipt
`handoff-a5027f2a02a2604855baf4dd`. P1b4 chỉ sửa hai test-owner file với conservative
churn `137/300` và replay ba proof `10/10 + 10/10 + 8/8`. Selector dependency-order
PASS `1/1`; mixed aggregate expected exit `2` báo đúng `2 passed / 4 deferred`, một
attempt, zero retry, closed streams và không timeout. Compile/Ruff/format/Pyright
PASS; working manifest/Core `267/267`, documentation/phase-review `6/6`, Adapter
`BOUND`, diff check sạch; Final Review toàn diff PASS. Dependency-order behavior
gate được tính PASS. P1b4 đã content/handoff/refresh tại
`81d2103`/`db4f624`/`d6040c3`, receipt
`handoff-014eaaad9d8d5fd463291993`.

Read-only P1c inventory trên base `d6040c3` đo `10.732` dòng owner/regression trực
tiếp và trả `STOP_AND_SPLIT` trước code. P1c chỉ là parent index cho P1c-L gồm
`P1c1` kernel-backed lock primitive, `P1c2a` Context Memory adoption, `P1c2b`
Continuity adoption; P1c-P gồm `P1c3` portability three-domain coordination và
`P1c4` stale-lock shard activation. Mỗi node có scope 6–7 non-generated path,
ceiling `260–340` dòng, tối đa `10` focused case hoặc `20` integration assertion,
watchdog `120s`/heartbeat `5s`/process-tree kill/zero retry, Final Review, commit và
handoff riêng. Kernel advisory lock là liveness authority; TTL/PID-only takeover bị
cấm và legacy empty lock không có evidence phải fail closed. Claim đầu thiếu working
manifest đã fail closed/handoff tại `0dfc449`; corrected planning task hiện tại là
`aos15-w6-p1c-capacity-split-r1` trên base `b558a7d`. Planning đã
content/handoff/refresh tại `a0e872e`/`3756cfd`/`d4dc025`, receipt
`handoff-ada524619129329a5aee6bbc`.

P1c1 trên base `d4dc025` chỉ thêm shared kernel-backed lock primitive và focused
shard, đúng hai code/test owner + bốn durable doc, conservative churn `318/320`.
Stable lock file không bị unlink; `flock`/`msvcrt` là liveness authority, metadata
tối đa `1.024` byte chỉ diagnostic, live owner không thể bị takeover, crash cho phép
reacquire và legacy empty/corrupt lock fail closed. Focused shard PASS `10/10`;
compile/Ruff/Pyright PASS. Registry vẫn `6/2/4`; selector `stale-lock` expected exit
`2` với `W6_CASE_DEFERRED`, zero retry, closed streams và không timeout. Working
manifest/Core `269/269`, documentation/phase-review `6/6`, Adapter `BOUND`; Final
Review PASS.

P1c1 đã content/handoff/refresh tại `65aa806`/`7a1d7e4`/`9667ff4`, receipt
`handoff-f616322327fb46f33f234b13`. P1c2a được claim trên base `9667ff4`, chỉ
migrate Context Memory acquire/release sang shared kernel-backed primitive và thêm
focused shard riêng; không sửa monolith 1.640 dòng, Continuity hoặc portability.
Stable lock file được giữ, live owner trả compatibility reason `TRANSACTION_BUSY`
cùng `TRANSACTION_LOCK_BUSY`, legacy empty/corrupt fail closed trước write/receipt.
Scope giữ 2 code/test owner + 4 durable doc, churn `199/260`; focused `6/6`, Context
Memory `55/55`, compile/Ruff lint/Pyright PASS và shard mới PASS format check.
Whole-file formatter drift của monolith là baseline pre-existing; auto-format ngoài
capacity đã bị dừng và khôi phục. Supplemental task-scope `7/8` vì fixture P1a1r đã
handed-off tại `HEAD`, out-of-scope. Registry vẫn `6/2/4`, stale selector expected
deferred; working manifest/Core `270/270`, docs/phase `6/6`, Adapter `BOUND`; Final
Review PASS. P1c2a đã content/handoff/refresh tại
`09df4e2`/`0ad9b44`/`ced55fb`, receipt
`handoff-a80baac58276abca14c21a04`.

P1c2b được claim trên base `ced55fb`, chỉ migrate Continuity acquire/release sang
shared primitive và thêm focused shard riêng. Owner `continuity-apply` giữ stable
`apply.lock`; live owner trả `CONTINUITY_TRANSACTION_BUSY` cùng
`TRANSACTION_LOCK_BUSY`, legacy empty/corrupt fail closed trước write/receipt.
Rollback giữ verified backup evidence, xóa false catalog/projection/receipt và nhả
kernel lock. Scope giữ 2 code/test owner + 4 durable doc, churn `204/260`. Focused
ban đầu `5/6` do assertion test hiểu sai backup retention; production không đổi và
lượt remediation PASS `6/6`. Continuity regression baseline/post-change `16/16`;
compile/Ruff import lint/Pyright và shard Ruff check/format PASS, production
`F401`/`BLE001` là debt có sẵn không hấp thụ. Registry vẫn `6/2/4`, stale selector
expected deferred; working manifest/Core `271/271`, docs/phase `6/6`, Adapter
`BOUND`; Final Review PASS. P1c3 chờ content commit/continuation/handoff P1c2b.
P1c2b đã content/handoff/refresh tại `a9ab638`/`44d1aea`/`5922e12`, receipt
`handoff-352283139e2695d34888e9da`.

P1c3 trên base `5922e12` chỉ bind portability coordinator vào ba stable kernel lock
theo fixed order portability → Context Memory → Continuity, release reverse order
và preflight đủ ba owned parent trước lock write. Stable owner metadata được giữ;
live owner trả `PORTABILITY_TRANSACTION_BUSY`, legacy empty/corrupt fail closed với
`TRANSACTION_LOCK_LEGACY_UNVERIFIED`, path/link/runtime unsafe giữ
`PORTABILITY_RUNTIME_UNSAFE`; process crash không tạo receipt giả. Scope giữ 2
code/test owner + 4 durable doc, conservative churn `304/340`; focused PASS `7/7`.
Path-security ban đầu `8/9` do downstream symlink được phát hiện sau portability
lock write; production được siết, không nới test, remediation PASS `9/9`. Export
PASS `32/32`, retention/archive PASS `17/17`; compile/Ruff import lint/Pyright và
shard Ruff check/format PASS. Registry giữ `6/2/4`, stale selector expected
deferred; working manifest/Core `272/272`, docs/phase `6/6`, lifecycle/Adapter
`BOUND`; Final Review **PASS_AFTER_REMEDIATION**. P1c4 chờ content
commit/continuation/handoff P1c3.

P1c3 đã content/handoff/refresh tại `167f5fa`/`8293ed6`/`712b311`, receipt
`handoff-ae3e82d44d07d7228d531666`. P1c4 được claim trên base `712b311`, chỉ sửa
W6 registry driver và stale-lock shard; production giữ nguyên. Conservative test
churn `147/300`; bốn proof đã handoff replay PASS `10/10 + 6/6 + 6/6 + 7/7`.
Selector stale-lock PASS `1/1` với `4/4` proof; registry chuyển đúng gate này thành
executable và hiện là `6 registered / 3 executable / 3 deferred`. Mixed aggregate
trả expected exit `2` với `3 passed / 3 deferred`, reason `W6_CASE_DEFERRED`, một
attempt mỗi worker, zero retry, closed streams, không protocol error và không
timeout. Compile, Ruff check/format, Pyright exact-file PASS; multi-generation,
partial-loss và clean-clone giữ nguyên byte hash. Working manifest/Core `272/272`,
documentation/phase-review `6/6`, lifecycle/Adapter `BOUND`, diff check sạch; Final
Review **PASS**; không hosted Actions nào được chạy hoặc claim.

P1c4 đã content/handoff/refresh tại `320e47b`/`9f562ee`/`cf7cbce`, receipt
`handoff-9c82e04e243a13453fccddff`; stale-lock gate đã đóng và ba recovery shard còn
lại vẫn deferred đúng byte hash.

P2a inventory trên base `cf7cbce` đo `14` direct owner/regression path với `9.631`
dòng, vượt ceiling `12` path và `500` diff line nên trả **STOP_AND_SPLIT** trước mọi
source/test/schema mutation. Contract hiện tại chỉ có hop `0→1` với current
generation `1`; two-hop acceptance cần explicit generation-2 contract, ordered
path/receipt và bounded unknown-extension evidence, không được fake hop hoặc silent
downgrade. Parent P2a không executable và chia `P2a-G` (`P2a1→P2a2`), `P2a-T`
(`P2a3a→P2a3b→P2a3c`), `P2a-P` (`P2a4a→P2a4b`) và `P2a-I` (`P2a5`). Mỗi node tối
đa `8` non-generated path, source/test churn `300–380`, focused case tối đa `10`
hoặc integration assertion tối đa `20`, watchdog `120s`/heartbeat
`5s`/kill-tree/zero-retry, Final Review và handoff độc lập. Unknown extension chỉ
được giữ trong bounded non-authoritative envelope qua byte-budget và recursive
secret/forbidden-payload guard; unsupported future generation giữ source bytes và
fail closed. Planning task `aos15-w6-p2a-capacity-split` chỉ sửa bốn durable
authority doc cùng working manifest/generated Context Memory, giữ
`0` source/test/schema churn. Planning diff giữ đúng `8` path đã claim;
diff/JSON PASS, working manifest/Core `272/272`, docs/phase `6/6`,
lifecycle/Adapter `BOUND`, mọi gate một attempt, zero timeout/retry; Final Review
**PASS**. Planning đã content/handoff/refresh tại
`5eb6c46`/`7c46830`/`2ef68cc`, receipt
`handoff-c9b9fd61c604d7c239b1b9bc`.

Task `aos15-w6-p2a1-migration-chain-primitive` trên base `2ef68cc` chỉ thêm
pure migration-chain resolver và focused shard riêng; registry, schema, transaction,
export, restore và deferred W6 shard giữ nguyên. Resolver trả unique stable path,
fail closed registry cycle/non-monotonic và requested path missing/ambiguous, hard
cap `8` hop; chưa có production binding hoặc generation-2 claim. Source/test churn
`276/300`, focused PASS `10/10`, compile/Ruff check+format/Pyright exact-file PASS
sau remediation executable bit + format cơ học. Final Review thay path enumeration
có nguy cơ tổ hợp bằng bounded dynamic counting; clean rerun vẫn PASS. Whole diff
đúng `10` claimed path/`6` non-generated path; working manifest/Core `274/274`,
docs/phase `6/6`, lifecycle/Adapter `BOUND`, ba deferred shard giữ nguyên hash. Final
Review **PASS_AFTER_REMEDIATION**. P2a1 đã content/handoff/refresh tại
`bae458d`/`2c388a0`/`d6f8088`, receipt
`handoff-ce7df590c599a6d0209f2ce9`; mọi invocation dùng watchdog và zero retry.

Task `aos15-w6-p2a2-capacity-split` đã inventory P2a2 trên clean base
`d6f8088`. Direct surface tối thiểu có `9` non-generated path: catalog schema,
Continuity doctor, project template, legacy doctor regression, focused shard mới và
bốn authority doc. Phạm vi vượt ceiling riêng `8` path và trộn generation contract
với runtime admission, nên quyết định **STOP_AND_SPLIT** trước mọi
source/test/schema/template mutation. Parent P2a2 không executable và được thay bằng
`P2a2a→P2a2b`: P2a2a chỉ sửa schema/template/focused schema shard (`7` path, churn
tối đa `320`, tối đa `8` case); P2a2b chỉ sửa doctor/legacy fixture/focused admission
shard (`7` path, churn tối đa `380`, tối đa `10` case). Generation `2` phải explicit;
`migration_extensions` là bounded non-authoritative envelope qua recursive
secret/forbidden-payload scan và byte budget; generation `1` trở thành
migration-required/authority unavailable, còn future generation giữ exact source
hash và fail closed. Transaction, portability, canonical catalog và deferred W6
shard bị freeze đến node phụ thuộc. Mọi command dùng watchdog
`120s`/heartbeat `5s`/kill-tree/zero-retry; mỗi node có Final Review, commit và
handoff riêng. Planning task chỉ sửa bốn authority doc cùng working
manifest/generated Context Memory, giữ `0` product churn. Diff đúng `8` claimed
path/`4` non-generated path; diff/JSON/path gate PASS, working manifest/Core
`274/274`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, mọi command một attempt và
zero timeout/retry; Final Review **PASS**. Planning đã content/handoff/refresh tại
`d9526ce`/`c899bef`/`d3bfff0`, receipt
`handoff-b4ebb42a5fd7d4de3a3fc032`.

Task `aos15-w6-p2a2a-generation-contract` trên base `d3bfff0` chỉ sở hữu
catalog schema, project template, focused generation-contract shard và bốn authority
doc. Schema explicit generation `2`; optional `migration_extensions` có tối đa `8`
strict envelope mang SHA-256 evidence, mỗi envelope tối đa `32` field và chỉ nhận scalar hoặc
shallow bounded scalar collection. Template dùng generation `2` với envelope rỗng.
Doctor, legacy regression, transaction, portability, canonical catalog và deferred
W6 shard không đổi. Contract/test churn `181/320`, focused PASS `8/8`, official Draft
2020-12 schema/instance gate PASS, legacy Continuity PASS `36/36`,
compile/Pyright PASS. Ruff import-order lần đầu fail, đã remediation cơ học và clean
check/format PASS. Final Review sửa overclaim “self-hashed” thành SHA-256 evidence
field và nhãn planning task lịch sử. Whole diff đúng `11` claimed path/`7`
non-generated path; focused `8/8`, schema gate, legacy `36/36`, static exact-file,
docs/phase `6/6`, Core `275/275`, lifecycle/Adapter `BOUND` đều clean; ba deferred
hash giữ nguyên. Final Review **PASS_AFTER_REMEDIATION**; content/handoff/refresh đã
đóng tại `da3349a`/`6bff064`/`b6473c9`, receipt
`handoff-33089512f004989c8ba8ef41`. Mọi command có watchdog
`120s`/heartbeat `5s`/kill-tree/zero-retry.

Owner đã ngắt W6 có chủ đích tại `b6473c9` trước P2a2b để xử lý tăng trưởng
append-only của task ledger và governance authority cùng chi phí full doctor/load.
P2a2b chưa được claim; BR0–BR5 là remediation lane độc lập, giữ nguyên semantic và
transaction/portability boundary của P2a2b. Audit, sub-plan và exact resume contract:
[`w6-bloat-containment-plan.md`](../evolution/aos-15/analysis/w6-bloat-containment-plan.md).

Decision
[`AOS15-D-W6-BOUNDED-001`](../evolution/aos-15/decisions/w6-bounded-execution-strategy.md)
và
[`W6 decomposition plan`](../evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md)
bắt buộc Capacity Gate, sub-plan/sub-task, watchdog verification và checkpoint/handoff
riêng. P0b enforcement rồi P0c harness phải hoàn tất trước sáu behavior gate.
AOS-14 vẫn là verified release gần nhất.

AOS15-W1 xác minh Context Memory v1 khi đó có 4 hot, 2 warm, 0 cold record, 19 task
đều `handed-off`, 20 handoff receipt và 24 fixture current-generation. Baseline tại
W1 đã có project isolation, freshness, authority, transaction, rollback, compaction
no-delete và projection budget nhưng chưa có versioned critical-set completeness,
multi-generation migration, durable reference graph, continuation/rebase,
retention/export/restore hoặc partial-loss recovery. Thiết kế được chấp nhận cho W2
là reference envelope nhỏ cùng type-specific authority; không copy Genesis, roadmap
hoặc handoff vào memory database cạnh tranh. Authority W1:
`docs/evolution/aos-15/analysis/durable-context-contract-inventory.md`.

W1 checkpoint tại `f0ee4d8` và handoff tại `b459fb9`. AOS15-W2 hiện đã thiết kế
application-owned continuity catalog, Core record type registry/recovery profile,
requirement `required`/`state-aware`/`advisory`, typed dependency/supersession và hai
trục topology completeness/authority readiness. Context Memory/Genesis v1 được giữ
nguyên byte khi adopt overlay; unknown generation phải preserve và fail closed.
Adversarial acceptance matrix khóa 29 case, không cho specification-only được tính
pass. Final review W2 trả `PASS_AFTER_REMEDIATION`; Core ownership, registry/profile
hash, role/cardinality, lifecycle và application-extension boundary đã được sửa. W2
đã checkpoint tại `b085bdb`; W3 read-only schema/doctor được mở sau cumulative gate.
Authority:
`docs/evolution/aos-15/analysis/critical-set-reference-envelope-proposal.md`.
Review evidence:
`docs/evolution/aos-15/analysis/w2-final-review.md` và
`docs/evolution/aos-15/analysis/w2-final-review-addendum.md`.

Cumulative review tại base `f944abe` replay PASS 14 release checkpoint đại diện và
xác minh 16 manifest lịch sử có source provenance nhất quán. Current local suite vẫn
PASS Core 209/209, aggregate 33/33, Context Memory 24/24 và Genesis adversarial
52/52. Tuy nhiên audit tìm thấy blocker về handoff evidence không còn reachable,
builder `verified-release` chưa enforce provenance, telemetry lưu raw evidence dù
claim redaction và Genesis fresh-clone fail khi Git dùng `core.autocrlf=true`.
Hosted run
[`29986491640`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29986491640)
PASS Ubuntu/macOS nhưng FAIL Windows đúng Genesis transaction case. Bốn material
finding bổ sung nằm ở Context Memory fail-closed/schema parity và CI
whitespace/diagnostics. Authority và repair gate:
`docs/evolution/aos-15/analysis/cumulative-roadmap-code-review.md`.

Cumulative Phase Review Gate không còn chỉ là policy trong `docs`. Enforcement
projection release-owned hiện nằm trong `.agents/AGENTS.md`, Core bootstrap/runtime
invariant, workflow routing, reviewer workflow và Agent OS maintenance guard; root
`AGENTS.md` bind projection đó vào source workspace. Focused enforcement fixture pass
6/6; working-baseline tại checkpoint projection pass Core 210/210 và aggregate
35/35. Manifest `aos15-cumulative-review-enforcement-working` của checkpoint đó có
provenance `working-baseline`; current working manifest đã được CR-F03 thay thế như
mô tả dưới. Không manifest nào trong repair gate này là verified release mới hoặc tự
đóng các runtime blocker còn lại của cumulative audit.

CR-F01 đã được remediate và checkpoint: Context Memory chỉ nhận evidence từ
exact Git blob thuộc commit có thật và reachable, refresh chặn file uncommitted hoặc
untracked, còn handoff mới dùng schema v2 với `path` + `sha256` + `git_commit`.
Receipt v1 lịch sử không bị sửa; doctor tìm exact bytes trong reachable path history
và disclosure 23/178 reference không thể phục hồi. Sau handoff, doctor trả `FRESH`
với 155/178 reference recoverable; focused fixture PASS 32/32. Content commit là
`1e4939f`, durable handoff commit là `273180a`; manifest
`aos15-cr-f01-git-durable-evidence-working` giữ provenance `working-baseline`.

CR-F02 đã checkpoint tại content `87611bc` và handoff `8154279`:
`verified-release` builder chỉ chấp nhận locator và
commit đầy đủ khi commit có thật, bằng exact HEAD, locator trùng configured Git
remote và mọi release-owned byte trùng snapshot commit. Failure không sửa manifest;
dirty tree chỉ có thể tạo `working-baseline`. Update consumer còn bắt buộc
`created_from_repository_head == source_commit`. Focused adversarial fixture PASS
10/10, Core 213/213 và aggregate 39/39 tại checkpoint. Scope trả
`PASS_AFTER_REMEDIATION`, không phải verified release và chưa đủ điều kiện mở W3.

CR-F03 đã checkpoint tại content `850af15d` và handoff `ae5ebd1`: activation receipt
schema v2 chỉ lưu HMAC cho task/evidence với domain separation, giới hạn input, exact
validator và khóa local 32 byte permission `0600`. Review/history chỉ nhận receipt v2 hợp lệ và
không trả raw evidence. Receipt v1 hoặc tampered record bị cô lập, đồng thời
`privacy_unsafe_records_ignored` disclosure số record local cũ có nguy cơ chứa raw
data thay vì tự ý xóa runtime consumer. Focused privacy fixture PASS 9/9. Final
Review đã sửa malformed Unicode, non-string hash container, key permission và
unbounded JSONL read. Working manifest hiện là
`aos15-cr-f03-telemetry-privacy-working`; Core PASS 214/214, aggregate PASS 40/40 và
lifecycle `BOUND`. Verdict scope là
`PASS_AFTER_REMEDIATION`.

CR-F04 đã được xác minh trên base `ae5ebd1`. Genesis dùng byte canonical của Git
`HEAD` cho path tracked và clean, còn path untracked/staged/đang transaction vẫn dùng
byte thực; fresh-clone fixture ép `core.autocrlf=true`, xác nhận CRLF thật và PASS
7/7. Context Memory runtime giữ exact Git-blob contract, còn fixture legacy CR-F01
được sửa để không claim hash CRLF không tồn tại trong history; focused PASS 32/32.
Telemetry giữ mode `0600` được kiểm chứng trên POSIX và dùng DPAPI current-user cho
khóa at-rest trên Windows; focused privacy PASS 10/10 và capability lifecycle
23/23. Genesis validator PASS 9/9, adversarial PASS 52/52. Working baseline tại
`f8294b9` PASS Core 215/215 và aggregate 41/41. Hosted
[`run #41`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30016001782)
PASS Ubuntu, macOS và Windows; Windows job hoàn tất trong 3m27s. Verdict CR-F04 là
`PASS_AFTER_REMEDIATION`. Tại checkpoint CR-F04, W3 tiếp tục bị giữ bởi
CR-F06–CR-F08 và cumulative verdict tổng khi đó vẫn là `REMEDIATION_REQUIRED`.

CR-F05 đã sửa trust boundary của Context Memory manifest validator. Doctor không còn
gọi `.get()`, tạo set hoặc đọc budget trên nested value chưa chứng minh type;
top-level/repository/sources/source fields/budgets sai shape trả `DEGRADED` cùng
reason code có cấu trúc thay vì traceback. Focused corruption matrix gồm bảy họ input
và PASS 33/33; working manifest
`aos15-cr-f05-context-manifest-fail-closed-working` PASS Core 215/215, aggregate
41/41, routing và Context Memory doctor vẫn `FRESH`. Final Review đã tìm rồi sửa
nhánh tier object không hashable và top-level scalar response. Hosted
[`run #44`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30059654882)
tại commit `fb10e874af4e491c398926a770bdb7ab1e70914b` PASS Ubuntu, macOS và
Windows trong 3m47s. CR-F05 đạt `PASS_AFTER_REMEDIATION` và chờ durable
checkpoint/handoff tại thời điểm scope verification.

CR-F05 sau đó đã được checkpoint bằng content commit `fb10e87`, evidence commit
`d7acdaa` và durable handoff commit `28b38b3`. CR-F06 đã khóa parity giữa active-task
ledger schema, runtime validator và transaction writer: enum status, giới hạn
title/owner/scope/evidence, full commit, timestamp có timezone và payload cấm đều
fail closed bằng reason code có cấu trúc. Corruption/writer matrix focused PASS
35/35; Core PASS 215/215 và aggregate PASS 41/41 trên working baseline
`aos15-cr-f06-task-ledger-parity-working`. Final Review bổ sung ledger-wide privacy
scan và writer-side type/size gate; không còn blocker/material finding trong scope.
Hosted CI observation cho checkpoint thông thường được giao cho chủ sở hữu, không
làm agent dừng lộ trình. CR-F06 đạt `PASS_AFTER_REMEDIATION` cục bộ và chờ durable
checkpoint/handoff; tại thời điểm scope verification, W3 vẫn bị CR-F07–CR-F08 cùng
cumulative `REMEDIATION_REQUIRED` chặn.

CR-F06 sau đó đã checkpoint bằng content commit `c52875a` và durable handoff commit
`e53aba7`. CR-F07 đã thay CI working-tree no-op bằng committed-range checker dùng
push `before` hoặc pull-request base tới `HEAD`, fallback bằng `diff-tree --root -m`
và vẫn kiểm working/staged diff. Workflow checkout full history để base luôn có thể
verify; missing/malformed base fail closed. Git fixture thật tái hiện lỗi cũ rồi
chứng minh HEAD và multi-commit range behavior PASS 5/5. Working baseline
`aos15-cr-f07-committed-whitespace-working` PASS Core 217/217 và aggregate 42/42.
Final Review sửa merge-commit fallback; CR-F07 đạt `PASS_AFTER_REMEDIATION`, content
checkpoint `4b1e05e` và durable handoff `bf9d4dd`. Hosted CI observation thuộc chủ
sở hữu.

CR-F08 đã reconcile implementation diagnostic có từ `3350e54`/`0ae4314` và gia cố
privacy/portability: decode partial bytes khi timeout, redaction trước bounded tail,
che JSON sensitive key và bearer token, unknown-JSON fallback, failed-child limit và
không project field sai type. Focused fixture PASS 7/7; Core PASS 217/217 và
aggregate PASS 42/42 trên working baseline
`aos15-cr-f08-bounded-child-diagnostics-working`. Final Review đã remediate sáu
material gap; content checkpoint là `c4b8790`, durable handoff là `75753e3`. Agent
không theo dõi hosted CI thông thường; integration timeout giữ tối thiểu 120 giây và
việc quan sát thuộc chủ sở hữu.

Cumulative rerun trên base `5f44fd4` không chỉ tin aggregate PASS mà audit lại
schema/runtime, privacy, provenance và adversarial surface. CR-F09 phát hiện
self-rehashed receipt vẫn có thể được list dù sai project/shape hoặc chứa transcript
marker. Runtime giờ validate exact field set, project binding, ID/filename,
reachable commit, evidence v1/v2 và forbidden payload trước khi list; focused Context
Memory PASS 39/39. Live repository có 35/35 receipt hợp lệ, 249 evidence reference,
226 recoverable và đúng 23 legacy unrecoverable warning.

CR-F10 phát hiện redactor của F08 bỏ lọt sensitive key có namespace prefix. Regex
hiện che `OPENAI_API_KEY`, `GITHUB_TOKEN`, `AWS_SECRET_ACCESS_KEY`,
`client_secret`, bearer/basic token trước bounded tail, đồng thời giữ false-positive
guard; focused fixture PASS 15/15. Working manifest
`aos15-cumulative-security-remediation-working` có provenance `working-baseline`,
lifecycle `BOUND`, Core 217/217 và aggregate 42/42. Cumulative verdict là
`PASS_AFTER_REMEDIATION` với 0 blocker/material finding còn mở trong scope. Content
checkpoint `0b825ce`, durable receipt `handoff-383cd6bb5f6b67b65eaefffc` và handoff
commit `eec3a21` đã được ghi; W3 chuyển sang `Ready` nhưng chưa được claim hoặc
triển khai.

AOS15-W3 hiện có continuity catalog schema v1, release-owned record type registry và
recovery profile, unbound consumer template, cùng read-only doctor trên CLI/MCP.
Doctor validate exact registry/profile hash, portable Git-durable source, role và
cardinality, dependency/supersession graph, privacy boundary và type-specific
authority readiness; topology complete không tự cấp authority. Focused fixture sau
Final Review PASS `36/36` với `non_executable=0`, Context Memory regression `39/39`,
Core working manifest `223/223` và aggregate `43/43`. Review đã remediate identity
tuple, missing revision rule, task-ledger result mapping và bounded failure path;
verdict là `PASS_AFTER_REMEDIATION`. Canonical workspace vẫn chưa materialize
application-owned `continuity.json`, nên continuity doctor trả `UNCONFIGURED` có chủ
đích. Content checkpoint W3 là `8cb40e4`; durable receipt
`handoff-7359d25602e5aa0599449819` đã đóng task. W4 hiện có transaction service cho
initialize/refresh/migrate/repair/rollback, backup và receipt strict, continuation
transaction của Context Memory, CLI/MCP adapter cùng migration v0→v1 đã đăng ký.
Final Review đã remediate plan/backup/receipt rehash boundary và lỗi khởi động MCP,
sau đó PASS transaction `16/16`, Continuity `36/36`, Context Memory `43/43`, Core
`228/228` và aggregate `44/44`. Catalog canonical đã được materialize bằng
transaction `continuity-tx-88f803695e92cfc847a35a49`; topology `complete`, nhưng
authority tạm `unavailable` trong dirty pre-checkpoint state do release manifest,
Context Memory và task ledger đang khác committed source; Genesis vẫn `missing` đúng
boundary. W4 đã checkpoint/handoff; Continuity hiện topology `complete`, toàn bộ 6
required reference `available`, còn Genesis state-aware `missing` đúng chủ đích.
W5 rescue giữ base `13fe73d`; design/acceptance authority:
`docs/evolution/aos-15/analysis/w5-retention-portability-design.md`. Decision
`AOS15-D-W5-RESCUE-001` chọn salvage-first với tối đa một task active. R1 đã inventory
đủ tracked/untracked source và chọn `SALVAGE_SELECTIVE`; R2 đã tách 5 shard cùng
support module, bỏ dynamic namespace injection, giữ exact parity `83/83` và đóng
orphan-pipe timeout blocker. R3a đã tách bounded IO/path/Git foundation 1.268 dòng,
giảm facade xuống 5.234 dòng và giữ exact parity. R3b tiếp tục tách retention/archive
mixin 1.020 dòng, giảm facade còn 4.313 dòng và giữ retention/archive `17/17`,
aggregate exact parity `83/83`. R3c đã tách export mixin 1.493 dòng, giảm facade còn
2.926 dòng và giữ exact parity. R3d đã tách restore mixin 1.604 dòng, giảm facade
còn 1.423 dòng và tiếp tục giữ exact parity `83/83`.
Production modularization R3 và integration R4 đã hoàn tất; source freeze 32 path
đã bind exact hash. R5 attempt đã cancel sau post-manifest static finding; R4b
static convergence đã complete và source freeze mới bind exact hash. R5b cùng
post-checkpoint Continuity seal đã handoff; W5 không còn task active.
W6 planning/control plane P0a–P0b đã handoff. P0c bị tách thành P0c1 shared
supervisor và P0c2 six-shard registry; cả hai đã handoff. P1a1r đã handoff; task
planning-only `aos15-w6-p1a2-capacity-split` đã handoff; P1a2a export collision
admission đã handoff; P1a2b archive collision admission đã handoff; P1a2c restore
collision admission đã handoff; P1a2d Windows-path activation đã handoff tại
`3d821f0` và refresh `66b9349`. Windows path collision là behavior gate W6 duy nhất
đã PASS implementation. P1b planning-only đã handoff tại `f74474d`; P1b1 pure
dependency-order primitive đã handoff tại `82117fb`; P1b2 restore-plan contract đã
handoff tại `b11d983`; P1b3 ordered apply đã handoff tại `1696542`; P1b4
dependency-order activation Final Review PASS và đang chờ content commit. Stale-lock,
multi-generation, partial-loss và clean-clone vẫn deferred.
Evidence W3:
`docs/evolution/aos-15/evidence/aos15-w3-continuity-doctor-verification.json`; review:
`docs/evolution/aos-15/analysis/w3-final-review.md`.
Evidence W4:
`docs/evolution/aos-15/evidence/aos15-w4-continuity-transactions-verification.json`;
review: `docs/evolution/aos-15/analysis/w4-final-review.md`.
Evidence W5:
[`aos15-w5-retention-portability-verification.json`](../evolution/aos-15/evidence/aos15-w5-retention-portability-verification.json);
review:
[`w5-final-review.md`](../evolution/aos-15/analysis/w5-final-review.md).
R2 characterization evidence:
[`aos15-w5-r2-test-harness-verification.json`](../evolution/aos-15/evidence/aos15-w5-r2-test-harness-verification.json);
review:
[`w5-r2-test-harness-review.md`](../evolution/aos-15/analysis/w5-r2-test-harness-review.md).
R3b retention/archive evidence:
[`aos15-w5-r3b-retention-archive-verification.json`](../evolution/aos-15/evidence/aos15-w5-r3b-retention-archive-verification.json);
review:
[`w5-r3b-retention-archive-review.md`](../evolution/aos-15/analysis/w5-r3b-retention-archive-review.md).
R3c export evidence:
[`aos15-w5-r3c-export-verification.json`](../evolution/aos-15/evidence/aos15-w5-r3c-export-verification.json);
review:
[`w5-r3c-export-review.md`](../evolution/aos-15/analysis/w5-r3c-export-review.md).

AOS14-W1 xác nhận repository chưa có Genesis schema, validator, lifecycle, doctor
reason code, actual instance hoặc adversarial fixture. Project Binding chỉ trả lời
đúng repository; Context Memory phục hồi state/evidence; Project Memory chỉ là derived
projection; `project-overview.md` chỉ là narrative template. Phase charter nằm tại
`docs/evolution/aos-14/phase-charter.md`, inventory và challenge gate nằm tại
`docs/evolution/aos-14/analysis/genesis-contract-inventory.md`. Kết quả challenge là
`ACCEPTED_WITH_GATES`: confirmation phải là explicit owner event, inference chỉ tạo
draft, actual Genesis thuộc application và package purity phải chặn consumer data.
W1 đã được checkpoint tại commit `4f326e7`; W2 được mở tại chính HEAD này trước mọi
thay đổi engine hoặc template.

AOS14-W2/R1 đã khóa schema proposal tại
`docs/evolution/aos-14/analysis/genesis-schema-proposal.md`. Thiết kế chọn claim group
có provenance riêng; lifecycle state luôn được derive; `confirmed` bắt buộc resolve
durable application-owned confirmation receipt bind project/document/claim/evidence;
Git/research/project-decision inference chỉ tạo draft. Actual instance ở
`.agents/project/genesis.json` và receipt ledger ở
`.agents/project/genesis-confirmations/**`, đều không thuộc release manifest.
W3/R1 đã thêm hai Core schema, validator dependency-free, CLI
`agent-os genesis doctor` và focused fixture 9/9. Doctor derive deterministic sáu
state; invalid document là `draft` với reason code riêng. W4/R1 đã review contract
template/projection/migration tại
`docs/evolution/aos-14/analysis/genesis-template-projection-migration.md`: placeholder
không có authority, projection tối đa 64 KiB chỉ chứa active confirmed claim và
Genesis migration tách khỏi release migration lẫn owner confirmation.

AOS14-R1 audit authority nằm tại
`docs/evolution/aos-14/analysis/w1-w5-integrity-audit.md`. Audit bác trạng thái
assurance cũ vì inline `confirmed_by=owner`, value-only confirmation basis, empty
product truth, bare project decision, required extension, schema parity và fixture
blind spot. Sau remediation W3/R1, focused fixture 9/9 và adversarial executable
46/46 PASS; ba domain Node monorepo, Python service và documentation site đều pass.
Predicted-release snapshot R1 với 205 release entry pass aggregate 32/32 gồm package,
update/rollback, migration và cross-project recovery.

W6 hiện đã thêm placeholder `unbound-consumer`, projection schema, source/projection
boot health và transaction tách biệt cho migration, owner semantic confirmation,
projection regeneration và interrupted recovery. Plan khóa Git HEAD, verified
Binding/fingerprint, revision/source/evidence hash và exact delta; write dùng
write-ahead backup/receipt, atomic replace, post-doctor và rollback. Migration chỉ tạo
draft và không sinh confirmation authority. Focused W6 pass 7/7; clean-clone recovery
đúng confirmed Genesis không cần chat; adversarial corpus hiện 52/52 executable và
không còn case specification-only.

Canonical manifest AOS-14 có 209 release-owned entry, không có unclassified path và
pass aggregate 33/33 gồm package/update/migration/cross-project tại commit `5d9389f`.
Receipt nằm tại `docs/evolution/aos-14/evidence/w6-verification.json`. Fresh-session
fixture đã phục hồi confirmed Genesis từ clean clone không cần chat; canonical
workspace vẫn không tạo actual Genesis.

AOS-13.2 được mở vì audit độc lập xác nhận aggregate 29/29 trước đây chỉ chứng minh
routing/integrity, không chứng minh chuỗi MCP/Studio; đồng thời local
`notebooklm-research` và global `nlm-skill` có policy chọn interface mâu thuẫn. Local
registered capability hiện được xác định là authority khi Agent OS `BOUND`; host
skill chỉ là reference. Behavioral contract mới chặn hỏi chọn CLI/MCP không cần thiết,
thiếu source scope, mất conversation continuity, convenience bulk-download và
mutation trong read-only.

Live gate hiện tại dùng MCP 0.9.0 trên notebook AOS-13 đã pin: `server_info`, notebook
hiện hữu, hai source alias, scoped query, completed mind map và focused follow-up dùng
cùng conversation đều PASS; không download hoặc external mutation. MCP không trả node
graph của mind map nên interaction dùng semantic fallback đã disclosure. Bằng chứng
đã redaction nằm tại
`docs/evolution/aos-13-2/evidence/live-notebooklm-acceptance.json`.

Hậu kiểm thực tế đã ghi nhận nợ kỹ thuật `AOS-NLM-DEBT-001`: MCP 0.9.0 chưa có một
operation hợp nhất để Codex đọc exact Studio artifact content cùng prompt,
source/citation mapping, hash và limitation trong một lần gọi. Khả năng này có thể
xây bằng companion MCP adapter hoặc upstream change hợp nhất status, targeted
retrieval, parsing và provenance. Nợ đang `DEFERRED`, không có active implementation
task, không chặn AOS-14 và không thay đổi sequence hiện hành. Record canonical cùng
acceptance gate nằm tại
`docs/evolution/aos-13-2/analysis/notebooklm-artifact-read-debt.md`; AOS-19 là cửa sổ
đánh giá implementation và AOS-21 sở hữu field proof.

Canonical roadmap, Durable Work Governance Contract, AOS-13 phase charter và active
scope đã được lưu. Các artifact quản trị chính dành cho chủ sở hữu đã chuyển sang
chính sách Vietnamese-first tại commit `dd8e7e8`; technical identifier và machine
record vẫn giữ tiếng Anh.

AOS13-W1 đã pin hai repository, sáu thời kỳ, milestone commit, artifact hash,
authority class, contamination boundary và known gap trong
`docs/evolution/aos-13/evidence/source-manifest.json`. Bản inventory cho người đọc nằm
tại `docs/evolution/aos-13/analysis/evidence-inventory.md`. Năm legacy artifact trong
canonical import đã được xác minh có byte trùng với LiveTube V9 snapshot; lịch sử
V1–V7.7.6 vẫn chỉ là retrospective narrative và không được coi là runtime proof.

AOS13-W2 đã dựng lại kiến trúc P0–P2 trong
`docs/evolution/aos-13/analysis/legacy-architecture-reconstruction.md`. Kết quả xác
minh V8 có nền mission/thinking/layering/routing thật nhưng nhiều hard-enforcement
claim vượt quá code; mixed manifest ký cả Project Adapter/Memory đang nhiễm InsureGO.
V9 tách ownership và derived lifecycle state, giảm `.agents` từ 590 xuống 123 file,
nhưng baseline vẫn giữ nguyên resolver và memory protocol; AOS-4 mới migration/bind
LiveTube. Không tìm thấy direct project input/output contract, chỉ tìm thấy các bề
mặt gần nghĩa Constitution First, Project Overview và Planner; claim mạnh hơn vẫn là
`UNKNOWN`.

AOS13-W3 đã audit kiến trúc canonical hiện tại độc lập tại base commit `4f1fe72`.
Report xác minh lifecycle `BOUND`, Core 195/195, 15 active capability, 10 workflow,
20 schema, 25 MCP read-only tool và Context Memory `FRESH`. Nền ownership, integrity,
transaction, rollback, migration và recovery đã có evidence mạnh. Router V2 vẫn là
lexical token scoring chứ chưa phải semantic reasoning; research connector chưa tự
truy vấn GitHub/NotebookLM; canonical workspace có 0 candidate/lifecycle receipt/
usage observation; Control Center chưa có browser UX E2E; Project Genesis completeness
contract và task rebase lifecycle chưa tồn tại.

W3 đã handoff bằng receipt bất biến `handoff-c33667b56c3af8d8c29fcee0`; aggregate eval
local pass 27/27. Receipt lưu hash của report, phase charter, current status và evidence
đầu vào tại thời điểm handoff, không phải release receipt.

AOS13-W4 đã hoàn thành comparison matrix và regression register. Kết luận hiện tại:
không có bằng chứng mission reversal; safety/project isolation/integrity/transaction/
memory/portability được cải thiện. Safe observability breadth là regression cần
replacement ở AOS-18; creative/UI route breadth bị remove nhưng impact vẫn `UNKNOWN`.
Project Genesis là current gap deferred AOS-14, không phải contract legacy đã chứng
minh bị xóa. Rủi ro chính là implementation imbalance: nền governance/release đi xa
hơn meaning, autonomy và learning; không có lý do evidence-backed để rewrite toàn bộ.
W4 đã handoff bằng receipt bất biến `handoff-529b01143ee4b7b1bae667e5` với exact
evidence hash; receipt không phải release receipt hay bằng chứng operational usage.

AOS13-W5 đã hoàn thành tại base commit `04c05ae`. Notebook owned/private
`f8cadf96-6ffb-4e5b-afe2-7d8c258ca7b1` có 23 independent source và ba source W2/W3/W4
chỉ được thêm sau independent synthesis. Reconciliation bác các claim bị trộn
legacy/consumer/advisory và giữ nguyên verdict W4. Studio report, data table, mind map
và slide deck đã hoàn tất; MCP misclassify mind-map type nhưng UI xác minh đúng, còn
slide được final UI + MCP xác minh `completed`.

Repository gate W5 pass: lifecycle `BOUND`, Core 195/195, routing validation pass và
aggregate eval 27/27. W5 đã handoff bằng receipt bất biến
`handoff-5e219fd2d7f43eef648004e1`; receipt lưu exact evidence hash, không biến Studio
artifact thành authority.

Owner đã khóa cách vận hành NotebookLM tại
`docs/notebooklm-research-operating-model.md`: notebook/corpus hiện có là research
runtime được agent dùng trực tiếp qua MCP; Studio là bề mặt khám phá và follow-up;
download/export không phải workflow mặc định. Agent chỉ lưu kết luận đã lọc cùng
provenance tối thiểu và vẫn phải xác minh claim kỹ thuật bằng Git/source/test/runtime.
Quy tắc này không nâng NotebookLM thành boot hoặc completion authority.

AOS13-W6 đã review target constitution, challenge record và dependency sequence.
Contract mới khóa primary user, input/transformation/output/outcome, định nghĩa hữu
hạn cho “100% recovery”, 12 invariant và risk-tiered autonomy. Challenge review bác
cách hiểu automation là quyền vô hạn, giữ owner sovereignty ở mission/risk ceiling và
giữ agent autonomy cho reasoning/planning/delegation trong scope được cấp. Thứ tự
AOS-14 → AOS-22 không đổi; AOS-14 Genesis là dependency kế tiếp.

Repository gate W6 pass: lifecycle `BOUND`, Core 195/195, routing validation và
aggregate eval 27/27. Handoff bất biến là
`handoff-3f5cb9b4d6b8d80406378278`; receipt lưu evidence hash tại thời điểm verification
và không phải bằng chứng AOS-14 runtime.

Host đã nâng `notebooklm-mcp-cli` bằng `uv tool` từ 0.8.6 lên 0.9.0, cài upstream
user-level skill 0.9.0 cho Codex và nâng skill Antigravity lên 0.9.0. Codex MCP được
cấu hình bằng `uvx`. Sau khi khởi động lại Codex, live MCP báo 0.9.0, auth
`configured`, đủ 40 tool và có `download_all_artifacts`; safe notebook-list read cũng
thành công. Upstream Codex skill là target cài đặt chính thức qua
`nlm skill install codex`, không phải skill chỉ dành cho Antigravity. Provenance
upstream pin tag `v0.9.0` tại commit
`2f28855b1545ea321568be6e39dc8c2efb338dd5`; bằng chứng đã lọc nằm trong dossier
AOS-13.1 và không chứa credential/account identifier.

AOS13.1-W3/W4 đã hoàn tất universal release skill, direct-research reference,
provenance 0.9.0, routing, decision/lifecycle receipt và eval coverage. Skill 12/12,
vendor/provenance, routing sync, Router V2 18/18, Research Lab 14/14 và capability
lifecycle 23/23 đều PASS. Ba route NotebookLM mới/cũ cũng PASS. `skill-creator` quick
validator PASS bằng PyYAML trong isolated `uv` environment, không thêm dependency vào
repository.

AOS13.1-W5 đã hoàn tất release hai commit. Content commit là
`9626f00b9faceb3eefcf91d2be0b6a5305ca4a79`; manifest commit là
`38ce7a6aba6f5ade48512cda38d65d511777cd97`, release ID
`aos13.1-v9.1.0-canonical`. Tại manifest commit, Core 196/196, lifecycle/Adapter
`BOUND`, routing sync PASS và aggregate eval 29/29 PASS. Đây là local release
verification; hosted CI cho commit này chưa được claim. Next action sau final
Context Memory handoff là investigation/design AOS-14 Project Genesis. Project
Genesis runtime chưa được implement. NotebookLM vẫn chỉ là advisory research, không
phải boot, project, runtime hoặc completion authority.

`docs/roadmap.md` là roadmap authority duy nhất. Câu hỏi và ý tưởng mới được ánh xạ
vào cấu trúc phase, không thay thế phase hiện tại trừ khi phát hiện blocker về
constitution, safety, integrity hoặc dependency.
`docs/work-governance-contract.md` định nghĩa nơi phải lưu plan, challenge, decision,
task, verification và handoff để công việc quan trọng không bị kẹt trong chat hoặc bị
tách thành các tracker cạnh tranh.

## Baseline đã release

AOS-13.2 đã được verify và release local bằng checkpoint hai commit. Nó giữ nguyên
AOS-13.1 direct MCP research runtime, đồng thời bổ sung repository-local precedence
trước host-global skill và behavioral trace contract. Release package vẫn bảo toàn
cross-project/private-beta cùng publication hardening của AOS-12.3. Hosted CI của
AOS-12.3 vẫn là bằng chứng host gần nhất; AOS-13.2 chưa claim hosted CI hoặc public
publication.

Cross-project suite bind các fixture Node monorepo, Python service và documentation
site không liên quan; mỗi fixture đạt lifecycle `BOUND` và Context Memory `FRESH`.
Context Memory vẫn có project binding, được index theo evidence, chia tier
hot/warm/cold và được chẩn đoán độc lập thành `UNCONFIGURED`, `FRESH`, `STALE` hoặc
`DEGRADED`. Actual record, active task, handoff và Project Memory projection được sinh
vẫn thuộc application. Core chỉ chứa engine, policy, schema, template, client và eval
có thể tái sử dụng.

Các disposable fixture đã pass fresh-session recovery, project/remote contamination,
stale evidence, authority conflict cùng rank, NotebookLM cold-only enforcement,
transaction rollback, concurrent task plan, scope overlap, stale task base, handoff
integrity và no-delete compaction. CLI và Control Center cung cấp thao tác ghi đã
review; MCP vẫn chỉ đọc.

Canonical workspace được bind với `universal-agent-os`. `origin` được chỉ định là
`pmtriit-91/Universal-Agent-OS` và local `main` theo dõi `origin/main`. Giao diện
GitHub có đăng nhập đã quan sát repository ở trạng thái `Private` ngày 2026-07-19.
Một phiên Codex sol-light mới sau đó đã khôi phục đúng identity, lifecycle, release,
Context Memory state và clean Git state mà không dùng context hội thoại trước hoặc
gây mutation. Evidence summary đã redaction và handoff receipt có thể xác minh bằng
hash đáp ứng admission gate cuối của private beta.

Private host sau đó được gia cố và xác minh lại. GitHub Actions dùng selected allowlist
với full-SHA enforcement; fork workflow bị tắt; workflow token chỉ đọc; Dependency
graph, Dependabot alert và malware alert được bật. Hosted CI run #10 pass cả ba hệ
điều hành trên commit checkpoint cuối
`04d5f1b0a513c517483e0258d80fb2cb5a0b2eaf`. Sau khi các host rule này hoạt động,
run #11 pass cả ba hệ điều hành trên commit
`140b42d8c0bd24882f344bdea0361cdef7b7f035`. Các lần acceptance tùy chọn cho Claude
Code và Gemini CLI bị chặn bởi credit tài khoản và điều kiện OAuth bên ngoài; vì vậy
không client nào được đánh dấu verified. Antigravity cũng vẫn cần bằng chứng.

Release AOS-12.3 tuân theo checkpoint hai commit bắt buộc. Manifest
`verified-release` được sinh trỏ tới content commit
`c9cadc6e395fabc8f0dd215266d1d020f27f74bb`; manifest commit
`5eb148cba83343c36fbe98d8e7482167f3b43a79` không thay đổi các byte source
release-owned đó.

## Ranh giới

- Source của application project nằm ngoài repository này và ngoài scope hiện tại.
- Gate local AOS-12.3 đã hoàn thành: aggregate eval 27/27, ba consumer fixture,
  migration V8/V9, portable path, reproducible package, release purity và publication
  readiness regression suite đều pass.
- [Hosted CI run #9](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686308734)
  pass Ubuntu, macOS và Windows trên manifest commit
  `5eb148cba83343c36fbe98d8e7482167f3b43a79`; repository visibility được quan sát độc
  lập là `Private` trên GitHub UI có đăng nhập.
- [Hosted CI run #10](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686455959)
  pass checkpoint documentation/Context Memory cuối trên cả ba hệ điều hành. Bằng
  chứng host hardening hiện tại được ghi trong
  `docs/evidence/host-security-hardening-2026-07-19.md`.
- [Hosted CI run #11](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686877044)
  pass cả ba hệ điều hành sau khi restricted Actions policy hoạt động.
- Research connector vẫn tùy chọn và không thể chứng minh release completion.
- Candidate state vận hành và connector receipt thuộc runtime. Release JSON lưu
  authority active routing/provenance/lifecycle, không lưu transient discovery state.
- Candidate `project-local` thuộc application và không thể đi vào universal release
  transaction.

## Trạng thái admission

Private beta đã được admission. Bằng chứng recovery có người chứng kiến được lưu tại
`docs/evidence/fresh-codex-recovery-2026-07-19.md`; application-owned receipt
`handoff-92a32d1a7d35e2fc15eb42bc` bảo toàn verified outcome, remaining risk, next
action và evidence hash. Shim ngoài Codex vẫn phụ thuộc client tới khi được chứng kiến
riêng. Review security/visibility của private host đã hoàn thành.

Public publication vẫn bị tắt và cần quyết định license riêng của chủ sở hữu, mọi
public-boundary security review liên quan và approval publication rõ ràng. Automatic
audit blocker hiện tại là `PROJECT_LICENSE_MISSING`.
