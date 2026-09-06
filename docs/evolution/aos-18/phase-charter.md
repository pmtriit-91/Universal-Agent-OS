# AOS-18 — Tự đánh giá và học có kiểm soát

Trạng thái: **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**.
[Team Lead final acceptance](decisions/team-lead-final-acceptance.md):
`TL-AOS18-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-06`, accepted HEAD `f5de9256`.
S0–V1 LOCAL-VERIFIED; [cumulative review](analysis/cumulative-phase-review.md)
PASS_AFTER_REMEDIATION được Team Lead accept, [handoff](handoff.md). AOS19 UNOPENED.
`team_lead_acceptance=true`, `phase_complete=true`, `accepted_local_verified_baseline=true`;
`verified_release=false`, `release_published_or_deployed=false`.
Execution authority: `TL-AOS18-FULL-GOAL-AUTONOMOUS-EXECUTION-2026-09-05`;
[kế hoạch thực thi](analysis/execution-plan.md), [S0 authority reuse](analysis/s0-authority-reuse-map.md),
[S1 epistemic contract](analysis/s1-epistemic-contract.md),
[S2 field/privacy proof](analysis/s2-field-privacy-proof.md),
[D0 decision](decisions/d0-architecture-durability.md).
Opening record bên dưới giữ phạm vi tại thời điểm mở; full-goal authority cho phép S0–V1
với task/gate riêng và Team Lead giữ final acceptance.
Ngày mở: 2026-09-05. Owner: project owner; executor opening: Codex.
Authority: `TL-AOS18-PHASE-OPENING-MATERIALIZATION-2026-09-05`.
Entry baseline: `da4d287c441426efa23ed033c89a074b998d5e60`, `main`, repository
`pmtriit-91/Universal-Agent-OS`; local/remote cùng baseline, worktree sạch trước claim.

## Purpose và authority

