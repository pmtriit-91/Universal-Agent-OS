# AOS-16 — Parent index và finite decomposition

Trạng thái: **ACTIVE INDEX — W6 hosted release remediation decomposed**

Request base: `1464b309d1bb4b94ed2a68ef6c01d41c2dea6c4f`; reconciliation base:
`cabd4b3bd7ba5865cf9dd9a718aa9fa8cd93aaaf`.

Tài liệu này là index, không phải task database. `.agents/project/context/**` giữ
active task authority; mỗi node chỉ chuyển trạng thái sau transaction/handoff riêng.

## Global execution contract

- Một active task, một behavior concern, một exact scope tại một thời điểm.
- Mỗi subplan tối đa tám executable node và tối đa ba dependency level nội bộ.
- Mỗi source task ≤ `500` non-generated source/test growth line, ≤ `12`
  non-generated path, ≤ `20` focused case; vượt trần là `STOP_AND_SPLIT`.
- Mọi potentially long command: timeout `120s`, heartbeat `5s`, kill process tree,
  zero automatic retry; tổng unsharded verification ≤ `10m`.
- `.agents/_tools` mutation phải record base root cardinality; không thêm direct-root
  name nếu thiếu committed exact-name exception.
- Mỗi node: claim → capacity admission → implementation → focused verification →
  Final Review → content checkpoint → handoff → Context Memory refresh.
- Hosted CI chỉ chạy khi evidence thật sự cần và có exact dispatch authority; không
  rerun mù quáng.

## W0 — Opening governance

Subplan `W0-P1`, dependency level `1/1`; blocker task
`aos16-w0-opening-governance` đã handoff, remediation R0/R0b đã handoff, active
closeout `aos16-w0b-opening-reconciliation` đã handoff; current task là
`aos16-w1-p1-t1-inventory`.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W0-P1-T1 | `phase-charter.md`, `opening-readiness-review.md`, `constitution-and-architecture-challenge.md`, `phase-decomposition-plan.md`, `docs/context/current-status.md` | Verify gates; reproduce blocker; challenge; write finite index; Final Review | Handed off `REMEDIATION_REQUIRED`; zero source mutation |
| W0-P1-T2 | `.agents/_tools/agent_os_genesis.py`, `.agents/_tools/project_genesis/git_evidence.py`, lifecycle test/topology, generated manifest | Enforce reachable pinned Git evidence; preserve current binding; falsify missing/unreachable/path/symlink/hash/drift cases | Handed off `PASS_AFTER_REMEDIATION`; content `9a52aed`, closeout `cabd4b3` |
| W0-P1-T3 | same five documentation paths as T1 | Reconcile current authority; rerun doctors/governance/capacity; Final Review; handoff | `PASS_AFTER_REMEDIATION` required before W1-P1-T1 claim |

Capacity envelope W0:

- non-generated paths: `5` documentation; generated claim/projection/manifest paths
  are transaction output and counted separately;
- source/test budget: `0` line, `0` path, `0` executable case;
- documentation growth budget: `900` lines; maximum file bytes `131072`;
- verification: JSON parse, documentation/governance fixtures, lifecycle, Genesis,
  Context Memory, diff/whitespace; watchdog contract toàn cục;
- Final Review boundary: fresh reread theo reviewer workflow trên exact W0 diff;
- checkpoint/handoff: one content commit, one durable handoff, one refresh.

W0 initial review giữ `0` source/test mutation và phát hiện lifecycle gap. R0 first
attempt bị Capacity Gate buộc split; R0b đóng gap trong bounded module. W0b phải
chứng minh đồng thời current-status accurate, Genesis confirmed, lifecycle BOUND và
Context Memory FRESH trước khi successor được claim; parent index không tự cấp quyền.

## W1 — Domain và authority contracts

