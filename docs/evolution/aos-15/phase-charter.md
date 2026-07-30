# AOS-15 — Context Continuity dài hạn

Trạng thái: **W1–W5 và CR-F01–CR-F10 đã checkpoint/handoff; cumulative gate
PASS_AFTER_REMEDIATION; W5 Continuity seal hoàn tất tại `e9c386b`; W6 P0a–P0c2 đã
handoff; P1a bị tách thành P1a1/P1a1r/P1a2; P1a1 đã supersede sau continuation
regression; P1a1r đã handoff; P1a2 inventory trả `STOP_AND_SPLIT` thành
P1a2a/P1a2b/P1a2c/P1a2d; planning index và P1a2a export admission đã handoff;
P1a2b/P1a2c admission đã handoff; P1a2d Windows-path activation đã handoff; P1b
inventory trả `STOP_AND_SPLIT` thành P1b1/P1b2/P1b3/P1b4 trước code; capacity split
và P1b1–P1b4 đã handoff; P1c inventory trả `STOP_AND_SPLIT` thành hai sub-plan;
planning/P1c1–P1c4 đã handoff; P2a capacity split/P2a1/P2a2 planning/P2a2a đã
handoff; P2a2b frozen bởi BR bloat-containment lane tại `b6473c9`**

## Mục đích

Bảo toàn đúng tập critical record của một project qua nhiều agent, máy, thế hệ schema
và khoảng nghỉ dài mà không cần raw conversation. Recovery phải phục hồi đúng
authority, lifecycle, supersession và dependency; state sai project, stale, corrupt,
contradictory hoặc incomplete không được trở thành authority.

## Base và authority

- Base mở phase: `1a2c6181398b302df55a5d9dcd4141dea56dc364`.
- Baseline release: `aos14-v9.1.0-canonical`, content `15858b5`, manifest `5d9389f`.
- Roadmap authority: `docs/roadmap.md`.
- Durable work policy: `docs/work-governance-contract.md`.
- Target constitution:
  `docs/evolution/aos-13/analysis/target-constitution-proposal.md`.
- AOS-14 handoff: `docs/evolution/aos-14/handoff.md`.
- Task ownership machine-readable thuộc
  `.agents/project/context/active-tasks.json`; bảng dưới chỉ là index.

Canonical workspace vẫn chưa có actual Genesis. AOS-15 không được tạo hoặc xác nhận
Genesis thay chủ sở hữu; nó chỉ định nghĩa cách tham chiếu và phục hồi authority khi
record tồn tại hợp lệ.

## Constitution First

- **Primary user:** owner/maintainer phát triển project dài hạn qua nhiều phiên, agent
  và máy.
- **Mission outcome:** agent mới tiếp tục đúng hướng mà owner không phải kể lại lịch
  sử hoặc nhớ vị trí nội bộ.
- **Observable success:** clean recovery trả đủ versioned critical set, migration
  không mất ngữ nghĩa và state sai/corrupt/incomplete fail closed.
- **Existing capability:** Context Memory v1, Project Genesis, Project Binding và
  governance artifact đã giải quyết từng miền nhưng chưa có continuity contract liên
  kết chúng qua schema generation và partial-loss recovery.
- **Removal harm:** bỏ AOS-15 giữ lại khoảng trống giữa “file còn tồn tại” và “agent
  chứng minh đã phục hồi đủ critical truth”.
- **Mission-drift guard:** không lưu mọi chat, không tạo universal event journal,
  không nhập canonical authority vào một memory database thứ hai và không kéo
  Decision Engine/Task Graph/UI từ AOS-16/AOS-17/AOS-20 vào phase này.

Kết luận: **PROCEED_WITH_GATES**.

## Boundary authority

| Concern | Canonical authority | Vai trò của AOS-15 |
| --- | --- | --- |
| Project identity | Project Binding | Tham chiếu và kiểm contamination; không sao chép identity owner |
| Product constitution | Confirmed Project Genesis | Khai báo critical reference và completeness; không copy claim thành memory truth |
| Phase order | `docs/roadmap.md` | Durable reference và migration metadata |
| Current verified state | `docs/context/current-status.md` | Reference có hash/revision; projection nhỏ |
| Phase/challenge/decision | Phase dossier và receipt canonical | Type-specific record/reference; không tạo authority song song |
| Active work | Task ledger | Continuation/rebase lifecycle và dependency integrity; chưa tự động điều phối |
| Handoff | Durable handoff receipt | Index, validate, recover và phát hiện dangling reference |
| Verification | Git/test/runtime evidence | Reference có claim status; không biến report thành runtime proof |
| Research | NotebookLM/external artifact | Cold advisory reference; không vào critical authority mặc định |

## Workstream

| ID | Công việc | Trạng thái |
| --- | --- | --- |
| AOS15-W1 | Inventory contract hiện tại, constitution review và challenge gate | Verified |
| AOS15-W2 | Thiết kế versioned critical set, durable reference envelope và type registry | Verified |
| AOS15-W3 | Lifecycle doctor cho completeness, graph, corruption và dangling reference | Verified |
| AOS15-W4 | Schema migration, continuation/rebase, backup, rollback và repair | Verified |
| AOS15-W5 | Retention, summarize/archive, offline export và restore | Verified, checkpoint/handoff và Continuity seal complete |
| AOS15-W6 | Windows path collision, dependency order, stale-lock recovery, multi-generation, partial-loss và clean-clone release proof | P0a–P0c2/P1a1r/P1a2 planning/P1a2a–P1a2d/P1b planning/P1b1–P1b4/P1c planning/P1c1–P1c4/P2a capacity split/P2a1/P2a2 planning/P2a2a handed off; Windows-path, dependency-order và stale-lock gate PASS; BR0–BR5 chặn P2a2b để contain bloat; three W6 gates deferred |

W1 authority:
[`analysis/durable-context-contract-inventory.md`](analysis/durable-context-contract-inventory.md).

