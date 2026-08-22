# AOS-17 W1 — Domain inventory

Ngày inventory: 2026-08-22

Base commit: `6b1fa53fb4f4021961892f5503ed073fe988e450`

## Kết luận

Inventory trả **ADMIT_WITH_PLAN_REVISIONS**. AOS-17 vẫn cần thiết, nhưng source chỉ
được bắt đầu sau khi áp dụng bốn ranh giới sau:

1. Context Memory task ledger tiếp tục là task authority duy nhất; orchestration
   graph chỉ là projection có hash guard trên task ID hiện hữu.
2. Application state mới thuộc `.agents/project/orchestration/**`; release chỉ sở
   hữu schema, service, policy seed và template, không sở hữu actual state.
3. Orchestration dùng transaction semantics riêng trên shared stable lock/atomic
   primitives; không tái dùng sai domain engine và chưa tạo generic framework thứ ba.
4. Current client evidence không chứng minh spawn/cancel protocol. Host adapter được
   ghi `NOT_ACTIVATED` trừ khi W5 có evidence mới, versioned và reproducible.

## Inventory đã xác minh

| Concern | Current owner/source | Capability quan sát được | Gap AOS-17 |
| --- | --- | --- | --- |
| Task truth | `project/context/active-tasks.json`, immutable task-ledger segments, `context_memory/task_ledger.py` | exact scope, base commit, overlap rejection, claim/continue/handoff | không có dependency edge, ready set, lease hoặc attempt |
| Context health | `agent_os_context_memory.py`, `context_memory/health.py` | project binding, freshness, conflicts, evidence/handoff validation | chưa có orchestration snapshot contract |
| Governed reasoning | `governed_reasoning/**`, `project/reasoning/**` | authority-bound plan/challenge/decision; immutable receipt transaction/recovery | không sở hữu mutable task/lease/attempt state |
| Continuity transaction | `agent_os_continuity_transactions.py`, `continuity_transactions/**` | multi-file plan/apply, backup, rollback, recovery cho continuity catalog | contract gắn chặt continuity critical set/catalog; không phải orchestration engine |
| Shared mutation safety | `agent_os_transaction_lock.py` cùng atomic-write patterns | cross-platform lock, stale-lock classification, bounded replace | orchestration cần own state guards, journal và receipts |
| Routing | `routing/workflow-registry.json`, `routing/capability-registry.json` | một canonical router; planner/reviewer/executor và governed-reasoning boundary | chưa có orchestration capability/workflow; chỉ thêm sau service proof |
| Public adapters | `agent_os_cli.py`, `agent_os_mcp_server.py`, Control Center | thin adapters gọi canonical services | chưa có orchestration command/tool; Control Center không thuộc current scope |
| Client evidence | `project-template/client-bridges.json`, `agent_os_clients.py` | Codex reference boot bridge; Claude/Gemini/Antigravity thin redirect | không registry entry nào khai báo stable spawn/cancel/heartbeat protocol |
| Release ownership | base release manifest, `package-release.py`, release package tests | manifest-only package; loại `project/**`, project-memory, project-local và runtime | cần template seed và preservation/clean-clone proof cho orchestration state |
| Topology | `_tools/module-topology-index.json`, per-domain `topology.json` | module owner/dependency/focused shard registry | orchestration domain phải đăng ký; plan cũ thiếu index trong W1 authority scope |
| Capacity | `tooling_topology/root_cardinality.py`, task Capacity Gate | direct `_tools` file ratchet | base hiện có `40` direct file; mọi AOS-17 implementation nằm trong nested package |

## Authority flow được chọn

```text
Genesis + Binding + current intent/approval
                    |
Context Memory task ledger (task truth)
                    |
orchestration snapshot {task_id, task/source hash, base, scope hash}
                    |
graph -> readiness -> assignment recommendation -> lease -> attempt
                    |
validation/evidence/conflict disposition -> explicit ledger handoff by owner workflow
```

Mũi tên cuối không cho orchestration tự sửa task truth. Service chỉ trả disposition
và proposed transition; Context Memory transaction vẫn là đường duy nhất để
claim/continue/handoff task.

## Storage classes

- Release-owned: `.agents/core/contracts/orchestration-*.schema.json`,
  `.agents/_tools/multi_agent_orchestration/**`, routing entries sau khi service đã
  pass, và `.agents/project-template/orchestration/**` làm seed rỗng/versioned.
- Application-owned: `.agents/project/orchestration/**`, gồm graph snapshot, active
  lease/attempt state, validation/conflict record và durable transaction receipt.
- Runtime-only: `.agents/_runtime/orchestration/**`, gồm pending plan, lock, journal,
  backup/staging và diagnostic bounded. Runtime không vào manifest/Git authority.
- Task truth không được copy: title/status/current owner/evidence list vẫn do Context
  Memory ledger/handoff sở hữu. Orchestration chỉ giữ minimum guarded snapshot cần
  để phát hiện stale/overlap và phục hồi transaction.

## Challenge findings

| ID | Finding | Disposition |
| --- | --- | --- |
| `AOS17-W1-F1` | Client boot bridge có thể bị suy diễn thành execution adapter | Remediated trong plan: W5 host adapter mặc định `NOT_ACTIVATED` |
| `AOS17-W1-F2` | W4-T1 trộn transaction và service trong envelope 500 dòng | Remediated bằng split T1a/T1b trước source mutation |
| `AOS17-W1-F3` | Topology file mới chưa có module index owner path | Remediated bằng thêm index vào W1-T3 exact scope |
| `AOS17-W1-F4` | Reuse engine theo tên “transaction” có thể kéo sai authority | ADR chọn reuse primitives, không reuse domain state machine |
| `AOS17-W1-F5` | Nhiều validator/agent có thể cùng oracle/context | Correlation enum + basis vẫn bắt buộc; số agent không chứng minh independence |

Không finding nào cần đổi Genesis hoặc roadmap phase order. Các unknown về host,
scale, cost, field maturity tiếp tục non-blocking và không được biến thành claim.

## Final Review

Verdict: **PASS_AFTER_REMEDIATION**.

- `AOS17-W1-F1` đến `F4` đã được sửa trong parent plan/decision trước source
  mutation; `F5` được giữ thành enforceable schema/authority acceptance.
- Zero blocker, zero unresolved material finding và zero unowned finding trong
  declared inventory envelope.
- Mission không drift: outcome vẫn là safe coordination cho owner, không phải tăng
  agent count, host automation hoặc maturity claim.
- Success không circular: task chỉ chứng minh inventory/decision/finite scope, chưa
  claim graph, lease, attempt, recovery hay adapter capability đã implemented.
- Review này là correlated self-review trên cùng repository context, không phải
  independent validator evidence; confidence cao cho source inventory, chưa áp dụng
  cho field/host behavior.

## Capacity và next boundary

- Task này: `5/5` exact documentation path; zero source/test/data schema mutation;
  documentation ceiling `700` positive line; zero executable case/hosted dispatch.
- Root cardinality frozen tại `40` direct `_tools` file ở base inventory.
- Sau durable handoff, W1-P1-T2 chỉ được claim bốn schema và một focused schema test.
- Nếu schema/test vượt envelope hoặc cần sửa task ledger, trả `STOP_AND_SPLIT`; không
  mở rộng authority ngầm.
