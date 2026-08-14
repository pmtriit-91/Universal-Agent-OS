# AOS-15 — Context Continuity dài hạn

Trạng thái phase: **RELEASED — W1–W6 VERIFIED; P3c
PASS_AFTER_REMEDIATION; DURABLE HANDOFF PENDING**

Verified release: `aos15-v9.1.0-canonical`, content `2ce2084`, manifest `38a2679`.

## Vai trò và lịch sử projection

Charter này chỉ giữ purpose, boundary, workstream, dependency, risk và exit gate của
AOS-15. Current task thuộc Context Memory; execution registry/current boot card
thuộc [`analysis/w6-opening-and-decomposition-plan.md`](analysis/w6-opening-and-decomposition-plan.md);
BR scope/resume thuộc
[`analysis/w6-bloat-containment-plan.md`](analysis/w6-bloat-containment-plan.md).

Projection 617 dòng trước compaction vẫn truy xuất tại commit
`a19b63da33c7dfca30930969abe113262a4a9f8c`, Git blob
`d70299c105368a9e2515ce5560e2fe30ece4ce3f`, SHA-256
`a60e8e20ab4c7433aad587e2e88a07f004b4c525a95ab6d91cedd6dff386948f`.
Receipt/evidence không bị xóa hoặc rewrite; không tạo archive Markdown cạnh tranh.

## Mục đích

Bảo toàn đúng tập critical record của một project qua nhiều agent, máy, thế hệ schema
và khoảng nghỉ dài mà không cần raw conversation. Recovery phải phục hồi đúng
authority, lifecycle, supersession và dependency; state sai project, stale, corrupt,
contradictory hoặc incomplete không được trở thành authority.

## Base và authority

- Base mở phase: `1a2c6181398b302df55a5d9dcd4141dea56dc364`.
- Baseline release: `aos14-v9.1.0-canonical`, content `15858b5`, manifest `5d9389f`.
- Roadmap authority: `docs/roadmap.md`.
- Current verified state: `docs/context/current-status.md`.
- Durable work policy: `docs/work-governance-contract.md`.
- Target constitution:
  [`../aos-13/analysis/target-constitution-proposal.md`](../aos-13/analysis/target-constitution-proposal.md).
- AOS-14 handoff: [`../aos-14/handoff.md`](../aos-14/handoff.md).
- Task/handoff machine authority: `.agents/project/context/**`.

Canonical workspace chưa có actual Genesis. AOS-15 không được tạo hoặc xác nhận
Genesis thay owner; phase chỉ định nghĩa cách tham chiếu và phục hồi authority khi
record tồn tại hợp lệ.

## Constitution First

- **Primary user:** owner/maintainer phát triển project dài hạn qua nhiều phiên,
  agent và máy.
- **Mission outcome:** agent mới tiếp tục đúng hướng mà owner không phải kể lại lịch
  sử hoặc nhớ vị trí nội bộ.
- **Observable success:** clean recovery trả đủ versioned critical set, migration
  không mất ngữ nghĩa và state sai/corrupt/incomplete fail closed.
- **Existing capability:** Context Memory v1, Project Genesis, Project Binding và
  governance artifacts đã giải quyết từng miền nhưng chưa liên kết continuity qua
  schema generation và partial-loss recovery.
- **Removal harm:** bỏ AOS-15 giữ khoảng trống giữa “file tồn tại” và “agent chứng
  minh đã phục hồi đủ critical truth”.
- **Mission-drift guard:** không lưu mọi chat, không tạo universal event journal,
  không nhập canonical authority vào memory database thứ hai và không kéo AOS-16,
  AOS-17 hoặc AOS-20 vào phase.

Kết luận: **PROCEED_WITH_GATES**.

## Boundary authority

| Concern | Canonical authority | Vai trò của AOS-15 |
| --- | --- | --- |
| Project identity | Project Binding | Tham chiếu, chống contamination; không copy identity owner |
| Product constitution | Confirmed Project Genesis | Critical reference/completeness; không copy claim thành memory truth |
| Phase order | `docs/roadmap.md` | Durable reference và migration metadata |
| Current verified state | `docs/context/current-status.md` | Reference có hash/revision; projection nhỏ |
| Phase/challenge/decision | Phase dossier và receipt canonical | Type-specific reference; không tạo authority song song |
| Active work | Task ledger | Continuation/rebase và dependency integrity; không tự động điều phối |
| Handoff | Durable handoff receipt | Index, validate, recover và phát hiện dangling reference |
| Verification | Git/test/runtime evidence | Reference có claim status; report không thành runtime proof |
| Research | NotebookLM/external artifact | Cold advisory reference; không vào critical set mặc định |