W1 content checkpoint là `f0ee4d8`; durable handoff
`handoff-58afbef55fdc326f5e0ddade` được ghi tại commit `b459fb9`.
W2 authority:
[`analysis/critical-set-reference-envelope-proposal.md`](analysis/critical-set-reference-envelope-proposal.md).
Final review:
[`analysis/w2-final-review.md`](analysis/w2-final-review.md) và
[`analysis/w2-final-review-addendum.md`](analysis/w2-final-review-addendum.md).
W2 content checkpoint: `b085bdb4852c3729e6e426732f51739d261b510d`.

Cumulative review authority:
[`analysis/cumulative-roadmap-code-review.md`](analysis/cumulative-roadmap-code-review.md).
Gate này review release snapshot từ roadmap baseline, source hiện tại, 23 handoff,
provenance/privacy/schema parity và hosted CI. Kết quả lượt đầu là
`REMEDIATION_REQUIRED`; đây là repair checkpoint nền trước W3, không đổi mục đích
hoặc thứ tự W3–W6.

Gate đã có enforcement projection release-owned tại boot contract, runtime kernel,
workflow routing, reviewer workflow và maintenance guard. Normative criteria vẫn
thuộc `docs/work-governance-contract.md`; projection không tạo roadmap hoặc status
authority thứ hai. Focused fixture 6/6 và predicted aggregate 35/35 PASS trên
working-baseline 210 Core entry.

Remediation scope 1 cho CR-F01 đã checkpoint tại content commit `1e4939f` và handoff
commit `273180a`: Context Memory source reference cùng receipt v2 bind exact
reachable Git blob, còn 23 reference lịch sử đã mất được disclosure thay vì sửa
ngược provenance. Focused fixture PASS 32/32, Core 212/212 và aggregate 38/38 tại
checkpoint.

Remediation scope 2 cho CR-F02 đã checkpoint tại content `87611bc` và handoff
`8154279`: verified builder bắt buộc commit
có thật bằng exact HEAD, locator khớp configured remote và release-owned checkout
trùng exact Git snapshot; mọi rejection giữ nguyên manifest. Consumer đồng thời bắt
buộc `created_from_repository_head == source_commit`. Focused adversarial fixture
PASS 10/10 và scope trả `PASS_AFTER_REMEDIATION`.

Remediation scope 3 cho CR-F03 đã checkpoint tại content `850af15d` và handoff
`ae5ebd1`: activation receipt v2 thay raw
evidence bằng HMAC domain-separated, giới hạn input/receipt, strict validator và
read projection chỉ chứa validated hash. Receipt v1 hoặc tampered record bị cô lập,
đếm `privacy_unsafe_records_ignored` và không tự ý xóa local runtime của consumer.
Focused fixture PASS 9/9; Final Review đã remediate malformed Unicode, hash container
sai type, key permission và unbounded read. Working baseline PASS Core 214/214,
aggregate 40/40 và lifecycle `BOUND`.

Remediation scope 4 cho CR-F04 đã được xác minh: Genesis dùng Git-canonical bytes
cho tracked clean evidence nhưng giữ raw transaction bytes cho path chưa commit;
fresh-clone fixture bắt buộc `core.autocrlf=true` và CRLF thật. Context Memory
fixture CR-F01 giờ chỉ claim exact Git blob thay vì working-tree CRLF. Telemetry giữ
mode `0600` được kiểm chứng trên POSIX và bảo vệ khóa current-user bằng DPAPI trên
Windows. Focused local PASS Genesis 7/7, Genesis validator 9/9, Genesis adversarial
52/52, Context Memory 32/32, telemetry privacy 10/10 và capability lifecycle 23/23.
Working head `f8294b9` PASS Core 215/215 và aggregate 41/41. Hosted
[`run #41`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30016001782)
PASS Ubuntu, macOS và Windows; verdict scope là `PASS_AFTER_REMEDIATION`. CR-F05 đã
hosted verified; CR-F06–CR-F08 vẫn giữ W3 bị chặn.

Remediation scope 5 cho CR-F05 đã làm Context Memory doctor fail closed có cấu trúc
khi nested manifest sai type. Repository, sources, source field và budgets được
kiểm shape trước semantic; tier object không hashable không còn lọt vào completeness
set. Corruption matrix focused PASS 33/33, Core 215/215 và aggregate 41/41 trên
working manifest `aos15-cr-f05-context-manifest-fail-closed-working`. Final Review
đã sửa thêm tier-set path và top-level scalar response. Hosted
[`run #44`](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/30059654882)
tại commit `fb10e874af4e491c398926a770bdb7ab1e70914b` PASS Ubuntu, macOS và
Windows trong 3m47s; verdict scope là `PASS_AFTER_REMEDIATION`. CR-F05 chờ durable
checkpoint/handoff tại thời điểm scope verification.

Remediation scope 6 cho CR-F06 đồng bộ active-task ledger runtime với schema và
privacy boundary. Validator hiện khóa exact field set, schema/project envelope,
status enum, giới hạn title/owner/scope/evidence, full Git commit và timestamp có
timezone; payload mang transcript/reasoning marker trả reason code privacy thay vì
được load. Transaction writer áp dụng cùng type/size/privacy gate nên không thể tự
tạo ledger mà doctor sẽ từ chối. Focused matrix gồm corruption lúc đọc và proposal
sai lúc ghi PASS 35/35; Core 215/215 và aggregate 41/41 trên working manifest
`aos15-cr-f06-task-ledger-parity-working`. Final Review đã bổ sung ledger-wide
privacy scan và writer-side gate; verdict scope là `PASS_AFTER_REMEDIATION` cục bộ.
Hosted CI observation thông thường thuộc chủ sở hữu; CR-F06 chờ durable
checkpoint/handoff, còn CR-F07–CR-F08 tiếp tục giữ W3 bị chặn.

