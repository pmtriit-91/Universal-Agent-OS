# AOS-17 — Parent index và finite decomposition

Trạng thái: **ACTIVE INDEX — AOS17-R1 REMEDIATION_REQUIRED; G0 active**

Tài liệu này là parent index, không phải task database. Context Memory task ledger
giữ active/terminal task authority. Mỗi subplan tối đa tám executable node và ba
dependency level nội bộ.

## Global execution contract

- Một active task, một behavior concern, một exact writable scope tại một thời điểm.
- Source/test task ≤ `500` positive net line, ≤ `12` non-generated path, ≤ `20`
  focused case; vượt trần là `STOP_AND_SPLIT`.
- Mỗi node có Capacity, acceptance, verification, Final Review, content commit,
  handoff và Context Memory refresh riêng.
- Long verification dùng versioned per-case/per-shard timeout hiện hành, heartbeat
  `5s`, process-tree kill và zero automatic retry. Default giữ `120s`; existing
  registry exceptions tối đa `300s` behavioral case và `180s` portability shard
  không cấp quyền nới thêm hoặc đổi restore shard `120s`. Mọi timeout mutation là
  task exact-scope riêng. Retry task/runtime luôn là explicit attempt mới.
- Generated manifest/projection/receipt được ghi rõ nhưng không dùng để che scope
  growth. Hosted dispatch chỉ xuất hiện trong release subplan khi thật sự cần.
- Với mọi row mutate ít nhất một release-owned path, exact writable scope là hợp hữu
  hạn của path ghi trong row và `.agents/_manifest/base-release-manifest.json`; đây
  là generated integrity path bắt buộc, không tăng non-generated path count. Row
  docs-only/application-owned không tự nhận manifest scope.

## R1 — Current remediation lane

Claim `COMPLETE — LOCAL-VERIFIED BASELINE; FINAL REVIEW PASS` là historical và bị
đình chỉ như current completion authority sau fresh composition audit. Current graph
là `G0 → A1 → A2 → (D, F tuần tự) → B1 → B2 → E1 → E2 → E3`; chi tiết concern,
provisional exact scope, Capacity, acceptance, verification, Final Review và handoff
nằm tại [AOS17-R1 remediation plan](aos17-r1-remediation-plan.md).

Chỉ G0 đang active. Mọi successor scope là provisional đến fresh-base Capacity
replay và canonical claim riêng; không successor nào được tự động activate. Hosted
dispatch bị cấm và AOS-18 vẫn unopened.

## W0-P1 — Phase opening

Dependency: transition gate handoff `handoff-5327d9cb2db1e2c3e4ee57c9`.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W0-P1-T1 | roadmap, current status, charter, opening challenge, parent index, opening evidence | Revise semantics; bind Genesis/gate; finite decomposition; Capacity; Final Review | `PASS`/`PASS_AFTER_REMEDIATION`, zero source/test/manifest mutation; handoff before W1 |

Envelope: `6` non-generated docs/data path; `0` source/test line; `0` executable case;
≤ `900` positive net documentation line; machine JSON ≤ `16 KiB`; zero hosted
dispatch và zero manifest rebuild.

## W1-P1 — Domain inventory và authority decision

Dependency: W0 handoff. Ba product node tuần tự; một remediation node docs-only đã
được chèn sau Capacity Gate để sửa exact scope mà không đổi outcome W1.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W1-P1-T1 inventory | `docs/evolution/aos-17/analysis/w1-domain-inventory.md`, `docs/evolution/aos-17/decisions/w1-authority-storage-decision.md`, charter, parent index, current status | Inventory ledger/transaction/routing/adapter; freeze root cardinality and ownership; choose storage | Zero source mutation; no second task DB/router; explicit rejected alternatives |
| W1-P1-T2 schemas — superseded before mutation | Bốn schema và focused test như dưới nhưng thiếu generated Core manifest | Capacity Gate phát hiện lifecycle sẽ mất `BOUND`; handoff `handoff-336785f1ab59135b0c12cfec` | `STOP_AND_SPLIT`; zero source/schema mutation |
| W1-P1-T2R manifest-bound replacement | `.agents/core/contracts/orchestration-graph.schema.json`, `orchestration-lease.schema.json`, `orchestration-attempt.schema.json`, `orchestration-validation.schema.json`, `.agents/_tools/multi_agent_orchestration/test_schema_contracts.py`, `.agents/_manifest/base-release-manifest.json` | Define bounded IDs, refs, states, generation, time, evidence and correlation enums; rebuild authorized working manifest | ≤360 source/test lines; ≤48 KiB schema; ≤20 cases; private/oversized/invalid payload rejected; lifecycle `BOUND` |
| W1-P1-T3 authority | `.agents/_tools/multi_agent_orchestration/contracts.py`, `authority.py`, `topology.json`, `test_authority.py`, `.agents/_tools/module-topology-index.json`, current status | Bind ledger task IDs, Genesis/Binding, capability facts and acceptance oracle; register one-way owners | ≤420 lines; missing/stale/conflicting task/authority fails closed; no scheduler yet; topology index valid |

