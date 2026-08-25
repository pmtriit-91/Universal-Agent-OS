# AOS17-R2 — Kế hoạch remediation canonical provenance và admission

Trạng thái: **R2 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2 AUDIT**

Authority mở lane: Team Lead Full Goal
`TL-AOS17-R2-FULL-GOAL-2026-08-25`, được kiểm lại tại exact HEAD
`9af11ab5ade5e2a3757df0dba568b2cdac56d252`. Packet sở hữu intent và causal
adjudication; Context Memory task ledger vẫn là executable task authority. Current
AOS-17 status là **REMEDIATION_REQUIRED — POST-EXECUTION CANONICAL PROVENANCE /
ADMISSION / CONTEXT-PROJECTION GAPS**. R1 vẫn là historical implemented evidence,
không phải terminal acceptance authority. AOS-18 chưa mở.

## Independently reproduced baseline

Codex tái hiện bảy negative observation bằng isolated current-source runtime trước
mutation:

1. caller-nominated task base được authority chấp nhận dù service Git HEAD khác;
2. graph với sai `source_commit` và `source_ledger_sha256` vẫn được build;
3. synthetic graph được canonical `ready_set` chấp nhận;
4. hai public lease issue cùng task với `existing=[]` đều nhận generation `1`;
5. fabricated schema-valid lease/attempt/validation mang real authority hash vẫn đạt
   completion eligibility;
6. schema-valid nhưng non-admitted graph vẫn được `plan_state` chấp nhận;
7. fabricated orchestration records vẫn đi qua recovery surface.

Context doctor đồng thời trả `FRESH`, nhưng hot `current-phase` projection vẫn nói
`COMPLETE / LOCAL_VERIFIED_BASELINE`, trái charter/current-status tại cùng HEAD.
Đây là ROOT-C đã biết; G0 chỉ sửa qua canonical Context transaction.

## Causal boundary

R2 sửa đúng ba root:

- **ROOT-A — canonical provenance/currentness**: Context currentness, graph provenance
  và canonical readiness không do caller tự định nghĩa;
- **ROOT-B — canonical admission/membership**: lease, attempt, validation, completion,
  persistence và recovery phải bind admitted lineage;
- **ROOT-C — current-state projection drift**: boot projection không vượt canonical
  phase ceiling.

Dependent manifestations gồm fabricated execution chain, synthetic canonical graph
và bypass canonical validation construction. Raw `attempt.succeeded`, global retry
depth, independently-derived global state hash, real-world validator independence,
semantic conflict detection và byte/Git-object attestation không phải R2 blocker.

Ngoài scope: cryptographic signing/PKI, distributed consensus/lock/scheduler, host
adapter, real-agent field proof, AOS-18+, UI, NotebookLM product work, installer,
vendor/model integration và publication. Hosted CI không được dispatch.

## Finite graph và subplan

`G0 → A1 → A2 → B1 → B2 → B3 → E1 → E2 → E3`

- S0 governance/continuity: G0;
- S1 canonical provenance: A1 → A2;
- S2 canonical admission: B1 → B2 → B3;
- S3 evidence/review: E1 → E2 → E3.

Parent này chỉ là coordination index. Mỗi node phải có fresh HEAD, đúng một task
claim, exact scope, Capacity/root-cardinality replay, negative reproduction, focused
verification, Final Review, content commit, durable handoff và Context refresh.

G0 đến B3 đã có content checkpoint, Final Review và durable handoff. E1 đã ghi fresh
local machine evidence cho đủ ma trận R2, R1 regression, orchestration `328/328`,
behavioral `67/67` và offline portability `83/83` tại
[`../evidence/aos17-r2-remediation-verification.json`](../evidence/aos17-r2-remediation-verification.json).
Kết quả này chỉ mở E2; chưa tạo phase completion, hosted PASS, verified release hoặc
AOS-18 authority.

E2 current cumulative review tại opening base `702375ae` đã falsify đúng normative
historical range, R1 và toàn R2; fresh orchestration `328/328` cùng package/update
`5/5` không phát hiện material defect mới ngoài R2. Verdict
`PASS_AFTER_REMEDIATION` chỉ mở E3. Hot Context đã đúng authority ceiling nhưng còn
progress narration “G0 active”; E3 phải supersede qua canonical Context transaction.

