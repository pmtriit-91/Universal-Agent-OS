# AOS-17 — Điều phối đa agent

Trạng thái: **AOS-17 ACCEPTED — LOCAL-VERIFIED BASELINE**

Opening base: `245693a8885f6179dedc6f72e5b79bc8cfae10fb`

## Semantic outcome projection

Ba field dưới đây chiếu intended purpose canonical từ roadmap vào boundary và trạng
thái hiện hành của AOS-17. Chúng không phải authority độc lập, không mở successor và
không thay acceptance/evidence source.

### PHASE ESSENCE

Nhiều lượt công việc của agent, với phạm vi và quyền hạn rõ ràng, có thể phối hợp
trên cùng một sự thật canonical của dự án; xung đột hoặc state không hợp lệ phải bị
chặn an toàn thay vì âm thầm trở thành authority.

### HUMAN OUTCOME

Individual software owner/maintainer có thể điều phối nhiều bounded work attempt mà
không phải quản lý từng micro-step, vẫn dựa vào một canonical project truth và biết
rằng conflict, stale hoặc invalid state không thể âm thầm trở thành authority.

### AGENT OUTCOME

Agent có thể dùng governed task, dependency, lease, attempt, validation và handoff
mechanics để phối hợp deterministic; overlap, stale hoặc invalid state fail closed;
completion gắn với authority, evidence và provenance; không agent nào tự cấp quyền mở
AOS-18.

## Constitutional alignment và acceptance state

AOS-17 cho phép một owner điều phối nhiều bounded work attempt đồng thời mà không
phải quản lý từng micro-step, nhưng vẫn giữ continuity → portability → governed
autonomy. Safety, constitutional correctness, project isolation và owner sovereignty
là invariant, không phải throughput trade-off.

Primary user là individual software owner/maintainer. Outcome của phase là **safe
coordination**, không phải “càng nhiều agent càng tốt” và không phải autonomous
execution không giới hạn.

Constitution source là confirmed Genesis revision `2`, SHA-256
`51271d71e78ae0c669834b34c51bea45c441e24dd2db5851fede01f60bf056d9`.
Không có product truth mới được tạo trong charter này.

Team Lead decision `TL-AOS17-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-04` đã accept AOS-17
dưới classification Local-Verified Baseline tại exact canonical HEAD
`69117848c23574654c82fbc1df628cdac140aec3` và accept W6 final phase-exit. Graph
`S0 → P1 → G1 → H1` đã hoàn tất content checkpoint, Final Review và durable handoff;
G1 là `PASS_AFTER_REMEDIATION`, P1 current-source package tuple `13/13`. Decision
không chạy lại evidence tuple, không tạo canonical verified release hoặc hosted proof
và không mở AOS-18. Authority:
[`decisions/team-lead-final-acceptance.md`](decisions/team-lead-final-acceptance.md)
và [`analysis/aos17-w6-final-lvb-closeout-plan.md`](analysis/aos17-w6-final-lvb-closeout-plan.md).

## Dependency và opening gate

- AOS-16 verified release: `aos16-v9.1.0-canonical`, content `340b634`, manifest
  `0637f53`, Core `474/474`.
- AOS-16 terminal handoff: `handoff-8b968639ccff5aea984d1692`.
- Opening transition Cumulative Phase Review Gate:
  `PASS_AFTER_REMEDIATION`, handoff `handoff-5327d9cb2db1e2c3e4ee57c9`.
- Opening boot: lifecycle `BOUND`, Genesis `confirmed`, Context Memory `FRESH`.
- AOS-18 và mọi dependent phase vẫn unopened.

Post-R1 source audit tại exact HEAD `9af11ab5` đình chỉ R1 terminal status như current
acceptance authority nhưng giữ toàn bộ R1 implementation/evidence trong declared
historical envelope. R2 xử lý canonical Context currentness, graph provenance,
lease/artifact admission lineage, authority-aware persistence/recovery và boot
current-phase drift theo finite graph
`G0 → A1 → A2 → B1 → B2 → B3 → E1 → E2 → E3`, route tại
[`analysis/aos17-r2-remediation-plan.md`](analysis/aos17-r2-remediation-plan.md).
R1 handoff vẫn traceable; R2 không tạo hosted/release/phase-complete authority và
AOS-18 vẫn unopened.

Team Lead post-R2 adjudication tại exact start HEAD `1ead543a` giữ R2 làm historical
remediation evidence, giữ ROOT-C `CLOSED`, và mở finite R2.1 graph
`G0 → D1 → D2 → T1 → T2 → I1 → V1 → R1 → H1` để xử lý hai blocker: durable
service-issued admission membership từng phụ thuộc runtime receipt, và Context task
authority có thể stale trước canonical progress visibility. Graph này đã hoàn tất
bounded implementation, local verification, cumulative review và terminal alignment;
current authority:
[`analysis/aos17-r2-1-remediation-plan.md`](analysis/aos17-r2-1-remediation-plan.md).
Trạng thái tối đa do Codex đặt là ceiling ở đầu charter; không có phase completion,
Local-Verified Baseline acceptance, Team Lead acceptance, verified release, hosted
proof hoặc AOS-18 authority được tạo.