Subplan `W1-P1`, tối đa `3` task, depth `2`; chỉ claim sau W0 handoff.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W1-P1-T1 inventory | `docs/evolution/aos-16/analysis/w1-domain-inventory.md`, `docs/evolution/aos-16/decisions/w1-authority-and-storage-decision.md`, charter/index/current-status | Inventory existing transaction/schema/CLI/MCP patterns; freeze ownership/path/cardinality; reject competing authority | Accepted; zero source/test mutation; durable handoff pending |
| W1-P1-T2 schemas | `.agents/core/contracts/governed-reasoning-request.schema.json`, `governed-plan-receipt.schema.json`, `governed-challenge-receipt.schema.json`, `governed-decision-receipt.schema.json`, `governed-reasoning-policy.schema.json`, `.agents/_tools/governed_reasoning/test_schema_contracts.py` | Define bounded primitives; enforce enums/cardinality/hash/time; schema fixtures | ≤360 source/test lines, ≤48 KiB data, ≤20 cases; malformed/oversized/private payload rejected |
| W1-P1-T3 shared authority | `.agents/_tools/governed_reasoning/contracts.py`, `authority.py`, `topology.json`, `test_authority.py`, `docs/context/current-status.md` | Bind Genesis/Binding/composite policy/source; classify fact/assumption/unknown; conservative irreversibility | ≤420 source/test lines, ≤18 cases; missing/stale/conflicting authority fail closed; no decision engine yet |

W1-P1 đã durable handoff tại `handoff-483d4e4eb16eef7f9f07617b`. Một remediation
documentation-only `W1-P2-T1` đồng bộ charter, decomposition index và current status;
nó không thêm behavior node, không đổi W2 dependency và phải handoff riêng trước khi
claim W2-P1-T1.

## W2 — Planning, critic, ranking và stop policy

Subplan `W2-P1`, tối đa `3` task, depth `3`; chỉ claim sau W1 handoff.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W2-P1-T1 plan normalizer | `.agents/_tools/governed_reasoning/planning.py`, `test_planning.py`, `.agents/evals/governed-reasoning-adversarial.json` | Normalize goal hierarchy/options/evidence; enforce bounds; compute deterministic plan hash | Same input → same plan; missing goal/evidence/budget fails |
| W2-P1-T2 critic | `.agents/_tools/governed_reasoning/challenge.py`, `test_challenge.py` | Require counterexample/finding/remediation; disclose independence/correlation; prevent self-authority | Correlated critic disclosed; unsupported pass rejected |
| W2-P1-T3 decision | `.agents/_tools/governed_reasoning/decision.py`, `policy.py`, `test_decision.py`, `test_policy.py` | Deterministic ranking; rejection rationale; retry/stop; proceed/escalate/block | Constitution conflict blocks; low-confidence/irreversible escalates; false-negative and excessive escalation measured separately |

W2-P1 đã hoàn tất tuần tự: planning handoff
`handoff-a4215e9e705fb33fa5a74d3d`, critic handoff
`handoff-233bbfd9f941974d79138a5f`, decision/policy handoff
`handoff-b2d5ad9eafffc21690781373`. Acceptance của T3 được diễn giải theo active
policy: irreversible thiếu matching approval phải `block`; unknown reversibility và
low confidence `escalate` hoặc `block` theo restrictive overlay. Score không thể
override authority/challenge và stop xóa autonomous retry budget.

Subplan remediation `W2-P2` giữ depth riêng và không thêm product behavior:

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W2-P2-T1 | topology, charter, decomposition index, current status, manifest | Inventory topology/state drift | `STOP_AND_SPLIT` tại `handoff-7983d42c49665c886bf51519`: owner shard nằm ngoài scope; zero production mutation |
| W2-P2-T1a | topology, `test_authority.py`, charter, decomposition index, current status, manifest | Reconcile six W1/W2 owners và executable shard; sync present state | Topology/owner test, aggregate W2 regression, doctors và capacity pass; handoff riêng trước W3 |

Parent dependency tiếp tục qua subplan riêng để giữ depth nội bộ ≤3.

## W3 — Durable transaction và recovery