Remediation scope 7 cho CR-F07 thay working-tree-only `git diff --check` bằng checker
portable có committed-range semantics. Push dùng `before..HEAD`, pull request dùng
base SHA tới `HEAD`, còn event không có base dùng `diff-tree --root -m`; base sai
shape hoặc không có Git object fail closed. Workflow fetch full history và checker
vẫn khóa cả working/staged diff. Fixture tạo Git repository thật, tái hiện clean
checkout no-op, defect ở HEAD, defect nằm sau clean tip và clean repaired range;
focused PASS 5/5. Final Review bổ sung merge-parent fallback. Working baseline
`aos15-cr-f07-committed-whitespace-working` PASS Core 217/217 và aggregate 42/42;
verdict scope là `PASS_AFTER_REMEDIATION` cục bộ. Hosted CI observation thông thường
thuộc chủ sở hữu; CR-F07 chờ durable checkpoint/handoff, còn CR-F08 tiếp tục giữ W3
bị chặn.

Remediation scope 8 cho CR-F08 đã checkpoint tại content `c4b8790` và handoff
`75753e3`. Failed child diagnostic được decode, redaction trước bounded tail, giới
hạn 2.000 ký tự/20 failure và chỉ project field an toàn. Focused fixture PASS 7/7,
Core 217/217 và aggregate 42/42.

Cumulative rerun trên base `5f44fd4` phát hiện rồi remediate thêm hai material
finding. CR-F09 buộc validator và list handoff dùng cùng exact schema/project/privacy
trust boundary; Context Memory fixture PASS 39/39 và live repository có 35/35
receipt hợp lệ, với 23 legacy evidence reference tiếp tục được disclosure. CR-F10
gia cố redactor cho sensitive key có namespace prefix như `OPENAI_API_KEY`,
`GITHUB_TOKEN` và `AWS_SECRET_ACCESS_KEY`; focused diagnostic fixture PASS 15/15.
Integrated Core 217/217 và aggregate 42/42 trên working manifest
`aos15-cumulative-security-remediation-working`.

Cumulative verdict là `PASS_AFTER_REMEDIATION` với 0 blocker/material finding còn
mở. CR-F09/CR-F10 và verdict đã checkpoint tại content `0b825ce`, handoff
`eec3a21`; W3 chuyển sang `Ready` nhưng chưa được claim hoặc triển khai. Working
manifest không phải verified release; agent không poll hosted CI và integration
timeout giữ tối thiểu 120 giây.

## Exit gate

- Versioned critical-set contract định nghĩa hữu hạn record bắt buộc theo project và
  schema generation.
- Fresh recovery trả về mọi critical record, authority và dependency cần thiết hoặc
  fail closed bằng reason code cụ thể.
- Schema cũ migrate qua reviewed transaction mà không âm thầm mất semantic,
  provenance, supersession hoặc unknown field.
- Wrong-project, stale, corrupt, contradictory, missing và dangling record không
  được load như authority.
- Compaction giữ source authority và archive nguyên bản; retention không âm thầm xóa
  mission, decision, active task hoặc handoff.
- Offline export/restore có manifest hash, portable path, project binding, partial
  failure recovery và fail closed khi scanner contract phát hiện raw
  conversation/chain-of-thought hoặc secret signature được hỗ trợ.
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

## Challenge gate

Blocker trước W2 implementation:

1. Critical set phải hữu hạn, versioned và project-bound; không dùng khẩu hiệu “100%
   memory”.
2. Shared envelope chỉ tham chiếu type-specific authority; không copy toàn bộ
   Genesis, roadmap, decision hoặc handoff vào một store cạnh tranh.
3. Migration phải giữ unknown field, provenance và supersession hoặc fail closed;
   không được nâng schema version chỉ vì JSON parse thành công.
4. Reference graph phải phát hiện missing, dangling, cycle, wrong-project và
   content-hash drift trước khi trả `FRESH`.
5. Export/restore và compaction phải có no-delete boundary cho critical record cùng
   explicit recovery.

Material risk và alternative đầy đủ nằm trong W1 inventory. Không có blocker còn mở
đối với **thiết kế W2**; chưa đủ evidence để bắt đầu runtime implementation.

## Kết quả W2 và hành động kế tiếp

W2 chọn một application-owned `project/context/continuity.json` chứa critical set và
reference envelope, cùng Core type registry/recovery profile. Catalog không chứa
payload; authority luôn do Binding, Genesis, Context Memory, governance hoặc
type-specific validator hiện có derive. Lifecycle tách topology completeness khỏi
authority readiness để `state-aware` Genesis có thể disclosure `missing` mà không tạo
truth hoặc hạ Core/Adapter.

Compatibility matrix giữ Context Memory/Genesis v1 nguyên byte khi adopt overlay;
unknown generation được preserve và fail closed. Adversarial matrix có 29 case cho
contamination, path/hash/schema drift, graph/supersession, missing state, payload/
secret rejection, registry/profile drift, role/extension collision, semantic
migration, recovery và clean clone.

Final Review Gate của W2 đã trả `PASS_AFTER_REMEDIATION`; blocker/material finding
trong scope đã được sửa và verification sạch nằm tại
[`analysis/w2-final-review.md`](analysis/w2-final-review.md), với lượt rà soát bổ sung
tại [`analysis/w2-final-review-addendum.md`](analysis/w2-final-review-addendum.md).
W2 đã checkpoint tại `b085bdb`. Cumulative review sau W2 giữ nguyên verdict design
nhưng phát hiện blocker nền về durable handoff evidence, release provenance,
telemetry privacy và Windows fresh-clone, cùng bốn material finding về fail-closed,
schema parity và CI assurance. W3 chưa được mở.