Team Lead final R2.2 authority tại exact start HEAD `681ceb53` đã supersede R2.1
post-audit wait state và mở bounded closeout cho hai root độc lập: per-record
certificate lineage chặn terminalization tại 4096, và per-kind live inventory có thể
tự ghi record thứ 257 rồi làm global read fail. Codex đã reproduce và remediate cả hai
trên source hiện hành; plan authority và finite decomposition:
[`analysis/aos17-r2-2-capacity-closeout-plan.md`](analysis/aos17-r2-2-capacity-closeout-plan.md).
Fresh V1 và cumulative R1 đều pass trong declared local envelope; H1 chỉ align
authority đến exact ceiling ở đầu charter. Không có phase completion, Local-Verified
Baseline acceptance, verified release, hosted proof hoặc AOS-18 authority được tạo.

Kết luận historical R2.2: **R2.2 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD
POST-R2.2 AUDIT**. Historical W0–W6/R1/R2/R2.1 evidence vẫn traceable; R2.2 finite
graph đã hoàn tất bounded implementation, V1, cumulative R1 và H1 alignment mà không
tự tạo phase acceptance hoặc successor-phase authority.

Team Lead final R2.3 authority tại exact start HEAD `a0167adf` supersede R2.2
post-audit wait state cho đúng Root-B successor closeout. Current source/runtime đã
reproduce durable-recovery runtime-index dependency, missing attempt-handoff branch,
graph plural capacity bypass và stale issued-cache authorization; exact historical
R2.1 fixture persist `258` graph. Root A focused `32/32` vẫn đóng và không có
`NEW_ROOT`. Finite graph
`S0 → DR1 → DR2 → DR3 → DR4 → AC1 → AC2 → GL1 → GL2 → GL3 → GL4 → GL5 → V1 → R1 → H1`
được route tại
[`analysis/aos17-r2-3-root-b-successor-closeout-plan.md`](analysis/aos17-r2-3-root-b-successor-closeout-plan.md).
R2.3 không mở AOS-18, không claim phase completion/release/hosted proof hoặc accepted
Local-Verified Baseline.

Fresh V1 đã bind local evidence `814/814` trên `60/60` orchestration driver,
focused R2.3 `154/154`, Root A `32/32`, behavioral `67/67`, portability `83/83`
trên `11/11` shard và package/update/application-state `13/13`. Current cumulative
R1 tiếp tục falsify RB-S1/RB-S2/RB-S3, Root A, closed roots, migration termination,
archived-current bypass và claim inflation; fresh result `419/419` trên `34/34`
driver, attempt một, zero automatic retry/timeout, verdict `PASS_AFTER_REMEDIATION`,
không có `NEW_ROOT`. H1 đã align các authority hiện hành đến đúng status ceiling;
Team Lead post-R2.3 audit vẫn là acceptance authority kế tiếp.

Team Lead final R2.4 authority tại exact start HEAD `d4d652a0` mở đúng surviving
Root-B closeout và không đổi phase purpose/dependency/exit gate. Exact source/runtime
challenge giữ F01 bootstrap/repair commit split, F03 monotonic older-lease cleanup,
F04 plural identity, F05 exact-bound count-neutral bootstrap và F06 durable replay
truth; F02 vẫn dropped, Root A đóng, `NEW_ROOT=false`. Finite graph
`S0 → I1 → G1A → G1B → B1 → L1 → R1 → V1 → C1 → H1` được route tại
[`analysis/aos17-r2-4-root-b-closeout-plan.md`](analysis/aos17-r2-4-root-b-closeout-plan.md).
S0–R1 cùng các mechanical Capacity splits đã hoàn tất bounded implementation và
durable handoff. V1B đạt full orchestration `857/857` trên `67/67` driver, focused
R2.4 `176/176`, Root A `32/32` cùng cross-version `4/4`, behavioral `67/67`,
portability `83/83` trên `11/11` shard và package/update/application-state `13/13`.
C1 fresh correlated falsification đạt `438/438` trên `36/36` driver, verdict
`PASS_AFTER_REMEDIATION`, Final Review `PASS`, `NEW_ROOT=false` và chỉ authorize H1
terminal alignment. Không có authority domain mới, AOS-17 acceptance hoặc AOS-18
authority.

Team Lead final R2.5 authority tại exact start HEAD `c7d34ed3` supersede post-R2.4
wait state chỉ như remediation execution authority. F04 vẫn open và làm F05 reopen
dependently qua nested direct child + exact-256 detector composition; same-ID
certificate lineage conflict là dependent consequence, không phải new root. Finite
graph `S0 → C1 → T1 → S1 → B1 → V1 → V2 → C2 → H1` được route tại
[`analysis/aos17-r2-5-canonical-target-closeout-plan.md`](analysis/aos17-r2-5-canonical-target-closeout-plan.md).
S0–V2 cùng mechanical Capacity splits đã hoàn tất bounded implementation, content
checkpoint, Final Review và durable handoff. V2 đạt O1–O16 `16/16` trên `95/95`
underlying case, full orchestration `936/936` trên `72/72` driver, behavioral
`67/67`, portability `83/83` trên `11/11` shard và
package/update/application-state `13/13`. C2 fresh correlated falsification đạt
`113/113` trên `7/7` driver, verdict `PASS_AFTER_REMEDIATION`, Final Review `PASS`,
`NEW_ROOT=false` và chỉ authorize H1. F04/F05 được remediate trong declared
envelope; same-ID certificate consequence bị ngăn cho mutation mới. Không có phase
acceptance, verified release, hosted proof hoặc AOS-18 authority.