Subplan `W3-P1`, tối đa `3` task.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W3-P1-T1 receipt integrity | `.agents/_tools/governed_reasoning/receipts.py`, `test_receipts.py`, `.agents/project-template/reasoning/.gitkeep` | Build/validate content hash, predecessor/supersession, cross-receipt bindings; define project storage | Tamper/wrong-project/dangling/stale rejected; project data excluded from release payload |
| W3-P1-T2 plan/apply | `.agents/_tools/governed_reasoning/transactions.py`, `service.py`, `test_transactions.py` | Plan exact diff; HEAD/source/policy guards; lock/backup/atomic apply/receipt | No write before confirm; stale plan rejected; exact bounded writes only |
| W3-P1-T3 rollback/recovery | `.agents/_tools/governed_reasoning/recovery.py`, `test_recovery.py`, `docs/context/current-status.md` | Recover stale lock; validate backup; rollback byte-for-byte; partial-loss fixtures | Crash/corruption recovery deterministic; invalid backup never restores |

W3-P1-T1 đã handoff tại `handoff-e260f398cbf6c2ab40eeab7e`; W3-P1-T2 tại
`handoff-3f5432c2489433afceae277a`. T3 preflight review phát hiện backup index chưa bind
đủ plan/transaction/after bytes để T3 phân giải nhiều pending plan cùng target sau
crash. Subplan remediation `W3-P2`, một task `W3-P2-T1`, chỉ sửa transaction journal,
focused fixture, index/current state và manifest. T3 bị chặn đến durable handoff của
remediation; remediation không claim rollback/recovery behavior.

W3-P2-T1 đã handoff tại `handoff-6b58a4a84693c90ad84f5b28`; W3-P1-T3 đã
handoff tại `handoff-dc3779b7b4a0b2a468d6d6c9` sau Final Review
`PASS_AFTER_REMEDIATION`. Subplan reconciliation `W3-P3` có đúng một task và không
thêm product behavior:

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W3-P3-T1 | topology, `test_authority.py`, charter, decomposition index, current status, manifest | Register receipt/transaction/service/recovery owners; bind focused shards; sync present state | Exact ten-entry topology, focused owner + aggregate W3 regression, doctors và capacity pass; handoff riêng trước W4 |

W3-P3-T1 đã handoff tại `handoff-10763c168dc3fd3026c3d654`; Context Memory đã
refresh FRESH trên commit handoff và W4 được phép preflight.

## W4 — Interface và routing projections

Preflight W4 xác nhận CLI hiện `486` dòng, MCP `591` dòng và canonical service chỉ
expose receipt transaction. CLI không được gọi domain engine trực tiếp vì sẽ phá
service parity; không thêm direct-root facade vì cardinality đã `40/40`. Default
reasoning policy/scaffold cũng chưa có ngoài `.gitkeep`, nên apply path chỉ hoạt động
trong fixture tự seed policy. Hai prerequisite này phải tách khỏi adapter mutation.

Subplan remediation `W4-P0`, tối đa `3` task:

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W4-P0-T1 preflight | charter, decomposition index, current status, manifest | Inventory service/adapter/policy boundary; chọn split hữu hạn; zero behavior mutation | Planning contradiction được đóng; Capacity, docs review, doctors pass; handoff riêng |
| W4-P0-T2 policy scaffold | `.agents/project-template/reasoning/policy.json`, `.agents/_tools/governed_reasoning/test_policy_scaffold.py`, topology, `test_authority.py`, manifest | Tạo restrictive unbound template có valid self-hash; chứng minh release-owned scaffold không phải application authority | Schema/hash/privacy pass; actual project policy vẫn application-owned; không implicit write |
| W4-P0-T3 service façade | `.agents/_tools/governed_reasoning/service.py`, `.agents/_tools/governed_reasoning/test_service.py`, topology, `test_authority.py`, manifest | Expose validate/plan/challenge/decide/persist/apply/recover qua một adapter-neutral service; không thêm permission | Service reason semantics parity; explicit confirmation; applied receipt immutable; interrupted-create recovery only |

Mỗi T2/T3 cần claim, Capacity envelope, TDD, Final Review và handoff riêng. T1 không
cho phép mutation vào scope của T2/T3.