## Workstream

| ID | Outcome hữu hạn | Trạng thái/Dependency |
| --- | --- | --- |
| AOS15-W1 | Inventory contract, constitution review và challenge gate | Verified |
| AOS15-W2 | Versioned critical set, durable reference envelope và type registry | Verified |
| AOS15-W3 | Lifecycle doctor cho completeness, graph, corruption và dangling reference | Verified |
| AOS15-W4 | Schema migration, continuation/rebase, backup, rollback và repair | Verified |
| AOS15-W5 | Retention, summarize/archive, offline export và restore | Verified; Continuity seal `e9c386b` |
| AOS15-W6 | Portable paths, dependency order, stale lock, multi-generation, partial loss và clean clone | P3a/P3b0/P3b1 handed off; run #107 failed; P3b2a STOP_AND_SPLIT |

W1 authority:
[`analysis/durable-context-contract-inventory.md`](analysis/durable-context-contract-inventory.md).
W2 authority:
[`analysis/critical-set-reference-envelope-proposal.md`](analysis/critical-set-reference-envelope-proposal.md).
Cumulative review authority:
[`analysis/cumulative-roadmap-code-review.md`](analysis/cumulative-roadmap-code-review.md).

W6 đóng đúng sáu gates:

1. Windows reserved-name, case-fold và Unicode path collision;
2. dependency-ordered restore;
3. stale-lock recovery;
4. multi-generation portability;
5. partial-loss recovery;
6. clean-clone release proof.

Cả sáu gate, BR remediation, NAV containment, local integration và exact source
freeze đã handoff. P3b0 đã đóng; authorized run #107 giữ Ubuntu success nhưng macOS
per-eval timeout và Windows job timeout nên verdict `REMEDIATION_REQUIRED`, zero
rerun. P3b1 chỉ sửa hosted eval scheduling/time budget, không đổi Continuity semantic
hoặc bỏ coverage. Release chỉ mở sau một exact authorized hosted proof đạt cả ba OS
và Cumulative Phase Review Gate.

## Dependency và transition gates

```text
W1 -> W2 -> cumulative remediation -> W3 -> W4 -> W5 -> W6
W6 safety gates -> W6 recovery proofs -> local freeze -> authorized hosted proof
  -> Cumulative Phase Review Gate -> AOS-15 release/handoff -> AOS-16
```

- Cumulative review sau W2 đã trả `PASS_AFTER_REMEDIATION`; verified authority nằm
  ở cumulative review report, không lặp CR-F01–CR-F10 tại đây.
- Cumulative trigger kế tiếp là sau AOS-15 release/handoff preparation và trước khi
  mở AOS-16. Reviewer `REMEDIATION_REQUIRED` hoặc missing gate chặn transition.
- GitHub Actions CI dùng `workflow_dispatch` thủ công. Local proof không được nâng
  thành hosted/cross-platform claim; run hosted cần authority riêng.
- P3b dispatch phải bind exact terminal `main` head, P3a range base, workflow digest
  và zero active task; ba platform job phải thuộc cùng một run. Generic continue,
  commit hoặc push authority không thay thế explicit owner run authority.
- Run #107 là failure evidence tại
  [`evidence/aos15-w6-p3b-hosted-verification.json`](evidence/aos15-w6-p3b-hosted-verification.json):
  Ubuntu `success`, macOS `failure`, Windows `cancelled`, zero automatic rerun. Mọi
  workflow/head/digest mới sau P3b1 phải xin lại exact owner authority.
- P3b2 architecture đã được owner duyệt; P3b2a claim đầu đạt actual Capacity
  `526/480` nên bắt buộc `STOP_AND_SPLIT` thành primitive, eval binding và
  portability binding theo
  [`analysis/w6-hosted-ci-observability-plan.md`](analysis/w6-hosted-ci-observability-plan.md);
  zero workflow mutation/dispatch và không hạ release acceptance ba OS cùng run.
- P3b2a1 đã cô lập summary primitive khỏi cả hai runner, resolve static finding và
  giữ hai integration concern blocked cho P3b2a2/P3b2a3; Final Review `PASS`, zero
  blocker/material finding mở và zero hosted dispatch.
- P3b2a2 đã `STOP_AND_SPLIT` tại preservation checkpoint vì source mutation không có
  caller-supplied Capacity envelope/admission recoverable. Focused và static proof
  sạch không thay thế admission. P3b2a2a runner isolation phải handoff trước
  P3b2a2b integration acceptance; P3b2a3/P3b2b vẫn blocked và zero hosted dispatch.