Team Lead final R2.6 authority tại exact start HEAD `44d069a5` supersede R2.5
post-audit wait state như remediation execution authority và không accept R2.5.
F04 được reopen `REOPENED_CONFIRMED` ở mức HIGH vì shared strict direct-plural target
contract chưa validate bound record ID theo canonical kind schema; F05 giữ
`REMEDIATED_PENDING_FINAL`, các root còn lại đóng subject to regression và
`NEW_ROOT=false`. Finite graph đúng tám node
`S0 → C1 → T1 → S1 → V1 → V2 → C2 → H1` được route tại
[`analysis/aos17-r2-6-canonical-identifier-closeout-plan.md`](analysis/aos17-r2-6-canonical-identifier-closeout-plan.md).
R2.6 chỉ thêm schema-derived kind-aware ID truth vào strict mutation admission trước
runtime residue/durable write; tolerant historical classifier, generic non-state JSON,
recovery preservation, certificate/retirement architecture, F05 và Root A semantics
giữ nguyên. S0–C2 cùng mechanical T1 splits đã hoàn tất bounded implementation,
verification, Final Review và durable handoff. V1 đạt O1–O16 `16/16` trên `226/226`
case thuộc `18/18` driver; V2 đạt orchestration `980/980` trên `74/74` driver,
behavioral `67/67`, portability `83/83` trên `11/11` shard và package/update/
application-state `13/13`. C2 fresh correlated falsification đạt `175/175` trên
`11/11` driver, verdict `PASS_AFTER_REMEDIATION`, `NEW_ROOT=false` và chỉ authorize
H1 terminal alignment. Không có AOS-17 acceptance, verified release, hosted proof,
independent verification hoặc AOS-18 authority.

Team Lead final R2.7 authority tại exact start HEAD `792da167` không accept R2.6,
reopen F04 vì canonical singular state target còn fail open khi required bound ID
absent/null, đồng thời xác nhận recovery adjacency cùng root. Fresh isolated runtime
đã reproduce raw no-admission mutation và recovery delete/restore malformed bytes;
baseline R2.6 vẫn đạt `16/16`, `226/226`. Finite graph
`S0 → I1 → R1 → V1 → V2 → C1 → H1` được route tại
[`analysis/aos17-r2-7-singular-identity-recovery-closeout-plan.md`](analysis/aos17-r2-7-singular-identity-recovery-closeout-plan.md).
R2.7 chỉ siết strict mutation preflight và thêm document-aware identity check trên
recovery candidate bytes; không đổi tolerant classifier, generic JSON ownership,
schema/certificate/retirement/capacity, F05, Root A hoặc F02. Finite graph đã hoàn
tất bounded implementation, V1 `18/18` với `128/128`, V2 effective direct
orchestration `1005/1005` trên `76/76` driver, behavioral `67/67`, portability
`83/83` trên `11/11` shard và package/update/application-state `13/13`. C1 fresh
correlated falsification đạt `235/235` trên `15/15` driver, verdict
`PASS_AFTER_REMEDIATION`, `NEW_ROOT=false`, và chỉ authorize H1 terminal alignment.
Team Lead post-R2.7 audit giữ acceptance authority; không có AOS-17 completion,
accepted Local-Verified Baseline, verified release, hosted proof hoặc AOS-18 authority.

## Current capability baseline

Đã có:

- task ledger v2 với active facade, immutable terminal history, exact scope,
  base-commit check, overlap rejection và task handoff;
- governed plan/challenge/decision cùng transaction/recovery từ AOS-16;
- lifecycle, routing/capability registry, release/update/package preservation và
  portable local verification;
- finite DAG/ready projection, bounded capacity và deterministic assignment;
- lease/attempt/cancel/retry state machines với zero default retry;
- guarded orchestration transaction, application/runtime storage boundary,
  deterministic rollback/recovery và correlation-aware validation/conflict plan;
- fresh local acceptance tại `4238634`: behavioral `67/67`, portability `83/83`
  trên `11/11` shard, attempt một, zero retry.

W5 hiện đã có canonical service, thin CLI/MCP adapters và single-router binding qua
service. Host spawn/cancel/heartbeat adapter không được tạo: current versioned
client/runtime contract chưa witness các primitive này, nên boundary giữ
`NOT_ACTIVATED` và fail closed. Hosted run #123 không execute test do billing/spending
limit; vì vậy vẫn chưa có current hosted proof hoặc verified AOS-17 release.

## AOS17-R1 evidence và recovery boundary

Fresh local R1 composition tại source `97fec23` đạt `294/294` trên `18/18`
orchestration driver; adversarial `20/20`, completion eligibility `11/11`, adapter
parity `20/20` và exact conflict `19/19`. Evidence máy đọc được nằm tại
[`evidence/aos17-r1-remediation-verification.json`](evidence/aos17-r1-remediation-verification.json).
Đây là local remediation evidence, chưa phải cumulative gate, phase completion,
hosted PASS hoặc canonical verified release.

Recovery có hai evidence layer độc lập. Orchestration application transaction
recovery đạt portability/recovery `18/18`, declared critical set `5/5` và recovery
driver `17/17` cho `.agents/project/orchestration/**` cùng runtime journal tương ứng.
Context Memory dùng Git-durable ledger/handoff tại `.agents/project/context/**`; trạng
thái `FRESH` và receipt durability của doctor không được suy từ orchestration `5/5`.
Các warning historical unrecoverable vẫn được disclose trong machine evidence.