## W2-P1 — Dependency graph và assignment

Dependency: W1 handoff. Ba node tuần tự.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W2-P1-T1 graph | `.agents/_tools/multi_agent_orchestration/graph.py`, `test_graph.py` | Normalize finite DAG; cycle/missing/self dependency; ready/blocked projection; deterministic hash | Same input → same graph/ready set; invalid dependency fail closed; ≤420 lines, ≤18 cases |
| W2-P1-T2 capacity | `.agents/_tools/multi_agent_orchestration/capacity.py`, `test_capacity.py` | Bind task need, path/line/case/time budget and concurrency ceiling | Over-capacity rejected before assignment; no implicit elastic budget; ≤360 lines |
| W2-P1-T3 assignment | `.agents/_tools/multi_agent_orchestration/assignment.py`, `test_assignment.py` | Match declared need to capability/availability; deterministic tie-break; unsupported disposition | No host/model authority; same facts → same recommendation/reason; ≤420 lines, ≤18 cases |

## W3-P1 — Lease và attempt lifecycle

Dependency: W2 handoff. Ba node tuần tự.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W3-P1-T1 lease | `.agents/_tools/multi_agent_orchestration/leases.py`, `test_leases.py` | Issue/renew/expire/revoke/reclaim; bind task/scope/base/owner/generation/time | Active overlap impossible; clock/duplicate heartbeat/stale generation fail closed; ≤480 lines |
| W3-P1-T2 attempt | `.agents/_tools/multi_agent_orchestration/attempts.py`, `test_attempts.py` | Pending/running/blocked/failed/cancelled/succeeded transition; budget/timeout | Illegal transition rejected; terminal immutable; evidence/risk retained; ≤440 lines |
| W3-P1-T3 cancel/retry | `.agents/_tools/multi_agent_orchestration/retry.py`, `test_retry.py` | Explicit cancel reason; zero default retry; successor attempt with new tuple/reason | Blind replay rejected; cancellation not success; predecessor chain preserved; ≤360 lines |

## W4-P1 — Durability, validation và conflict

Dependency: W3 handoff. Ba node tuần tự.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W4-P1-T1a transaction primitive | `.agents/_tools/multi_agent_orchestration/transactions.py`, `test_transactions.py` | Plan/apply with HEAD/state guards, shared stable lock, backup, atomic replace, receipt | No write before confirm; stale/tamper/partial write fail; ≤460 lines |
| W4-P1-T1b transaction integration | `.agents/_tools/multi_agent_orchestration/service.py`, `test_service_transactions.py`, `topology.json`, `.agents/project-template/orchestration/.gitkeep` | Integrate canonical service and application/runtime storage boundary | Project data excluded from release; adapter cannot bypass service; ≤420 lines |
| W4-P1-T2 recovery | `.agents/_tools/multi_agent_orchestration/recovery.py`, `test_recovery.py` | Interrupted create/update, stale lock, rollback, orphan lease/attempt recovery | Declared critical set restores byte/state deterministically; invalid backup rejected; ≤460 lines |
| W4-P1-T3 validation/conflict | `.agents/_tools/multi_agent_orchestration/validation.py`, `conflicts.py`, `test_validation_conflicts.py` | Bind oracle/provenance/correlation; merge evidence refs; create resolution plan | False independence rejected; evidence conflict blocks; no semantic auto-merge; ≤500 lines, ≤20 cases |

W1 inventory đã split W4-P1-T1 trước source mutation vì transaction và service có
authority/focused shard khác nhau. Nếu T1a/T1b vẫn vượt envelope, tiếp tục
`STOP_AND_SPLIT`; W4-P1-T2/T3 vẫn blocked.

## W5-P1 — Service và adapters

