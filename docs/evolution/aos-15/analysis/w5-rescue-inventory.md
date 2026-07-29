# AOS15-W5 R1 — Snapshot inventory và salvage verdict

Trạng thái: **PASS — SALVAGE_SELECTIVE**

Task: `aos15-w5-r1-snapshot-inventory`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Decision:
[`../decisions/w5-rescue-strategy.md`](../decisions/w5-rescue-strategy.md).

Plan:
[`w5-rescue-plan.md`](w5-rescue-plan.md).

## Boundary

Pre-rescue W5 có 32 path. R0 thêm hai authority
`w5-rescue-plan.md` và `w5-rescue-strategy.md`, nên snapshot trước khi tạo inventory
này có 34 path. Inventory artifact hiện tại là output thứ 35 và không được tính vào
implementation snapshot.

Không file nào bị reset, clean, delete, move hoặc stage trong R1. Hash dưới đây bind
working-tree bytes tại thời điểm inventory; chúng không phải Git-durable evidence cho
đến khi có checkpoint hợp lệ.

Ownership:

- `release`: release-owned `.agents` Core/tool/policy;
- `application`: `.agents/project/**` hoặc Project Memory projection;
- `docs`: repository-owned durable documentation.

Disposition:

- `KEEP_AS_IS`: giữ nguyên như rescue/historical authority;
- `SALVAGE_WITH_CHANGE`: bảo toàn nội dung làm input nhưng còn task hữu hạn phải sửa
  hoặc modularize;
- `REGENERATE_AT_CLOSEOUT`: không dùng current bytes làm completion evidence; sinh
  lại bằng canonical workflow sau source freeze;
- `OUT_OF_RESCUE_SCOPE`: không có path nào trong snapshot hiện tại.

## Exact current inventory