- P3b2a2a giữ summary binding trong eval runner nhưng tách CLI acceptance/topology
  edge sang P3b2a2b. Capacity `ADMITTED`, focused/static/direct smoke sạch và Final
  Review `PASS`; P3b2a2b vẫn blocked đến terminal handoff/refresh, zero dispatch.
- P3b2a2a đã handoff/refresh. P3b2a2b thêm hai CLI acceptance giữ source exit `0/2`
  và focused topology edge; Capacity `ADMITTED`, focused/diagnostics/static sạch và
  Final Review `PASS`. P3b2a3 vẫn blocked đến terminal handoff/refresh, zero dispatch.
- P3b2a2b đã handoff/refresh. P3b2a3 bind compact summary vào W5 portability runner,
  giữ source exit `0/2/124` và thêm focused acceptance success/failure/timeout;
  Capacity `ADMITTED`, focused/full W5/static/Core sạch và Final Review `PASS`.
  Zero workflow mutation/hosted dispatch; P3b2b vẫn blocked đến terminal
  handoff/refresh của P3b2a3.
- P3b2a3 đã handoff/refresh. P3b2b bind release summary vào workflow matrix, giữ
  failure semantics của eval/portability, publication/upload chạy `always()` nhưng
  non-masking, artifact retention `5` ngày và action pin exact SHA. Capacity
  `ADMITTED`, focused workflow contract `12/12`; Final Review
  `PASS_AFTER_REMEDIATION` sau raw-Git-blob digest fix, zero hosted dispatch.
- Owner-authorized run #108 bind exact head `cc9dba8`, P3a range base và workflow
  digest nhưng kết thúc `startup_failure` trong `1s`, zero job và zero rerun. GitHub
  selected-actions policy chỉ allow checkout/setup-python nên chặn pinned
  upload-artifact trước scheduler. P3b3 ghi evidence; P3b4 policy remediation cần
  owner security authority riêng và một exact dispatch authorization mới.
- P3b4 đã dùng owner authority để thêm exact `actions/upload-artifact@*` vào
  selected-actions patterns; read-back giữ selected mode, SHA pinning và cả hai deny
  flag. Workflow/source không đổi, zero dispatch. Hosted proof kế tiếp chỉ mở sau
  terminal handoff/refresh và exact tuple pin.
- Run #109 chứng minh policy remediation và Linux/macOS pass nhưng Windows fail
  aggregate `51/62`; ba redacted artifact upload thành công, zero rerun. P3b6 phải
  tuần tự xử lý process supervision, canonical fixture bytes và Windows lock ordering
  dưới ba bounded child trước hosted proof mới.
- P3b6a đã local-verify command eval process-group supervision, full descendant-tree
  kill, heartbeat `5s`, `1` attempt/`0` retry và Context Memory hard envelope `300s`;
  case set/workflow không đổi. Focused diagnostics pass `20/20`, Context Memory qua
  runner `1/1`, bounded aggregate `62/62`; đây chưa phải hosted Windows proof.
- P3b6b đã local-verify canonical UTF-8/LF fixture bytes mà không normalize hoặc nới
  Git evidence comparison. Focused worktree/blob/digest parity pass `5/5` cả với
  `core.autocrlf=true`; Continuity Core aggregate pass `41/41`. P3b6c vẫn phải có
  terminal handoff/refresh trước hosted proof mới.
- P3b6c đã local-verify kernel-lock-before-metadata-read trên existing stable file;
  successful acquisition vẫn validate metadata, còn legacy/empty/corrupt tiếp tục
  fail closed. Primitive `10/10`, hai adoption suite `6/6 + 6/6` và aggregate `4/4`;
  workflow/retry không đổi. Hosted proof mới chỉ mở sau handoff/refresh và local replay.
- Run #110 trên terminal head `5e3ef20` hosted-confirm ba P3b6 remediation: Linux/macOS
  pass đủ, Windows đạt `56/62` và không tái hiện contamination/CRLF/lock failure. Sáu
  non-contiguous command eval còn lại cùng timeout ở implicit default `30s`; run
  attempt `1`, zero rerun, ba compact artifact upload thành công.
- P3b7 tách P3b8 chỉ sở hữu explicit `90s` envelope cho exact sáu registry entry và
  focused contract giữ global default `30s`; không đổi behavior, workflow, job timeout
  hoặc retry. P3b/P3c vẫn blocked đến một exact three-platform passing run.