Dependency: W4 handoff. Bốn node tuần tự; inventory có thể loại host adapter nếu
runtime không có witnessed primitive.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W5-P1-T1 service | `.agents/_tools/multi_agent_orchestration/service.py`, `test_service.py`, `topology.json`, `test_authority.py` | Expose graph/assign/lease/attempt/validate/transaction through one service | Domain modules không bị adapter gọi vòng; reason semantics parity; ≤420 lines |
| W5-P1-T2 CLI/MCP | `.agents/_tools/agent_os_cli.py`, `.agents/_tools/agent_os_mcp_server.py`, `.agents/_tools/multi_agent_orchestration/test_cli_mcp.py` | Thin read/plan/apply commands; explicit confirmation for writes | No ambient authority; same service result; ≤420 changed lines, ≤18 cases |
| W5-P1-T3 routing | `.agents/routing/capability-registry.json`, `.agents/routing/workflow-registry.json`, `.agents/workflows/planner.md`, `.agents/workflows/reviewer.md`, `.agents/_tools/multi_agent_orchestration/test_routing.py` | Route orchestration intent; preserve reviewer and AOS-16 decision boundary | One router; no automatic spawn; registry sync pass; ≤260 lines |
| W5-P1-T4 witnessed host boundary | `docs/evolution/aos-17/evidence/host-boundary-verification.json`, `docs/evolution/aos-17/phase-charter.md`, `docs/context/current-status.md`; adapter path chỉ bằng replacement task sau evidence | Recheck versioned client/runtime contract; current inventory records no spawn/cancel protocol | Default `NOT_ACTIVATED`; unsupported host fails closed; no host-global mutation hoặc chat-capability inference |

## W6 — Evidence, review, release và handoff

Dependency: W5 handoff.

### W6-P1 — Integrated evidence

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P1-T1 adversarial concurrency | `.agents/_tools/multi_agent_orchestration/test_adversarial.py`, `docs/evolution/aos-17/evidence/adversarial-verification.json` | Overlap race, cycle, stale base, lease expiry, duplicate heartbeat, invalid validation, conflict | Declared matrix pass; zero observed critical failure only in envelope; ≤20 scenarios |
| W6-P1-T2 recovery/portability | `.agents/_tools/multi_agent_orchestration/test_portability_recovery.py`, `docs/evolution/aos-17/evidence/portability-recovery-verification.json` | Agent loss, orphan attempt, interrupted write, CRLF/path/symlink, clean clone, package preservation | 100% declared critical set recovery; application data preserved; no hosted claim |
| W6-P1-T3 initial aggregate — handed off `STOP_AND_SPLIT` | `.agents/evals/agent-os-evals.json`, `docs/evolution/aos-17/evidence/local-aggregate-verification.json`, `docs/context/current-status.md`, generated manifest | Register bounded shards; consume one 68-case tuple; triage two outer timeout failures | Registry `68`, focused `2/2`, initial `66/68`, one attempt, zero retry; no aggregate PASS claim; durable replacement scopes |
| W6-P1-T3a planner envelope — handed off | `.agents/evals/agent-os-evals.json`, local aggregate evidence, current status, generated manifest | Bind only `update-planner-preservation` to witnessed `120s` ceiling | Canonical selected eval `1/1`; command/global default/retry unchanged; Core/doctor pass |
| W6-P1-T3b composite local acceptance — handed off `STOP_AND_SPLIT` | phase decomposition plan, local aggregate evidence, current status | Consume one bounded aggregate tuple, fail fast before standalone portability, record exact new timeout and split planning from mutation | Bounded eval observed `66/67`; only `project-genesis-derived-lifecycle` hit default `30s`; portability `NOT_RUN_FAIL_FAST`; attempt one, zero retry; no aggregate PASS claim |
| W6-P1-T3c remediation subplan — handed off | phase decomposition plan, `w6-local-acceptance-remediation.md`, local aggregate evidence, current status | Create two-node finite remediation plan with exact scope/capacity/acceptance/verification/review/handoff | Docs-only; T3d envelope then T3e fresh composite; no registry/source mutation |
| W6-P1-T3d Genesis lifecycle envelope — handed off | registry, local aggregate evidence, current status, generated manifest | Bind only `project-genesis-derived-lifecycle` to explicit `120s`; selected canonical verification | `1/1`, one attempt, zero retry; command/global policy unchanged; Core/lifecycle pass; handoff `handoff-c1ecee77136aae974978257b` |
| W6-P1-T3e fresh composite acceptance — handed off | phase plan, remediation subplan, local aggregate evidence, current status | New invocation A `67/67`, then B portability `83/83`; union and doctors | Local declared envelope `68/68`; zero retry/hosted claim; durable handoff `handoff-b7840588d58e8f03952eb427` opened W6-P2 |