## AOS17-R2 evidence boundary

G0 đến B3 đã hoàn tất implementation checkpoint và durable handoff. Fresh E1 local
verification tại source `6f2b110` đạt đủ ma trận 12 R2 blind spot, các R1 regression,
orchestration `328/328` trên `23/23` driver, behavioral `67/67` và offline portability
`83/83` trên `11/11` shard; attempt một, zero automatic retry. Machine record:
[`evidence/aos17-r2-remediation-verification.json`](evidence/aos17-r2-remediation-verification.json).

R2 E2 cumulative review tại checkpoint lịch sử đó ở
[`analysis/cumulative-phase-review.md`](analysis/cumulative-phase-review.md) trả
`PASS_AFTER_REMEDIATION` sau fresh orchestration `328/328` và package/update `5/5`;
machine companion nằm tại
[`evidence/cumulative-phase-review.json`](evidence/cumulative-phase-review.json).
Gate khi đó chỉ mở E3 terminal alignment; R2.1 R1 phía dưới đã supersede nó như
current review authority. Chưa có
hosted/cross-platform PASS, canonical verified release, phase completion hoặc AOS-18
authority.

E3 terminal artifact tại [`handoff.md`](handoff.md) đóng bounded R2 graph và giữ
Team Lead post-R2 audit là authority kế tiếp. Trạng thái này không phải phase
acceptance, verified release hoặc current Local-Verified Baseline.

## AOS17-R2.1 evidence boundary

G0 đến I1 đã triển khai durable admission certificate, crash-consistent
record/certificate protocol, legacy fail-closed compatibility, canonical Context
snapshot và atomic progress admission dưới lock order `Context → orchestration`.
V1 machine record tại
[`evidence/aos17-r2-1-verification.json`](evidence/aos17-r2-1-verification.json)
bind focused `147/147`, full orchestration `473/473`, adversarial `20/20`, behavioral
`67/67`, offline portability `83/83` trên `11/11` shard, lifecycle/package `97/97`
và package purity `1/1`; attempt một, zero automatic retry.

R2.1 R1 historical review tại
[`analysis/cumulative-phase-review.md`](analysis/cumulative-phase-review.md) và
[`evidence/cumulative-phase-review.json`](evidence/cumulative-phase-review.json)
falsify normative AOS-17 history qua R2.1, chạy fresh `137/137` trên mười driver và
trả `PASS_AFTER_REMEDIATION`. Reviewer relation là `correlated-self-review`, không
được quảng bá thành independent. Gate chỉ authorize H1 terminal alignment và Team
Lead audit kế tiếp; hosted dispatch count giữ `0`.

## AOS17-R2.2 evidence boundary

Root A giữ `progress_limit=4096`, `physical_limit=4097`, một terminalization reserve,
internal canonical operation classification và guarded same-byte no-op. Root B giữ
`live_limit_per_kind=256`, exact admitted-record lookup, preflight trước distinct
create, explicit immutable terminal-history retirement, preserved
generation/retry/completion provenance và bounded legacy-257 repair. History không
tự trở thành current execution authority.

V1 machine record tại
[`evidence/aos17-r2-2-verification.json`](evidence/aos17-r2-2-verification.json)
bind mandatory matrix `56/56`, full orchestration `678/678` trên `50/50` driver,
adversarial `20/20`, orchestration portability/recovery `19/19`, behavioral `67/67`,
offline portability `83/83` trên `11/11` shard và package/update/fresh-service
`13/13`; attempt một, zero automatic retry.

R2.4 C1 current cumulative review tại
[`analysis/cumulative-phase-review.md`](analysis/cumulative-phase-review.md) và
[`evidence/cumulative-phase-review.json`](evidence/cumulative-phase-review.json)
falsify frozen R2.4 roots, F02 nonissue, Root A và closed-root floor, chạy fresh
`438/438` trên `36/36` driver, zero retry/timeout và trả
`PASS_AFTER_REMEDIATION`. Reviewer relation là `correlated-review`; không có
`NEW_ROOT` hoặc authority-domain expansion. Gate chỉ authorize bounded H1 alignment
và Team Lead audit kế tiếp. Runtime chỉ claim zero observed critical failure trong
declared local evidence envelope; hosted dispatch count giữ `0`.

## AOS17-R2.4 evidence registry

- [V1B machine evidence](evidence/aos17-r2-4-verification.json) bind source tuple,
  mandatory oracle O1–O12, full orchestration `857/857` trên `67/67` driver, focused
  R2.4 `176/176`, Root A `32/32` cùng cross-version `4/4`, behavioral `67/67`, portability `83/83` trên
  `11/11` shard và package/update/application-state `13/13`. Evidence SHA-256:
  `cf6ccca1ecbb2052cc42ae35709579c69069095a7d3cda046c8b8abef4eadcfb`.
- [Cumulative review](analysis/cumulative-phase-review.md) và
  [machine companion](evidence/cumulative-phase-review.json) bind fresh C1
  falsification `438/438` trên `36/36` driver, attempt một, zero automatic retry,
  zero timeout, verdict `PASS_AFTER_REMEDIATION`, Final Review `PASS`, reviewer
  relation `correlated-review` và `NEW_ROOT=false`.