CR-F01–CR-F08 đã trả `PASS_AFTER_REMEDIATION` rồi checkpoint/handoff riêng.
Cumulative rerun theo
[`analysis/cumulative-roadmap-code-review.md`](analysis/cumulative-roadmap-code-review.md)
đã remediate CR-F09/CR-F10 và trả `PASS_AFTER_REMEDIATION`. Content `0b825ce` cùng
handoff `eec3a21` đã đóng gate. W3 sau đó được claim tại base `73f63b9` và implement
schema/registry/profile cùng read-only continuity doctor. Final Review W3 đã
remediate bốn material finding rồi trả `PASS_AFTER_REMEDIATION`; focused fixture
PASS `36/36`, Context Memory `39/39`, Core `223/223` và aggregate `43/43`.
Verification nằm tại
[`evidence/aos15-w3-continuity-doctor-verification.json`](evidence/aos15-w3-continuity-doctor-verification.json)
và review tại
[`analysis/w3-final-review.md`](analysis/w3-final-review.md). W3 đã checkpoint tại
content `8cb40e4` và đóng bằng receipt
`handoff-7359d25602e5aa0599449819`. Write migration, task continuation/rebase,
backup/rollback và repair thuộc W4; retention cùng export/restore tiếp tục thuộc W5.
W4 đã implement và Final Review trả `PASS_AFTER_REMEDIATION`. Transaction fixture
PASS `16/16`, Continuity regression `36/36`, Context Memory `43/43`, Core working
manifest `228/228` và aggregate `44/44`. Application catalog được materialize bằng
receipt `continuity-tx-88f803695e92cfc847a35a49`; dirty pre-checkpoint source làm
authority tạm `unavailable` dù topology `complete`, không phải verified-release
claim. Review nằm tại
[`analysis/w4-final-review.md`](analysis/w4-final-review.md), evidence tại
[`evidence/aos15-w4-continuity-transactions-verification.json`](evidence/aos15-w4-continuity-transactions-verification.json).
W4 content checkpoint là `551e6e8`; durable handoff
`handoff-b2d23e2ee8d15b230c1297b7` đã đóng task. Continuity revision 3 được seal
bằng transaction `continuity-tx-78ac761fa13a39d3c07b8f63` tại checkpoint
`13fe73d`: topology `complete`, 6/6 required reference `available`, còn Genesis
state-aware `missing` có chủ đích.

W5 ban đầu được claim bằng task `aos15-w5-retention-portability` tại base `13fe73d`.
Task này cùng `aos15-w5-review-remediation` đã được chuyển `cancelled` khi owner mở
rescue; source chưa bị xóa hoặc reset. Thiết kế và acceptance contract nằm tại
[`analysis/w5-retention-portability-design.md`](analysis/w5-retention-portability-design.md).
Final Review nằm tại [`analysis/w5-final-review.md`](analysis/w5-final-review.md),
với verification authority tại
[`evidence/aos15-w5-retention-portability-verification.json`](evidence/aos15-w5-retention-portability-verification.json).
Rescue decision và decomposition authority:
[`decisions/w5-rescue-strategy.md`](decisions/w5-rescue-strategy.md) và
[`analysis/w5-rescue-plan.md`](analysis/w5-rescue-plan.md).
Implementation phải harden Context Memory compaction trước khi reuse, giữ no-delete
critical boundary, dùng provider-driven transitive export closure và restore
plan/apply có backup/rollback. W6 vẫn sở hữu clean-clone, multi-generation và
partial-loss release proof.