T3b dùng composite pattern đã versioned trong CI, không xóa case
`continuity-offline-portability` khỏi registry và không làm yếu per-shard watchdog.
Nó thay một outer ceiling không biểu diễn đúng mười một sequential shards bằng hai
terminal invocation độc lập, có fail-fast và evidence riêng. Một failure tiêu thụ
tuple T3b; vì invocation đầu dừng ở `66/67`, invocation portability không chạy.
T3c phải tạo subplan replacement trước mọi registry mutation; không rerun mù hoặc
âm thầm tăng timeout trong task đã fail.

Fresh T3e tuple tại HEAD `2569329894304ffd5af7fd7cbe582c18ed4e690d`
đã pass invocation A `67/67` và standalone portability B `83/83` trên đủ `11`
shard, attempt một, zero automatic retry. Union cover đủ `68/68` registry case;
đây chỉ là local declared envelope, không phải hosted, multi-platform, field maturity
hoặc AOS-18 authority.

Chi tiết Capacity, subtasks, verification, Final Review và handoff của T3d/T3e nằm
tại [W6 local acceptance remediation](w6-local-acceptance-remediation.md).

### W6-P2 — Current cumulative review

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P2-T1 historical gate | `docs/evolution/aos-17/analysis/cumulative-phase-review.md`, `docs/evolution/aos-17/evidence/cumulative-phase-review.json`, `docs/evolution/aos-17/phase-charter.md`, `docs/roadmap.md`, `docs/context/current-status.md` | Review all workstreams/receipts/source/evals through `c66b3a5`; architecture challenge; findings ownership | Accepted historical `PASS_AFTER_REMEDIATION`; stale for release after later material remediation/failure evidence |
| W6-P2-T1k current re-review | `docs/evolution/aos-17/analysis/cumulative-phase-review.md`, `docs/evolution/aos-17/evidence/cumulative-phase-review.json`, `docs/evolution/aos-17/phase-charter.md`, `docs/roadmap.md`, `docs/context/current-status.md` | Reconcile every commit and durable receipt after `c66b3a5`, T1j local PASS/hosted pre-execution failure, Owner Directive và exact Local-Verified claim boundary; resolve canonical reviewer | `PASS`/`PASS_AFTER_REMEDIATION`; zero blocker và zero unowned material finding; hosted gap chỉ defer với owner `project owner`, target `AOS-19` và finite acceptance trong decision `AOS17-W6-D2` |