- [Terminal handoff](handoff.md) là human-facing H1 summary. Durable task handoff
  receipt được tạo bởi canonical Context transaction sau content checkpoint; task
  ledger và Context Memory giữ machine authority, không phải bảng Markdown này.
- Runtime falsification SHA-256
  `62915581a16a82dc7ed632b8690c3cf1dd83628cf5db7407f34b9f7915972dc9` là
  execution evidence được hash-bind trong cumulative companion; `_runtime/**` không
  phải release hoặc durable project authority.

R2.4 chỉ claim **zero observed critical failure trong declared local evidence
envelope**. Hosted dispatch count là `0`; không có hosted/three-OS proof, verified
release, accepted Local-Verified Baseline, Team Lead acceptance, phase completion
hoặc AOS-18 authority.

## AOS17-R2.5 evidence registry

- [Focused evidence](evidence/aos17-r2-5-focused-verification.json) bind O1–O16
  `16/16` trên `95/95` underlying case; SHA-256
  `241bea1db8b8dbac635f307277e573de477d0eb85f2f52872c483fa882d665d9`.
- [V2 machine evidence](evidence/aos17-r2-5-verification.json) bind full
  orchestration `936/936` trên `72/72` driver, closed-root regressions, Root A
  `32/32` cùng cross-version `4/4`, behavioral `67/67`, portability `83/83` trên
  `11/11` shard và package/update/application-state `13/13`; SHA-256
  `2b6c070da610f09994b83c8990f91849ea6640b0cf9ffa679eddcaa1afaa53a1`.
- [Cumulative review](analysis/cumulative-phase-review.md) và
  [machine companion](evidence/cumulative-phase-review.json) bind fresh C2
  falsification `113/113` trên `7/7` driver, zero retry/timeout, verdict
  `PASS_AFTER_REMEDIATION`, Final Review `PASS`, reviewer relation
  `correlated-self-review` và `NEW_ROOT=false`.
- [Terminal handoff](handoff.md) là human-facing H1 summary. Canonical Context
  transaction tạo durable task receipt sau content checkpoint; Markdown không thay
  task-ledger authority.

R2.5 chỉ claim **zero observed critical failure trong declared local evidence
envelope**. Automatic retry và hosted dispatch đều `0`; không có hosted/three-OS
proof, verified release, accepted Local-Verified Baseline, Team Lead acceptance,
phase completion hoặc AOS-18 authority.

## AOS17-R2.6 evidence registry

- [Focused evidence](evidence/aos17-r2-6-focused-verification.json) bind O1–O16
  `16/16`, `226/226` underlying case trên `18/18` driver; SHA-256
  `b68d2908a092235faccd0dac553c95a896accaa6c3a842b1e57cfbc948e85d38`.
- [V2 machine evidence](evidence/aos17-r2-6-verification.json) bind full
  orchestration `980/980` trên `74/74` driver, closed-root regressions, Root A
  `32/32` cùng cross-version `4/4`, behavioral `67/67`, portability `83/83` trên
  `11/11` shard và package/update/application-state `13/13`; SHA-256
  `8978118512a5be925e50ab5ee46d27324f5e43a5fa465d32a3ebcce35e924be8`.
- [Cumulative review](analysis/cumulative-phase-review.md) và
  [machine companion](evidence/cumulative-phase-review.json) bind fresh C2
  falsification `175/175` trên `11/11` driver, one attempt, zero retry/timeout,
  verdict `PASS_AFTER_REMEDIATION`, reviewer relation
  `correlated-codex-self-review` và `NEW_ROOT=false`.
- [Terminal handoff](handoff.md) là human-facing H1 summary. Canonical Context
  transaction tạo durable task receipt sau content checkpoint; Markdown không thay
  task-ledger authority.

R2.6 chỉ claim **zero observed critical failure trong declared local evidence
envelope**. Hosted dispatch, automatic retry và Codex push đều `0`; Owner-published
checkpoints được ghi riêng. Không có hosted/three-OS proof, verified release,
accepted Local-Verified Baseline, Team Lead acceptance, independent verification,
phase completion hoặc AOS-18 authority.

## W5 witnessed host boundary

- Audit tại base `0a9c218` xác minh client registry chỉ sở hữu boot bridge/discovery;
  Project Binding có `commands: []`; canonical service cùng CLI/MCP không expose host
  spawn/cancel/heartbeat entrypoint.
- Hai routing registry đặt `automatic_spawn: false` và
  `host_adapter: witness-required`. Availability hoặc permission không được suy từ
  chat/session capability.
- Quyết định hiện hành là **`NOT_ACTIVATED`**. Không source adapter, host-global
  configuration hoặc replacement task nào được tạo.
- Activation trong tương lai chỉ hợp lệ qua replacement task mới, versioned host
  contract, matching owner intent/approval và runtime verification. Evidence:
  [`evidence/host-boundary-verification.json`](evidence/host-boundary-verification.json).

## Authority và ownership boundary

1. Genesis/Binding và matching owner intent/approval giữ authority cao nhất.
2. Canonical task authority vẫn là Context Memory task ledger và immutable handoff
   history. Orchestration graph chỉ tham chiếu/project task IDs; không sao chép task
   truth thành database thứ hai.