Sau W4-P0, subplan `W4-P1` có tối đa `3` task.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W4-P1-T1 CLI | `.agents/_tools/agent_os_cli.py`, `.agents/_tools/governed_reasoning/test_cli.py` | Add validate/plan/challenge/decide/persist/apply/recover commands; regular bounded input | CLI is thin adapter; service parity; no implicit confirmation; recovery không rollback terminal receipt |
| W4-P1-T2 MCP | `.agents/_tools/agent_os_mcp_server.py`, `.agents/_tools/governed_reasoning/test_mcp.py` | Expose read/plan and explicitly confirmed mutations; normalize paths | MCP/CLI return same reason semantics; no ambient authority |
| W4-P1-T3 routing | `.agents/routing/capability-registry.json`, `.agents/routing/workflow-registry.json`, `.agents/workflows/planner.md`, `.agents/workflows/reviewer.md`, `.agents/_tools/governed_reasoning/test_routing.py` | Route governed decision requests; preserve reviewer boundary; avoid second router | Routing sync/fixture pass; AOS-17 delegation absent |

## W5 — Integrated evidence envelope

Subplan `W5-P1`, tối đa `3` task.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W5-P1-T1 adversarial | `.agents/_tools/governed_reasoning/test_adversarial.py`, `.agents/evals/governed-reasoning-adversarial.json`, `docs/evolution/aos-16/evidence/w5-adversarial-verification.json` | Mission drift, circular score, authority conflict, private payload, false escalation matrix | Declared cases pass; FN/FP escalation separate; zero observed critical failure wording |
| W5-P1-T2 portability/recovery | `.agents/_tools/governed_reasoning/test_portability_recovery.py`, `docs/evolution/aos-16/evidence/w5-portability-recovery-verification.json` | Clean clone, path safety, CRLF, interruption, rollback | Exact critical set recovery within declared envelope; wrong-project fails closed |
| W5-P1-T3 aggregate | `.agents/evals/agent-os-evals.json`, `.agents/_tools/run-agent-os-evals.py`, `docs/evolution/aos-16/evidence/w5-aggregate-verification.json`, `docs/context/current-status.md` | Register bounded shards; run local aggregate; freeze source tuple | Aggregate/local proof pass; no hosted claim; zero retry |

## W6 — Review, release và handoff

Subplan `W6-P1`, tối đa `3` task. W6 không mở AOS-17.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P1-T1 cumulative review | `docs/evolution/aos-16/analysis/cumulative-roadmap-code-review.md`, `docs/evolution/aos-16/evidence/cumulative-roadmap-review-verification.json`, `docs/evolution/aos-16/phase-charter.md`, `docs/context/current-status.md` | Review from accepted checkpoint; reconcile roadmap/code/receipts; remediate or stop | Reviewer verdict `PASS`/`PASS_AFTER_REMEDIATION`; zero unowned blocker/material finding |
| W6-P1-T2 release | `.agents/_manifest/base-release-manifest.json`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Freeze exact content; purity/provenance; build/verify manifest | `STOP_AND_SPLIT` sau hosted run #117; release chưa được claim |
| W6-P1-T3 terminal handoff | `docs/evolution/aos-16/handoff.md`, `docs/evolution/aos-16/phase-charter.md`, `docs/context/current-status.md`, `.agents/project/context/**` transaction output | Final review; durable handoff; refresh; zero active task | AOS-16 terminal state durable, doctors pass, Git clean/pushed; AOS-17 remains unopened |

Hosted run #117 là exact tuple head `a8773eb`, range base `38a2679`, workflow digest
`306350f2…`, attempt `1`, zero rerun. Ubuntu và macOS pass; Windows aggregate chỉ
đạt `63/65`. Failure evidence và giới hạn claim nằm tại
[`../evidence/release-verification.json`](../evidence/release-verification.json).
Final Review của T2 chỉ `PASS` cho việc lưu failure evidence và split an toàn; nó
không pass release acceptance.

Subplan remediation `W6-P2` có đúng `3` task, depth `2`, chạy tuần tự. Đây là
successor của W6-P1-T2; không phải workstream sản phẩm mới:

| Task | Exact writable scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P2-T1 Genesis fixture portability | `.agents/_tools/project_genesis/test_support.py`, `.agents/_tools/project_genesis/test_lifecycle_contracts.py`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/context/current-status.md`; generated: `.agents/_manifest/base-release-manifest.json` | Reproduce Git-blob/checkout-byte newline mismatch; derive repository evidence hash from canonical Git bytes after pinning; add Windows/CRLF-focused falsification; retain binding and reachable-commit semantics | Focused Genesis lifecycle pass under LF and CRLF-aware fixture; Project Genesis aggregate and full relevant local aggregate pass; no production Genesis semantic change |
| W6-P2-T2 lifecycle eval supervision | `.agents/_tools/run-agent-os-evals.py`, `.agents/_tools/eval_diagnostics/test_structured_diagnostics.py`, `.agents/_tools/eval_diagnostics/test_eval_runner_diagnostics.py`, `.agents/evals/agent-os-evals.json`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/context/current-status.md`; generated: `.agents/_manifest/base-release-manifest.json` | Make lifecycle cases honor a validated per-case timeout; preserve bounded heartbeat/process-tree kill/zero retry; attach timeout, return code and redacted failure diagnostics instead of null-only result; pin an explicit lifecycle envelope | Focused synthetic timeout/failure/success cases and real lifecycle case pass; diagnostics stay bounded/redacted; aggregate and portability regressions pass; default command envelope unchanged |
| W6-P2-T3 replacement release proof | `.agents/_manifest/base-release-manifest.json`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Rerun full local release acceptance after both handoffs; pin a new head/base/workflow tuple; dispatch exactly once with zero automatic retry; inspect compact terminal artifacts; only then build the two-commit manifest and publish authority state | Same new run passes Ubuntu, macOS and Windows; manifest binds the exact content commit; package/update/provenance and application-data exclusion pass; otherwise `STOP_AND_SPLIT` again |

Capacity envelope của decomposition task hiện tại: đúng một outcome docs-only, `3`
non-generated documentation path, `0` source/test line, `0` executable case, tối đa
`180` dòng tài liệu và không quá `131072` byte/file. Verification dùng JSON parse,
documentation governance, phase-review contract, portable-path/provenance checks,
ba doctor, `git diff --check`; hard timeout `120s`, heartbeat tối đa `5s`, kill toàn
bộ process tree, zero automatic retry và tổng dưới `10m`. Checkpoint, Final Review,
handoff và refresh đều riêng.

Capacity của mỗi child:

- T1: tối đa `5` path kể cả generated manifest, `100` non-generated source/test
  line, `2` focused case, `12 KiB` evidence/data; direct `_tools` root giữ `40/40`.
- T2: tối đa `7` path kể cả generated manifest, `180` non-generated source/test
  line, `4` focused case, `12 KiB` evidence/data; direct `_tools` root giữ `40/40`.
- T3: `4` path, `0` source/test line, `0` case mới; local verification chia shard
  dưới `120s` mỗi command, hosted dispatch đúng một lần và không automatic retry.

Challenge kết luận: rerun mù quáng không tạo evidence mới về root cause; chỉ tăng
timeout sẽ che F1 và làm F2 khó chẩn đoán; gộp hai behavior fix với hosted release sẽ
vi phạm Capacity/Final Review boundary. Alternative đáng tin duy nhất là hai
remediation độc lập rồi một replacement tuple. T1 không được sửa runner; T2 không
được sửa Genesis fixture; T3 không được sửa production behavior. W6-P1-T3 và AOS-17
tiếp tục blocked đến durable handoff/refresh của W6-P2-T3.

Final Review của decomposition: `PASS`. Không có blocker/material finding trong
exact docs-only scope; dependency hữu hạn, owner/scope không chồng lấn, acceptance
không circular, hosted claim không bị suy diễn và rollback là Git revert của đúng
checkpoint tài liệu. Hai hypothesis vẫn là `INFERRED` cho đến focused runtime proof.

### W6-P3 — Windows lifecycle transport và fixture portability