- P3b8 đã local-verify exact sáu explicit envelope: focused/aggregate diagnostics
  `13/13 + 21/21`, production-runner replay `6/6` trong `44.412s`; global default,
  full aggregate `62/62`, portability `83/83`; command/result, workflow/job timeout
  và retry không đổi. Run #111 hosted-confirm outer remediation: năm case trước pass,
  Windows đạt `61/62` và failure duy nhất là inner fixture `git add .` timeout `30s`.
- P3b9 tách P3b10 chỉ sở hữu exact-call `git add .` inner envelope `90s`, giữ mọi
  fixture Git command khác ở `30s`; production migration, eval registry, workflow,
  job/outer timeout và retry không đổi. P3b/P3c vẫn blocked đến exact three-platform
  passing run.
- P3b10 đã local-verify exact inner envelope: focused/migration integration
  `3/3 + 3/3`, exact eval `1/1`, aggregate `62/62`, portability `83/83`; mọi
  production/eval/workflow/result/retry contract giữ nguyên. Run #112 xác nhận
  migration eval pass trên Windows, nên P3b10 được hosted-confirmed.
- Run #112 vẫn `REMEDIATION_REQUIRED`: Linux/macOS pass đủ, Windows đạt `59/62` rồi
  ba continuity eval timeout ở `90/30/30s`; process tree terminate sạch, zero retry.
  P3b11 tách P3b12 chỉ sở hữu exact margin `120/60/60s`, giữ global default,
  command/result, workflow/job timeout và supervisor. P3b/P3c vẫn blocked đến một
  exact three-platform passing run.
- P3b12 local-verify exact `120/60/60s`: focused/diagnostics `13/13 + 21/21`,
  exact-three `3/3`, aggregate `62/62`, portability `83/83`; global default,
  argv/result, production, workflow/job timeout và zero-retry policy không đổi.
- Run #113 hosted-confirm P3b12 vì Windows bounded evals pass `62/62`; Linux/macOS
  pass đủ. Windows portability fail không-timeout tại `retention-archive` khi apply
  result thiếu receipt và scenario phát `KeyError`; P3b13 tách P3b14 chỉ sở hữu
  exact archive apply/fail-closed scenario boundary. P3b/P3c vẫn blocked; #113 không
  được rerun và timeout/workflow/retention semantics không được nới.
- P3b14 đã xác nhận root cause là test fixture JSON dùng host text newline: Windows
  worktree CRLF khác Git blob LF dưới `core.autocrlf=true`, làm staged archive
  authority mismatch. Fixture đã chuyển sang canonical byte writer; scenario kiểm
  apply result và fail closed trước receipt dereference. Focused `8/8 + 8/8`,
  transaction regressions `63/63`, aggregate `62/62`, portability `83/83`, zero
  retry; production archive, case set, workflow, timeout và retention semantics giữ
  nguyên. Hosted proof mới chỉ được dispatch sau terminal replay trên clean head.
- Run #114 hosted-confirm P3b14: Windows pass bounded `62/62`, retention policy
  `9/9` và retention archive `8/8`; Linux/macOS pass toàn job. Failure duy nhất là
  outer job timeout `20m` cancel Windows giữa restore shard đang còn dưới independent
  `120s` bound. P3b15 chỉ tăng riêng Windows lên `45m`, giữ Linux/macOS `20m`, mọi
  inner supervisor, case set, retry và production behavior.
- Run #115 vượt trần cũ và chạy Windows `21m48s`, pass bounded `62/62`, nên
  hosted-confirm P3b15. Portability dừng ở `60/83` do đúng restore-admission shard
  exhaust `120s`; bốn scenario đầu đã pass trong khoảng `80.5s`, không có assertion
  failure. P3b16 chỉ tăng shard đó lên `180s`, giữ mười shard khác `120s`, one
  attempt, zero retry, heartbeat/kill-tree, case/result và production restore.
- Run #116 pass Ubuntu/macOS/Windows trên cùng exact head/base/workflow digest; mỗi
  OS đạt `62/62 + 83/83`, release profile, redacted, attempt `1`, zero retry. P3b
  đạt `PASS`; Cumulative Phase Review Gate P3c hiện đến hạn trước release/handoff.
- Mỗi W6 task phải tuân Capacity Gate, bounded watchdog, Final Review, content commit
  và durable handoff; vượt threshold phải `STOP_AND_SPLIT`.

## Exit gate

- Versioned critical-set contract định nghĩa hữu hạn record bắt buộc theo project và
  schema generation.
- Fresh recovery trả mọi critical record, authority và dependency cần thiết hoặc
  fail closed bằng reason code cụ thể.
