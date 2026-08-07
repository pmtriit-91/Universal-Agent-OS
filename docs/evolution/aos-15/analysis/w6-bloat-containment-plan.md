# AOS-15 W6 — Bloat containment audit và remediation lane

Trạng thái: **BR0–BR4 HANDED_OFF; BR5 ACTIVE; exact task state thuộc Context Memory**

Task authority hiện tại: Context Memory active task hoặc terminal handoff mới nhất

## Mục đích và điểm đóng băng

W6 bị ngắt có chủ đích sau khi P2a2a đóng bền vững để ngăn task ledger, tài liệu
điều phối và owner module lớn tiếp tục tăng không kiểm soát. Baseline bất biến là
`b6473c950f753fda56b7a9f66cf6b7d1081a4995`:

- content P2a2a `da3349a`;
- handoff `6bff064`;
- refresh `b6473c9`;
- receipt `handoff-33089512f004989c8ba8ef41`.

P2a2b chưa được claim. `MIGRATION_REQUIRED`, content-hash matching, byte budget và
transaction/portability boundary của P2a2b không bị thay đổi bởi remediation lane.

## Capacity envelope BR0

- **Outcome duy nhất:** lưu audit, challenge và parent remediation plan có thể phục
  hồi mà không cần lịch sử chat.
- **Năm non-generated writable path:** file hiện tại, W6 parent plan, phase charter,
  roadmap và current status.
- **Application-generated state:** task ledger, context manifest, hot/warm state,
  Project Memory projection và handoff receipt được tính riêng.
- **Budget:** tối đa `300` dòng tài liệu churn; `0` source/test/schema line; `0`
  executable case.
- **Watchdog:** timeout `120s`, heartbeat `5s`, process-tree kill, zero retry.
- **Boundary:** Final Review, content commit, continuation, handoff và refresh độc
  lập trước BR1.
- **Stop:** behavior mutation, path tài liệu thứ sáu hoặc vượt budget đều trả
  `STOP_AND_SPLIT`.

## Bằng chứng định lượng tại baseline

| Artifact | AOS-14 | W5 seal `e9c386b` | Baseline `b6473c9` |
| --- | ---: | ---: | ---: |
| `project/context/active-tasks.json` | 494 dòng / 20.621 byte | 1.560 / 72.418 | 2.583 / 121.778 |
| `_tools/agent_os_context_memory.py` | 1.094 / 57.797 | 2.477 / 114.290 | 2.511 / 115.751 |
| `_tools/agent_os_lifecycle.py` | 1.581 / 65.859 | 1.790 / 74.294 | 1.790 / 74.294 |
| `_tools/agent_os_continuity_portability_restore.py` | chưa có | 1.604 / 63.389 | 1.772 / 70.386 |
| W6 decomposition plan | chưa có | chưa có | 1.516 / 93.037 |
| Roadmap | 539 / 31.925 | 684 / 42.721 | 933 / 61.930 |
| Current status | 283 / 19.417 | 554 / 39.744 | 824 / 59.859 |
| AOS-15 phase charter | chưa có | 362 / 24.147 | 612 / 43.192 |

Baseline ledger có `77` task: `65 handed-off`, `9 complete`, `3 cancelled`, `0`
active. Từ W5 seal đến baseline, `27` terminal task làm ledger tăng `1.023` dòng.
Ledger đã bị chạm bởi `110` commit; W6 plan `27`, roadmap `75`, current status `80`
và phase charter `48` commit.

## Runtime và đối chiếu nguồn tư vấn

Owner-local `tpm_active_tasks_bloat_report.md` chỉ là advisory input. Source/Git bác
bỏ hoặc giới hạn các claim:

1. Claim `1 active task` đã stale; baseline có `0`.
2. Parse JSON không phải bottleneck: `100` lượt `jq empty` mất khoảng `0,42s`.
3. Project Memory projection chỉ render task `active/blocked`.
4. `load --tier hot` gọi full doctor rồi trả toàn bộ `77` task, nên client dùng bề
   mặt này có thể nhận payload tương đương toàn ledger.
5. Full doctor kiểm `67` receipt, `523` evidence reference và mất khoảng `43s`. BR0
   claim/apply có watchdog lần lượt mất `51,187s` và `49,199s`.
6. Nút thắt là repeated Git subprocess cho evidence durability, không phải đọc JSON.
7. Chuyển terminal task thủ công sang một `archived-tasks.json` thiếu schema, index,
   dual-read, duplicate guard và rollback là không an toàn.

## Root cause và quyết định

Ba nguồn tăng nóng phải xử lý trước:

1. `active-tasks.json` giữ cả terminal record vô thời hạn;
2. `load hot` trả lịch sử đầy đủ và doctor revalidate từng Git reference;
3. roadmap, current status, phase charter và W6 plan cùng lặp checkpoint detail.

Các engine 1.000–2.500 dòng là material debt nhưng đa số không tăng nhanh trong W6.
Mass refactor ngay bị bác bỏ vì trộn owner, tăng regression risk và có thể chỉ di
chuyển complexity.

Thứ tự được chọn:

```text
contain growth
  -> task ledger v2
  -> bounded load + quick/deep doctor
  -> compact governance authorities
  -> extract oversized owners theo dependency
  -> resume inventory-only P2a2b
```

Không chọn mega-refactor, một archive JSON vô hạn, một file cho mỗi terminal task,
move thẳng 90 flat tool file hoặc dùng Git history làm archive duy nhất.

## Folder và discoverability contract

Public path giữ ổn định như facade/CLI. Implementation được gom theo domain ở độ sâu
tối đa hai tầng:

```text
.agents/_tools/
├── agent_os_context_memory.py
├── context_memory/
│   ├── task_ledger.py
│   ├── handoff_validation.py
│   ├── evidence.py
│   ├── stores.py
│   └── transactions.py
└── module-topology.json
```

Facade re-export public API/CLI. Topology map phải ghi entrypoint, owner, dependency
direction và focused shard. Không tạo file vụn thiếu owner. Historical receipt vẫn
trỏ Git commit/path cũ; move hiện tại cần migration map và compatibility proof.

## Remediation parent registry

| Node | Outcome | Trạng thái/Dependency |
| --- | --- | --- |
| BR0 | Audit, challenge, freeze/resume authority | Handed off tại `7ca39a7`; refresh `d5d5b65` |
| BR1 | File-growth ratchet và capacity admission | Handed off; refresh cuối `1649a86` |
| BR2 | Task Ledger v2 parent index | Handed off; refresh cuối `ab700c3` |
| BR3 | Bounded load và quick/deep doctor | Handed off; refresh cuối `9b08e81` |
| BR4 | Governance authority compaction | Handed off; refresh cuối `5ab0b8a` |
| BR5 | Oversized module decomposition + integration | Active; BR5a, RS1, RS2 inventory và RS2a complete; NAV lane giữ interruption routing trước RS2b0 |
| Resume | Inventory/claim lại P2a2b | Blocked by BR5 handoff |

Parent registry chỉ là index. Mỗi node implementation phải có task claim, exact
scope, Final Review, content commit và handoff riêng.

### BR1 — Growth ratchet

- Derive size ở task base/current tree; không tạo database kích thước cạnh tranh.
- Source/test trên `1.000` dòng là oversized baseline: feature mới không được làm nó
  tăng; phải extract-first hoặc chứng minh net non-growth.
- Data/docs có budget theo artifact class; generated artifact được báo riêng.
- Gate fail closed trước mutation và trả exact offending path.

Read-only inventory tại `d5d5b65` xác nhận BR1 chứa hai behavior/ownership boundary:
primitive đo Git/worktree và admission projection vào workflow. Gộp chúng làm một
task sẽ đặt source/test estimate sát hoặc vượt ceiling `500` dòng và khiến primitive
không có checkpoint độc lập. BR1 vì vậy là parent index, thay bằng đúng hai node:

#### BR1a — Growth-ratchet primitive parent

Task `aos15-w6-br1a-growth-ratchet-primitive` đã dừng sau format, trước test và trước
content commit: tool `326` dòng + focused fixture `206` + Capacity fixture churn
`25/10` tạo conservative source/test churn `567`, vượt ceiling `480`. Bytes được giữ
owner-local tại `/tmp/aos15-br1a-overrun.cBnecX`; SHA-256 lần lượt:

- tool `959e610f910d25bc1ccb3c7b3ffddd3f8fd813039d0e68d6c3e7fb2c25f0c95d`;
- focused fixture `9d11a108cd35e612b025597e90bc944672d85337337a265600c0de9d4e76f216`;
- Capacity fixture `c77f10a8d6b75f3875a873f0ba1929b2e81d7038fb4ab3def478c6ea8a55f680`;
- eval registry `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`.

Repository source/eval bytes đã được trả về exact `1712c88`; không claim PASS từ
snapshot. BR1a trở thành parent index của hai node:

##### BR1a1 — Primitive và core fixture

- **Outcome:** dependency-free command nhận explicit envelope rồi đo Git base/current
  tree; không lưu size snapshot cạnh tranh.
- **Non-generated writable path:** `_tools/agent_os_capacity.py`,
  `_tools/test-task-growth-ratchet.py` và file plan hiện tại.
- **Generated/release state:** working manifest và application-owned
  task/context/projection/receipt được báo riêng.
- **Budget:** tối đa `470` source/test line, `100` documentation churn, `6` focused
  case. Tool formatted không quá `330` dòng; core fixture không quá `140`.
- **Acceptance:** explicit base/path/class/budget; oversized source/test net
  non-growth; docs/data class budget; generated report riêng; undeclared/non-regular
  path và invalid envelope fail closed với exact path.
- **Non-goal:** không sửa Capacity fixture, eval registry, preflight hoặc workflow.
- **Kết quả implementation:** primitive `327` dòng, core fixture `137` dòng, tổng
  `464/470`; đúng `6/6` case PASS. `py_compile`, Ruff check/format và Pyright
  exact-file đều PASS dưới supervisor `120s`, heartbeat `5s`, zero retry. BR1a2 vẫn
  giữ riêng adversarial/activation scope; kết quả này không claim các case đó.
  Final Review giữ đúng `7` changed path; self-ratchet `ADMITTED`, docs/phase
  `6/6`, working manifest/Core `277/277`, lifecycle/Adapter `BOUND`.

##### BR1a2 — Adversarial fixture và activation

- **Dependency:** chỉ mở sau BR1a1 durable handoff; primitive source read-only.
- **Non-generated writable path:** `_tools/test-task-growth-ratchet.py`,
  `_tools/test-task-capacity-contract.py`, `evals/agent-os-evals.json` và file plan.
- **Budget:** tối đa `180` test-source line churn, test driver tối đa `10` case,
  documentation churn `100`.
- **Acceptance:** bổ sung CLI/invalid-base/non-regular/byte-bound cases; sửa assertion
  stale “ba executable node” thành current `12` path/`500` dòng/`20` case semantic;
  đăng ký aggregate eval và chứng minh fixture/aggregate xanh.
- **Kết quả implementation:** giữ nguyên sáu core case, bổ sung đúng CLI,
  invalid-base và byte-bound để driver đạt `9/10`; non-regular proof hiện hữu vẫn
  PASS. Conservative test-source churn là `75/180`; Capacity fixture từ baseline
  `9/10` lên `10/10`, growth fixture `9/9`; primitive source không đổi. Targeted
  aggregate projection của đúng hai registered case PASS `2/2`; working
  manifest/Core `277/277`, docs/phase `6/6`, lifecycle/Adapter `BOUND`.
- **Verification overrun:** full `run-agent-os-evals.py` chạm watchdog `120s` và bị
  kill-tree, zero retry, trước khi in aggregate result. Không claim aggregate PASS.
  Bytes tại điểm dừng được giữ ở `/tmp/aos15-br1a2-overrun.MWB9IZ`; SHA-256 của
  growth fixture là `a94f71a18cf0afb08e54b3f8a925bfa6863bc1bd9b959c6d0c56a5fe8efdabfc`,
  Capacity fixture `c77f10a8d6b75f3875a873f0ba1929b2e81d7038fb4ab3def478c6ea8a55f680`
  và eval registry `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`.
  BR1a2 chỉ được checkpoint focused activation; full-registry proof chuyển sang
  BR1a2b, không retry nguyên lệnh.

##### BR1a2b — Bounded full-registry proof