Run #118 giữ F3 mở nhưng hai local falsification probe đã chứng minh hai concern
độc lập ở cùng failure boundary. Lifecycle doctor thoát `1` và không phát JSON khi
chạy với `PYTHONIOENCODING=cp1252`, do `lifecycle.shared.dump()` serialize claim
tiếng Việt bằng `ensure_ascii=False`; cùng encoding đó Genesis lifecycle shard vẫn
pass. Probe thứ hai inject host từ chối `Path.symlink_to()` và Genesis lifecycle
shard crash trước result vì fixture symlink không có Git-index fallback. Hai probe
chứng minh portability defects cục bộ; chúng chưa chứng minh fingerprint hosted là
cùng root cause vì artifact/log #118 chưa đọc được qua bounded authenticated path.

Subplan `W6-P3` có đúng `3` task, depth `2`, chạy tuần tự:

| Task | Exact writable scope | Outcome và acceptance |
| --- | --- | --- |
| W6-P3-T1 lifecycle JSON transport | `.agents/_tools/lifecycle/shared.py`, `.agents/_tools/lifecycle/test_shared.py`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/context/current-status.md`; generated: `.agents/_manifest/base-release-manifest.json` | Giữ machine JSON hợp lệ khi stdout dùng encoding hẹp mà không đổi semantic payload; focused strict-encoding case, real lifecycle qua `cp1252`, lifecycle aggregate và full local aggregate pass |
| W6-P3-T2 Genesis symlink fixture | `.agents/_tools/project_genesis/test_lifecycle_contracts.py`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/context/current-status.md`; generated: `.agents/_manifest/base-release-manifest.json` | Dựng pinned symlink Git mode `120000` bằng portable Git plumbing, không cần filesystem symlink privilege; existing symlink contract pass khi `Path.symlink_to` bị từ chối; Genesis focused/transaction/adversarial và full aggregate pass |
| W6-P3-T3 replacement release proof | `.agents/_manifest/base-release-manifest.json`, `docs/evolution/aos-16/evidence/release-verification.json`, `docs/roadmap.md`, `docs/context/current-status.md` | Replay local release gate sau hai handoff; pin fresh head/base/workflow tuple; dispatch đúng một lần, zero rerun; chỉ build verified two-commit manifest nếu Ubuntu/macOS/Windows cùng pass, nếu không tiếp tục `STOP_AND_SPLIT` |

Capacity của decomposition T0: đúng `3` documentation path, `0` source/test line,
`0` executable case, tối đa `180` dòng và `49152` byte growth; zero hosted dispatch.
T1 tối đa `5` path kể cả generated manifest, `80` non-generated source/test line,
`1` focused case và `8 KiB` evidence/data. T2 tối đa `4` path kể cả manifest, `70`
source/test line, `0` case mới và `8 KiB` evidence/data. T3 là `4` path, `0`
source/test line, `0` case mới và đúng `1` fresh hosted dispatch. Mỗi executable
task dùng watchdog `120s`, heartbeat tối đa `5s`, process-tree kill và zero retry.

Challenge giữ hai claim ở `INFERRED`: encoding probe không chứng minh encoding thật
của Windows runner; symlink-denied probe không chứng minh runner thiếu privilege.
Alternative còn lại là một Windows cause khác trong projection, path hoặc subprocess.
Vì vậy task không được suppress case, nới timeout hay claim hosted fix từ local pass.
Mỗi child cần claim, TDD/falsification, Final Review, content checkpoint và handoff
riêng; W6-P1-T3 và AOS-17 tiếp tục blocked đến W6-P3-T3 terminal evidence.

Final Review W6-P3-T0: `PASS`. Hai concern có owner/path/acceptance riêng, claim
hosted vẫn `UNKNOWN`, alternative còn mở, dependency không circular và không có
blocker/material finding trong exact docs-only scope.

## Claim discipline

Các exact scope trên là upper-bound candidate cho từng task, không phải quyền sửa
trước claim. Inventory có quyền thu hẹp hoặc `STOP_AND_SPLIT`; mở rộng path, budget,
behavior domain hoặc executable cases bắt buộc tạo/supersede subplan và claim mới.
Không workstream nào được tự suy completion từ parent index.