Mục đích: học từ kết quả mà không tự sửa đổi Core một cách thiếu an toàn.
[Master roadmap](../../roadmap.md#aos-18--tự-đánh-giá-và-học-có-kiểm-soát) sở hữu
purpose, frozen architecture, sequence và exit intent. Charter chiếu chúng vào
execution boundary, không tạo roadmap hoặc analytical authority thứ hai.
[Work governance](../../work-governance-contract.md) sở hữu lifecycle/gate;
[current status](../../context/current-status.md) sở hữu current state;
[task ledger](../../../.agents/project/context/active-tasks.json) sở hữu task/owner/base.
Task opening: `aos18-phase-opening-materialization`. Không claim task S0 trong opening packet.

Mission alignment: phục vụ individual software owner/maintainer đã xác nhận trong
[Genesis](../../../.agents/project/genesis.json), giúp hiểu evidence và uncertainty
trước behavioral change, bảo toàn continuity, portability và governed autonomy.
Opening chỉ làm phase recoverable từ repository; không chứng minh learning capability
đã tồn tại, không tạo mới constitution hoặc thay thế capability authority hiện có.

## Phase essence và outcomes

**PHASE ESSENCE:** analytical claim hữu hạn, có thể review từ canonical execution
evidence về outcome, recurring pattern và chất lượng routing/plan/memory; uncertainty
được bảo toàn, learning luôn non-authoritative.

**HUMAN OUTCOME:** owner hiểu observation, pattern, evidence ủng hộ/phản bác hypothesis
và phần còn `UNKNOWN` hoặc `NOT IDENTIFIABLE` trước quyết định behavioral change.

**AGENT OUTCOME:** evaluation on demand trên typed canonical subjects, tách outcome
dimensions và confounder, dùng frozen deterministic corpus; sparse irreducible fact
chỉ khi có justification; improvement input đi vào governed decision path hiện có.
Đây là intended outcome đã freeze, chưa phải achieved runtime claim của opening.

## Hai root và epistemic boundary đã freeze

Freeze authority: `TL-AOS18-PAR-02-CANONICAL-ARCHITECTURE-FREEZE-2026-09-05`.
Không redesign hoặc replay pre-activation review.

- `AOS18-PAR-ROOT-01 — EPISTEMIC SEMANTICS & CLAIM CEILING`: observation/claim,
  comparability, causal ceiling và unknown trước durable learning conclusion.
- `AOS18-PAR-ROOT-02 — LEARNING NON-AUTHORITY & FAILURE ISOLATION`: evaluation,
  proposal và learning state không có authority; failure không phá ordinary continuity.

Observation/oracle result không chứng minh cause. Giữ riêng association/pattern,
hypothesis, competing explanation, discriminating evidence và causal identification
chỉ khi được biện minh; `UNKNOWN` / `NOT IDENTIFIABLE` là result hợp lệ.
Tách `execution`, `task completion`, `acceptance`, `safety/governance`, `owner outcome`;
không scalar generic success/failure label. Typed canonical subject không đồng nhất
một task với một analytical episode và không tạo subject authority mới.
`REPEATED_OBSERVATION`, `RECURRING_PATTERN`, `RECURRENCE_RATE_OR_PREVALENCE` khác nhau;
pattern cần comparability/dedup/version/confounder; rate cần denominator/exposure,
thiếu thì `UNKNOWN`, không hardcode N. Giữ riêng oracle result, evaluator relation,
ancestry/correlation, human review, causal confidence; `INDEPENDENT` chỉ trong declared
evaluation-specific envelope, nếu không `UNKNOWN` / `CORRELATION_NOT_ESTABLISHED`.

## Durability, privacy và failure isolation

Mặc định derive on demand từ canonical evidence. Không universal Observation Record,
learning control plane, approval authority riêng hoặc direct learning-to-policy path.

```text
canonical authority -> read-only/on-demand evaluation
-> optional justified sparse analytical evidence
-> existing governed plan/challenge/decision -> existing task/mutation/release authority
```

`evaluation != acceptance`; `proposal != decision`; `score != routing policy`;
`finding != task authority`; `shadow pass != release`.

Candidate fact được phân loại `DERIVABLE_LATER`,
`MUST_CAPTURE_CONTEMPORANEOUSLY_IF_CLAIM_DEPENDS_ON_IT`, `MAY_REMAIN_UNKNOWN`,
`UNNECESSARY`. Sparse persistence cần chứng minh irreducibility, material dependency,
không thể an toàn giữ unknown và privacy cost hợp lý. **Không durable analytical
schema/storage hoặc engine trước D0**; D0 decision không tự thay task/mutation authority.

**MINIMIZE BEFORE COLLECTION**: áp đúng allowlist/denylist trong roadmap, không raw
conversation/prompt, chain-of-thought, secrets, task title, arbitrary literal path,
error dump, account/session IDs hoặc broad future-proof telemetry. Privacy review cả
feature combination; unknown tốt hơn collection không được biện minh. Model/host/session
chỉ là confounder, không identity/authority; không account census hoặc tracking mới.

Learning fail closed cho claim; missing/corrupt/stale analytical state không trở thành
dependency chặn boot, normal task continuation, mutation authority, orchestration
recovery, rollback hoặc release rollback. Learning index không là boot authority.
Shadow ưu tiên frozen synthetic/adversarial corpus; không reconstruct original prompt
hoặc thêm prompt logging. Counterfactual route không chứng minh task outcome.
`ROUTER-SEM-01` là seed có synthetic wrong-selection evidence; field impact
`UNKNOWN / NOT VERIFIED`; resolver không là oracle của chính nó và không bị sửa ở opening.

## Finite execution graph

```text
S0 Authority Reuse Map
-> S1 Epistemic Contract
-> S2 Irreducible Field + Privacy Proof
-> D0 Architecture / Durability Decision Gate
-> I1 Smallest falsifiable ROUTER-SEM-01 read-only evaluator over frozen corpus
-> I2 Routing/plan/memory diagnosis after observability contract holds
-> G1 Proposal into existing governed decision path
-> G2 Privacy / recovery / learning-failure isolation
-> V1 Shadow/regression + Cumulative Phase Review
```

Đây là phase sequence đã freeze, không phải executable task graph chín node được
claim cùng lúc. Trước execution, áp Capacity Gate và sub-plan hữu hạn theo governance;
node sau chỉ đi tiếp khi predecessor evidence/decision đủ và có matching authority.
Opening không implement S0, telemetry, evaluator, schema/storage, engine, routing,
policy/Core behavior; không AOS-19 work hoặc reopen AOS-17.

## Entry gate và review model

Cumulative entry gate: **PASS_AFTER_REMEDIATION** được carry forward trong declared
local envelope, không quảng bá thành hosted/release readiness. Evidence:

- [AOS-17 final phase-exit review](../aos-17/analysis/aos17-w6-final-phase-exit-review.md)
  và [machine receipt](../aos-17/evidence/aos17-w6-final-phase-exit-review.json),
  SHA-256 `5319913e72153de0a788fb82858f7c5cd9cf9f27beb435f2dd4a5d7f4d41e87d`;
- [Team Lead final acceptance](../aos-17/decisions/team-lead-final-acceptance.md):
  AOS-17 accepted/closed, zero blocker và zero unowned material finding;
- post-phase delta: [process remediation evidence](../../evidence/process-remediation.md)
  được Team Lead accept local baseline `7564922f`; F01/F02 reconciliation tại entry
  HEAD chỉ đổi status và generated Context, không đổi implementation;
- current Lifecycle BOUND, confirmed Genesis, Context FRESH trước opening claim;
  accepted commits là ancestor của entry HEAD. Reuse settled architecture/verification;
  không suy historical PASS thành independent current runtime proof mới.

Unresolved: hosted/canonical release thuộc project owner/AOS-19 (`AOS17-W6-D2`);
`VERIFY-HARNESS-01` low/nonblocking; 23 historical Context warnings không claim resolved;
process-remediation justified deferrals giữ owner/gate trong report, không chặn opening.
V1 cumulative PASS_AFTER_REMEDIATION đã được Team Lead accept; gate lại khi evidence/authority bị invalidated hoặc
trước phase release/final handoff/dependent phase opening theo governance.

Review adaptive theo risk và marginal information gain; không fixed reviewer council.
Independent review chỉ khi risk/uncertainty cần, relation phải khai báo; correlated
self-review không thành independent proof. Opening dùng final diff/authority review,
không triệu tập reviewer chỉ vì phase mở. Test/evaluation không tự là acceptance.

## Exit, stop và next action

Exit intent giữ đúng roadmap: OS giải thích failure, recurrence và evidence hỗ trợ
improvement trong causal ceiling; proposal/eval reviewable, không âm thầm đổi policy.
Để đóng phase cần V1 shadow/regression, privacy/recovery/failure-isolation evidence,
Cumulative Phase Review PASS/PASS_AFTER_REMEDIATION và governed acceptance/handoff;
unknown được giữ rõ, không manufactured certainty. Opening chưa đạt exit gate.

`STOP_AND_REPORT` khi local/remote/base/owner/scope drift, task conflict, authority
không current, gate thiếu/REMEDIATION_REQUIRED, frozen-root contradiction, durable
schema trước D0, privacy justification thiếu, claim vượt evidence hoặc learning bắt
đầu điều khiển policy/ordinary continuity. Capacity vượt trần: `STOP_AND_SPLIT`.
Team Lead adjudication khi material architecture/authority/claim conflict không thể
giải quyết trong frozen scope; không tự nâng risk ceiling hoặc mở phase kế tiếp.

**Current execution: S0 → S1 → S2 → D0 → I1 → I2 → G1 → G2 → V1 hoàn tất trong local envelope.**
Actual capability: read-only routing evaluator, bounded plan/memory/recurrence diagnosis,
reviewable proposal vào existing governed service. Human outcome: phân biệt observed
mismatch/source gaps và phần unknown trước quyết định thay đổi; agent output không cấp authority.
D0 zero persistent analytical state; frozen roots và purpose/exit intent giữ nguyên.
**Next canonical action: Team Lead AOS19 pre-opening currentness / admission audit.**
AOS18 accepted/closed theo Team Lead; AOS19 UNOPENED. ROUTER-SEM-01 giữ NONBLOCKING
governed proposal, field impact UNKNOWN, causal improvement NOT IDENTIFIABLE. Opening evidence bên dưới giữ historical opening scope;
current completion evidence thuộc cumulative review/handoff, không opening receipt.

Opening envelope: một outcome, ba semantic paths (charter, current-status, roadmap),
source/test/data growth 0, docs growth tối đa 220 dòng; primitive need/max paths 3,
source_test_lines 0, cases 2, seconds 120, concurrency 1, allocated 0. Hai fixture
governance có timeout 30s, zero retry; targeted link/scope/root-byte checks và Final
Review trước commit. Generated claim/refresh/handoff qua Context transactions: exact
plan paths được inventory trước apply, gồm active ledger, manifest, hot/warm/cold nếu
plan cần, Project Memory projection, terminal receipt/index/segment; không chỉnh tay.
Checkpoint: opening content → Context refresh/continue/handoff → commit/push clean.

Final Review opening: PASS; docs/phase governance fixtures 2/2 PASS, link check PASS,
frozen roadmap architecture bytes không đổi, source/test/data delta 0. Review chỉ
chứng minh opening materialization, không S0 completion hoặc phase acceptance.