- **Dependency:** chỉ mở sau BR1a2 focused-activation durable handoff; source,
  fixtures, registry và primitive đều read-only.
- **Outcome:** chiếu canonical registry thành đúng ba temporary runtime shard,
  mỗi shard tối đa `20` case, union không thiếu/trùng ID; chạy từng shard bằng
  aggregate runner với watchdog `120s`, heartbeat `5s`, kill-tree, zero retry.
- **Non-generated writable path:** chỉ file plan hiện tại; Context Memory
  application state được báo riêng. Source/test churn `0`, documentation churn
  tối đa `100`, đúng ba executable shard.
- **Acceptance:** cả ba shard xanh, union bằng exact canonical case set và kết quả
  tổng hợp không overclaim hosted CI. Shard nào chạm watchdog phải `STOP_AND_SPLIT`
  tiếp, không tăng timeout hoặc rerun nguyên full registry.
- **Kết quả:** registry hash
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`
  được chiếu đúng `16/16/15`; union `47/47`, unique `47`, không gap/duplicate.
  Shard 1 PASS `16/16`, shard 2 PASS `16/16`; shard 3 chạm watchdog `120s`,
  kill-tree và zero retry. BR1a2b chỉ checkpoint partial proof `32/47`, không claim
  full aggregate PASS. Shard 3 hash
  `26ec3d36090733a45cb4f969b826b1b2e6d088f3a45f0df3802321c346d61e2f`
  được tách tiếp trước execution.

##### BR1a2b1 — Release and migration proof

- **Dependency:** chỉ mở sau BR1a2b partial-proof durable handoff.
- **Read-only case range:** canonical case `33..40`, từ `client-bridge-registry`
  đến `release-manifest-provenance`, đúng `8` case.
- **Writable/budget:** chỉ file plan và generated Context Memory state; source/test
  churn `0`, documentation churn tối đa `80`, một executable shard.
- **Acceptance:** exact range/registry-hash parity và aggregate runner PASS `8/8`
  dưới watchdog chuẩn; không chạy lại shard 3 cũ.
- **Kết quả:** canonical registry giữ nguyên SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`.
  Projection runtime chứa đúng case `33..40`, từ `client-bridge-registry` đến
  `release-manifest-provenance`, có SHA-256
  `fdadcddc2983aeec7773edacc76e4fae7665e252baa08a6f619989fce7e1ac27`.
  Aggregate runner PASS `8/8` sau khoảng `14.06s` trong đúng một lần chạy dưới
  watchdog `120s`; không timeout, không retry và không chạy lại shard 3 cũ.
  Source, fixture, registry và release state không đổi. Bằng chứng bounded aggregate
  hiện đạt `40/47`; bảy case cuối vẫn thuộc riêng BR1a2b2 và chưa được claim.
  Final Review `PASS`: growth ratchet `ADMITTED`, docs/phase `6/6`, working
  manifest/Core `277/277`, lifecycle/Adapter `BOUND`; không có finding mở.

##### BR1a2b2 — Publication, continuity and MCP proof

- **Dependency:** chỉ mở sau BR1a2b1 durable handoff.
- **Read-only case range:** canonical case `41..47`, từ
  `publication-readiness-gates` đến `mcp-lifecycle-and-transaction-tools`, đúng
  `7` case.
- **Writable/budget:** chỉ file plan và generated Context Memory state; source/test
  churn `0`, documentation churn tối đa `80`, một executable shard.
- **Acceptance:** exact range/registry-hash parity, aggregate runner PASS `7/7`,
  và union của BR1a2b `32` + BR1a2b1 `8` + BR1a2b2 `7` bằng canonical `47/47`.
- **Verification overrun:** canonical registry vẫn giữ SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`.
  Projection runtime chứa đúng case `41..47`, từ `publication-readiness-gates` đến
  `mcp-lifecycle-and-transaction-tools`, có SHA-256
  `bcb8542a52ef31cf0af7e9247edf3579a0b043051218b122f5719c6fc91b72f8`.
  Lần chạy duy nhất chạm watchdog `120s`; supervisor kill toàn bộ process group và
  zero retry. Không có aggregate result nên BR1a2b2 không claim PASS và dừng theo
  `STOP_AND_SPLIT`. Source, fixture, registry và release state không đổi.
  Final Review của checkpoint `PASS`: growth ratchet `ADMITTED`, docs/phase `6/6`,
  working manifest/Core `277/277`, lifecycle/Adapter `BOUND`; overrun đã được
  phân rã thành ba owner boundary hữu hạn bên dưới.

##### BR1a2b2a — Publication and diagnostics proof

- **Dependency:** chỉ mở sau BR1a2b2 overrun durable handoff.
- **Read-only case range:** canonical case `41..43`, từ
  `publication-readiness-gates` đến `aggregate-failure-diagnostics`, đúng `3` case.
- **Writable/budget:** chỉ file plan và generated Context Memory state; source/test
  churn `0`, documentation churn tối đa `80`, một executable shard.
- **Acceptance:** exact range/registry-hash parity và aggregate runner PASS `3/3`
  dưới watchdog chuẩn. Overrun phải tách thành single-case, không retry shard này.
- **Kết quả:** canonical registry giữ nguyên SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`;
  projection runtime case `41..43` có SHA-256
  `74eca7c03fbe04bf7aeaf15da238febcdf8c21d4e2bc919d3a7d13220f69c643`.
  Aggregate runner PASS `3/3` sau khoảng `4.02s` trong đúng một lần chạy, không
  timeout/retry. Source, fixture, registry và release state không đổi; bounded
  aggregate hiện đạt `43/47`, bốn case còn lại thuộc BR1a2b2b/c.
  Final Review `PASS`: growth ratchet `ADMITTED`, docs/phase `6/6`, working
  manifest/Core `277/277`, lifecycle/Adapter `BOUND`; không có finding mở.

##### BR1a2b2b — Continuity core proof

- **Dependency:** chỉ mở sau BR1a2b2a durable handoff.
- **Read-only case range:** canonical case `44..45`, từ
  `continuity-catalog-lifecycle` đến `continuity-transaction-recovery`, đúng `2` case.
- **Writable/budget:** giống BR1a2b2a, một executable shard.
- **Acceptance:** exact range/registry-hash parity và aggregate runner PASS `2/2`.
  Overrun phải tách thành single-case, không retry shard này.
- **Kết quả:** canonical registry giữ nguyên SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`;
  projection runtime case `44..45` có SHA-256
  `7ad25adb5bbbaa88617fa1b42ee6f528d04743624ddaa74e09dd2dbcae983dd5`.
  Aggregate runner PASS `2/2` sau khoảng `30.12s` trong đúng một lần chạy dưới
  watchdog `120s`; không timeout/retry. Source, fixture, registry và release state
  không đổi; bounded aggregate hiện đạt `45/47`, hai case còn lại chỉ thuộc
  BR1a2b2c.
  Final Review `PASS`: growth ratchet `ADMITTED`, docs/phase `6/6`, working
  manifest/Core `277/277`, lifecycle/Adapter `BOUND`; không có finding mở.

##### BR1a2b2c — Portability and MCP proof

- **Dependency:** chỉ mở sau BR1a2b2b durable handoff.
- **Read-only case range:** canonical case `46..47`, từ
  `continuity-offline-portability` đến `mcp-lifecycle-and-transaction-tools`, đúng
  `2` case.
- **Writable/budget:** giống BR1a2b2a, một executable shard.
- **Acceptance:** exact range/registry-hash parity, aggregate runner PASS `2/2`, và
  union của BR1a2b `32` + BR1a2b1 `8` + ba child shard `3+2+2` bằng canonical
  `47/47`. Overrun phải tách thành single-case, không retry shard này.
- **Verification overrun:** canonical registry vẫn giữ SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`.
  Projection runtime chứa đúng case `46..47`, từ
  `continuity-offline-portability` đến `mcp-lifecycle-and-transaction-tools`, có
  SHA-256 `fa1146914c6b3c90753758487ce9fd32b4837c236c2b499b4cfacfa3f9114699`.
  Lần chạy duy nhất chạm watchdog `120s`; supervisor kill toàn bộ process group và
  zero retry. Không có aggregate result nên BR1a2b2c không claim PASS hoặc
  canonical `47/47`, và dừng theo `STOP_AND_SPLIT`. Source, fixture, registry và
  release state không đổi. Final Review của checkpoint `PASS`: growth ratchet
  `ADMITTED`, docs/phase `6/6`, working manifest/Core `277/277`,
  lifecycle/Adapter `BOUND`; overrun đã được phân rã thành hai owner boundary hữu
  hạn bên dưới.

##### BR1a2b2c1 — Offline portability proof

- **Dependency:** chỉ mở sau BR1a2b2c overrun durable handoff.
- **Read-only case range:** chỉ canonical case `46`,
  `continuity-offline-portability`.
- **Writable/budget:** chỉ file plan và generated Context Memory state; source/test
  churn `0`, documentation churn tối đa `80`, một executable case.
- **Acceptance:** exact case/registry-hash parity và aggregate runner PASS `1/1`
  dưới watchdog chuẩn. Nếu single case vẫn overrun thì không retry hoặc tăng timeout;
  phải mở diagnostic-only decomposition của case này.