- Schema cũ migrate qua reviewed transaction mà không âm thầm mất semantic,
  provenance, supersession hoặc unknown field.
- Wrong-project, stale, corrupt, contradictory, missing và dangling record không
  được load như authority.
- Compaction giữ source authority và archive nguyên bản; retention không âm thầm xóa
  mission, decision, active task hoặc handoff.
- Offline export/restore có manifest hash, portable path, project binding, partial
  failure recovery và fail closed khi scanner phát hiện raw conversation,
  chain-of-thought hoặc supported secret signature.
- Clean-clone, multi-generation và partial-loss fixture pass trước release.

## Non-goal

- Không xây Decision Engine, critic ranking hoặc objective function của AOS-16.
- Không xây dependency scheduler, lease hoặc multi-agent orchestration của AOS-17.
- Không xây telemetry learning của AOS-18 hoặc Control Center UI của AOS-20.
- Không thay Project Genesis, Project Binding, roadmap hoặc canonical phase dossier
  bằng Context Memory.
- Không lưu raw conversation, prompt, private chain-of-thought, secret hoặc bulk
  NotebookLM corpus.
- Không khôi phục V8 arbitrary trace/event journal.

## Challenge và risk controls

| Finding | Class | Control bắt buộc |
| --- | --- | --- |
| Critical set không hữu hạn/project-bound | Blocker | Versioned finite registry và completeness gate |
| Shared envelope copy canonical payload | Blocker | Chỉ reference type-specific authority |
| Migration mất semantic/provenance/unknown field | Blocker | Reviewed transaction hoặc fail closed |
| Reference graph nhận missing/cycle/wrong-project/hash drift | Blocker | Validate graph trước khi trả `FRESH` |
| Retention/compaction xóa critical truth | Blocker | No-delete boundary và explicit recovery |
| Hosted/local evidence bị nhập nhằng | Material | Ghi platform/run authority; local không claim hosted |
| Phase/task authority lặp checkpoint | Material | Registry/projection nhỏ; detail ở task/handoff/Git evidence |
| Oversized owner tiếp tục tăng | Material | Capacity ratchet và BR5 extraction boundary |

Không còn blocker đối với design đã verified; implementation/release vẫn phải chứng
minh từng exit gate. Material risk chỉ được defer khi có owner, phase đích và
acceptance rõ trong authoritative task/handoff.

## Current phase dependency

