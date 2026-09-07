# AOS20 — Faithful Understanding và Faithful Control

Trạng thái: **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**, 2026-09-07.
[Team Lead final decision](decisions/team-lead-final-acceptance.md) sở hữu acceptance
baseline `1d30579f`; opening authority dưới đây là lịch sử execution.
Authority: `TL-AOS20-V2-FULL-GOAL-EXECUTION-2026-09-07`. Owner cho phép O0 opening,
implementation/refactoring/testing trong frozen architecture, governed Context/task,
bounded commits và push `origin/main`; không force-push. Exact start local/remote:
`89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`.

## Essence và authority

**PHASE ESSENCE:** Enable the Owner to understand authoritative project state
and operational consequences faithfully, then exercise supported controls whose effects
remain exactly bound to the reviewed intent through existing governed authorities.
**HUMAN OUTCOME:** Owner hiểu đúng project/state/uncertainty/consequence và thực hiện
được supported action đã review mà không phải sửa raw internal files.
**AGENT OUTCOME:** Adapter trình bày đúng provenance và gọi đúng owning service;
view không tự cấp mutation authority, không tạo project truth hoặc store thứ hai.

[Roadmap](../../roadmap.md) giữ phase order/purpose/exit; [current status](../../context/current-status.md)
giữ tiến độ đã verify; canonical task ledger/handoff giữ execution ownership.
Team Lead giữ frozen roots, scope adjudication và final canonical acceptance.
Codex tự quyết decomposition, schema, algorithm, UI details, support matrix và
bounded verification; không chờ ordinary engineering approval/checkpoint.

## Frozen roots và cross-root invariant

`AOS20-PAR-ROOT-01` — **FAITHFUL UNDERSTANDING**: project/domain/source identity;
authority/advisory; current/stale/unavailable; known/UNKNOWN; per-domain freshness;
composite coherence/provenance; owner-legible consequence; explanation temporality;
durable/last-known vs actual liveness; bounded/minimized/redacted presentation.

`AOS20-PAR-ROOT-02` — **FAITHFUL CONTROL**: intent/project/domain binding; supported
controls; permission/confirmation; service currentness; personalization enforcement;
recovery-control fidelity; adapter semantic equivalence; stale/duplicate/cross-project
rejection. Mọi mutation đi qua owning governed service/transaction. UI enable state
không là enforcement; mọi read/view có ZERO implicit mutation authority.

`AOS20-XR-01` — **REVIEW-TO-EFFECT FIDELITY**: effect có thể được approval gây ra
phải bind đúng PROJECT + AUTHORITY/TRANSACTION DOMAIN + PLAN/VERSION + REVIEWED EFFECT.
Đổi material tuple làm approval cũ không đủ: reject/review lại, không fallback domain.
Plan-ID-only service inference là gap cần falsify, chưa là exploit đã chứng minh.
Không dùng collision improbability làm authority contract. Không Root C.

## Journeys và semantic obligations

- J1 Orient: đúng project/state/freshness, relevant phase/task/recovery và next safe action.
- J2 Understand action/block: grounded outcome/reason/authority/evidence/gates/scope/
  consequence/next action; không private chain-of-thought.
- J3 Adjust: supported preference/policy/control có consequence, review/confirmation,
  đúng effect, receipt và stale rejection qua service hiện có.
- J4 Recover: hiểu interrupted state, review đúng target/state/effect hoặc chứng minh
  một effect deterministic duy nhất và disclose trước confirm. State đổi làm outcome
  đổi => review lại; UNKNOWN external effect cấm blind replay.

Domain currentness và composite coherence là hai claims riêng. Fresh từng domain,
HEAD bằng nhau, timestamp gần hoặc mọi request thành công không chứng minh joint state.
Không đủ witness => COHERENCE_UNVERIFIED; conflict => MIXED; missing => INCOMPLETE;
STALE/UNKNOWN phải visible. Không global green giả, không snapshot DB/global lock mới.
Historical explanation bind durable version/evidence; current simulation phải gắn nhãn
hiện tại. Task/lease/attempt/heartbeat không tự chứng minh process alive: liveness
UNKNOWN nếu không witnessed. Không background daemon, heartbeat DB hoặc surveillance.

Personalization phân loại CONSUMER → EFFECT → OWNER → ENFORCEMENT → MUTATION PATH:
presentation preference, behavior preference, project policy, risk/approval authority,
Core hard safety. Không setting self-escalation; không quảng bá field thiếu consumer.
UI/CLI/MCP parity là semantic equivalence cho supported operations, không feature-count
parity. Unsupported được công bố. Redaction/allowlisting phải giữ meaningful review;
thiếu thông tin critical thì disclose hoặc approval unsupported, không approve mù.

## Inherited boundaries và claim ceiling

AOS19 accepted/closed local-verified; recovery correctness/no-silent-loss/no-blind-replay
vẫn thuộc engine. AOS18 D0 DERIVE-ON-DEMAND / ZERO NEW PERSISTENT ANALYTICAL STATE giữ
nguyên; ROUTER-SEM-01 proposal-only. Không frontend rewrite/new UI chỉ vì aesthetics,
second authority store, analytics/telemetry DB, orchestration engine, recovery redesign,
remote/distributed control, cloud hub, learning-to-policy hoặc NotebookLM implementation.
Frontend changes chỉ cho falsified requirement trong frozen scope.