| Path | Git | Owner | Bytes | Lines | SHA-256 | Disposition |
| --- | --- | --- | ---: | ---: | --- | --- |
| `.agents/README.md` | `M` | release | 19.319 | 386 | `bd8fc2026aeb745a5a9f91159983cb5889359571c1e3da75bff68e61b3a5d7ad` | `SALVAGE_WITH_CHANGE` |
| `.agents/USER_GUIDE_VI.md` | `M` | release | 18.445 | 318 | `71a23b22243713841f152f2e17aac6b27a9abdefd084712b76ef74bab1d3eea5` | `SALVAGE_WITH_CHANGE` |
| `.agents/_manifest/CHANGELOG.md` | `M` | release | 19.291 | 306 | `a6406dfa287d58556bd690e29c62b27190e30993f13a3c26e3fdb804a07ce9e9` | `SALVAGE_WITH_CHANGE` |
| `.agents/_manifest/base-release-manifest.json` | `M` | release | 41.580 | 1.221 | `d46b091e23b4a296d3f34f757d0a4580b7833e540d467c37b18858a4eba97dbb` | `REGENERATE_AT_CLOSEOUT` |
| `.agents/_tools/agent_os_cli.py` | `M` | release | 24.222 | 478 | `5320c855fa2c984ac5024ed2f967a4ac2631fe29dafbb3d17a70dd9a9498ccda` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/agent_os_context_memory.py` | `M` | release | 114.264 | 2.477 | `2fd56457fbbd2883ca6cf61dab321a9dd808b9e54422c049386188b1da813454` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/agent_os_continuity.py` | `M` | release | 58.963 | 1.365 | `8f0031fd8a4594a5cb8901286ceaac2ff69923247d26452bdf72166a60cc4195` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/test-context-memory.py` | `M` | release | 65.755 | 1.643 | `7bf95100cfab0539b19d93d07ec5ba736a117e16e895368ec62c8617ce582bbb` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/test-continuity.py` | `M` | release | 28.091 | 736 | `46d847511398e321cf38f2c5f6896961261ed431283b0006ebf4999df666bbe3` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/context-memory-plan.schema.json` | `M` | release | 6.547 | 157 | `787e40543e8284a6aa36b208563d0ecd596308543986194ddb1e47d73e0e0e40` | `SALVAGE_WITH_CHANGE` |
| `.agents/evals/agent-os-evals.json` | `M` | release | 10.619 | 320 | `13ba07240f7b16ea8a5ad86ea168a78e5cd3267af1967bae3d4ae7fc810886f6` | `SALVAGE_WITH_CHANGE` |
| `.agents/project/context/active-tasks.json` | `M` | application | 47.350 | 1.111 | `6a7b7b521f1f5ac397a1d77532aafb80b4827287cad68e44475c0731a66a9dde` | `SALVAGE_WITH_CHANGE` |
| `.agents/project/context/context-manifest.json` | `M` | application | 2.138 | 76 | `df888c690d88dbf3b264672295ab87662e46fbf3fb858d2c905dfe92d9d9afa4` | `REGENERATE_AT_CLOSEOUT` |
| `.agents/project/context/hot.json` | `M` | application | 7.221 | 158 | `27cac507266c732fc50528aa9175ce1aac164ed2c44a69efb04aa129b6f44902` | `REGENERATE_AT_CLOSEOUT` |
| `.agents/skills/project-memory/SKILL.md` | `M` | application | 3.376 | 27 | `067284aef6b3d39dc359fc41201d3f28d38f3c0fd4fd47e0049bd4fe86f7a126` | `REGENERATE_AT_CLOSEOUT` |
| `docs/context/current-status.md` | `M` | docs | 35.845 | 503 | `cd138eacf3f8c6f04987b1d439e49749cd6b8c0d8426cb41e9877cc76a0d6554` | `SALVAGE_WITH_CHANGE` |
| `docs/evolution/aos-15/phase-charter.md` | `M` | docs | 20.201 | 311 | `02f5eb440d366efd8a9474c28d3dec1a759d71064f3b139e6accb0c0230c2181` | `SALVAGE_WITH_CHANGE` |
| `docs/roadmap.md` | `M` | docs | 41.947 | 675 | `d2217f40df0389683ac440dac95cccf20192debf3a8bfdc541837e52c5eef821` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/agent_os_continuity_portability.py` | `??` | release | 255.997 | 6.418 | `5c9173492e7ff65417fd9736529762cdcee3f00eb3bd455fdd057e1b41de1566` | `SALVAGE_WITH_CHANGE` |
| `.agents/_tools/test-continuity-portability.py` | `??` | release | 95.456 | 2.411 | `69f479f1ead58de4483911f40a770e13bf21100ff156f407bf98377d5567cc39` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-archive-manifest.schema.json` | `??` | release | 6.042 | 175 | `34ff90f03cd09599c4dd44a7bd6a511567c014dffcf4a7af854a5de03f74f988` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-export-manifest.schema.json` | `??` | release | 5.911 | 174 | `c16a8e5aa64cad6a707cd7491b66256745aae4372eb2b683c99f38ab05f16f63` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-portability-plan.schema.json` | `??` | release | 3.758 | 113 | `5675a8144fff6245922db2da7394c3223c4a2158e4a3d4914613344240084a1c` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-portability-receipt.schema.json` | `??` | release | 3.611 | 101 | `d0cf4db1e544bbd5c6e8301edb11840e3158846ef72b5ddf74667e6527cb7ad7` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-restore-backup-index.schema.json` | `??` | release | 2.075 | 65 | `1f56fa1e3690dd2b77a234605cdfe10ec2339224e724718ac3c55632b8d33c2a` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-restore-plan.schema.json` | `??` | release | 3.577 | 104 | `7b31a20451004082ea819b53742532d7e06dce5df3db818def7b088397fd3984` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-restore-receipt.schema.json` | `??` | release | 4.955 | 142 | `d6fdbdc87a1a91bbd0835d8570415f006ea04ed75b80459ee7a648de064ea27c` | `SALVAGE_WITH_CHANGE` |
| `.agents/core/contracts/continuity-retention-policy.schema.json` | `??` | release | 2.351 | 72 | `b6845c16015ed528d1ec9cd13587be7ac2b2a4116d090685e3fcbde88c7d234d` | `SALVAGE_WITH_CHANGE` |
| `.agents/memory/continuity-retention-policy.json` | `??` | release | 1.338 | 57 | `f496184bc1fd75899313f527adf3b8acfb63f24c6ac1d87a1baae1273f63099b` | `SALVAGE_WITH_CHANGE` |
| `docs/evolution/aos-15/analysis/w5-final-review.md` | `??` | docs | 10.490 | 189 | `6882e9507832f4a683db05bcaa7810430ac7e3e1e488dedcf79b8dfa667f4173` | `SALVAGE_WITH_CHANGE` |
| `docs/evolution/aos-15/analysis/w5-rescue-plan.md` | `??` | docs | 9.952 | 263 | `84192c089f5af19d9d17536ff01eb31268eccdde5513fa3fd8dd1c3f1f0b2fdc` | `KEEP_AS_IS` |
| `docs/evolution/aos-15/analysis/w5-retention-portability-design.md` | `??` | docs | 16.047 | 247 | `1d8db7ceab0b0f3ddf63dcc928a2f4e47109d00a7542fb4912e3f1a58317d704` | `SALVAGE_WITH_CHANGE` |
| `docs/evolution/aos-15/decisions/w5-rescue-strategy.md` | `??` | docs | 6.866 | 125 | `95a3b9230adfb609c00acd97153080572c7562b4a779556e2c239bd479d59a89` | `KEEP_AS_IS` |
| `docs/evolution/aos-15/evidence/aos15-w5-retention-portability-verification.json` | `??` | docs | 6.055 | 130 | `d63765ea5d2d7d28e132b27b54b01296a035722da4016a80a0d026e5c787abe9` | `KEEP_AS_IS` |

## Structural findings

### Python và JSON

- 7 changed/new Python file đều parse bằng `ast` không lỗi.
- 16 changed/new JSON file đều parse không lỗi.
- JSON Schema meta-validation chưa chạy vì environment không có `jsonschema`;
  lifecycle doctor trước rescue không báo `schema_errors`, nhưng đó không thay thế
  meta-schema validation tại R2/R5.
- Task ledger validator trả 0 error, 0 stale base và 0 scope conflict; task active duy
  nhất là `aos15-w5-r1-snapshot-inventory`.

### Monolith và test surface

- Portability engine: 6.418 dòng, 92 function/method, một class. Method lớn nhất:
  `validate_export_git_provenance` 415 dòng, `apply_portability` 303 dòng,
  `apply_restore` 295 dòng.
- Portability test: 2.411 dòng; `main()` chiếm 2.120 dòng. Script không có case
  selector và chỉ emit JSON cuối run.
- Bounded probe trước R1 cho thấy suite tiến qua nhiều line/case nhưng dành phần lớn
  thời gian ở Git fixture/provenance subprocess. Chưa có evidence infinite loop hoặc
  current full pass.

### Dependency map

```text
agent_os_cli.py
  -> agent_os_continuity_portability.py  (public canonical facade hiện tại)