3. Host-neutral orchestration service sở hữu graph validation, ready set, assignment
   recommendation, lease/attempt transition, evidence/validation disposition và
   transaction/recovery.
4. Capability registry cung cấp facts về capability đã đăng ký; witnessed host
   adapter cung cấp availability. Không thành phần nào tự cấp permission.
5. CLI/MCP/client bridge/spawn/cancel là adapter. Adapter không được bypass service
   hoặc trở thành boot/constitution authority.
6. Application-owned orchestration state nằm ngoài universal Core payload và phải
   được release/update bảo toàn.
7. W1 decision đặt actual state tại `.agents/project/orchestration/**`, runtime
   transaction tại `.agents/_runtime/orchestration/**`; Core chỉ sở hữu
   schema/service/template. Transaction reuse stable primitives, không reuse sai
   state machine hoặc tạo generic framework chưa có evidence.

## In scope

- finite acyclic dependency graph, ready/blocked/terminal projection và cycle/missing
  dependency detection;
- bounded assignment recommendation dựa trên declared task need, capability,
  capacity, availability và deterministic tie-break;
- lease `{task, scope, base, owner, generation, issued, expires, heartbeat}` cùng
  renew, revoke, expire, reclaim và overlap check;
- explicit attempt lifecycle, capacity/time budget, cancellation reason và retry chỉ
  bằng attempt mới có reason/evidence tuple mới;
- validation record bind acceptance oracle, evidence provenance, correlation
  disclosure và pass/fail/escalate disposition;
- fail-closed evidence conflict, explicit resolution plan và durable handoff;
- plan-before-apply, exact HEAD/state guards, lock, backup, atomic apply, immutable
  receipt, rollback/recovery và clean-clone portability;
- host-neutral service, thin CLI/MCP và tối đa một witnessed local host adapter nếu
  current host contracts thực sự hỗ trợ.

## Out of scope / non-goals

- automatic semantic merge, autonomous conflict arbitration hoặc last-writer-wins;
- host-global configuration, vendor meta-router, model marketplace hoặc scheduler
  service từ xa;
- tự chọn model/host, tự spawn/cancel khi không có matching host capability/intent;
- autonomous irreversible/external action hoặc self-issued approval;
- guarantee rằng validator độc lập chỉ vì khác role/agent;
- outcome telemetry/learning của AOS-18, scale claim của AOS-19, UI của AOS-20 và
  maturity thresholds của AOS-21;
- non-Git operation, hosted distribution, installer, marketplace, public publication
  và enterprise administration.

## Runtime invariants

1. Không task ID hợp lệ trong canonical ledger thì không có graph node/lease/attempt.
2. Dependency cycle, missing dependency, stale base, expired lease, scope overlap,
   insufficient capacity hoặc invalid authority đều fail closed.
3. Cùng một `{project, task, scope, base, generation}` không có hai active lease.
4. Heartbeat không tự gia hạn vô hạn; renew là guarded transition có ceiling.
5. Retry mặc định bằng `0`; retry hợp lệ tạo attempt mới và giữ predecessor/failure
   reason. Không replay cùng evidence tuple mù quáng.
6. Cancellation không xóa evidence/risk/next action và không biến task thành success.
7. Completion chỉ được project khi acceptance oracle và evidence provenance hợp lệ.
8. Validator relation luôn là `independent`, `partially-correlated` hoặc `correlated`
   kèm basis; unknown/correlated không được quảng bá thành independent.
9. Conflict không tự merge. Resolution cần explicit plan, authority và verification.
10. Crash/interruption không làm mất active state; invalid recovery artifact không
    được restore.
11. Raw conversation, prompt, private chain-of-thought và credential không được persist.
12. AOS-17 không tự mở AOS-18.

## Workstream index

| Workstream | Outcome | Dependency | Trạng thái |
| --- | --- | --- | --- |
| W0 | Current gate, revised roadmap, charter, architecture challenge và finite decomposition | AOS-16 terminal + current cumulative gate | Handed off — `handoff-69dbf34f0b7c2f5512d9195b` |
| W1 | Domain inventory, authority/storage decision và versioned contracts | W0 handoff | Handed off — `handoff-857222ef5a28e0f700895e1a` |
| W2 | Pure dependency graph, ready set, assignment và capacity admission | W1 handoff | Handed off — `handoff-a63984074765079a32a11414` |
| W3 | Lease, heartbeat, attempt, cancellation và explicit retry state machine | W2 handoff | Handed off — `handoff-cedd9e53936bff14e90c1c41` |
| W4 | Durable transaction/recovery, evidence merge, validation và conflict resolution plan | W3 handoff | Handed off — `handoff-2b5f1769575299dca1678685` |
| W5 | Canonical service, thin adapters, routing và witnessed host boundary | W4 handoff | Handed off — `handoff-e9de048750d4a71af8cfd409`; host adapter `NOT_ACTIVATED` |
| W6 | Adversarial/concurrency/portability proof, remediation review, package checkpoint và terminal handoff | W5 handoff | Local-Verified Baseline phase exit accepted and handed off by Team Lead; package `13/13`; phase-exit `PASS_AFTER_REMEDIATION`; hosted verified release deferred-owned to AOS-19; AOS-18 unopened |