Historical pre-rescue snapshot từng đạt focused executable `185/185`, nhưng tại lúc
mở rescue engine/test không còn khớp evidence hash và lifecycle là `DEGRADED`. R1
inventory đã trả
`SALVAGE_SELECTIVE`. R2 `aos15-w5-r2-test-harness` đã complete với
`PASS_AFTER_REMEDIATION`: 5 shard có import tường minh, exact parity `83/83`, static
gate sạch và dual timeout probe bounded. Review/evidence nằm tại
[`analysis/w5-r2-test-harness-review.md`](analysis/w5-r2-test-harness-review.md) và
[`evidence/aos15-w5-r2-test-harness-verification.json`](evidence/aos15-w5-r2-test-harness-verification.json).
R3a sau đó tách foundation 1.268 dòng khỏi facade, chuyển 28 method bounded
IO/path/Git sang dependency một chiều và giữ aggregate exact parity `83/83`; Final
Review trả `PASS_AFTER_REMEDIATION`. Review/evidence:
[`analysis/w5-r3a-portability-foundation-review.md`](analysis/w5-r3a-portability-foundation-review.md)
và
[`evidence/aos15-w5-r3a-portability-foundation-verification.json`](evidence/aos15-w5-r3a-portability-foundation-verification.json).
R3b tiếp tục tách retention/archive mixin 1.020 dòng, giảm facade còn 4.313 dòng,
giữ no-delete/holds/provenance và aggregate exact parity `83/83`; Final Review trả
`PASS_AFTER_REMEDIATION`. Review/evidence:
[`analysis/w5-r3b-retention-archive-review.md`](analysis/w5-r3b-retention-archive-review.md)
và
[`evidence/aos15-w5-r3b-retention-archive-verification.json`](evidence/aos15-w5-r3b-retention-archive-verification.json).
R3c đã tách export mixin 1.493 dòng, giảm facade còn 2.926 dòng, giữ bundle
byte/hash/project binding, `external-unverified` semantic và aggregate exact parity
`83/83`; Final Review trả `PASS_AFTER_REMEDIATION`. Review/evidence:
[`analysis/w5-r3c-export-review.md`](analysis/w5-r3c-export-review.md) và
[`evidence/aos15-w5-r3c-export-verification.json`](evidence/aos15-w5-r3c-export-verification.json).
R3d đã tách restore mixin 1.604 dòng, giảm facade còn 1.423 dòng, giữ
backup-before-write, rollback byte-exact, false-receipt cleanup và aggregate exact
parity `83/83`; Final Review trả `PASS_AFTER_REMEDIATION`. Review/evidence:
[`analysis/w5-r3d-restore-review.md`](analysis/w5-r3d-restore-review.md) và
[`evidence/aos15-w5-r3d-restore-verification.json`](evidence/aos15-w5-r3d-restore-verification.json).
R4 integration/remediation đã pass Context Memory `55/55`, W3 `36/36`, W4 `16/16`,
W5 exact parity `83/83` và đóng source freeze 32 path. Review/evidence:
[`analysis/w5-r4-integration-remediation-review.md`](analysis/w5-r4-integration-remediation-review.md)
và
[`evidence/aos15-w5-r4-integration-remediation-verification.json`](evidence/aos15-w5-r4-integration-remediation-verification.json).
R5 closeout attempt đã bị cancel sau khi post-manifest full-source static gate tìm
thấy import hygiene debt ngoài focused scope cũ; manifest attempt không phải
completion proof. R4b static convergence đã complete với `PASS_AFTER_REMEDIATION`:
Ruff contract sạch trên 17 frozen Python path, Pyright sạch trên 7 harness và 3
remediation path, Context Memory `55/55`, W3 `36/36`, W5 `83/83`. Source freeze mới
bind 32 path bằng digest
`bab298b31516f6ecaf920f742db19a79b8965ce98943fad8bc2ba958637153a5`.
Review:
[`analysis/w5-r4b-static-convergence-review.md`](analysis/w5-r4b-static-convergence-review.md).
R5b đã hoàn tất exact 63-path content-closeout/handoff scope sau pre-apply correction.
Final Review trả `PASS_AFTER_REMEDIATION`: replacement manifest 250/250, Context
Memory `FRESH`, aggregate `45/45`, source freeze replay đúng exact digest. Content
checkpoint là `e2c53a2`; durable handoff
`handoff-6bbc34c31e47dc7c5c414d34` được ghi tại commit `52d1d0e`. Task
`aos15-w5-post-checkpoint-seal` đã handoff bằng receipt
`handoff-90dac2de4a44eb3255e373a5`; Continuity refresh cuối được commit tại `e9c386b`
bằng transaction `continuity-tx-9f8da7710427d9eb42e65569`. Catalog revision 4 có
topology `complete`, 6/6 required reference `available`, Genesis state-aware
`missing` đúng boundary và rollback đã verified.
Review/evidence:
[`analysis/w5-r5b-closeout-review.md`](analysis/w5-r5b-closeout-review.md) và
[`evidence/aos15-w5-r5b-closeout-verification.json`](evidence/aos15-w5-r5b-closeout-verification.json).
Sáu gate vẫn thuộc W6: Windows path collision, dependency-ordered restore,
stale-lock recovery, clean-clone, multi-generation và partial-loss release proof.
W6 đã mở **planning/control plane** bằng decision
[`AOS15-D-W6-BOUNDED-001`](decisions/w6-bounded-execution-strategy.md) và parent
index
[`analysis/w6-opening-and-decomposition-plan.md`](analysis/w6-opening-and-decomposition-plan.md).
P0a không sở hữu production/test source; implementation chỉ được claim sau P0b
capacity enforcement và P0c bounded harness. Mỗi gate có task, Final Review,
checkpoint và handoff riêng; vượt Capacity Gate phải `STOP_AND_SPLIT`.
P0a đã checkpoint content tại `6bada65`, handoff tại `e27fb87` bằng receipt
`handoff-f6cb726d0b03135331e38769`. P0b checkpoint tại `f72641d`, handoff tại
`398e6f9` bằng receipt `handoff-68a7d58ac8c842b71b3429fe`. P0c inventory vượt
12-path ceiling nên đã `STOP_AND_SPLIT`: P0c1 chỉ extract shared supervisor, P0c2 mới
được tạo six-shard registry sau handoff. Chưa task nào sở hữu sáu behavior gate.
P1a2b archive admission đã content/handoff/refresh tại
`0e250ce`/`8ee9259`/`97d3ec6`. P1a2c restore-artifact admission giữ 213 dòng
source/test churn, PASS focused `10/10` và W5 restore regression `23/23`;
content/handoff/refresh tại `778b692`/`c30cc55`/`9f7be7e`. P1a2d giữ 215 dòng test
churn, selector Windows-path PASS `1/1`; mixed aggregate giữ đúng một pass và năm
deferred case; content/handoff/refresh tại `44bfb2d`/`3d821f0`/`66b9349`, receipt
`handoff-d908ed52f1e4f6afe64bb9e2`.

Read-only P1b inventory trên base `66b9349` đo restore owner `1.631` dòng,
continuity doctor `1.364` dòng và W5 restore shard `719` dòng, đồng thời xác định
dependency truth nằm trong staged catalog trong khi `targets`/backup/receipt hiện
giữ canonical path order. P1b nguyên khối vì vậy trả `STOP_AND_SPLIT` trước mọi
source/schema/test mutation. P1b chỉ còn là parent index cho P1b1 pure graph
primitive, P1b2 restore-plan order contract, P1b3 ordered apply/receipt/rollback và
P1b4 shard activation. Mỗi node có tối đa 6–7 non-generated path, ceiling
`300–380` dòng, tối đa `10` focused case hoặc `20` integration assertion, watchdog
`120s`/heartbeat `5s`/process-tree kill/zero retry, Final Review, commit và handoff
riêng. P1c bị chặn đến khi P1b4 handoff.

P1b planning Final Review PASS với đúng bốn durable doc path, `0` source/test/schema
churn và `0` executable case; documentation/phase-review `6/6`, working manifest
`263/263`, lifecycle/Adapter `BOUND`. Planning task đã content/handoff/refresh tại
`471216b`/`f74474d`/`90e21fa`, receipt
`handoff-280cec118675567251b3cfd1`.