AOS20 local proof có thể cover presentation/coherence/explanation/status/privacy,
review-to-effect/recovery-control, supported adapter equivalence và safe journeys.
Actual-user comprehension/fresh-session usability/field maturity/multi-environment
consumer proof thuộc AOS21 trừ khi có actual matching evidence. Không suy developer
fixture thành người thật đã hiểu; thiếu AOS21 proof không block local AOS20 exit.
Hosted, cross-platform, actual client, release/publication claims phải có evidence riêng.
AOS21 **UNOPENED**. Deferrals của AOS19 giữ Owner/gate đã chấp nhận.

## Execution graph, review và stop

O0 opening → A0 authority/consumer/journey inventory → C0 contract binding → F0
falsification → R0 evidence-driven remediation → V0 matched verification/cumulative review/
handoff. Đây là index dependency, không task sở hữu tất cả implementation concerns.
Mỗi task một outcome, <=500 source/test lines, <=12 non-generated paths, <=20 cases/driver;
capacity admission/replay, exact generated path inventory, checkpoint và Final Review riêng.
Command <=120s; khi cần supervisor dùng heartbeat <=15s, process-tree kill, zero retry.
Reuse predicate-bound evidence; chỉ rerun khi relevant input/predicate invalidated.

Closest accepted cumulative checkpoint: [AOS19 review](../aos-19/analysis/v0-cumulative-review.md)
PASS, với [Team Lead final acceptance](../aos-19/decisions/team-lead-final-acceptance.md).
Trigger tiếp theo: V0 cumulative review trước terminal handoff/release/dependent opening.
Self-review là correlated, không independent proof; auxiliary reviewer chỉ khi có
marginal gain, không reviewer council cố định hoặc blocker vì thiếu reviewer phụ.

Stop/escalate chỉ khi frozen root/XR-01/authority contradiction, necessary Root C,
remote/distributed requirement, unsafe product-intent inference, Owner sovereignty hoặc
privacy/safety ceiling cần đổi, required evidence không khả dụng và không valid claim,
hoặc tiếp tục phải fabricate/weaken acceptance. Routine bugs/failures sửa trong scope.
Capacity vượt phải STOP_AND_SPLIT; không tự nới limit. Không tự accept AOS20/mở AOS21.

## Historical O0 → F0 checkpoints

Task `aos20-o0-opening`, Codex; charter/current-status/roadmap, <=220 docs growth lines,
source/test/data 0. Generated Context claim/refresh/continue/upsert/handoff/index/new
segment/projection chỉ qua canonical transactions, inventory exact plan paths riêng.
Final Review kiểm semantic alignment, links, capacity, docs/governance; content commit
rồi Context handoff checkpoint. O0 chỉ chứng minh opening, không runtime completion.
Next: A0 inventory trong full-goal authority, không đợi Team Lead opening audit.

Final Review O0: **PASS**, correlated source/diff review. Documentation governance
6/6 và phase-review contract 6/6 PASS; capacity/link/scope/semantic review PASS.
Không source/test/manifest delta; zero known O0 blocker/material. Accepted AOS19
checkpoint và lịch sử evidence giữ nguyên; opening không là runtime achieved claim.

A0: [authority/consumer/journey inventory](analysis/authority-consumer-inventory.md)
đã phân biệt existing source facts và candidate supported matrix; next C0 contract
binding rồi F0 falsification. Không coi inventory là implementation hoặc runtime PASS.

C0: [interaction contracts](analysis/interaction-contracts.md) bind falsifiable
coherence/review-effect/recovery/explanation/status/privacy/support oracles và finite
R0 checkpoint index; next F0, chưa implementation hoặc whole-phase PASS.

F0: [baseline findings](analysis/baseline-findings.md) record sáu scoped observations;
product **REMEDIATION_REQUIRED**. No production exploit claim. Remaining C0 counterexamples
và all J1–J4 evidence vẫn required; Codex sở hữu bounded R0/V0, không phase PASS.

## Terminal accepted state

R0 remediation và V0 matched verification hoàn tất; historical checkpoint statements
phía trên không là current unresolved status. [Claim matrix](analysis/v0-claim-matrix.md)
bind 197/197 local predicates, CLI effect6 và bounded actual Chrome effects.
[Cumulative review](analysis/v0-cumulative-review.md): **PASS_AFTER_REMEDIATION**,
correlated, blockers0/unowned material0/NEW_ROOT=NO. F01–F06 và source follow-up đã
resolved locally; historical process deviation được giữ, không sửa receipts quá khứ.
[Terminal handoff](handoff.md) ghi accepted O0 → V0, hai roots, XR-01 và local J1–J4
trong declared support matrix. Team Lead đã accepted/closed local baseline theo
[final decision](decisions/team-lead-final-acceptance.md). PROCESS-01 vẫn valid nonblocking
historical governance deviation, NOT RETROACTIVELY COMPLIANT; disclosure giữ nguyên.
Security claim chỉ bounded local contracts; actual-client chỉ correlated Chrome
localhost isolated fixtures. Không hosted/cross-platform/actual-user/field/release/
publication claim; UNKNOWN liveness/coherence thiếu witness giữ nguyên.
AOS21 UNOPENED. Next: **AOS21 Codex-first pre-activation admission / architecture audit**.