R2.2 là finite remediation graph bên trong W6:
`G0 → A0 → A1 → A2 → A3 → B0 → B1 → B2 → B3 → B4a → B4b → B4c → B5 → V1 → R1 → H1`.
Parent plan chỉ là coordination index; Root A, Root B và verification/closeout là ba
subplan tối đa tám node, mỗi node có canonical task/Final Review/handoff riêng.

R2.3 là bounded Root-B successor graph bên trong W6:
`S0 → DR1 → DR2 → DR3 → DR4 → AC1 → AC2 → GL1 → GL2 → GL3 → GL4 → GL5 → V1 → R1 → H1`.
Mechanical split `GL2A/GL2B` giữ nguyên một semantic node; mọi logical node đã có
content checkpoint, Final Review và durable handoff, còn H1 kết thúc bằng terminal
Context transaction/refresh.

R2.4 là bounded Root-B convergence/identity graph bên trong W6:
`S0 → I1 → G1A → G1B → B1 → L1 → R1 → V1 → C1 → H1`. Parent plan chỉ là
coordination index; graph maintenance, lease convergence và verification/closeout là
ba subplan tối đa tám node. S0–C1 cùng mechanical splits đã có canonical task,
Capacity admission, Final Review, content checkpoint, durable handoff và Context
refresh riêng; H1 chỉ align terminal authority surfaces.

R2.5 là bounded canonical mutation-target graph bên trong W6:
`S0 → C1 → T1 → S1 → B1 → V1 → V2 → C2 → H1`. C1A và T1A là mechanical
Capacity splits trong cùng frozen concern; T1 dùng `STOP_AND_SPLIT`, không tạo root
hoặc authority domain mới. S0–C2 đã có canonical task, Capacity admission, Final
Review, content checkpoint, durable handoff và Context refresh; H1 chỉ align terminal
authority surfaces.

R2.6 là bounded canonical record-identifier admission graph bên trong W6:
`S0 → C1 → T1 → S1 → V1 → V2 → C2 → H1`. T1 dùng bounded mechanical splits để
giữ Capacity nhưng không đổi semantic ownership. S0–C2 đã có canonical task,
Capacity admission, Final Review, content checkpoint, durable handoff và Context
refresh; H1 chỉ align terminal authority surfaces tới frozen ceiling.

Exact task/subtask scope và Capacity Gate nằm tại
[`analysis/phase-decomposition-plan.md`](analysis/phase-decomposition-plan.md).
Inventory handoff là `handoff-984033bef4a97b8baccf00d3`. Schema task đầu tiên đã
`STOP_AND_SPLIT` trước mutation tại `handoff-336785f1ab59135b0c12cfec`; replacement
phải bind generated Core manifest trong exact scope để giữ lifecycle `BOUND`.
Rule áp dụng cho toàn phase: mọi task mutate release-owned path phải claim thêm
`.agents/_manifest/base-release-manifest.json`; docs-only/application-owned task
không được dùng rule này để mở rộng scope.

## Verification contract

- Mỗi task: claim → Capacity admission → TDD/implementation → focused verification →
  Final Review → content commit → durable handoff → Context Memory refresh.
- Release-owned mutation phải rebuild authorized working manifest trong chính exact
  scope của task và trả lifecycle về `BOUND` trước handoff.
- Source/test task: tối đa `500` positive net source/test line, `12` non-generated
  path, `20` focused case; vượt trần là `STOP_AND_SPLIT` trước mutation tiếp theo.
- Data/schema task: tối đa `64 KiB` positive net machine data trừ khi child envelope
  đặt trần thấp hơn.
- Long command mặc định dùng declared ceiling `120s`, heartbeat `5s`, kill process
  tree và zero automatic retry. Registry hiện hành đã version hóa riêng ceiling
  `300s` cho behavioral case và `180s` cho portability shard khi case contract khai
  báo; đây không phải global default và không cấp quyền đổi restore shard `120s`.
- Không dispatch thêm AOS-17 hosted CI trước `2026-09-01` Asia/Ho_Chi_Minh và owner
  xác nhận runner allocation restored; không rerun mù quáng.
- Mỗi workstream có Final Review và handoff riêng. Cumulative Phase Review Gate bắt
  buộc trước release và terminal handoff.

## Exit gate

- Overlapping/stale/expired work không thể cùng được admit hoặc overwrite âm thầm.
- Dependency/readiness/assignment/lease/attempt/validation result deterministic trên
  cùng canonical input và có reason code.
- Completion bind acceptance oracle, provenance và validator relation; false
  independence bị reject.
- Agent loss/interruption recovery giữ task, lease/attempt, evidence, risk và next
  action trong declared critical set.
- Package/update bảo toàn application-owned orchestration state; clean clone và
  declared local portability envelope pass.
- Current cumulative review, Local-Verified Baseline package checkpoint và terminal
  handoff hoàn tất; canonical verified release/hosted proof được defer có owner,
  target AOS-19 và finite acceptance; AOS-18 vẫn unopened.

## Cumulative gate state và current trigger

Team Lead final decision tại exact HEAD
`69117848c23574654c82fbc1df628cdac140aec3` đã accept current Local-Verified
Baseline phase exit và supersede trạng thái chờ final phase audit. Decision này không
chạy lại evidence tuple, không claim canonical verified release/hosted proof và không
mở AOS-18. Authority:
[`decisions/team-lead-final-acceptance.md`](decisions/team-lead-final-acceptance.md).