P1b1 giữ đúng primitive + focused proof, tổng `319/320` dòng, không filesystem
IO và không sửa restore plan/apply/schema/W6 registry. Focused proof PASS `10/10`;
`py_compile`, Ruff check/format và Pyright exact-file đều PASS dưới watchdog
`120s`, heartbeat `5s`, process-tree kill và zero retry. Dependency-order behavior
gate vẫn deferred. Working manifest `265/265`, documentation/phase-review `6/6`,
lifecycle/Adapter `BOUND`, `git diff --check` sạch; Final Review toàn diff **PASS**.
P1b1 đã content/handoff/refresh tại `f17f484`/`82117fb`/`46703d2`, receipt
`handoff-004a5ef6561428a0d22cb3e4`.

P1b2 bind `target_execution_order` riêng vào restore plan từ staged catalog đã
hash-bind và giữ `targets` cùng inventory digest theo canonical path. Focused proof
PASS `10/10`; malformed/unbound catalog, dangling/cycle/ambiguous graph và
forged/missing order đều fail closed trước write. Actual source/test/schema churn
đúng `380/380` dòng; compile, test-file Ruff check/format, Pyright và schema JSON
đều PASS dưới watchdog. Apply/W6 registry chưa đổi và dependency-order gate vẫn
deferred. Working manifest `266/266`, documentation/phase-review `6/6`, Core PASS,
Adapter `BOUND` và diff check sạch; Final Review toàn diff **PASS**. Tại checkpoint
đó P1b3 còn chờ content commit, continuation và handoff riêng của P1b2.

P1b2 đã content/handoff/refresh tại `76f3372`/`b11d983`/`9d0c391`, receipt
`handoff-075c8297164c8ba80c3bb679`. P1b3 hiện apply theo validated order, giữ backup
và receipt target inventory path-sorted, bind receipt order riêng và rollback reverse
execution order. Actual churn `268/380` dòng; focused PASS `8/8`, W5 restore
regression PASS `23/23`, compile/Ruff/format/Pyright/schema PASS. Forged order bị
chặn trước backup/write, malformed order fail closed và injected mid-order failure
rollback byte-for-byte. Working manifest và Core PASS `267/267`;
documentation-governance/phase-review PASS `6/6`; Adapter `BOUND`, diff check sạch;
Final Review toàn diff **PASS**. W6 registry chưa đổi; tại checkpoint đó P1b4 còn
chờ content commit, continuation và handoff P1b3.

P1b3 đã content/handoff/refresh tại `37169d0`/`1696542`/`6794ec7`, receipt
`handoff-a5027f2a02a2604855baf4dd`. P1b4 chỉ sửa hai test-owner file, conservative
churn `137/300`, replay primitive `10/10`, plan `10/10` và apply `8/8`. Selector
dependency-order PASS `1/1`; mixed aggregate expected exit `2` báo đúng `2 passed /
4 deferred`, một attempt, zero retry, closed streams và không timeout. Compile,
Ruff check/format và Pyright PASS; working manifest/Core `267/267`,
documentation/phase-review `6/6`, Adapter `BOUND`, diff check sạch; Final Review
toàn diff **PASS**. Dependency-order behavior gate được tính PASS; P1c còn chờ
content commit, continuation và handoff P1b4.

P1b4 đã content/handoff/refresh tại `81d2103`/`db4f624`/`d6040c3`, receipt
`handoff-014eaaad9d8d5fd463291993`. Read-only P1c inventory trên base `d6040c3` đo
`10.732` dòng owner/regression trực tiếp quanh Context Memory, Continuity và
portability, nên trả `STOP_AND_SPLIT` trước code. P1c chỉ còn là parent index cho
hai sub-plan: P1c-L gồm `P1c1` kernel-backed lock primitive, `P1c2a` Context Memory
adoption, `P1c2b` Continuity adoption; P1c-P gồm `P1c3` portability three-domain
coordination và `P1c4` stale-lock shard activation. Mỗi node có tối đa 6–7
non-generated path, ceiling `260–340` dòng, tối đa `10` focused case hoặc `20`
integration assertion, watchdog `120s`/heartbeat `5s`/process-tree kill/zero retry,
Final Review, commit và handoff riêng. TTL/PID-only takeover bị cấm; kernel advisory
lock là liveness authority, legacy empty lock không có evidence phải fail closed.
Planning checkpoint có `0` source/test/schema churn và P1c1 bị chặn đến durable
handoff planning. Claim đầu thiếu working manifest đã dừng trước durable-doc commit
và handoff tại `0dfc449`; corrected claim `aos15-w6-p1c-capacity-split-r1` mở trên
base `b558a7d` với exact manifest/generated scope.

P1c planning đã content/handoff/refresh tại `a0e872e`/`3756cfd`/`d4dc025`, receipt
`handoff-ada524619129329a5aee6bbc`. P1c1 trên base `d4dc025` chỉ thêm shared
kernel-backed primitive và focused shard, giữ đúng 2 code/test owner + 4 durable
doc, conservative churn `318/320`. Stable lock file không bị unlink; `flock`/`msvcrt`
là liveness authority, metadata tối đa `1.024` byte chỉ diagnostic, live owner không
thể bị cướp, crash cho phép reacquire, legacy empty/corrupt lock fail closed. Focused
shard PASS `10/10`; compile/Ruff/Pyright PASS. Registry vẫn `6/2/4`, selector
`stale-lock` expected exit `2` với `W6_CASE_DEFERRED`, zero retry và không timeout.
Working manifest/Core `269/269`, documentation/phase-review `6/6`, Adapter `BOUND`;
Final Review PASS. P1c1 đã content/handoff/refresh tại
`65aa806`/`7a1d7e4`/`9667ff4`, receipt
`handoff-f616322327fb46f33f234b13`.