P2a2a đã handoff bền vững tại content `da3349a`, handoff `6bff064`, refresh
`b6473c9`, receipt `handoff-33089512f004989c8ba8ef41`. P2a2b đã đóng tại content
`c347408`, handoff `d138381`, refresh `b6ae6d7`. P2a3a planning đã handoff tại
`0937daf`, refresh `eef415b`; P2a3a1 đã handoff tại `ee74c62`, refresh `ca766c4`;
P2a3a2 scope split đã handoff tại `28950cd`, refresh `1135f4a`. P2a3a2a đã đóng tại
content `456bddd`, handoff `f0aa21e`, refresh `0b725ea`. P2a3a2b đã đóng tại content
`291944c`, handoff `8943c2d`, refresh `33f84f9`. P2a3a3 đã đóng tại content `7b946f3`,
handoff `dbfa14e`, refresh `0e4ea66`; P2a3b inventory trả `STOP_AND_SPLIT` vì tám
implementation path thuộc năm focused shard. Decomposition đã handoff tại `339ac33`,
refresh `de3a2ab`; P2a3b1a receipt contract được claim tại `6776620`.
P2a3b1a đã đóng tại content `87273e9`, handoff `1206b98`, refresh `caf72e7`;
P2a3b1b đóng tại content `7043f9d`, handoff `99e1c66`, refresh `65e82c1`.
P2a3b2 inventory trả `STOP_AND_SPLIT` giữa Core schema admission và apply producer;
split checkpoint đóng tại content `16f8c6b`, handoff `80453ce`, refresh `198997c`;
P2a3b1c đóng tại content `903a4ab`, handoff `53d3617`, refresh `97f2991`; P2a3b2
ordered receipt producer được claim tại `22bba2b` và Final Review `PASS` với exact
19-shard suite, zero retry/remediation; capacity `60/220` source-test, `36/120` docs,
zero data và cardinality `40`. P2a3b2 đóng tại content `58a4d18`, handoff `1d1184f`,
refresh `d7c9a5d`; P2a3b3a acceptance được claim tại `080e0ab` trên riêng
`test_initialize_rollback_contracts.py`. Final Review P2a3b3a `PASS` với exact
22-shard suite, zero retry/remediation; capacity `6/100` source-test, `32/100` docs,
zero data và cardinality `40`. P2a3b3a đóng tại content `8801427`, handoff `874e2d7`,
refresh `34ad3d0`; P2a3b3b end-to-end acceptance được claim tại `d3d1460`. Final
Review P2a3b3b `PASS_AFTER_REMEDIATION` với exact 23-shard suite, zero automatic
retry; owner + regressions + boundary `96/96`, capacity `35/180` source-test,
`38/120` docs, zero data và cardinality `40`; remediation chỉ sửa số liệu docs tạm.
P2a3b3b đóng tại content `689353e`, handoff `c739c7e`, refresh `1be8173`; P2a3c
inventory được claim tại `a8d8494`. Canonical clone proof tách generation-2
refresh/repair compatibility, rollback về migration-required predecessor, canonical
migrate và canonical refresh thành bốn child tuần tự trước P2a4. Final Review
inventory `PASS`; capacity zero source-test/data, `61/160` docs.
P2a3c inventory đóng tại content `32e7d07`, handoff `98d1df3`, refresh `4d012c7`;
P2a3c1 generation-2 refresh/repair compatibility được claim tại `3c331a8`. Final
Review P2a3c1 `PASS_AFTER_REMEDIATION` với exact 24-shard suite, zero automatic
retry; capacity `17/180` source-test, `37/120` docs, zero data và
cardinality `40`.
Remediation chỉ sửa current-status lịch sử còn route finding đã resolve.
P2a3c1 đóng tại content `3f40bb0`, handoff `2f75f3b`, refresh `aa85819`, receipt
`handoff-c706ec379611c0fcc98ba08b`; P2a3c2 predecessor rollback được claim tại
`6a5df88`. Apply health gate chỉ admit exact rollback generation `2→1` về
`MIGRATION_REQUIRED`; receipt-validation semantic enum nhận đúng
`migration-required`, còn generation `0` và operation khác tiếp tục fail closed.
Final Review P2a3c2 `PASS_AFTER_REMEDIATION`: invocation đầu dừng tại stale generated
manifest sau `21` shard pass; exact 24-shard suite sau regeneration đạt behavior +
boundary `102/102`, lifecycle/Core `428/428`, capacity `77/180` source-test,
`47/120` docs, zero data và cardinality `40`.
P2a3c2 đóng tại content `f6dcc36`, handoff `30bc1e3`, refresh `315bfb1`, receipt
`handoff-fd17abb72d923cf1758c89d2`; P2a3c3a planning/freeze được claim tại
`f90dbeb`. Reviewed specimen plan bind generation `1→2`, critical set `7/7`, đúng hai
target và sáu confirmed-apply data path; clean-clone proof `8/8` xác nhận backup,
receipt, expected `1/6` authority và rollback byte-exact. Vì plan bind HEAD và TTL,
apply child phải claim rồi regenerate/review exact plan trước confirm; specimen hiện
tại không được apply và canonical data vẫn nguyên vẹn.
Final Review planning/freeze `PASS`: exact 13-shard suite đạt invocation đầu, proof +
boundary `14/14`, lifecycle/Core `428/428`, zero source-test/data,
`65/120` docs và direct `_tools` cardinality `40`.
Planning đóng tại content `f159a28`, handoff `a417c22`, refresh `6a536b7`, receipt
`handoff-f07e17a78eb7935ab58092ac`. Apply child claim `541197d` tạo fresh plan
`6a45e66abfafe784cfcd4380`, đạt pre-apply `8/8` và được confirm đúng một lần.
Transaction `continuity-tx-5098339bf3bf5e70ddeb447a` cùng backup
`continuity-backup-ee3fdfb20c590c9c72675ad5` materialize đúng sáu data path,
`12871/65536` bytes, zero source-test; doctor đạt complete topology nhưng authority
vẫn expected `1/6`. P2a3c3b còn blocked đến apply checkpoint handoff.
Final Review apply `PASS_AFTER_REMEDIATION`: evidence counter được sửa để expand ba
file trong untracked backup directory; exact 18-shard suite đạt behavior + checkpoint
`55/55`, lifecycle/Core `428/428`, zero source-test,
`57/120` docs và `12871/65536` data bytes.
Apply checkpoint đóng tại content `7c84519`, handoff `974e452`, refresh `da97d58`.
P2a3c3b claim `ec580c8` lộ ordering blocker trước confirm: canonical refresh target
chỉ `4/6` required available khi claim commit làm active task stale. No-active-task
clean-clone control tại `da97d58` đạt `6/6`, nên finding thuộc task freshness
self-reference. P2a3c3b `STOP_AND_SPLIT` thành P2a3c3b0 exact claim-only Git-edge
admission rồi P2a3c3b1 canonical refresh; specimen `3a8b56ee836289cc6557a13a`
không được apply.
Final Review split `PASS_AFTER_REMEDIATION`: evidence helper đầu dừng `7/8` do đọc
working docs/manifest dirty; exact-commit proof đạt `8/8`, suite 12 shard đạt static,
governance/provenance, lifecycle/Core `428/428`, capacity và diff.
P2a3c3b0 claim `92a101b` đã triển khai exact claim-only admission cho ledger v2:
single-parent edge, exact generated tree, new-task-only delta và canonical
manifest/projection đều bắt buộc; doctor tại claim checkpoint trả `FRESH`, còn
ancestor/merge/tamper vẫn fail closed.
Final Review P2a3c3b0 `PASS_AFTER_REMEDIATION`: full doctor pre-commit được thay bằng
exact authority-boundary proof để không trộn historical evidence dirty ngoài scope;
suite 19 shard đạt behavior `64/64`, static/governance/provenance, lifecycle/Core,
capacity và diff. P2a3c3b1 chỉ mở sau handoff/refresh checkpoint này.
P2a3c3b0 đóng tại handoff `90468d6`, refresh `d83b537`. P2a3c3b1 claim `bb64402`
tạo fresh plan `f43eb730547838776f25187e`, đạt pre/post-apply `8/8 + 8/8` và confirm
đúng một lần. Canonical generation giữ `2→2`; transaction/backup mới ghi exact sáu
data path, authority đạt `6/6` required available và chỉ Genesis còn state-aware
missing.
Final Review P2a3c3b1 `PASS_AFTER_REMEDIATION`: live pre-commit proof bị docs/manifest
dirty làm nhiễu và được bind lại bằng applied plan/receipt exact. Suite 20 shard đạt
behavior `55/55`, workspace compile/Pyright `375` file, static/governance/provenance,
lifecycle/Core `429/429`, capacity và diff; zero retry. Handoff đang pending.
P2a3c3b1 đã đóng tại content `bcb4d2f`, handoff `dc661e9`, refresh `58b072e`.
P2a4a claim `10a7169` đang giới hạn thay đổi ở export descriptor/provenance: generation
`2`, catalog revision/bytes và canonical `migration_extensions` hash phải cùng bind
với source Git authority. Focused `10/10` và W5 export regression `32/32` đã pass;
restore admission vẫn thuộc P2a4b và chưa được kéo vào child này.
Final Review P2a4a `PASS`: exact 14-step suite đạt focused `10/10`, generation
contract `8/8`, export regression `32/32`, static/governance/provenance,
lifecycle/Core `430/430`, capacity và diff; zero automatic retry. Handoff đang
pending, P2a4b vẫn blocked.
P2a4a đã đóng tại content `cec1277`, handoff `ad4a1cd`, refresh `4bc7836`.
P2a4b claim `d6beb7e` phát hiện dependency-plan fixture còn descriptor ba field đời
cũ; candidate strict validation làm regression còn `5/10`. Source/test được hoàn
nguyên và parent `STOP_AND_SPLIT` thành P2a4b0 với exact bảy path, gồm fixture owner.
P2a5 vẫn blocked đến P2a4b0 handoff.
Final Review split P2a4b `PASS`: boundary `2/2`, owner regressions `18/18`, generation
proof `18/18`, governance/provenance, lifecycle/Core `430/430`, capacity và diff đều
pass; zero source-test/data, `43/120` docs, zero automatic retry.
P2a4b đã handoff tại `1764669`, refresh `cc5257d`; P2a4b0 claim `49c64af` sửa đúng
fixture owner và giữ dependency-order contract. Restore admission bind generation,
canonical extension-envelope hash và registered contiguous migration path đến
generation đích; focused/owner/restore đạt `10/10 + 10/10 + 8/8 + 23/23`.
Final Review P2a4b0 `PASS`: exact 17-step invocation pass behavior, generation,
static, governance/provenance, lifecycle/Core `431/431`, capacity và diff; capacity
`261/320` source-test, zero data, docs dưới `120`, cardinality `40`, zero retry.
P2a5 tiếp tục blocked đến terminal handoff và final refresh của P2a4b0.
P2a4b0 đã đóng tại content `ff47cce`, handoff `adb5713`, refresh `19ddf9d`. P2a5
claim `d013dbd` activate riêng multi-generation case bằng bốn handed-off proof:
chain `10/10`, atomic apply/rollback `6/6`, export `10/10`, restore `10/10`; W6
selected execution pass `1/1`, case set sáu phần tử không đổi và P2b/P2c còn deferred.
Final Review P2a5 `PASS`: activation, bốn executable W6 gates, static,
governance/provenance, lifecycle/Core `431/431`, capacity và diff đều pass; capacity
`116/160` source-test, `32/120` docs, zero data, cardinality `40`, zero automatic retry. P2b chỉ
được mở sau P2a5 terminal handoff và final refresh.
P2a5 đã đóng tại content `d9dfc82`, handoff `ade26a5`, refresh `947334c`. P2b claim
`573d40d` chứng minh required source loss trả missing/incomplete đúng contract;
repair có/không backup đều không tạo plan, source, owner truth hay raw conversation.
Focused/doctor/repair proof đạt `9/9 + 9/9 + 5/5`; selected W6 đạt `1/1`, proof
`3/3`, registry giữ năm executable và clean-clone deferred.
Final Review P2b `PASS`: partial-loss, năm executable W6 gates, static,
governance/provenance, lifecycle/Core, capacity và diff đều pass với attempt một,
watchdog `120s`, heartbeat `5s`, zero retry; Core `432/432`, capacity `296/320`
source-test, `32/120` docs, zero data, cardinality `40`. P2c chỉ mở sau handoff/refresh.
P2b đã đóng tại content `90cb899`, handoff `12fefca`, refresh `d2521ee`. P2c claim
`1dcce9f` activate case cuối `C26`: exact clean clone bind current Git HEAD, giữ
critical set `7/7`, chứng minh đủ `6/6` required source byte-reachable, năm boot
reference `available`, roadmap just-in-time và Genesis state-aware `missing` duy
nhất; canonical continuity bytes và privacy boundary không đổi. Focused/ledger/
lifecycle đạt `10/10 + 8/8 + 8/8`; direct/selected W6 đạt `1/1`, proof `3/3`.
Final Review P2c `PASS`: clean-clone và năm predecessor gate, static, governance/
provenance, lifecycle/Core `433/433`, capacity `390/420` source-test, `41/120` docs,
zero data, cardinality `40` và diff đều pass với attempt một,
watchdog `120s`, heartbeat `5s`, zero retry. Registry hiện đủ sáu executable case,
zero deferred; P3a chỉ mở sau terminal handoff/refresh P2c.

