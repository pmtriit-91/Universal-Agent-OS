# AOS-17 — Parent index và finite decomposition

Trạng thái: **ACTIVE INDEX — W0 phase opening**

Tài liệu này là parent index, không phải task database. Context Memory task ledger
giữ active/terminal task authority. Mỗi subplan tối đa tám executable node và ba
dependency level nội bộ.

## Global execution contract

- Một active task, một behavior concern, một exact writable scope tại một thời điểm.
- Source/test task ≤ `500` positive net line, ≤ `12` non-generated path, ≤ `20`
  focused case; vượt trần là `STOP_AND_SPLIT`.
- Mỗi node có Capacity, acceptance, verification, Final Review, content commit,
  handoff và Context Memory refresh riêng.
- Long shard timeout ≤ `120s`, heartbeat `5s`, process-tree kill, zero automatic
  retry. Retry task/runtime luôn là explicit attempt mới.
- Generated manifest/projection/receipt được ghi rõ nhưng không dùng để che scope
  growth. Hosted dispatch chỉ xuất hiện trong release subplan khi thật sự cần.

## W0-P1 — Phase opening

Dependency: transition gate handoff `handoff-5327d9cb2db1e2c3e4ee57c9`.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W0-P1-T1 | roadmap, current status, charter, opening challenge, parent index, opening evidence | Revise semantics; bind Genesis/gate; finite decomposition; Capacity; Final Review | `PASS`/`PASS_AFTER_REMEDIATION`, zero source/test/manifest mutation; handoff before W1 |

Envelope: `6` non-generated docs/data path; `0` source/test line; `0` executable case;
≤ `900` positive net documentation line; machine JSON ≤ `16 KiB`; zero hosted
dispatch và zero manifest rebuild.

## W1-P1 — Domain inventory và authority decision

Dependency: W0 handoff. Ba node tuần tự.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W1-P1-T1 inventory | `docs/evolution/aos-17/analysis/w1-domain-inventory.md`, `docs/evolution/aos-17/decisions/w1-authority-storage-decision.md`, charter, parent index, current status | Inventory ledger/transaction/routing/adapter; freeze root cardinality and ownership; choose storage | Zero source mutation; no second task DB/router; explicit rejected alternatives |
| W1-P1-T2 schemas | `.agents/core/contracts/orchestration-graph.schema.json`, `orchestration-lease.schema.json`, `orchestration-attempt.schema.json`, `orchestration-validation.schema.json`, `.agents/_tools/multi_agent_orchestration/test_schema_contracts.py` | Define bounded IDs, refs, states, generation, time, evidence and correlation enums | ≤360 source/test lines; ≤48 KiB schema; ≤20 cases; private/oversized/invalid payload rejected |
| W1-P1-T3 authority | `.agents/_tools/multi_agent_orchestration/contracts.py`, `authority.py`, `topology.json`, `test_authority.py`, current status | Bind ledger task IDs, Genesis/Binding, capability facts and acceptance oracle; one-way owners | ≤420 lines; missing/stale/conflicting task/authority fails closed; no scheduler yet |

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
| W4-P1-T1 transaction | `.agents/_tools/multi_agent_orchestration/transactions.py`, `service.py`, `test_transactions.py`, `.agents/project-template/orchestration/.gitkeep` | Plan/apply with HEAD/state guards, lock, backup, atomic replace, receipt | No write before confirm; stale/tamper/partial write fail; project data excluded from release; ≤500 lines |
| W4-P1-T2 recovery | `.agents/_tools/multi_agent_orchestration/recovery.py`, `test_recovery.py` | Interrupted create/update, stale lock, rollback, orphan lease/attempt recovery | Declared critical set restores byte/state deterministically; invalid backup rejected; ≤460 lines |
| W4-P1-T3 validation/conflict | `.agents/_tools/multi_agent_orchestration/validation.py`, `conflicts.py`, `test_validation_conflicts.py` | Bind oracle/provenance/correlation; merge evidence refs; create resolution plan | False independence rejected; evidence conflict blocks; no semantic auto-merge; ≤500 lines, ≤20 cases |