P1c2a trên base `9667ff4` chỉ migrate Context Memory acquire/release và thêm focused
shard mới, không sửa acceptance monolith, Continuity hoặc portability. Shared
primitive giữ stable file; live owner trả cả compatibility reason
`TRANSACTION_BUSY` và kernel evidence `TRANSACTION_LOCK_BUSY`; empty/corrupt legacy
lock fail closed trước write/receipt. Scope giữ 2 code/test owner + 4 durable doc,
churn `199/260`, focused `6/6`, Context Memory `55/55`, compile/Ruff lint/Pyright
PASS và shard mới PASS format check. Whole-file formatter drift của monolith là
baseline pre-existing nên auto-format ngoài capacity đã bị khôi phục. Supplemental
task-scope `7/8` do fixture tham chiếu task P1a1r đã handed-off tại `HEAD`, được ghi
nhận out-of-scope. Registry vẫn `6/2/4`, stale selector expected deferred; working
manifest/Core `270/270`, docs/phase `6/6`, Adapter `BOUND`, Final Review PASS. P1c2b
chỉ mở sau content commit/continuation/handoff P1c2a. P1c2a đã
content/handoff/refresh tại `09df4e2`/`0ad9b44`/`ced55fb`, receipt
`handoff-a80baac58276abca14c21a04`.

P1c2b trên base `ced55fb` chỉ migrate Continuity acquire/release sang shared
primitive và thêm focused shard riêng, không sửa regression owner hoặc portability.
Owner `continuity-apply` giữ stable `apply.lock`; live owner trả
`CONTINUITY_TRANSACTION_BUSY` cùng `TRANSACTION_LOCK_BUSY`, legacy empty/corrupt
fail closed trước write/receipt. Rollback giữ verified backup evidence, xóa false
catalog/projection/receipt và nhả kernel lock. Scope giữ 2 code/test owner + 4 durable
doc, churn `204/260`. Focused ban đầu `5/6` do assertion test hiểu sai backup
retention; production không đổi, remediation test PASS `6/6`. Continuity regression
baseline/post-change `16/16`; compile/Ruff import lint/Pyright và shard Ruff
check/format PASS, còn production `F401`/`BLE001` là debt có sẵn không hấp thụ.
Registry vẫn `6/2/4`, stale selector expected deferred; working manifest/Core
`271/271`, docs/phase `6/6`, Adapter `BOUND`, Final Review PASS. P1c3 chờ content
commit/continuation/handoff P1c2b. P1c2b đã content/handoff/refresh tại
`a9ab638`/`44d1aea`/`5922e12`, receipt
`handoff-352283139e2695d34888e9da`.

P1c3 trên base `5922e12` bind portability coordinator vào ba stable kernel lock theo
fixed order portability → Context Memory → Continuity, release reverse order và
preflight cả ba owned parent trước lock write. Stable file/owner evidence được giữ;
live owner trả `PORTABILITY_TRANSACTION_BUSY`, legacy empty/corrupt trả
`TRANSACTION_LOCK_LEGACY_UNVERIFIED`, path/link/runtime unsafe giữ
`PORTABILITY_RUNTIME_UNSAFE`. Process crash nhả cả ba kernel ownership mà không tạo
receipt giả. Scope giữ 2 code/test owner + 4 durable doc, conservative churn
`304/340`; focused PASS `7/7`. Path-security ban đầu `8/9` do downstream symlink chỉ
được phát hiện sau portability lock write; production được siết bằng three-parent
preflight, không nới test, lượt remediation PASS `9/9`. Export PASS `32/32`,
retention/archive PASS `17/17`; compile/Ruff import lint/Pyright và shard Ruff
check/format PASS. Registry giữ `6/2/4`, stale selector expected deferred; working
manifest/Core `272/272`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, Final Review
**PASS_AFTER_REMEDIATION**. P1c4 chờ content commit/continuation/handoff P1c3.

P1c3 đã content/handoff/refresh tại `167f5fa`/`8293ed6`/`712b311`, receipt
`handoff-ae3e82d44d07d7228d531666`. P1c4 trên base `712b311` chỉ sửa W6 registry
driver và stale-lock shard, không sửa production. Conservative test churn `147/300`;
bốn proof đã handoff replay PASS `10/10 + 6/6 + 6/6 + 7/7`, selector stale-lock
PASS `1/1`. Registry chuyển đúng một gate thành executable và hiện giữ
`6 registered / 3 executable / 3 deferred`; mixed aggregate expected exit `2` báo
đúng `3 passed / 3 deferred`, zero retry và không timeout. Compile, Ruff
check/format và Pyright exact-file PASS; ba deferred shard còn lại giữ nguyên byte
hash. Working manifest/Core `272/272`, documentation/phase-review `6/6`,
lifecycle/Adapter `BOUND`, diff check sạch; Final Review **PASS**. P1c4 đã
content/handoff/refresh tại `320e47b`/`9f562ee`/`cf7cbce`, receipt
`handoff-9c82e04e243a13453fccddff`; không hosted Actions nào được chạy hoặc claim.

P2a inventory trên base `cf7cbce` đo direct owner/regression surface `14` path và
`9.631` dòng, vượt cả ceiling `12` path và `500` diff line nên trả
**STOP_AND_SPLIT** trước source/test/schema mutation. Contract hiện tại chỉ có
migration `0→1`, current catalog generation `1`, export pin generation `1` và
receipt chỉ giữ một migration ID; do đó two-hop acceptance cần explicit generation
`2`, không được fake hop hoặc nới test. Parent P2a không executable và chia thành
bốn sub-plan bounded: `P2a-G` (`P2a1→P2a2`) cho pure chain + generation-2 contract;
`P2a-T` (`P2a3a→P2a3b→P2a3c`) cho planning, atomic apply/rollback và canonical
materialization; `P2a-P` (`P2a4a→P2a4b`) cho export/restore; `P2a-I` (`P2a5`) chỉ
activate multi-generation shard. Mỗi node tối đa `8` non-generated path, churn
`300–380`, focused case tối đa `10` hoặc integration assertion tối đa `20`, watchdog
`120s`/heartbeat `5s`/kill-tree/zero-retry, Final Review và handoff riêng. Bounded
unknown extension phải non-authoritative, qua byte-budget và recursive
secret/forbidden-payload guard; unsupported future generation giữ source bytes và
fail closed. Planning checkpoint hiện có `0` source/test/schema churn; P2a1 bị chặn
đến planning content/continuation/handoff/refresh. Planning diff giữ đúng `8` path đã
claim; diff/JSON PASS, working manifest/Core `272/272`, docs/phase `6/6`,
lifecycle/Adapter `BOUND`, mọi gate một attempt, zero timeout/retry; Final Review
**PASS**. Planning đã content/handoff/refresh tại
`5eb6c46`/`7c46830`/`2ef68cc`, receipt
`handoff-c9b9fd61c604d7c239b1b9bc`.