P2c đã đóng tại content `1e1ebb0`, handoff `3516339`, refresh `dd9d426`. P3a bind
exact repaired source `72d5eab`, manifest/Core `433/433` và source/test inventory
`245` entry. Sau remediation restore owner-contract `a9eac33`/`fa02e73`, aggregate
local đạt Context Memory `55/55`, Continuity Core `40/40`, restore `81/81`,
transaction `94/94`, lifecycle `64/64`, capability lifecycle `97/97`, W5 `83/83`
và sáu W6 gate `20/20` proof. C26 giữ chuẩn năm boot reference bằng terminal fixture
source-identical thay vì nới assertion cho active-task state. Verdict P3a là
`PASS_AFTER_REMEDIATION`, zero hosted claim. P3a đóng tại content `bf86722`, handoff
`a4a85e7`, refresh `7000232`, receipt `handoff-fd74ccfd81473bde23d76d53`. P3b0
inventory được claim tại `1d78c3a`; workflow manual matrix đã pin nhưng chưa có
explicit owner run authority và chưa dispatch. Cumulative Phase Review Gate vẫn
thuộc P3c.
Post-BR5 owner boundary tách execution thành registry/chain admission, ordered-plan
validation, generation-2 target planning và initializer admission. Task state và
exact next action phải đọc từ Context Memory cùng W6 parent registry.

## Final Review BR4c

BR4c chỉ được handoff khi whole-file review chứng minh purpose, authority boundary,
workstream order, dependencies, risks, exit gates và cumulative trigger không đổi;
historical blob/receipt còn reachable; docs/phase/path checks, capacity, lifecycle và
Context Memory sạch. BR4d sở hữu roadmap compaction và không được kéo vào task này.

Kết quả BR4c: **PASS**. Không có blocker/material finding; authority map không tạo
current-status/task ledger thứ hai, phase order và exit gate không đổi. Documentation
và phase-review `6/6`, portable paths `12/12`, invariant/reachability và capacity
admission sạch; source/test growth `0`. Reconciliation chéo vẫn thuộc BR4f.