Nếu W4-P1-T1 vượt `500` dòng hoặc trộn transaction và service authority, task phải
`STOP_AND_SPLIT` thành transaction primitive và service integration trước mutation
tiếp theo; W4-P1-T2/T3 vẫn blocked.

## W5-P1 — Service và adapters

Dependency: W4 handoff. Bốn node tuần tự; inventory có thể loại host adapter nếu
runtime không có witnessed primitive.

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W5-P1-T1 service | `.agents/_tools/multi_agent_orchestration/service.py`, `test_service.py`, topology, authority test | Expose graph/assign/lease/attempt/validate/transaction through one service | Domain modules không bị adapter gọi vòng; reason semantics parity; ≤420 lines |
| W5-P1-T2 CLI/MCP | `.agents/_tools/agent_os_cli.py`, `.agents/_tools/agent_os_mcp_server.py`, `.agents/_tools/multi_agent_orchestration/test_cli_mcp.py` | Thin read/plan/apply commands; explicit confirmation for writes | No ambient authority; same service result; ≤420 changed lines, ≤18 cases |
| W5-P1-T3 routing | capability/workflow registries, planner/reviewer workflow, `.agents/_tools/multi_agent_orchestration/test_routing.py` | Route orchestration intent; preserve reviewer and AOS-16 decision boundary | One router; no automatic spawn; registry sync pass; ≤260 lines |
| W5-P1-T4 witnessed host adapter | exact adapter path selected by W5 inventory, focused adapter test, topology | Translate execution intent only if current host capability is witnessed | Unsupported host fails closed; no host-global mutation; otherwise record `NOT_ACTIVATED` with zero code |

## W6 — Evidence, review, release và handoff

Dependency: W5 handoff.

### W6-P1 — Integrated evidence

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P1-T1 adversarial concurrency | `.agents/_tools/multi_agent_orchestration/test_adversarial.py`, `docs/evolution/aos-17/evidence/adversarial-verification.json` | Overlap race, cycle, stale base, lease expiry, duplicate heartbeat, invalid validation, conflict | Declared matrix pass; zero observed critical failure only in envelope; ≤20 scenarios |
| W6-P1-T2 recovery/portability | `.agents/_tools/multi_agent_orchestration/test_portability_recovery.py`, evidence JSON | Agent loss, orphan attempt, interrupted write, CRLF/path/symlink, clean clone, package preservation | 100% declared critical set recovery; application data preserved; no hosted claim |
| W6-P1-T3 aggregate | eval registry, eval runner only if needed, aggregate evidence, current status | Register bounded shards; run one local aggregate; freeze tuple | Every case attempt 1; zero automatic retry; Core/doctor pass |

### W6-P2 — Current cumulative review

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P2-T1 | cumulative review report/evidence, charter, roadmap, current status | Review all workstreams/receipts/source/evals; architecture challenge; findings ownership | `PASS`/`PASS_AFTER_REMEDIATION`; zero unowned blocker/material finding |

### W6-P3 — Verified release và terminal handoff

| Task | Exact scope | Subtasks | Acceptance |
| --- | --- | --- | --- |
| W6-P3-T1 release | manifest, release evidence, roadmap/current status; generated manifest | Freeze content commit; local release gates; hosted tuple only if platform claim requires; build manifest commit | Provenance/package/update/cross-project pass; application state preserved; otherwise split |
| W6-P3-T2 terminal | handoff, charter, roadmap/current status, Context transaction output | Final Review; durable receipt; zero active task; no AOS-18 opening | Verified release exists; doctors pass; Git clean/pushed; AOS-18 remains unopened |

## Dependency summary

`W0 → W1 → W2 → W3 → W4 → W5 → W6-P1 → W6-P2 → W6-P3`.

Không node nào được claim theo chat status. Chỉ durable predecessor handoff và fresh
Context Memory mới mở dependency kế tiếp. Inventory/final review có quyền dừng hoặc
split, nhưng không được âm thầm mở rộng phase outcome.