agent_os_continuity_portability.py
  -> agent_os_context_memory.py
  -> agent_os_continuity.py
  -> agent_os_continuity_transactions.py
  -> agent_os_paths.py

test-continuity-portability.py
  -> agent_os_continuity_portability.py
  -> agent_os_cli.py
  -> agent_os_context_memory.py
  -> dynamic W4/W3 fixture chain

schemas/policy
  -> runtime field sets và validators trong portability service

manifest/evidence/projection
  -> derived closeout consumers; không được dẫn source refactor
```

Coupling chính cần tháo theo thứ tự là test observability → shared foundation →
retention/archive → export → restore. CLI phải tiếp tục phụ thuộc facade, không import
module nội bộ.

## Privacy/provenance check

Bounded marker scan không phát hiện private-key header hoặc GitHub token pattern.
Một OpenAI-like token pattern nằm trong portability test như synthetic secret fixture
để chứng minh scanner reject; không phải credential vận hành. Các marker
`raw_prompt`/`chain_of_thought` còn lại nằm trong contract, documentation hoặc
negative fixture; R1 không tìm thấy bằng chứng chúng là raw conversation được lưu.

Limitation: đây là supported-pattern scan, không phải universal secret detection.

## Findings

| ID | Finding | Mức | Resolution |
| --- | --- | --- | --- |
| W5-R1-F01 | 14 path untracked làm standard Git diff bỏ sót phần lớn implementation | Blocker | Inventory hash đầy đủ; R2/R5 phải dùng tracked + untracked review surface |
| W5-R1-F02 | Current manifest/evidence không bind ba source file đã drift | Blocker | Không dùng làm current proof; regenerate tại R5 sau source freeze |
| W5-R1-F03 | Mega-test không shard/progress nên failure không cô lập được | Blocker | R2 test harness là task tiếp theo |
| W5-R1-F04 | Production service 6.418 dòng trộn nhiều concern | Material | P3 extraction tuần tự sau characterization |
| W5-R1-F05 | Context Memory/continuity remediation trộn cùng portability closeout | Material | P4 verify concern riêng; projection/manifest regenerate sau freeze |
| W5-R1-F06 | `jsonschema` package không có trong environment | Follow-up | Dùng canonical validation path hoặc isolated dependency ở R2/R5; không cài ngầm |

Không finding nào yêu cầu bỏ toàn bộ production snapshot hoặc thực hiện destructive
recovery.

## Salvage verdict

Verdict: **SALVAGE_SELECTIVE**.

Ý nghĩa:

1. Giữ toàn bộ production code, test, schema, policy và docs làm input cho các task
   hữu hạn; không reset về W4.
2. Không chấp nhận current manifest, Context Memory projection hoặc historical
   verification như closeout proof; các artifact được đánh
   `REGENERATE_AT_CLOSEOUT` phải sinh lại sau source freeze.
3. Không modularize production trước khi R2 tạo characterization shard.
4. Historical evidence được giữ để truy vết, không sửa thành current evidence.

Rollback path vẫn là `RESTART_FROM_W4`, nhưng chỉ được mở bằng decision addendum nếu
R2 không thể tạo case parity hoặc characterization phát hiện contract contradiction
không thể cô lập.

## R1 Final Review

- Objective/scope: đạt; chỉ thêm inventory artifact.
- Coverage: đủ 34 path trước inventory, gồm mọi untracked path.
- Ownership: release/application/docs đã phân loại.
- Privacy: bounded pattern scan, limitation disclosed.
- Destructive action: không.
- Runtime completion claim: không; current full test vẫn `UNKNOWN`.
- Finding: 3 blocker đã có owner/task gate, 2 material đã có workstream, 1 follow-up
  có target.

Kết quả: **PASS** cho inventory và salvage decision. Kết quả này không phải W5
implementation PASS.

## Exact next task

Claim `aos15-w5-r2-test-harness` với write scope giới hạn ở portability test harness
và một inventory addendum nếu case parity cần ghi. Không sửa production, schema,
manifest hoặc historical evidence trong R2.