### W6-P3 — Local-Verified Baseline và terminal handoff

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P3-T1 legacy release family | `.agents/_manifest/base-release-manifest.json`, `docs/evolution/aos-17/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Earlier attempts T1/T1c/T1f and direct T1i edge are consumed or superseded; preserve immutable failure evidence | Không claim release từ partial pass hoặc stale cumulative gate |
| W6-P3-T1h1c charter trigger sync | `docs/evolution/aos-17/phase-charter.md`, `docs/evolution/aos-17/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Mark `c66b3a5` historical/stale for release; bind T1j evidence then W6-P2-T1k as next cumulative trigger | Charter/roadmap/status agree; zero source/manifest/hosted mutation; separate handoff before T1j |
| W6-P3-T1j fresh evidence | `docs/evolution/aos-17/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Pin clean source; fresh local `67/67 + 83/83`; exactly one hosted Ubuntu/macOS/Windows tuple; no manifest mutation | All jobs pass exact freeze, attempt one, zero retry; evidence-only handoff, otherwise consume and split |
| W6-P3-T1m governance amendment | decision `AOS17-W6-D2`, parent/child plans, release evidence, charter, roadmap, current status | Bind Owner Directive; challenge classification; supersede immediate T1j1/T1l edge; define T1k → T1n → T2 and AOS-19 defer | Zero source/test/workflow/manifest mutation or hosted dispatch; explicit non-release claim; Final Review + durable handoff |
| W6-P3-T1l guarded release — deferred | Existing four-path release scope, not current-claimable | Preserve canonical two-commit contract; move hosted promotion to AOS-19 after quota restoration and fresh tuple | `DEFERRED`, not verified/released; no manifest mutation in AOS-17 closeout |
| W6-P3-T1n local baseline package | release evidence, roadmap, current status | Require accepted current T1k; replay local Core/package/update/preservation/provenance-with-working-baseline gates; record hashes | Local gates pass; `verified_release=false`; zero hosted dispatch/source/test/manifest mutation |
| W6-P3-T2 terminal | `docs/evolution/aos-17/handoff.md`, `docs/evolution/aos-17/phase-charter.md`, `docs/roadmap.md`, `docs/context/current-status.md`, Context transaction output | Require T1k + T1n handoffs; Final Review; durable receipt; zero active task; no AOS-18 opening | Local-Verified Baseline handoff; doctors pass; Git clean/pushed; hosted/canonical release explicitly deferred; AOS-18 remains unopened |

W6-P3-T1 đã `STOP_AND_SPLIT` tại handoff
`handoff-816c3ee8eabc05b37df77705`: local tuple pass nhưng committed-whitespace gate
fail trước hosted dispatch. Replacement graph tuần tự là T1a plan → T1b one-line
whitespace remediation → T1c fresh verified release. T1c sau đó `STOP_AND_SPLIT` tại
`handoff-1719068ac0b308906e057e1d`: hosted run #121 pass macOS/Windows nhưng Ubuntu
fail duy nhất adversarial concurrency case `66/67`. Successor graph là T1d plan →
T1e1 bounded diagnosis → T1e2 conditional TDD remediation → T1f fresh release.
Exact scope, capacity, acceptance, verification, Final Review và handoff nằm tại
[whitespace remediation](w6-release-whitespace-remediation.md) và
[hosted concurrency remediation](w6-hosted-concurrency-remediation.md). T1f sau đó
`STOP_AND_SPLIT` tại `handoff-380555ec45d1ed0551b4becd`: run #122 pass đầy đủ
Linux/macOS và Windows behavioral, nhưng Windows portability chỉ `76/83` do
`restore-diff-output-bound` timeout tại `120s`. Successor graph là T1g docs-only
plan → T1h1 bounded diagnosis. Diagnosis trả cause `UNKNOWN`, pressure
`STRONG_ENVELOPE_PRESSURE`, disposition `NO_MUTATION_JUSTIFIED`; T1h2 vì vậy không
claimable. Direct T1i release edge bị supersede vì gate `c66b3a5` predates material
atomic-lock remediation và later failure evidence. T1h1b thay bằng graph T1h1c
charter current-trigger sync → T1j fresh local + exactly one hosted evidence tuple,
không manifest mutation. T1j local pass nhưng hosted run #123 bị billing chặn trước
execution. Owner Directive ngày 2026-08-24 mở bounded governance amendment T1m:
W6-P2-T1k current cumulative re-review → T1n Local-Verified Baseline package → T2
terminal; T1l canonical verified release defer sang AOS-19. Exact scope,
capacity, acceptance, verification, Final Review và handoff nằm tại
[Windows restore timeout remediation](w6-windows-restore-timeout-remediation.md).
Run #123 đã consumed và không rerun. T2 terminal vẫn blocked đến accepted T1k và
T1n handoff; không node nào tạo AOS-18 authority hoặc hosted release claim.

Route này là coordination projection, được chia thành child subplan tối đa ba level:
`aos17-w6-p3-sp4-pre-evidence-authority-and-tuple` sở hữu historical T1h1c→T1j;
`aos17-w6-closeout-sp6-local-baseline-terminal` sở hữu
T1m→W6-P2-T1k→T1n→T2. Không claim nào sở hữu cả hai subplan.
T2 có envelope riêng `120` documentation line, `8192` machine-data byte, zero
source/manifest/hosted, verification budget `10m`; exact contract nằm trong Windows
restore timeout coordination index.

## Dependency summary

`W0 → W1 → W2 → W3 → W4 → W5 → W6-P1 → W6-P2 → W6-P3`.

Trong closeout W6, failure material phát sinh sau historical W6-P2 gate buộc task
DAG tạm quay lại governance lane: `W6-P3 owner decision → W6-P2 current re-review
→ W6-P3 local baseline package/terminal`. Đây là gate re-entry bắt buộc, không mở
lại workstream đã đóng và không đổi phase-level dependency order. Canonical verified
release là deferred follow-up của AOS-19, không phải output ẩn của T1n.

Không node nào được claim theo chat status. Chỉ durable predecessor handoff và fresh
Context Memory mới mở dependency kế tiếp. Inventory/final review có quyền dừng hoặc
split, nhưng không được âm thầm mở rộng phase outcome.