- **Kết quả:** canonical registry giữ nguyên SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`;
  projection runtime chỉ case `46` có SHA-256
  `d70d782a01f39e0368e5b60cba6f9638f69fb9f93247aeb2cc2d8267f50c8f15`.
  Aggregate runner PASS `1/1` sau khoảng `107.43s` trong đúng một lần chạy dưới
  watchdog `120s`; không timeout/retry. Source, fixture, registry và release state
  không đổi; bounded aggregate hiện đạt `46/47`, case cuối chỉ thuộc BR1a2b2c2.
  Final Review `PASS`: growth ratchet `ADMITTED`, docs/phase `6/6`, working
  manifest/Core `277/277`, lifecycle/Adapter `BOUND`; không có finding mở.

##### BR1a2b2c2 — MCP lifecycle proof

- **Dependency:** chỉ mở sau BR1a2b2c1 durable handoff.
- **Read-only case range:** chỉ canonical case `47`,
  `mcp-lifecycle-and-transaction-tools`.
- **Writable/budget:** giống BR1a2b2c1, một executable case.
- **Acceptance:** exact case/registry-hash parity, aggregate runner PASS `1/1`, và
  union của các bounded proof `32+8+3+2+1+1` bằng canonical `47/47`. Nếu single
  case overrun thì áp dụng cùng diagnostic-only split, không retry.
- **Kết quả:** canonical registry giữ nguyên SHA-256
  `00c3364ebe0ac2e23d0565c14b9fcc4a2fe25ac772190721b342acb63d040e5d`;
  projection runtime chỉ case `47` có SHA-256
  `9d1edc1916c72ae9b4f6050091b9718bb41c41574c5a9061cba1c5feef3f04b9`.
  Aggregate runner PASS `1/1` sau khoảng `1.007s` trong đúng một lần chạy, không
  timeout/retry. Union chỉ của các shard đã PASS độc lập có SHA-256
  `de32d90346eef61856f2c1c2cab904439d346c4224c62a1ecc0ce2c4a9c8813d`,
  chứa đúng `47` ID duy nhất và đúng thứ tự canonical; bounded full-registry
  evidence vì vậy đạt `47/47` mà không retry full command hoặc shard đã overrun.
  Source, fixture, registry và release state không đổi. Final Review `PASS`: growth
  ratchet `ADMITTED`, docs/phase `6/6`, working manifest/Core `277/277`,
  lifecycle/Adapter `BOUND`; không có finding mở.

BR1a1/BR1a2 đều chạy `py_compile`, Ruff check/format, Pyright exact-file, focused
fixture và working manifest với timeout `120s`, heartbeat `5s`, kill-tree, zero retry.
Mỗi node có Final Review, content commit, continuation, handoff và refresh riêng.

#### BR1b — Capacity admission integration parent

- **Dependency:** chỉ mở sau BR1a2b2c2 durable handoff.
- **Inventory finding:** scope cũ gộp một adapter CLI có thể thực thi,
  ba policy projection độc lập và release closeout; đồng thời không liệt kê focused
  fixture cần để chứng minh adapter. Đây là nhiều behavior/ownership boundary trong
  một claim, nên không được code theo envelope cũ.
- **STOP_AND_SPLIT:** BR1b là parent index. Mỗi child dưới đây có claim, Final Review,
  content commit, handoff và refresh độc lập. Không child nào sửa primitive behavior,
  P2a2b, registry aggregate hoặc MCP schema; working manifest và application-owned
  state luôn được báo riêng.
- **Kết quả inventory:** không có source/test mutation. Growth ratchet `ADMITTED`
  với source/test growth `0`; documentation/phase review đều `6/6`, working
  manifest/Core `277/277`, lifecycle/Adapter `BOUND`. Final Review `PASS`: finding
  multi-boundary đã được xử lý bằng child scope hữu hạn, không còn blocker mở tại
  inventory checkpoint.

##### BR1b1 — Explicit preflight admission adapter

- **Outcome:** preflight CLI nhận một capacity envelope do caller cung cấp rõ ràng và
  trả nguyên fail-closed reason/path của primitive; preflight không tự suy diễn hay
  tạo numeric threshold mới khi envelope không được cung cấp.
- **Non-generated writable path:** `_tools/preflight.py`, focused fixture mới
  `_tools/test-preflight-capacity-admission.py` và file plan hiện tại.
- **Generated/release state:** working manifest và application-owned
  task/context/projection/receipt được báo riêng.
- **Budget:** tối đa `190` source/test line, `70` documentation churn, tối đa `8`
  focused case. Mỗi command tối đa `120s`, heartbeat `5s`, process-tree kill và zero
  retry.
- **Acceptance:** valid explicit envelope được admitted; invalid/missing/unreadable
  envelope fail closed với reason/path của primitive; normal mode không có envelope
  giữ compatibility hiện hữu và không tạo threshold ngầm. Focused fixture,
  `py_compile`, Ruff check/format, Pyright exact-file, documentation/phase review,
  working manifest/Core và lifecycle/Adapter phải pass trước handoff.

**BR1b1 Final Review / result:** PASS. Adapter chỉ gọi `check_growth` và giữ nguyên
`reason_codes`/`offending_paths`; envelope thiếu hoặc không đọc được trả
`CAPACITY_ENVELOPE_INVALID`, không có threshold nội suy. Focused fixture pass `6/6`
trong `0.58s`; `py_compile`, Pyright exact-file và Ruff scoped contract pass; fixture
đã format sạch. Growth ratchet `ADMITTED`: source/test `189/190`, documentation
`0/70`, data `0`; manifest/Core `278/278`, documentation/phase review `6/6`,
lifecycle/Adapter `BOUND`. Không sửa primitive, P2a2b, registry aggregate hay MCP
schema. Content checkpoint đủ điều kiện; handoff tiếp theo phải giữ BR1b2 blocked
cho đến khi BR1b1 durable.

##### BR1b2 — Admission policy projections

- **Dependency:** chỉ mở sau BR1b1 durable handoff; adapter và fixture của BR1b1 chỉ
  read-only.
- **Outcome:** planner, reviewer và maintenance projection yêu cầu caller supply
  envelope từ BR1b1 trước source mutation, replay ratchet trong Final Review, và trả
  `STOP_AND_SPLIT` thay vì tự tạo threshold khi envelope thiếu.
- **Non-generated writable path:** `workflows/planner.md`, `workflows/reviewer.md`,
  `skills/agent-os-maintenance/SKILL.md`, focused contract
  `_tools/test-task-capacity-contract.py` và file plan hiện tại.
- **Generated/release state:** working manifest và application-owned
  task/context/projection/receipt được báo riêng.
- **Budget:** tối đa `70` source/test line, `110` instruction/documentation churn,
  driver tối đa `10` case; watchdog giống BR1b1.
- **Acceptance:** ba projection giữ project authority normative, không duplicate
  numeric ceiling, không waive threshold, và contract fixture chứng minh admission
  wording có thể enforce/review. Handoff BR1b2 mới mở BR2.

**BR1b2 Final Review / result:** PASS. Planner, reviewer và maintenance đều yêu cầu
caller-supplied capacity envelope cùng primitive admission trước source mutation;
reviewer phải replay cùng envelope và đối chiếu `reason_codes`/`offending_paths`,
không có inferred hoặc waived threshold. Contract fixture giữ nguyên `10` case và
pass `10/10`; source/test growth `10/70`, documentation growth sau review `9/110`,
data `0`. `py_compile`, Ruff check/format và Pyright exact-file pass; documentation
và phase review `6/6`, working manifest/Core `278/278`, lifecycle/Adapter `BOUND`.
Không sửa preflight/primitive behavior, P2a2b, registry aggregate hay MCP schema;
BR2 vẫn blocked cho tới durable handoff.

Mỗi node có claim, Final Review, content commit, continuation, handoff và refresh độc
lập. GitHub-hosted Actions vẫn không được gọi trước ngày reset `2026-08-01`.

### BR2 — Task Ledger v2

**Inventory-only checkpoint:** BR2 là parent index, chưa có source/test/schema
mutation. Base inventory tại `1649a86e6f50eed33f8b1b3ff715ad5591f3f6f5` ghi nhận
`active-tasks.json` có `93` task (`81` handed-off, `9` complete, `3` cancelled,
`0` active) và `140277` byte; handoff tree có `83` receipt/`288191` byte.
`agent_os_context_memory.py` đang `2511` dòng, `test-context-memory.py` `1640`
dòng với `55` case, còn `agent_os_continuity_transactions.py` `1710` dòng. Vì
engine/test driver đã vượt Capacity Gate, không được thêm case vào driver hiện hữu
và không được vừa đổi behavior vừa refactor oversized owner trong cùng một claim.

BR2 được chia thành đúng năm bounded child, theo thứ tự sau:

1. **BR2a — v2 contract và topology/index schema.** Giữ facade public
   `.agents/project/context/active-tasks.json` ổn định nhưng quy định terminal record
   nằm trong application-owned
   `.agents/project/context/task-ledger/segments/`; một index deterministic giữ
   segment ID, sequence, record count, byte count, SHA-256, project binding và
   rollover predecessor/successor. Active facade chỉ giữ `active/blocked` và tham
   chiếu index; history không được load mặc định. Scope tương lai tối đa `5` path
   (ledger schema, index schema, segment schema, focused contract shard và plan),
   tối đa `240` source/test line, `8` case, không đổi runtime writer.
2. **BR2b0 — extraction boundary và compatibility facade.** Tách ledger-specific
   validation/writer helpers khỏi `agent_os_context_memory.py` sang
   `context_memory/task_ledger.py`, giữ exact v1 semantics và public CLI/API parity;
   không thêm v2 behavior. Focused parity shard mới độc lập, không chạm
   `test-context-memory.py`. Scope tối đa `7` path, `480` source/test line,
   `8` case; engine hiện hữu phải net non-growth. Đây là dependency bắt buộc trước
   dual-reader vì nếu không, behavior mutation sẽ tiếp tục làm oversized owner phình.
3. **BR2b — dual-reader và terminal transaction.** Trên boundary BR2b0, reader hỗ trợ
   v1/v2 trong cửa sổ chuyển tiếp; writer đưa terminal record vào immutable bounded
   segment, cập nhật index/hash và rollover theo record/byte ceiling; facade vẫn chỉ
   expose `active/blocked`. Scope tối đa `7` path, `380` source/test line, `10`
   focused case; không sửa migration semantics hoặc clean-clone proof trong node này.
4. **BR2c — canonical v1→v2 migration/rollback.** Migration phải giữ semantic
   fields, project binding, task ID và privacy guard; receipt ghi source/target hash,
   segment/index hashes và rollback result. Fault giữa index/segment write phải
   khôi phục byte v1 exact, không tạo partial terminal history. Scope tối đa `7`
   path, `420` source/test line, `10` case; chỉ mở sau BR2b handoff.
5. **BR2d — clean-clone integrity proof.** Focused shard dựng clone sạch từ active
   facade + segment/index tree và fail closed khi thiếu, hash mismatch, duplicate
   ID/sequence, sai project hoặc corrupt rollover; history query có filter/page
   explicit. Scope tối đa `6` path, `260` source/test line, `8` case; chỉ là proof,
   không mở thêm runtime feature.

Mỗi child có claim, caller-supplied capacity envelope, Final Review, content commit,
handoff và refresh riêng; watchdog là `120s`, heartbeat `5s`, process-tree kill và
zero retry. Không child nào được thêm case vào `test-context-memory.py`, sửa
transaction/portability/P2a2b/MCP semantics hoặc gọi hosted Actions.

**Constitution/architecture challenge:** primary user là maintainer cần agent mới
resume đúng task state mà không tải toàn terminal history; success là active boot
nhẹ, terminal history có index/hash và migration/rollback/clean-clone fail closed.
Giải pháp giữ public facade + domain folder không tạo authority thứ hai: topology map
và compatibility import giữ discoverability, còn index/segments là application-owned
storage. Các blocker đã resolve bằng extraction-first BR2b0, immutable segment/index,
no-default-history và exact rollback; material follow-up là cross-platform clean
clone và bounded query UX. BR5 sau này chỉ xử lý oversized owners còn lại; Context
Memory extraction của BR5 được supersede bởi BR2b0 để tránh vòng dependency.

Inventory parent này có `0` source/test/schema churn và `0` executable case. BR2 chỉ
được mở child đầu tiên sau khi parent inventory được handoff durable; P2a2b vẫn
frozen cho tới BR5 handoff.

**BR2 inventory Final Review / result:** PASS. Scope/ownership, folder discoverability,
oversized-owner sequencing, privacy boundary và rollback risk đã được challenge trước
mutation; không có blocker mở trong inventory scope. Growth ratchet `ADMITTED`:
source/test `0/0`, documentation `56/90`, data `0`; documentation/phase review đều
`6/6`, `py_compile` exact inventory owners pass. Không sửa schema, runtime, test
driver, transaction/portability, P2a2b hoặc hosted CI. Child đầu tiên được handoff
để phiên sau chỉ claim BR2a sau khi đọc lại exact base và capacity envelope.

#### BR2a — v2 contract và topology/index schema

Task `aos15-w6-br2a-task-ledger-v2-contract` mở tại base `c959f88`. Đây là một
contract-only child: không đổi Context Memory writer/reader, không migrate dữ liệu,
không thêm history query và không sửa `test-context-memory.py`.

- Exact non-generated scope: ba schema Core, một focused contract shard và plan này;
  release manifest cùng Context Memory projections là generated state riêng.
- `task-ledger-v2.schema.json` giữ public `active-tasks.json` facade, chỉ cho
  `active/blocked` và bắt buộc reference tới index.
- `task-ledger-v2-index.schema.json` khóa project binding, explicit-only history,
  sequence/record/byte ceiling, SHA-256 và predecessor/successor rollover metadata.
- `task-ledger-v2-segment.schema.json` khóa immutable terminal statuses và không cho
  transcript/reasoning field lọt vào segment.
- Focused shard có đúng `8` case, không gọi writer hay hosted CI. Capacity envelope là
  `240` source/test lines, `80` documentation lines, `0` data bytes; watchdog `120s`,
  heartbeat `5s`, process-tree kill và zero retry.

Acceptance chỉ chứng minh contract shape, active-vs-terminal boundary, explicit
history, hash/byte bounds, duplicate sequence fail-closed, privacy guard và rollover
binding. BR2b0 vẫn là dependency bắt buộc trước mọi dual-reader hoặc writer change.

**BR2a Final Review:** PASS. Exact five non-generated path, `8/8` focused case,
growth `183/240` source-test và `22/80` documentation đều dưới envelope; manifest
`282/282`, JSON parse, documentation governance và phase review đạt. Không có
runtime/schema migration, terminal write, P2a2b hay hosted CI scope nào được mở.

#### BR2b0 — extraction boundary và compatibility facade

Task `aos15-w6-br2b0-task-ledger-v1-extraction` mở tại base `43561f8`. `ContextMemoryService`
vẫn là public facade/CLI và transaction owner; ledger-specific scope validation,
ledger validation, claim/continue/handoff plan builders và task listing chuyển sang
`context_memory/task_ledger.py` qua one-way import. Module mới chỉ giữ v1 rules, không
đọc hoặc ghi schema v2, segment, index hay history.

- Topology map khóa entrypoint, owner, dependency direction và focused parity shard.
- Facade re-export giữ `validate_tasks`, `valid_task_scope`, `ACTIVE_TASK_STATES`,
  scope overlap và toàn bộ `plan_*`/`list_tasks` API hiện hữu.
- Focused parity shard độc lập có đúng `8` case; `test-context-memory.py` không bị sửa
  và full driver hiện tại vẫn đạt `55/55`.
- Capacity envelope `480` source/test lines, `80` documentation lines, `0` data bytes;
  watchdog `120s`, heartbeat `5s`, process-tree kill và zero retry.

**BR2b0 Final Review:** PASS. Engine giảm `2511 -> 2225` dòng (net non-growth),
extraction boundary thêm `379/480` source-test lines; parity `8/8`, full Context
Memory `55/55`, py_compile và import facade pass. Task-scope fixture cũ còn một case
`historical-globs-do-not-block-continuation` không áp dụng vì task fixture đã
`handed-off` tại baseline; không phải regression của extraction và không đổi fixture
ngoài scope. BR2b0 bàn giao trước khi mở dual-reader/writer BR2b.

#### BR2b — dual-reader và immutable terminal segment

Task `aos15-w6-br2b-task-ledger-v2-transition` mở tại base `dd92100`. Đây là behavior
node bounded duy nhất cho cửa sổ chuyển tiếp v1/v2: v1 vẫn đọc/ghi nguyên semantics;
v2 active facade đọc index và SHA-256 nhưng không tự tải history; chỉ terminal handoff
explicit mới đọc segment để chống duplicate và tạo một segment mới bất biến. Segment
không bị rewrite, index ghi predecessor/successor, sequence và byte/record ceiling;
rollover tạo segment kế tiếp khi boundary cũ đầy. Không có migration, rollback,
clean-clone proof, transaction/portability, P2a2b hay hosted CI trong node này.

- `task_ledger.py` giữ facade-compatible v1 validator và thêm v2 index/history
  boundary; `agent_os_context_memory.py` chỉ nới metadata allow-list cho handoff
  v2, còn transaction engine và apply rollback giữ nguyên.
- Focused shard mới có đúng `10` case: v1 parity, v2 hash/status guard, explicit-only
  read, immutable append, duplicate rejection, rollover predecessor, corrupt history
  và plan-path admission. Watchdog `120s`, heartbeat `5s`, process-tree kill và zero
  retry được dùng cho shard.
- Exact non-generated scope là năm path: facade engine, task-ledger module,
  transition shard, topology map và W6 plan; generated Context Memory/release state
  chỉ được cập nhật qua plan/apply. Source/test growth ceiling `380`, documentation
  ceiling `80`, data `0`, oversized source/test ceiling `2511` dòng.

BR2b chỉ được handoff sau khi focused shard đạt `10/10`, v1 full regression, doctor,
manifest/Core/Adapter, static checks và phase review đều pass; nếu growth hoặc path
count vượt envelope thì `STOP_AND_SPLIT` trước behavior tiếp theo.

#### BR2c0 — inventory operation contract và STOP_AND_SPLIT

Task `aos15-w6-br2c-task-ledger-migration-rollback` mở tại base `e0eb2e5` chỉ hoàn
tất inventory trước mutation. Migration/rollback phải đi qua Context Memory
plan/apply transaction hiện hữu để giữ exact-byte restore, nhưng việc thêm hai
operation mới đồng thời bắt buộc cập nhật contract
`core/contracts/context-memory-plan.schema.json`. Path contract này chưa có trong
claim BR2c0, nên không được mở rộng scope ngầm dù tổng dự kiến vẫn dưới ceiling.

BR2c0 kích hoạt `STOP_AND_SPLIT` trước source mutation. Child kế tiếp BR2c1 nhận đúng
sáu non-generated path: facade/transaction engine, task-ledger module, Context Memory
plan schema, focused migration shard mới, topology map và plan này. Envelope giữ
nguyên tối đa `420` source/test line, `80` documentation line, `0` data byte và `10`
case; không sửa schema v2 đã khóa, full driver, transaction/portability, P2a2b,
clean-clone BR2d hoặc hosted CI. BR2c1 phải chứng minh source/target/index/segment
hash receipt, semantic/project/privacy preservation và injected fault khôi phục byte
v1 exact mà không để lại index/segment history một phần.

#### BR2c1 — bounded migration và byte-exact rollback

Task `aos15-w6-br2c1-task-ledger-migration-rollback` mở tại base `82755ca` đúng sáu
non-generated path đã khóa ở BR2c0. Facade chỉ thêm hai operation/CLI entrypoint;
task-ledger module sở hữu partition deterministic, metadata/path validation và
rollback-plan reconstruction. Migration giữ `active/blocked` trong facade, chuyển
terminal record theo đúng thứ tự sang tối đa ba segment, mỗi segment tuân thủ trần
`256` record/`65536` byte; vượt capacity hoặc privacy guard thì fail closed.

Receipt transition bind source/target ledger hash, index hash, từng segment hash/byte
count và rollback result. Explicit rollback chỉ nhận migration plan đã apply, còn
khớp byte target và project binding; nó dùng exact `before_base64` của transaction
plan để phục hồi cả formatting v1 và xóa index/segment. Injected failure giữa các
write tái sử dụng rollback boundary hiện hữu, không để lại partial history.

**BR2c1 Final Review:** PASS cho implementation boundary. Focused migration `10/10`,
v2 transition `10/10`, extraction parity `8/8`, full Context Memory `55/55`, v2
contract `8/8`, Ruff/Pyright/py_compile đều đạt. Growth replay và release manifest
được khóa trước content commit; migration dữ liệu project thật là checkpoint riêng
sau content commit để plan bind đúng Git HEAD, không được gộp vào source mutation.

#### BR2d — clean-clone integrity proof

Task `aos15-w6-br2d-task-ledger-clean-clone-proof` mở tại base `1aea667` với bốn
non-generated path. Node này không thêm CLI, writer hoặc history API: reader hiện
hữu chỉ được siết fail-closed cho sequence/predecessor/successor chain và terminal
task ID trùng/không hợp lệ. Focused shard tự materialize active facade + index +
segment tree trong clone rỗng; default validation chỉ đọc index, còn history được
đọc bằng lời gọi explicit rồi consumer mới áp filter/offset/limit.

Đúng `8` case khóa clean-clone recovery, no-default-history, explicit filter/page,
missing segment, hash mismatch, duplicate ID, duplicate sequence, foreign project
và corrupt rollover. Scope không chạm facade/transaction, migration/rollback,
portability, P2a2b hoặc hosted CI; envelope là `260` source/test line, `80` docs,
`0` data byte với watchdog `120s`, heartbeat `5s`, process-tree kill và zero retry.

**BR2d Final Review:** PASS. Clean-clone `8/8`, transition `10/10`, migration
`10/10`, extraction parity `8/8`, full Context Memory `55/55`, Ruff/Pyright và
py_compile đạt; final growth replay `178/260` source-test và documentation dưới
`80`. BR2 hoàn tất dependency chain contract → extraction → transition → migration
→ clean-clone proof; bước kế tiếp phải quay về W6 parent để inventory BR3, không tự
mở history product feature.

### BR3 — Load và doctor

- `load hot` mặc định chỉ trả active/blocked; history cần explicit filter/page.
- Quick doctor phục vụ boot và vẫn fail closed current authority.
- Deep doctor kiểm historical Git durability dưới watchdog.
- Cache/deep receipt bind HEAD cùng handoff/archive tree digest.
- Reuse/batch Git object access thay vì spawn theo từng evidence reference.

#### BR3 inventory và STOP_AND_SPLIT

Task `aos15-w6-br3-inventory-load-doctor-decomposition` mở tại base `ab700c3` chỉ
đo runtime/call graph và chia ownership, không sửa source. Workspace v2 hiện có `91`
handoff receipt và `634` evidence reference. Một `doctor()` `FRESH` mất `55,332s`,
trong đó `54,226s` nằm ở `4.743` subprocess: `3.642 cat-file`, `719 merge-base`,
`195 rev-parse`, `138 log`, `48 diff` và một `remote`. `load()` luôn gọi full doctor,
nên boot/read path đang trả giá của toàn historical durability dù facade v2 không
load terminal task mặc định.

BR3 nguyên khối bị bác bỏ: nó trộn boot semantics, module extraction, Git process
lifetime, historical verdict và durable cache receipt; đồng thời facade
`agent_os_context_memory.py` đang `2.261` dòng nên không được feature-growth. BR3
kích hoạt `STOP_AND_SPLIT` thành đúng các child tuần tự sau:

1. **BR3a0 — health/load extraction parity.** Chuyển facade-compatible doctor/load
   orchestration sang `context_memory/health.py`, giữ exact deep behavior và CLI/API;
   engine phải net non-growth. Tối đa `7` path, `480` source/test line, `10` case.
2. **BR3a1 — bounded load + quick doctor.** `load hot` chỉ trả active/blocked và gọi
   quick current-authority validation; deep history không chạy ngầm. Quick fail closed
   manifest/store/task/index/project/projection hiện tại. Tối đa `6` path, `340`
   source/test line, `10` case; không đổi historical verdict.
3. **BR3b0 — Git evidence extraction parity.** Chuyển Git/ref helpers sang
   `context_memory/evidence.py` bằng one-way dependency và parity trước optimization;
   engine tiếp tục net shrink. Tối đa `7` path, `520` source/test line, `10` case.
4. **BR3b1 — batched Git object reader.** Reuse một bounded `cat-file --batch`
   session cho `(commit,path)` và memoize commit ancestry/head trong một deep run;
   timeout phải kill cả process tree, zero retry. Tối đa `6` path, `320` source/test
   line, `8` case; không cache verdict qua HEAD.
5. **BR3c0 — handoff validation extraction parity.** Chuyển receipt traversal sang
   `context_memory/handoff_validation.py`, giữ exact warning/error/summary và facade;
   tối đa `7` path, `520` source/test line, `10` case, engine net non-growth.
6. **BR3c1 — deep doctor integration.** Deep mode dùng batch reader, giữ đầy đủ v1/v2
   durability disclosure và chạy dưới watchdog `120s`; focused proof khóa subprocess
   ceiling thay vì wall-clock máy cụ thể. Tối đa `6` path, `300` source/test line,
   `8` case.
7. **BR3d0/BR3d1 — deep receipt contract rồi cache runtime.** Contract child khóa
   HEAD, handoff-tree digest, task-ledger index/segment-tree digest, verdict và expiry;
   runtime child chỉ reuse receipt khi mọi binding khớp, stale/corrupt/missing đều
   chạy deep lại. Mỗi child tối đa `6` path, lần lượt `220/360` source/test line và
   `8/10` case; cache là application-owned generated state, không là authority.

Mọi child dùng documentation ceiling `80`, data `0`, max file `1 MiB`, watchdog
`120s`, heartbeat `5s`, process-tree kill và zero retry; có claim, capacity replay,
Final Review, content commit, handoff và refresh riêng. Không child nào gọi hosted
CI, sửa transaction/portability/P2a2b, mở history product feature hoặc gộp BR4/BR5.
Child đầu tiên chỉ được claim sau inventory handoff durable này.

##### BR3a0 — health/load extraction parity

Task `aos15-w6-br3a0-health-load-extraction` mở tại base `47497fb` đúng năm
non-generated path. `ContextMemoryService.doctor/load` vẫn là public facade nhưng
chỉ delegate sang `context_memory/health.py`; deep manifest/handoff validation,
return shape, tier behavior và CLI không đổi. Topology giữ legacy task-ledger
dependency field, đồng thời khai orchestration dependency và focused health shard.

Focused shard có đúng `10` case cho delegation, unconfigured/fresh/stale/degraded,
reason precedence, invalid tier, degraded empty load, hot tasks và non-hot exclusion.
Full Context Memory `55/55`, ledger parity `8/8`, transition/migration `10/10`,
clean-clone `8/8`, Ruff/Pyright/py_compile đều đạt. Facade giảm `2.261 -> 2.205`
dòng; final growth replay dưới `480` source/test và `80` docs. Node này không tạo
quick mode, batch Git, cache/receipt hay thay đổi subprocess count; BR3a1 chỉ được
mở sau content/handoff/refresh riêng của extraction checkpoint.

##### BR3a1 — bounded load + quick doctor

Task `aos15-w6-br3a1-bounded-load-quick-doctor` mở tại base `770366f` với năm
non-generated path. `doctor()` mặc định tiếp tục deep và giữ historical verdict;
`load()` dùng quick current-authority validation, bỏ traversal handoff và Git evidence
lịch sử nhưng vẫn fail closed manifest/store hash, project binding, active task/index
và canonical projection. Hot load lọc phòng thủ chỉ còn task `active/blocked`; warm và
cold không trả task. Scope này không batch Git, không cache verdict và không đổi
historical handoff validation; các việc đó thuộc BR3b/BR3c/BR3d.

Focused shard đạt `10/10`; BR3a0 parity `10/10`, full Context Memory `55/55`,
ledger `8/8`, transition/migration `10/10` và clean-clone `8/8`. Một `load hot`
thật tại working tree hoàn tất trong `0,12s`, thay vì trả giá đường deep khoảng
`55s`; kết quả vẫn `FRESH`, authoritative và không lộ terminal history.

##### BR3b0 — Git evidence extraction parity

Task `aos15-w6-br3b0-git-evidence-extraction` mở tại base `591c2c1` với năm
non-generated path. Mười một Git/ref helper từ raw command, HEAD/ancestry/blob,
committed/current evidence, legacy reachable lookup đến remote aliases chuyển sang
`context_memory/evidence.py`; facade giữ nguyên method/API và dependency một chiều.
Node này phải giữ exact command, timeout `10s`, cache key và fail-closed verdict;
không được thêm batch session, memoization mới hoặc thay subprocess count của deep
doctor. Tối ưu đó chỉ được mở trong BR3b1 sau handoff/refresh riêng.

Focused shard đạt `10/10`, full Context Memory `55/55` cùng toàn bộ BR3a/ledger
regression. Facade giảm `2.217 -> 2.073` dòng; capacity replay là `510/520`
source/test và `10/80` docs. Deep doctor thật vẫn `FRESH`, đủ `94` receipt và `639`
evidence reference trong `52,98s`, xác nhận extraction chưa tối ưu runtime/verdict.

##### BR3b1 — STOP_AND_SPLIT checkpoint

Task `aos15-w6-br3b1-batched-git-reader` mở tại base `e9625de` nhưng capacity replay
sau prototype đạt `331/320` source-test line. Claim phải dừng với
`CAPACITY_SOURCE_TEST_GROWTH_BUDGET_EXCEEDED`; byte hiện tại chỉ là WIP được bảo toàn,
không phải implementation hoàn tất và chưa được tích hợp vào deep doctor.

Inventory WIP: `evidence.py` hash `6f98f0dd5b6d6ebe9aab62e0038c6d87320c84f893095c957d48505564802028`,
focused shard hash `85452433d3deeae7dcad8b84c5ac9e9ec20f2fb86f31be674b55d0917559b40f`,
topology hash `2467422a3ab7314c044cc3cc411ef948886e5438dc996843553bf91a11c371b4`.
`py_compile`, Ruff, Pyright và focused prototype `5/5` sạch dưới watchdog; kết quả này
chỉ chứng minh checkpoint có thể tiếp tục, không miễn Final Review của child.

BR3b1 được tách tuần tự: **BR3b1a** sở hữu bounded `cat-file --batch` session trong
module riêng, protocol/size bound/process-tree kill/zero retry và focused proof;
**BR3b1b** chỉ thêm HEAD-bound ancestry memoization theo lifetime của một deep run.
Mỗi child có claim, envelope, checkpoint, Final Review và handoff riêng; BR3c1 vẫn là
nơi duy nhất được tích hợp primitive vào deep doctor.

##### BR3b1a — bounded cat-file session

Task `aos15-w6-br3b1a-bounded-cat-file-session` mở tại base `823ea94` và chỉ sở hữu
process/session primitive. `GitBatchObjectReader` nằm trong module riêng
`context_memory/git_batch.py`; `evidence.py` trở lại `226` dòng. Reader reuse đúng
một `cat-file --batch`, giới hạn blob `1 MiB`, fail closed khi protocol/pipe/timeout
lỗi, kill toàn process group kể cả khi leader đã thoát và không tự retry.

Final Review là `PASS_AFTER_REMEDIATION`: review phát hiện nhánh POSIX từng có thể bỏ
sót descendant sau leader exit; helper và case hồi quy đã được sửa. Focused shard đạt
`5/5`, BR3b0 parity `10/10`, topology/task-ledger `8/8`; `py_compile`, Ruff và Pyright
sạch dưới watchdog. Capacity replay `168/260` source-test và `14/80` documentation.
Child này không chứa HEAD/ancestry memoization và không tích hợp deep doctor.

##### BR3b1b — per-run HEAD/ancestry memoization

Task `aos15-w6-br3b1b-head-ancestry-memoization` mở tại base `ff95926` và chỉ thêm
cache theo lifetime của một `GitBatchObjectReader`. HEAD được chụp đúng một lần;
ancestry dùng commit HEAD đã chụp thay vì literal `HEAD`, memoize cả verdict true/false
theo cặp `(head, commit)`. Reader mới luôn chạy lại Git, nên không có cache qua run,
instance hoặc khi HEAD thay đổi. One-shot subprocess vẫn có timeout, process-tree
kill, fail closed và zero retry; BR3c1 tiếp tục là nơi duy nhất được tích hợp doctor.

Final Review `PASS`: focused shard `8/8`, BR3b0 parity `10/10`, task-ledger/topology
`8/8`, full Context Memory `55/55`; `py_compile`, Ruff và Pyright sạch dưới watchdog.
Capacity replay dùng `97/150` source-test line và nằm trong docs
budget `80` dòng.

##### BR3c0 — handoff validation extraction parity

Task `aos15-w6-br3c0-handoff-validation-extraction` chuyển nguyên receipt traversal
sang `context_memory/handoff_validation.py`; facade public chỉ delegate và topology
khai báo owner/shard mới. Thứ tự traversal, error/warning code, summary, legacy v1
disclosure và v2 Git-durability verdict không đổi; batch reader/deep optimization vẫn
thuộc riêng BR3c1.

Final Review `PASS`: focused shard `8/8`, full Context Memory `55/55`, health/load,
evidence/batch và task-ledger/topology regression đều sạch; `py_compile`, Ruff và
Pyright qua dưới watchdog. Facade giảm `2.073 -> 1.886` dòng; capacity replay dùng
`441/520` source-test line và nằm trong documentation budget `80` dòng.

##### Transaction-lock platform binding remediation

Child `aos15-w6-lock-platform-binding-diagnostic` sửa editor portability diagnostic
trước BR3c1. Backend chuẩn `msvcrt`/`fcntl` được bind động theo platform qua một tên
module duy nhất, nên Pylance không còn tham chiếu tên chỉ tồn tại ở nhánh OS khác;
kernel lock, stable metadata, fail-closed và release semantics không đổi.

Final Review `PASS`: Pyright sạch trên current/Windows/Darwin, Ruff và `py_compile`
sạch; primitive `10/10`, coordination `7/7` và aggregate stale-lock `4/4` qua dưới
watchdog. Capacity replay là `0/30` source-test growth và `11/30` documentation.

##### BR3c1 — deep doctor batch integration

Task `aos15-w6-br3c1-deep-doctor-batch-integration` bind đúng một
`GitBatchObjectReader` vào scope của mỗi handoff traversal. HEAD, ancestry và blob
được route qua reader chỉ khi service identity khớp; quick/legacy path ngoài scope
không đổi. Context-local token được reset và process luôn đóng ở normal/exception;
không cache reader hoặc verdict qua deep run, service hay HEAD.

Final Review `PASS`: focused subprocess-ceiling shard `8/8`, BR3c0 `8/8`, BR3b0
`10/10`, BR3b1 `8/8`, task-ledger/topology `8/8` và full Context Memory `55/55`;
`py_compile`, Ruff, Pyright sạch dưới watchdog. Deep doctor thật giữ `FRESH`, đủ
`101` receipt/`655` evidence reference và hoàn tất `17,30s < 120s`. Capacity replay
dùng `253/300` source-test line và `14/80` documentation.

##### BR3d0 — deep receipt contract

Task `aos15-w6-br3d0-deep-receipt-contract` chỉ định nghĩa receipt bất biến cho
deep verdict; chưa đọc, ghi hoặc reuse cache runtime. Contract bind exact project,
HEAD, handoff-tree digest, task-ledger index/segment-tree digest, created/expiry với
TTL tối đa `300s`, verdict shape, privacy guard, byte ceiling `1 MiB` và content hash.
Sai, thiếu, stale, expired, foreign hoặc tampered đều trả cache miss fail closed.

Final Review `PASS`: focused `5/5`, BR3c1 integration `8/8`, task-ledger/topology
`8/8` và full Context Memory `55/55`; `py_compile`, Ruff và Pyright sạch dưới
watchdog. Capacity replay dùng đúng `220/220` source-test line và `14/80` docs.
BR3d1 phải sở hữu riêng tree-digest I/O, atomic cache persistence và deep fallback;
không được nới contract hoặc biến cache thành authority.

##### BR3d1 — fail-closed deep doctor cache runtime

Task `aos15-w6-br3d1-deep-cache-runtime` chỉ cho deep doctor reuse verdict đã bind
đúng project, HEAD, handoff tree và task-ledger tree; `handoffs` public vẫn luôn chạy
full traversal và trả đủ receipt. Cache application-owned nằm dưới
`project/context/cache`, bị Git ignore, ghi atomic và có TTL `300s`. Missing, corrupt,
expired, foreign, tree/HEAD mismatch, binding race hoặc write failure đều fallback
deep; write failure không được đổi verdict. Tree digest tự chặn ở `8.192` entry,
`16 MiB` tổng và `1 MiB` mỗi JSON để cache không tạo một unbounded traversal mới.

Final Review `PASS`: focused `8/8`, BR3d0 `5/5`, BR3c1/BR3c0 `8/8`, evidence
`10/10` + `8/8`, task-ledger/topology `8/8`, bounded-load `10/10` và full Context
Memory `55/55`; `py_compile`, Ruff và Pyright sạch dưới watchdog. Doctor thật giữ
exact `FRESH`, `103` receipt/`661` evidence reference: cold `16,78s`, cache hit
`2,16s`. Public `handoffs` vẫn trả đủ `103` receipt, `0` error và `23` historical
warning. Capacity replay dùng `302/360` source-test line và nằm trong docs budget
`80` dòng; không chạy GitHub Actions.

### BR4 — Governance compaction

BR4 là parent index, không được claim như một đợt rewrite bốn authority. Inventory
tại base `9b08e81` xác nhận năm tài liệu điều phối đang mang tổng cộng `4.844` dòng:

| Authority | Dòng tại base inventory | Nội dung duy nhất được giữ ở current projection |
| --- | ---: | --- |
| `docs/roadmap.md` | 940 | Phase order, purpose và exit gate |
| `docs/context/current-status.md` | 831 | Trạng thái hiện tại đã verify và next action |
| `docs/evolution/aos-15/phase-charter.md` | 617 | Boundary, workstream, dependency và risk |
| W6 opening/decomposition plan | 1.530 | Parent registry và current boot card của W6 |
| W6 bloat-containment plan | 926 | Remediation lane, decomposition và resume contract |

Genesis canonical đang `missing`; BR4 không tạo product truth hay success criterion
mới. Người dùng trực tiếp là maintainer/agent phiên sau; giá trị quan sát được là
boot surface ngắn hơn, một checkpoint chỉ có một current authority và lịch sử vẫn
truy xuất được từ receipt/Git evidence.

#### Authority và supersession contract

- Roadmap không giữ execution diary hoặc test transcript.
- Current status không giữ lịch sử checkpoint đã terminal.
- Phase charter không làm task ledger hoặc handoff registry thứ hai.
- W6 plan chỉ giữ parent registry/current boot card và link tới authority chi tiết.
- Bloat plan hiện tại là authority riêng cho BR remediation và điều kiện resume.
- Completed detail trỏ task, handoff, evidence hoặc exact historical commit; không
  sao chép lại giữa bốn current authority.
- Không move/rename path trong BR4. Blob cũ được giữ trong Git và receipt hiện hữu;
  current path trở thành bounded projection/navigation surface, không tạo thêm một
  archive Markdown cạnh tranh.
- Không xóa hoặc rewrite receipt/evidence. Link và historical reachability phải được
  review trước khi một child được handoff.

#### Challenge gate trước implementation

| Vector | Class | Control bắt buộc |
| --- | --- | --- |
| Xóa nhầm authority hoặc làm mất historical reference | Blocker | Giữ path; proof blob/receipt reachable trước handoff |
| Mất current boot state giữa các child | Blocker | Mỗi child giữ current card và next-child link |
| Cross-document tạm lệch trong chuỗi compaction | Material | Thứ tự tuần tự và BR4f reconciliation cuối |
| Mass deletion tạo review surface không kiểm soát | Material | Một non-generated authority/child, exact diff budget |
| Tài liệu lớn ngoài AOS-15 | Follow-up | Không mở rộng scope của BR4 |

Kết luận challenge là `STOP_AND_SPLIT`: triển khai theo đúng chuỗi sau, mỗi child có
claim, capacity envelope, Final Review, content commit và terminal handoff/refresh
riêng. Child sau chỉ dùng content/handoff đã bền vững của child trước làm base.

| Child | Outcome duy nhất | Exact non-generated scope | Stop condition |
| --- | --- | --- | --- |
| BR4a | Inventory, authority map và decomposition | Bloat plan hiện tại | Chạm authority thứ hai hoặc vượt `140` dòng docs growth |
| BR4b | Compact W6 plan thành parent registry/current boot card | `w6-opening-and-decomposition-plan.md` | Thay đổi phase truth hoặc evidence payload |
| BR4c | Compact AOS-15 phase charter | `phase-charter.md` | Thay đổi boundary/workstream/dependency/risk |
| BR4d | Compact riêng section AOS-15 của roadmap | `docs/roadmap.md` | Chạm phase khác hoặc đổi order/exit gate |
| BR4e | Compact current status thành verified present state | `docs/context/current-status.md` | Mất next action hoặc claim trạng thái chưa verify |
| BR4f | Reconcile authority, link và duplication proof | Chỉ các authority còn mismatch đã inventory chính xác | Behavior/schema change hoặc mở archive mới |

Thứ tự cứng là `BR4a -> BR4b -> BR4c -> BR4d -> BR4e -> BR4f`. BR4 không được
claim code, schema, transaction/portability, P2a2b, BR5 extraction hoặc GitHub
Actions. Mỗi child dùng watchdog `120s`, heartbeat `5s`, zero retry; vượt exact
scope/budget phải trả `STOP_AND_SPLIT`, không được nới ngưỡng giữa chừng.

BR4a chỉ hoàn tất khi documentation/phase-review checks, link/path review,
`git diff --check`, capacity replay và Context Memory health đều sạch. Kết quả của
BR4a chỉ mở BR4b; không tự claim các child còn lại và không claim governance
compaction đã hoàn tất.

Final Review BR4a `PASS`: objective/scope/non-goal khớp; không có blocker hoặc
material finding. Documentation và phase-review `6/6`, portable paths `12/12`,
path/commit reachability và `git diff --check` sạch. Capacity replay dùng `63/140`
dòng documentation growth, `0` source/test line; tài liệu lớn ngoài AOS-15 vẫn là
follow-up bị chặn khỏi scope BR4.

#### BR4 checkpoint registry và BR4f reconciliation

| Child | Content | Handoff | Refresh | Durable receipt |
| --- | --- | --- | --- | --- |
| BR4a | `018b55a` | `9b77d3d` | `b6201e0` | `handoff-11f6515327758a311025d8bc` |
| BR4b | `96a3f95` | `5dd431b` | `a19b63d` | `handoff-5ec3521ffcfd5bfab67bde23` |
| BR4c | `5610c7a` | `d9b0fe7` | `04cc5ff` | `handoff-479275485a99615d69a967c6` |
| BR4d | `9268060` | `e8c5159` | `556537b` | `handoff-c4bbb13606fb0fdaf6eb598e` |
| BR4e | `c4dcbd9` | `36244a7` | `260dcb5` | `handoff-b6523fa353391a45cd31e82a` |

BR4f inventory xác định đúng ba writable authority còn mismatch: current status còn
resume routing tại BR4e, W6 registry còn child label blocked/boot card BR4b và BR
plan còn nhãn BR4a active. Roadmap cùng phase charter không mâu thuẫn nên bị loại
khỏi writable scope. BR4f chỉ cập nhật routing/registry và duplication proof; không
đổi phase truth, behavior, schema, receipt/evidence hoặc tạo archive mới. Khi BR4f
terminal handoff, child kế tiếp duy nhất là BR5; P2a2b vẫn frozen đến BR5 handoff.

Final Review BR4f: **PASS_AFTER_REMEDIATION**. Review đã loại hard-coded BR4a task
authority và các label phụ thuộc thời điểm, thay bằng Context Memory routing. Năm
authority có `33` relative link hợp lệ, không còn blocked label BR4b–BR4e hoặc
duplication authority material; roadmap/phase charter giữ byte nguyên vẹn. Capacity
`ADMITTED`, documentation/phase-review `6/6`, portable paths `12/12`, diff sạch và
source/test growth `0`.

### BR5 — Oversized owner decomposition

BR5 là parent index, không claim nguyên khối. Inventory-only BR5a tại base
`5ab0b8a59e81e907a910d4df070edcb9352d8a1b` trả `STOP_AND_SPLIT`: các owner ưu
tiên chứa nhiều concern độc lập và không thể nằm trong một capacity envelope. Mọi
line count dưới đây là physical line tại base; BR5 không thêm behavior, schema hoặc
transaction/portability semantics của P2a2b.

#### Inventory, disposition và ratchet

| Owner | Dòng | Callable unit | Disposition |
| --- | ---: | ---: | --- |
| `agent_os_context_memory.py` | 1.886 | 79 | `SATISFIED_BY_PREDECESSOR`: BR2b0/BR3 đã tạo sáu module, facade và topology một chiều; BR5 không refactor lại |
| `test-context-memory.py` | 1.640 | 55 case | `NO_APPEND`: chỉ shard mới; không chạm vì Context Memory không còn implementation BR5 |
| `agent_os_continuity_portability_restore.py` | 1.772 | 15 | Target `BR5-RS` |
| `agent_os_continuity_transactions.py` | 1.710 | 50 | Target `BR5-TX` |
| `agent_os_lifecycle.py` | 1.790 | 50 | Target `BR5-LC` |
| `agent_os_capability_lifecycle.py` | 1.710 | 64 | Target `BR5-CL` |

Các baseline trên `1.000` dòng ngoài dependency chain hiện tại — portability export
`1.517`, portability facade `1.440`, continuity `1.364`, genesis transactions
`1.305`, portability foundation `1.268` và retention/archive `1.040` — không được
kéo vào scope. Chúng nhận zero-growth ratchet: task tương lai chạm domain phải
inventory riêng và `STOP_AND_SPLIT` trước khi append. Đây là registry nợ, không phải
quyền refactor ngầm.

Context Memory đã giảm từ `2.511` xuống `1.886` qua task-ledger, health, evidence,
handoff-validation, deep-receipt và Git-batch boundary. Lặp extraction trong BR5 sẽ
phá predecessor contract và tạo vòng dependency; acceptance của BR5 đối với owner
này là facade/API parity, topology còn đúng và cả facade lẫn driver `1.640` dòng
không tăng.

#### Folder và discoverability contract

- Public flat entrypoint, class/function import và CLI giữ nguyên. Implementation
  mới nằm đúng một tầng trong `continuity_portability_restore/`,
  `continuity_transactions/`, `lifecycle/` hoặc `capability_lifecycle/`.
- Internal module không import ngược public facade; facade chỉ import helper/mixin
  theo một chiều. Không tạo package sâu hơn hoặc broad wildcard re-export.
- Mỗi folder có topology khai owner, role, dependency và focused shard. Root index
  trỏ một hop đến topology domain; không tái sử dụng
  `module-topology.json` đang thuộc Context Memory cho entry không liên quan.
- Facade docstring và topology là navigation surface; source file vẫn là authority
  hành vi. Chia folder theo concern không làm giảm khả năng agent tìm file đích:
  entrypoint ổn định cộng one-hop index giảm search surface, còn tên folder tùy ý,
  nhiều tầng hoặc duplicate facade mới là failure mode bị cấm.

#### Parent graph và sub-plan hữu hạn

BR5 chỉ điều phối sáu node: `CM0 predecessor audit -> RS -> TX -> LC -> CL -> X`.
Mỗi sub-plan dưới tám executable node, mỗi child có claim, base, Final Review,
content commit và handoff riêng. Không child nào vừa extraction vừa thêm behavior.

| Sub-plan | Child tuần tự | Concern được sở hữu |
| --- | --- | --- |
| CM0 | predecessor audit | `SATISFIED_BY_PREDECESSOR` qua BR5a; không phải executable child còn thiếu |
| RS | RS1, RS2 parent, RS3–RS5 | target analysis; nested stage/plan split; backup lifecycle; receipt contract; apply orchestration |
| TX | TX1–TX5 | contract validation; catalog inventory/init; transition planning; backup/repair/rollback; apply engine |
| LC | LC1–LC5 | release tree/provenance; update transaction; vendor/Core/skills; binding/Adapter/doctor; builders/CLI integration |
| CL | CL1–CL5 | platform crypto/telemetry; candidate validation/assembly; integration builder; state planning; apply/recover/rollback |
| X | X1 | Aggregate facade/import parity, topology reachability, line ratchet và local bounded suite trước BR5 handoff |

Trong từng sub-plan, child chỉ chuyển đúng method family đã liệt kê sang module cùng
concern; child sau mới được claim khi predecessor handoff. Default envelope mỗi
extraction là tối đa `7` non-generated path, `480` dòng source/test churn và `10`
focused case. Nếu move + parity proof không vừa envelope, child phải tách thêm thành
inventory/implementation pair; không tăng ceiling. Test driver trên `1.000` dòng
không được sửa: parity đi vào shard độc lập có selector, progress và watchdog.

Mọi executable verification dùng timeout `120s`, heartbeat hữu hạn, process-tree
kill và zero retry. Hosted Actions vẫn chỉ `workflow_dispatch` do owner chủ động;
BR5 không gọi CI. Exact next child sau durable BR5a handoff là **RS1 target-analysis
extraction**; TX/LC/CL/X và P2a2b tiếp tục blocked.

RS1 chỉ sở hữu `restore_target_execution_order`, `restore_compatibility` và
`render_restore_diff` (tổng baseline `210` dòng) trong module
`continuity_portability_restore/target_analysis.py`; public
`ContinuityRestoreMixin` và import path giữ nguyên. Exact non-generated scope tối đa
sáu path: facade restore, package/module target-analysis, topology root/domain và
focused parity shard; BR plan chỉ là authority document. Acceptance là byte/return
parity cho dependency order, compatibility issue và exact diff, one-way import,
facade net giảm, source/test không quá `480` dòng và tối đa `10` case. Stage, plan,
backup, receipt, apply, P2a2b và hosted CI đều ngoài scope RS1.

RS1 Final Review: **PASS_AFTER_REMEDIATION**. Review phát hiện bản nháp còn giữ
`render_restore_diff` trong facade và capacity đầu tiên đạt `486/480`; bản trùng đã
được loại, hai file mới được canonical formatter chuẩn hóa và không tăng threshold.
Diff cuối `ADMITTED` ở `478/480` source/test, tối đa `8/10` focused case và đúng sáu
non-generated path. Facade giảm `1.772 -> 1.551` dòng; target-analysis `235` dòng,
focused shard `202` dòng, dependency direction một chiều và public method
identity/MRO/instance monkeypatch đều giữ nguyên. Focused parity `8/8`, dependency
plan `10/10`, restore regression `23/23` trong `91s`; `py_compile`, focused Ruff và
Pyright exact-file đều sạch. Working manifest/Core `305/305`, lifecycle/Adapter
`BOUND`, documentation/phase-review `6/6`, portable paths `12/12`; hosted CI không
được gọi. Tám Ruff finding hiện hữu trong facade thuộc baseline và không bị mở rộng.
RS1 handoff chỉ mở quyền inventory RS2 trên exact refreshed base; nó không mở
RS2 implementation, TX/LC/CL/X hoặc P2a2b.

RS2 inventory-only tại base `f84ca1609034980bd5dbf3968eed2657548df3df`
trả `STOP_AND_SPLIT`. `stage_bundle` là `104` dòng, `plan_restore` `163` và
`validate_restore_plan` `161`, tổng `428`; move cả family không còn chỗ cho topology
và parity proof trong ceiling `480`. `stage_bundle` chỉ là dependency nội bộ của
`plan_restore`; `plan_restore` là CLI/public surface, còn validator được gọi từ cả
plan và apply cùng các W6 shard. Không có direct defining-module import hoặc
monkeypatch mới cần migration.

RS2 trở thành parent index không executable gồm ba child tuần tự; như vậy RS vẫn có
năm top-level child `RS1 -> RS2(parent) -> RS3 -> RS4 -> RS5`, còn nested sub-plan
RS2 chỉ có ba child:

| Child | Boundary | Capacity và acceptance |
| --- | --- | --- |
| RS2a parent | chuyển `stage_bundle` + `plan_restore` (`267` dòng) sang `continuity_portability_restore/stage_plan.py` | non-executable; điều phối RS2a-I implementation/parity rồi RS2a-D documentation closeout |
| RS2b0 | chuyển shared restore field/ID/hash/time/collision primitives (`130` dòng baseline) sang `continuity_portability_restore/contracts.py` | đúng 5 path; tối đa `380` source/test, module `155`, shard `190`, topology growth `12`, `8` case; facade re-export giữ nguyên và không duplicate/reverse import |
| RS2b1 | chuyển `validate_restore_plan` (`161` dòng) sang `continuity_portability_restore/plan_validation.py` | đúng 5 path; tối đa `420` source/test, module `190`, shard `200`, topology growth `12`, `8` case; exact reason/order/diff parity và apply caller giữ nguyên |

RS2a implementation preflight tại base `33627886730cc170453e3b8e165e07eff73b1dff`
trả `STOP_AND_SPLIT`: topology hợp lệ phải thêm `stage_plan.py` vào exact
`facade.depends_on`, nhưng shard RS1 read-only đang khóa list cũ bằng equality. Sửa
shard đó trong claim ban đầu sẽ thành path thứ sáu, vượt exact scope năm path; không
được khai báo topology thiếu dependency hoặc tự tăng ceiling. Byte WIP được giữ ở
hash facade `a08dad78f127`, stage-plan `85e408794385`, topology `f69116bdfe42` và
focused shard mới `8c0b86eaef09`; AST của hai method bằng base, focused `7/7`, còn
RS1 target-analysis `7/8` chỉ fail case topology kể trên.

RS2a do đó là nested parent hai child tuần tự:

| Child | Exact writable scope và capacity | Acceptance |
| --- | --- | --- |
| RS2a-I | đúng 5 code/test path: facade, `stage_plan.py`, domain topology, focused stage-plan shard và shard target-analysis bị tác động; tối đa `480` source/test, module `300`, shard mới `160`, topology growth `12`, tổng focused case mới `7` | topology phản ánh đủ direct dependency; cả shard mới và RS1 đều xanh; public identity/MRO/monkeypatch, CLI và failure result giữ nguyên |
| RS2a-D | chỉ file plan này; tối đa `100` documentation line, không source/test/data mutation | ghi Final Review, content commit, bounded local evidence và terminal handoff của RS2a-I trước khi mở RS2b0 |

RS2a-I Final Review: **PASS**. Exact scope là năm code/test path; conservative
capacity `455/480`, module `294/300`, shard mới `140/160`, topology tăng ròng
`10/12` và `7/7` case mới. Hai method có AST bằng base, dependency một chiều và
facade giảm `1.551 -> 1.280` dòng. Stage-plan `7/7`, target-analysis `8/8`,
dependency-order proofs đều xanh; restore regression `23/23` trong `103.078s`,
timeout `120s`, một attempt, zero retry, không failed case/harness error. PyCompile,
focused Ruff/format và Pyright sạch; working manifest/Core `307/307`,
lifecycle/Adapter `BOUND`, portable paths `12/12`, documentation/phase-review
`6/6`. Content `94e12fc`, handoff `7414ed0`, receipt
`handoff-c235f700a8f7d35f04d31326`; hosted CI không chạy.

RS2a parent đã complete: implementation content `94e12fc`, implementation handoff
`7414ed0`, documentation content `648149e`, closeout handoff `c9aaad5`, receipt
`handoff-51f29d28e66ee6eb23dba733` và refresh `2e6d54e`.

GR0 đã reconcile ba authority và handoff tại receipt
`handoff-3f9974da336b47a78cb67017`. NAV0 inventory tại base `1e746ad` xác nhận
`110` direct root file, `72` test-like artifact, `157` root-module import edge và
path-relative coupling material; chi tiết tái lập thuộc
[W6 tools topology inventory](w6-tools-topology-inventory.md). NAV0 trả
`STOP_AND_SPLIT`, không move/rename hoặc đổi source/test.

NAV1 guard lane đã đóng qua NAV1b3; RS2b0 shared contracts và RS2b1 plan validation
cũng đã handoff bền vững. RS2b0 có content `9824d9c`, handoff `513c86f`, refresh
`ffc4837`, receipt `handoff-efc2cc958ce7ca84b4a3e3e4`; RS2b1 có content
`cf030ec`, handoff `578b055`, refresh `78bcd04`, receipt
`handoff-be5fdd692497fa7ae0a839b3`. NAV-CM/NAV-CP/NAV-DOM vẫn là migration parent
riêng; NAV-X khóa ceiling tối đa `40` direct root file trước P2a2b. RS3–RS5,
TX/LC/CL/X giữ dependency gốc; hosted CI vẫn manual/read-only. Parent plan chỉ giữ
routing và checkpoint terminal, không nhận execution diary chi tiết của từng child.

RS3 inventory-only tại base `78bcd04c799bbe5169cb8a6a1c1a30a7f315b953`
trả `STOP_AND_SPLIT` trước production mutation. Facade hiện `1.005` dòng; family
backup gồm `validate_restore_backup_index` `113` dòng, `create_restore_backup` `102`
và `restore_backup` `88`, tổng `303`. Gộp cả ba chỉ còn `177` dòng trong ceiling
`480` cho import/class scaffold, topology, facade/MRO wiring, impacted topology proof
và focused parity shard; floor shard gần nhất đã `127` dòng nên không có admission
defensible nếu giữ đầy đủ failure, path, privacy và rollback proof.

RS3 trở thành parent index không executable gồm hai child tuần tự:

| Child | Boundary | Exact envelope và acceptance |
| --- | --- | --- |
| RS3a | chuyển riêng `validate_restore_backup_index` sang `continuity_portability_restore/backup_validation.py` | đúng 5 path: facade, module, nested focused shard, domain topology và target-analysis shard bị tác động; tối đa `400` source/test dòng, module `160`, shard `200`, topology growth `12`, `8` case; giữ exact AST/reason order, file-set/hash/byte/path-collision semantics, public identity/MRO/monkeypatch và receipt/apply caller qua `self` |
| RS3b | chuyển `create_restore_backup` + `restore_backup` sang `continuity_portability_restore/backup_lifecycle.py` sau RS3a handoff | đúng 5 path cùng loại; tối đa `480` source/test dòng, module `240`, shard `210`, topology growth `12`, `8` case; dependency một chiều tới RS3a, giữ backup-before-write, privacy gate, scoped atomic write, reverse dependency-order rollback, byte-exact verification và apply monkeypatch behavior |

Exact non-generated scope của RS3a:

1. `.agents/_tools/agent_os_continuity_portability_restore.py`;
2. `.agents/_tools/continuity_portability_restore/backup_validation.py`;
3. `.agents/_tools/continuity_portability_restore/test_backup_validation.py`;
4. `.agents/_tools/continuity_portability_restore/topology.json`;
5. `.agents/_tools/test-continuity-portability-restore-target-analysis.py`.

RS3b dùng cùng facade/topology/impacted shard, thay hai path nested bằng
`backup_lifecycle.py` và `test_backup_lifecycle.py`. Baseline AST SHA-256 lần lượt là
`71be79f8298b07f3bf1f488fbbdf51350542c00aa54d05eaf6066ecbe48ef6a8` cho
validator, `422efceeaf8b7dcbd435b671478a7ff3cd39c6f83d2b6431c6ffece63cbacb3f`
cho create và `30f1da4d666e1ba034bb7d81c3a98e4839c970aebd5b2ffc1cc84653e50febf3`
cho rollback. Mỗi focused shard phải khóa các hash này trước khi claim parity.

Hai child chỉ extraction/parity, không đổi schema, reason code hoặc behavior. Module và
shard mới đều nested nên direct `_tools` cardinality phải giữ `110/110`; internal
module không import ngược public facade. Focused verification tối đa `120s`, heartbeat,
process-tree kill và zero retry; chạy thêm impacted Windows-path/dependency/restore
shard read-only. RS4 receipt contract, RS5 apply orchestration, legacy migration,
P2a2b và hosted CI tiếp tục blocked. Exact next sau terminal handoff của inventory là
claim riêng RS3a trên refreshed base; vượt bất kỳ ceiling nào tiếp tục
`STOP_AND_SPLIT`, không tăng threshold hoặc giảm proof.

RS3a đã đóng tại content `4a39306`, handoff `712a12a`, refresh `59d4a53`,
receipt `handoff-319664c7e7daa988c4db9fc7`. Lần claim RS3b đầu tiên trên base
`59d4a53` trả `STOP_AND_SPLIT` và được hoàn nguyên toàn bộ trước commit nguồn:
focused shard RS3a giả định cứng cả ba expression
`self.validate_restore_backup_index(` luôn nằm trong facade, nên extraction đúng làm
shard cũ giảm từ `8/8` xuống `7/8`. Sửa đúng cần path thứ sáu ngoài exact claim;
không được lách bằng comment, bỏ regression hoặc tự nới scope. Checkpoint terminal là
handoff `77146ae`, refresh `c779387`, receipt
`handoff-5786228f21b324ee832b0c7c`.

RS3b cũ trở thành attempt không executable và được thay bằng hai child tuần tự:

| Child | Boundary | Exact envelope và acceptance |
| --- | --- | --- |
| RS3b0 | làm caller-location proof của RS3a topology-aware trước extraction | đúng 2 non-generated path: plan này và `continuity_portability_restore/test_backup_validation.py`; tối đa `60` source/test dòng, `80` documentation dòng, shard `190`, giữ đúng `8` case; resolve defining source của create/rollback thay vì mặc định facade, vẫn đếm chính xác ba caller qua `self`, chứng minh current facade-owned layout và future split layout; watchdog `120s`, heartbeat, process-tree kill, zero retry |
| RS3b1 | extraction create + rollback sau terminal handoff RS3b0 | giữ nguyên đúng 5 path và ceiling cũ `480/240/210/12/8`; module `backup_lifecycle.py` phụ thuộc một chiều vào RS3a validator, giữ hai AST baseline, backup-before-write, privacy gate, scoped atomic write, reverse dependency-order rollback, byte-exact verification và apply monkeypatch behavior |

RS3b0 là test/governance-only, không đổi production, schema, reason code, topology hay
manifest payload. RS3b1 phải chạy lại RS3a focused shard cùng Windows-path,
dependency-order và restore aggregate; mọi path ngoài exact năm path vẫn là blocker.
Exact next sau handoff inventory này là claim riêng RS3b0 trên refreshed base. RS4–RS5
và mọi node đang deferred tiếp tục bị khóa.

RS3b0 implementation checkpoint trên base `f32b499`: focused shard không còn đọc
cứng cả ba caller từ facade. Guard suy ra defining source của
`create_restore_backup`, `restore_backup` và `validate_restore_receipt`, khử trùng
theo owner rồi đếm đúng ba expression dispatch qua `self`; cùng case đó chứng minh
aggregation `1 facade + 2 lifecycle = 3` cho topology sau split. Focused shard giữ
đúng `8/8`, dài đúng ceiling `190`, tăng `20/60` source/test dòng; Ruff và Pyright
sạch, capacity ADMITTED và direct `_tools` giữ `110/110`. RS3b1 vẫn blocked cho đến
khi content, handoff và refresh của checkpoint này đều bền vững.

RS3b1 đã đóng bền vững tại content `4ed1872`, handoff `0c6aace`, refresh
`c452cb0`, receipt `handoff-e2258bce5c5252a67aca851e`. Facade giảm
`849 -> 669` dòng; backup lifecycle `8/8`, RS3a regression `8/8`, restore aggregate
`23/23` và các proof Windows-path/dependency-order đều xanh dưới watchdog `120s`,
heartbeat, process-tree kill và zero retry. Exact next được mở chỉ là inventory RS4;
RS5 và các node deferred vẫn bị khóa.

RS4 inventory-only tại base `c452cb09823023800053ee85c403907f91cecd15`
trả `STOP_AND_SPLIT` trước production mutation. Facade còn ba method: receipt builder
`78` dòng, apply orchestration `291` dòng và receipt validator `226` dòng. RS4 sở hữu
builder + validator, tổng `304` dòng; RS5 tiếp tục sở hữu riêng apply. Chỉ hai body
RS4 cộng focused-shard floor gần nhất `180` dòng đã là `484`, vượt ceiling `480`
trước import/class scaffold, topology và impacted exact-dependency proof. Một claim
gộp không có capacity admission defensible.

RS4 trở thành parent index không executable gồm hai child tuần tự:

| Child | Boundary | Exact envelope và acceptance |
| --- | --- | --- |
| RS4a | chuyển riêng `validate_restore_receipt` sang `continuity_portability_restore/receipt_validation.py` | đúng 5 path: facade, module, nested focused shard, domain topology và target-analysis shard bị tác động; tối đa `480` source/test dòng, module `275`, shard `190`, topology growth `12`, `8` case; giữ AST `f42c99d4d71839080443aec61dbb0540eacbaef1a665316c33ad8495a63d9004`, exact structural/provenance/path/byte/execution-order/backup semantics và reason precedence; public identity/MRO/monkeypatch cùng RS3a caller proof phải giữ nguyên |
| RS4b | chuyển riêng `build_restore_receipt` sang `continuity_portability_restore/receipt_builder.py` sau RS4a handoff | đúng 5 path: facade, module, nested focused shard, domain topology và target-analysis shard bị tác động; tối đa `340` source/test dòng, module `120`, shard `190`, topology growth `12`, `8` case; giữ AST `81b84595f988f28eadb45fffe14a5372f036f5b5da38db6b7e83716be5c8c514`, exact field/id/hash/time/target-order/backup/post-apply/privacy flags và instance monkeypatch behavior; output builder phải tiếp tục được validator chấp nhận |

RS4a module chỉ phụ thuộc một chiều vào contracts, backup validation và các primitive
hiện hữu; RS4b không import ngược facade. Cả hai child phải giữ public facade/import
path, không sửa aggregate driver trên `1.000` dòng và không thêm direct root file;
cardinality phải giữ `110/110`. Focused proof cùng impacted restore,
Windows-path/dependency-order regression dùng timeout `120s`, heartbeat tối đa `5s`,
process-tree kill và zero automatic retry. Mỗi child có Final Review, content commit,
handoff và refresh riêng. RS5 apply orchestration, TX/LC/CL/X, legacy migration,
P2a2b và hosted CI tiếp tục blocked. Exact next sau terminal handoff inventory này là
claim riêng RS4a trên refreshed base; mọi ceiling overrun tiếp tục
`STOP_AND_SPLIT`, không tăng threshold hoặc giảm proof.

RS4 inventory Final Review: **PASS**. Whole diff chỉ tăng `40/100` dòng
documentation, `0` source/test và `0` data; capacity replay `ADMITTED`, direct
`_tools` giữ `110/110`. Documentation `6/6`, phase-review `6/6`, capacity contract
`10/10`, portable paths `12/12` và manifest provenance `10/10` đều xanh dưới bounded
supervisor; lifecycle/Adapter `BOUND`, Context Memory `FRESH`. Không có production,
schema, topology, manifest payload, aggregate driver hoặc hosted workflow mutation.

RS4 đã đóng bền vững qua hai child. RS4a có content `9311757`, handoff `8180911`,
refresh `6a02629`, receipt `handoff-5f5bd8f6862a157005359eb1`; RS4b có content
`01ce98e`, compatibility proof `10a3c13`, handoff `75bb4d1`, refresh `4f08470`,
receipt `handoff-393377c9d47617a408e94267`. Facade giảm `669 -> 359` dòng; receipt
validation/builder giữ nguyên AST, public identity và monkeypatch behavior. Restore
aggregate `23/23`, Windows-path/dependency-order `3/3`, focused shards, static checks,
documentation/phase review và lifecycle/Core/Adapter đều xanh. RS4b Final Review là
`PASS_AFTER_REMEDIATION`; hosted CI không chạy.

RS5 inventory-only tại base `4f0847096213a053c1081c9c5550576105db0fbb` trả
`STOP_AND_SPLIT` trước production mutation. Facade hiện `359` dòng và chỉ còn
`apply_restore` từ dòng `69..359`, đúng `291` dòng, AST SHA-256
`637093cff24e3b1a4cc6dded2d1a8ba88a5274a4f4a394c2be9ed47e38236ac4`.
Method này sở hữu một concern orchestration nhưng gắn bốn stage tuần tự: admission và
lock; plan/bundle/backup validation; dependency-ordered write + post-apply doctors;
prepared/final receipt commit và rollback recovery. Move nguyên method cần module
tối đa khoảng `340` dòng; focused shard theo các predecessor gần nhất cần
`150..190` dòng, nên một claim vừa source vừa dựng proof sẽ vượt ceiling `480` trước
topology/import wiring.

RS5 còn có compatibility dependency phải khai báo trước: topology hiện `89` dòng,
`9` entry và direct `_tools` cardinality `110`. Thêm apply owner dự kiến tạo entry thứ
`10` với tăng tối đa `12` dòng; hai receipt shard đang khóa ceiling `93` dòng và
backup-lifecycle shard đang khóa đúng `9` entry. Ba proof đó cùng target-analysis
topology equality phải nằm trong exact extraction scope; không được để Final Review
phát hiện muộn rồi mở rộng claim.

RS5 vì vậy là nested parent không executable gồm hai child tuần tự:

| Child | Exact envelope | Acceptance |
| --- | --- | --- |
| RS5a | test-contract-only: `continuity_portability_restore/test_apply_orchestration.py`; plan hiện tại là authority đã commit, production/topology read-only; tối đa `190` test-source dòng, đúng `8` case | khóa AST/signature, source-owner resolution phải chấp nhận current facade nhưng yêu cầu exact `RestoreApplyOrchestrationMixin` identity/MRO khi nested owner tồn tại, public dispatch và instance monkeypatch; confirmation/ID/lock fail-closed, admission-before-backup, ordered success/finalization và rollback complete/incomplete semantics; shard phải pass trên facade hiện tại và không cần sửa khi owner chuyển nested |
| RS5b | đúng `7` code/test path: facade, `continuity_portability_restore/apply_orchestration.py`, domain topology, target-analysis shard và ba proof `test_receipt_validation.py`, `test_receipt_builder.py`, `test_backup_lifecycle.py`; tối đa `400` source/test growth, module `340`, topology growth `12`, không thêm case | chuyển nguyên `apply_restore` sau RS5a handoff; mixin mới standalone, không kế thừa sibling owner và không import ngược facade; giữ exact AST/signature/result/reason/order/receipt/rollback/lock semantics, public identity/MRO/monkeypatch; topology khai đủ direct import + `self`-dispatch dependency, đạt `10` entry, direct root giữ `110/110`, RS5a `8/8` cùng mọi impacted regression đều xanh |

Capacity envelope của cả hai child phải đo `root_cardinality` từ exact refreshed base;
working manifest cùng task/context/projection/handoff receipt được liệt kê riêng như
generated/release/application state, không dùng để che source/test growth.

RS5a và RS5b dùng watchdog `120s`, heartbeat tối đa `5s`, process-tree kill và zero
automatic retry. Aggregate restore `719` dòng, dependency-apply `233` dòng và
Windows-path restore `182` dòng chỉ được chạy read-only qua bounded supervisor; không
append hoặc sửa các driver này. Nếu một command chạm timeout thì dừng và tách proof,
không rerun nguyên lệnh hoặc tăng timeout. Mỗi child có Capacity admission, Final
Review, content commit, terminal handoff và Context Memory refresh riêng.

RS5 inventory Final Review: **PASS_AFTER_REMEDIATION**. Architecture challenge phát
hiện topology có thể chỉ ghi import mà bỏ các sibling dependency được dispatch qua
`self`, và pre-extraction shard có thể chấp nhận nested owner quá rộng. Plan đã khóa
exact mixin identity/MRO khi module tồn tại, standalone one-way owner, đủ direct +
dispatch dependency và generated/root-cardinality accounting. Không còn blocker;
production/test/topology/manifest payload vẫn chưa đổi ở checkpoint inventory.

Exact next sau terminal handoff của inventory này chỉ là claim RS5a trên refreshed
base. RS5b, TX/LC/CL/X, legacy migration, P2a2b và hosted CI tiếp tục blocked.

Checkpoint inventory đã đóng bền vững: BR5a content `614f530`, handoff `fa67392`,
refresh `24d68d9`, receipt `handoff-4b233d8041b2a7e4844b5c6f`; RS2 inventory
content `0f30cf7`, handoff `e3ca5ac`, refresh `3362788`, receipt
`handoff-c1adf0d2e5a7a1f5cfea04d9`. Exact Final Review thuộc các receipt/Git đó.

RS đã hoàn tất tại apply content `6200718`, terminal handoff `918a8a4`, refresh
`6a578de` và receipt `handoff-9c07e569f4e599ea61990ceb`. TX, LC và CL sau đó đã
được inventory/decompose thành các leaf bounded rồi handoff tuần tự; CL terminal
receipt hiện tại là `handoff-50fe06496375783fe29a2f4f`, refresh `ed25d86`.

X1 aggregate closeout trên base `ed25d861465e1f8fdfbec40e4d98943dbb700206`
trả **PASS_AFTER_REMEDIATION** với zero source/test mutation. Context Memory đạt
`55/55`, restore `23/23`, transaction `16/16`, tám lifecycle shard `64/64` và
capability lifecycle `23/23`; năm facade/topology domain đều import/reachable.
Facade ratchet là Context Memory `1886/1886`, restore `50/1772`, transaction
`194/1710`, lifecycle `91/1790` và capability lifecycle `149/1710`.

Probe X1 đầu áp nhầm one-way import rule mới lên Context Memory predecessor và báo
năm lazy `_engine()` import. Parent authority chỉ yêu cầu API/topology reachability
cùng zero growth cho CM0 `SATISFIED_BY_PREDECESSOR`; probe được sửa theo boundary
này, còn RS/TX/LC/CL vẫn có zero reverse import. Không product file nào đổi do
remediation. Evidence máy đọc được nằm tại
[`../evidence/aos15-w6-br5-x1-aggregate-verification.json`](../evidence/aos15-w6-br5-x1-aggregate-verification.json).

Sau X1 terminal handoff, BR5 đóng nhưng P2a2b vẫn frozen đến NAV-X. Exact lane tiếp
theo là inventory/decomposition riêng NAV-CM/NAV-CP/NAV-DOM rồi NAV-X theo
[topology inventory](w6-tools-topology-inventory.md); không migration nào được gộp
vào BR5 closeout. Cumulative Phase Review Gate chưa đến hạn tại X1; trigger đã khai
báo vẫn là P3c trước AOS-15 release/handoff và AOS-16.

## Challenge findings

| Vector | Finding | Class | Control |
| --- | --- | --- | --- |
| Product | Bloat làm tốn quota và khó continuation | Blocker | BR1–BR4 trước P2a2b |
| UX | Nhiều file có thể mất discoverability | Material | Facade + topology index |
| Architecture | Move flat imports phá API/manifest | Blocker | Compatibility-first |
| Scale | Doctor tăng theo receipt × evidence × Git process | Blocker | BR3 |
| Operations | Partial archive migration có thể mất task | Blocker | BR2 rollback |
| Cost | Mass refactor tạo regression surface lớn | Material | Extract theo owner |
| Privacy | Archive không được nhận transcript/reasoning | Blocker | Payload guard |
| Black swan | Corrupt index, duplicate ID, stale cache | Material | Fail closed |

Genesis canonical đang `missing`, nên không suy diễn product truth mới. Direction vẫn
phù hợp Runtime Kernel: giảm orchestration overhead nhưng giữ evidence, human
control, project isolation và safe transaction.

## Resume contract

P2a2b chỉ được inventory/claim lại sau BR5 handoff khi:

- ledger/load/doctor không trả terminal history mặc định;
- governance authority không append cùng checkpoint ở bốn nơi;
- target oversized owner có ratchet hoặc extraction boundary;
- lifecycle/Core/Adapter và Context Memory hợp lệ;
- checkpoint cuối ghi exact resume base và giữ ba deferred W6 blob hash.

Không remediation node nào được claim transaction/portability behavior của P2a2b.