P2a1 trên base `2ef68cc` chỉ thêm pure migration-chain resolver và focused shard
riêng; registry/schema/transaction/export/restore/deferred shard không đổi. Resolver
khóa unique stable path, registry-wide cycle/non-monotonic validation, missing và
ambiguous fail-closed cùng hard cap `8` hop; chưa claim generation-2 support hoặc
production binding. Source/test churn `276/300`, focused PASS `10/10`, compile/Ruff
check+format/Pyright exact-file PASS sau remediation executable bit + format cơ học.
Final Review thay path enumeration có nguy cơ tổ hợp bằng bounded dynamic counting;
clean rerun vẫn PASS. Whole diff đúng `10` claimed path/`6` non-generated path;
working manifest/Core `274/274`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, ba
deferred shard giữ nguyên hash. Final Review **PASS_AFTER_REMEDIATION**. P2a1 đã
content/handoff/refresh tại `bae458d`/`2c388a0`/`d6f8088`, receipt
`handoff-ce7df590c599a6d0209f2ce9`; mọi command dùng watchdog và zero retry.

P2a2 inventory trên clean base `d6f8088` đo tối thiểu `9` non-generated path:
schema, doctor, template, legacy doctor regression, focused shard mới và bốn durable
authority doc. Scope vượt ceiling riêng `8` path và trộn contract ownership với
runtime admission, nên trả **STOP_AND_SPLIT** trước mọi product mutation. Parent
P2a2 không executable; `P2a2a` chỉ sở hữu generation-2 schema, bounded
non-authoritative `migration_extensions` envelope, project template và focused
schema shard (`7` path, churn tối đa `320`, tối đa `8` case). `P2a2b` chỉ sở hữu
doctor admission, legacy doctor fixture và focused admission shard (`7` path, churn
tối đa `380`, tối đa `10` case): generation `1` migration-required/không có
authority, generation `2` current, future generation unsupported và giữ exact source
hash; secret/forbidden-payload/byte-budget guard giữ fail closed. Transaction,
portability, canonical catalog và deferred W6 shard bị freeze đến node phụ thuộc.
Mỗi node có watchdog `120s`/heartbeat `5s`/kill-tree/zero-retry, Final Review,
commit/handoff riêng. Planning task hiện tại chỉ sửa bốn authority doc cùng generated
Context Memory/manifest, source/test/schema/template churn `0`. Planning diff đúng
`8` claimed path/`4` non-generated path; diff/JSON/path gate PASS, working
manifest/Core `274/274`, docs/phase `6/6`, lifecycle/Adapter `BOUND`, mọi command một
attempt và zero timeout/retry; Final Review **PASS**, đang chờ
content/continuation/handoff trước P2a2a. Planning đã
content/handoff/refresh tại `d9526ce`/`c899bef`/`d3bfff0`, receipt
`handoff-b4ebb42a5fd7d4de3a3fc032`.

P2a2a trên base `d3bfff0` chỉ sửa catalog schema, project template và focused
generation-contract shard cùng bốn authority doc; doctor/legacy regression/
transaction/portability/canonical catalog/deferred shard không đổi. Generation `2`
explicit; optional `migration_extensions` tối đa `8` envelope, mỗi envelope strict,
mang SHA-256 evidence, tối đa `32` field và chỉ nhận scalar hoặc shallow scalar collection có
bound. Template dùng generation `2` với envelope rỗng. Contract/test churn
`181/320`, focused PASS `8/8`, official Draft 2020-12 schema + instance gate PASS,
legacy Continuity PASS `36/36`, compile/Pyright PASS. Ruff import-order lần đầu fail,
đã remediation cơ học và clean check/format PASS; verification
**PASS_AFTER_REMEDIATION**. Final Review sửa overclaim “self-hashed” thành
SHA-256 evidence field và nhãn planning task lịch sử. Whole diff đúng `11` claimed
path/`7` non-generated path; focused `8/8`, schema gate, legacy `36/36`, static,
docs/phase `6/6`, Core `275/275`, lifecycle/Adapter `BOUND` đều clean; ba deferred
hash giữ nguyên. Final Review **PASS_AFTER_REMEDIATION**. P2a2a đã
content/handoff/refresh tại `da3349a`/`6bff064`/`b6473c9`, receipt
`handoff-33089512f004989c8ba8ef41`; mọi command có watchdog và zero retry.

W6 được ngắt có chủ đích tại refresh này; P2a2b chưa được claim. BR0–BR5
containment/remediation authority và exact resume contract nằm tại
[`analysis/w6-bloat-containment-plan.md`](analysis/w6-bloat-containment-plan.md).

GitHub-hosted Actions tạm unavailable từ 2026-07-29 đến hết 2026-07-31 do tài khoản
đã dùng hết monthly minutes và dự kiến reset ngày 2026-08-01. Không kích hoạt run
hosted trong cửa sổ này, không claim hosted CI từ local proof và không coi failure
chỉ do exhausted minutes là product finding; failure tái lập cục bộ vẫn chặn task.

Trigger cumulative kế tiếp: sau AOS-15 release/handoff và trước khi mở AOS-16. Agent
phải tự thực hiện theo work governance contract, không chờ chủ sở hữu nhắc lại.