W6-P2 review tại base `c66b3a5` trả `PASS_AFTER_REMEDIATION` với `0` blocker,
`0` material finding mở và `0` unowned material finding sau remediation. Đây là gate
lịch sử hợp lệ cho transition khi đó, nhưng không còn current release authority vì
atomic-lock remediation và các hosted failure/evidence chain phát sinh sau review.

T1j đã durable handoff `STOP_AND_SPLIT`: local `67/67 + 83/83` pass nhưng hosted
run #123 execute zero test vì account billing/spending limit. Owner Directive ngày
2026-08-24 chấp nhận local tuple làm basis hẹp cho Local-Verified Baseline và defer
hosted dispatch. Current trigger là T1m governance amendment handoff, Context Memory
`FRESH`, rồi W6-P2-T1k re-review toàn khoảng `c66b3a5..890365f`. T1k đã trả
`PASS_AFTER_REMEDIATION` với `0` blocker, `0` unowned material finding và cấp
authority cho T1n local package; T2 chỉ mở sau accepted T1n handoff. Hosted material
defer giữ owner `project owner`, target `AOS-19` và finite acceptance trong decision
`AOS17-W6-D2`.
Không gate nào tự tạo verified release, hosted/cross-platform claim, field maturity
hoặc AOS-18 authority. Decision:
[`decisions/local-verified-baseline-closeout.md`](decisions/local-verified-baseline-closeout.md).
Current gate evidence:
[`analysis/cumulative-phase-review.md`](analysis/cumulative-phase-review.md) và
[`evidence/cumulative-phase-review.json`](evidence/cumulative-phase-review.json).

R2.1 R1 historical cumulative review phủ normative checkpoint `c66b3a5` qua R2.1,
đóng finding B1/B2 trong declared local/versioned envelope và trả
`PASS_AFTER_REMEDIATION` sau fresh `137/137`, attempt một, zero automatic retry,
zero timeout. Tại checkpoint R2.1, dependent closeout còn lại chỉ là H1 alignment;
H1 không được nâng
status vượt `R2.1 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.1 AUDIT`.
Team Lead phải audit exact final HEAD trước mọi acceptance; hosted proof vẫn do owner
defer sang AOS-19 và AOS-18 vẫn unopened.

R2.2 supersede R2.1 R1 như current transition trigger. Fresh V1 đã pass và R2.2 R1
đã trả `PASS_AFTER_REMEDIATION` sau fresh `348/348`; reviewer relation được disclose
`correlated-self-review` và NEW_ROOT là false. Gate chỉ mở bounded H1 terminal
alignment với status ceiling
`R2.2 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.2 AUDIT`. Team Lead phải
audit exact final HEAD trước mọi acceptance; hosted proof vẫn owner-deferred sang
AOS-19 và AOS-18 vẫn unopened.

R2.3 supersede R2.2 R1 như current transition trigger cho đúng Root-B successor
closeout. Fresh V1 đã pass và current R2.3 R1 trả `PASS_AFTER_REMEDIATION` sau fresh
`419/419` trên `34/34` driver; reviewer relation là `correlated-review`, Final Review
`PASS` và `NEW_ROOT=false`. H1 đã align authority đến ceiling
`AOS-17 R2.3 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.3 AUDIT`.
Team Lead phải audit exact final HEAD trước mọi acceptance; hosted proof vẫn
owner-deferred sang AOS-19 và AOS-18 vẫn unopened.

R2.4 Team Lead adjudication supersede post-R2.3 wait state chỉ như remediation
execution authority; nó không accept R2.3/AOS-17. Fresh V1B pass và C1 sau exact V1B
checkpoint trả `PASS_AFTER_REMEDIATION` sau fresh `438/438` trên `36/36` driver;
reviewer relation là `correlated-review`, Final Review `PASS` và `NEW_ROOT=false`.
H1 align authority đến ceiling `AOS-17 R2.4 REMEDIATION IMPLEMENTED — AWAITING TEAM
LEAD POST-R2.4 AUDIT`. Team Lead post-R2.4 audit giữ acceptance authority; hosted
proof vẫn owner-deferred và AOS-18 unopened.

R2.5 Team Lead adjudication supersede post-R2.4 wait state chỉ như remediation
execution authority; nó không accept R2.4/AOS-17. V2 pass declared local envelope;
C2 trả `PASS_AFTER_REMEDIATION` sau fresh `113/113` trên `7/7` driver, reviewer
relation `correlated-self-review`, Final Review `PASS` và `NEW_ROOT=false`. H1 align
authority đến ceiling `AOS-17 R2.5 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD
POST-R2.5 AUDIT`. Team Lead post-R2.5 audit giữ acceptance authority; hosted dispatch
giữ zero và AOS-18 unopened.

R2.6 Team Lead adjudication supersede post-R2.5 wait state chỉ như remediation
execution authority; nó không accept R2.5/AOS-17. V2 pass declared local envelope;
C2 trả `PASS_AFTER_REMEDIATION` sau fresh `175/175` trên `11/11` driver, reviewer
relation `correlated-codex-self-review`, `NEW_ROOT=false` và authorize H1. H1 align
authority đến ceiling `AOS-17 R2.6 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD
POST-R2.6 AUDIT`. Team Lead post-R2.6 audit giữ acceptance authority; hosted
dispatch, automatic retry và Codex push giữ zero, Owner publication được ghi riêng,
và AOS-18 vẫn unopened.