| Node | One bounded outcome | Provisional non-generated scope | Capacity envelope | Acceptance checkpoint |
| --- | --- | --- | --- | --- |
| G0 | Activate R2 và sửa current-phase projection | new plan, charter, roadmap, current status | 4 docs; ≤320 positive lines; 0 executable case | Canonical Context projection khớp phase ceiling; G0 handoff |
| A1 | Canonical Context currentness authority | `service.py`, `authority.py`, Context facade reuse, focused authority/service tests | ≤420 source/test lines; ≤10 cases | False caller currentness fail; claim checkpoint vẫn pass |
| A2 | Canonical graph provenance và readiness | service, graph only if required, thin adapters, authority/service/adapter/adversarial tests | ≤460 lines; ≤12 cases | Wrong commit/digest/synthetic canonical graph fail |
| B1 | Canonical race-safe lease admission | service, existing transaction/state helpers, lease/service/adversarial tests | ≤420 lines; ≤10 cases | Incomplete caller view không tạo dual active lease |
| B2 | Canonical admission lineage | service, focused completion/validation/service tests | ≤480 lines; ≤14 cases | Fabricated lease/attempt/validation fail; valid chain completes |
| B3 | Authority-aware persistence/recovery/adapters | service, contracts if needed, adapter/transaction/recovery tests | ≤500 lines; ≤16 cases | Non-admitted state không thành canonical truth; byte recovery giữ nguyên |
| E1 | Fresh R2 adversarial evidence | new machine evidence plus bounded phase/status references | 0 source/test; ≤240 docs lines; ≤48 KiB data | Required 12-case matrix + R1 regressions + full local suites |
| E2 | Cumulative/Final Review | current cumulative review Markdown/JSON plus phase/status links | 0 source/test; ≤360 docs lines; ≤48 KiB data | Correct historical range + R1 + R2; no new material outside scope |
| E3 | Terminal R2 handoff | handoff, charter, roadmap, current status | ≤140 docs lines; generated Context separate | Max status R2 remediation implemented awaiting Team Lead audit |

Các scope successor là provisional và chỉ được thu hẹp hoặc mechanically split sau
fresh inventory. Nếu cần schema/ownership architecture mới, cryptographic attestation,
distributed/host/AOS-18 scope hoặc weakening gate, phải `STOP_AND_REPORT`.

## Architecture challenge và alternatives

- **Currentness**: reuse Context Memory `validate_manifest` và claim-checkpoint
  semantics; bác bỏ raw `task.base_commit == Git HEAD` vì tạo false negative trên
  durable claim edge; bác bỏ caller snapshot vì ambient authority.
- **Graph/readiness**: canonical surface phải authenticate provenance. Pure arbitrary
  graph chỉ có thể tồn tại dưới explicit simulation semantics; không được ngụy trang
  thành project readiness.
- **Lease admission**: pure `issue_lease(existing, …)` vẫn là deterministic primitive;
  public service sở hữu authoritative state và transaction lock. Không tạo distributed
  database hoặc generic framework.
- **Admission lineage**: dùng canonical persisted membership/content identity trong
  application-owned orchestration state; không nâng evidence descriptor thành PKI hay
  real-host attestation.
- **Recovery**: tách byte restoration khỏi semantic re-admission. Rollback fidelity
  không tự cấp canonical truth cho state mà current authority từ chối.

Material risks: state/lock race, claim-checkpoint false rejection, simulation/canonical
API ambiguity, backward compatibility và recovery overclaim. Mỗi risk thuộc node sở
hữu và phải có focused concurrent/failure tests. Rollback là revert node content commit
cùng canonical Context handoff; transaction primitives không được rewrite.

## Terminal bound

E3 chỉ được đặt
`R2 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2 AUDIT`. Không tự đặt
`COMPLETE`, current `LOCAL_VERIFIED_BASELINE`, Team Lead `FINAL REVIEW PASS`,
`VERIFIED RELEASE` hoặc mở AOS-18.

E3 terminal artifact: [`../handoff.md`](../handoff.md). Canonical Context phải phản
chiếu đúng trần này và active task count `0` sau durable handoff/refresh.
