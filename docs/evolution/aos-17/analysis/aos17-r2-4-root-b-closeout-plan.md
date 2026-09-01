# AOS17-R2.4 — Kế hoạch Root-B convergence và identity closeout

Trạng thái: **AOS-17 R2.4 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.4 AUDIT**

Authority packet: `TL-AOS17-R2.4-FULL-GOAL-FINAL-2026-08-31`.

Exact start HEAD: `d4d652a0ed0d4fe61baf277eefbf4fdd7088a54b`.

Packet SHA-256: `68ef9892a3b4e39a9ac8e9365c2337dacc9ffcce3c81c5e571062214a76ea946`.

Đây là parent coordination index, không phải implementation, acceptance hay phase
completion authority. Genesis, roadmap, current status, task ledger, source/runtime
evidence, review và handoff tiếp tục giữ authority riêng. Không push, hosted dispatch
hoặc mở AOS-18 trong goal này.

## Start gate và causal lock

Start gate đạt trên `main` sạch tại exact start HEAD: Lifecycle `BOUND`, Genesis
revision `2` confirmed, Context Memory `FRESH`, active task count `0`, current ceiling
vẫn là `AOS-17 R2.3 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.3 AUDIT`,
AOS-18 unopened và không có Team Lead packet mới hơn trong audit workspace.

Codex đã challenge lại causal model bằng exact source và isolated temporary runtime
evidence; reviewer packet không được dùng thay repository truth:

| Finding | Exact observation tại start HEAD | Source anchor | Disposition |
| --- | --- | --- | --- |
| F01A | Bootstrap publish terminal HISTORY trước durable canonical admission; sau runtime deletion và provenance drift, old plan fail stale/provenance còn new plan thấy retired tombstone | `graph_repair.py::apply`, `transactions.py::_exact_record` | CONFIRMED |
| F01B | Repair có admitted canonical trước HISTORY, nhưng post-commit cleanup vẫn revalidate current canonical/provenance và có thể block sau drift | `graph_repair.py::apply_repair` | CONFIRMED, protocol tách F01A |
| F03 | Gen1 partial retirement, gen2 head advance rồi gen1 recovery trả `DURABLE_LEASE_GENERATION_CONFLICT` | `retirement.py::_durable_lease_history_state` | CONFIRMED |
| F04 | Public plan/apply chấp nhận `graphs/OLD.json` chứa document `graph_id=NEW`; inventory nhận alias nhưng exact NEW lookup fail | `transactions.py::plan/apply/_record_inventory/_exact_record` | CONFIRMED |
| F05 | Đúng 256 plural graph, không canonical: bootstrap trả not-required trong khi canonical distinct-create trả capacity exhausted | `graph_repair.py::_over_capacity_without_canonical`, `transactions.py::apply` | CONFIRMED |
| F06 | First repair và replay terminal đều report `live_count_delta=-1` dù replay không xóa LIVE | `graph_repair.py::apply_repair` | CONFIRMED |
| F02 | Frozen exact successor-or-current Git-durable task handoff contract không cấp attempt/lease/generation/readiness authority | `retirement.py::_handoff_closure`, `test_attempt_handoff_closure.py` | REJECTED/DROP |

Các reproduction chỉ mutate isolated temporary state. Không có current application
orchestration state cần migration. Không có `NEW_ROOT`; Root A 4096/4097, candidate /
current split, Context → orchestration lock order và package/update preservation vẫn
là closed-root regression floor.

## Frozen outcome và invariants

R2.4 chỉ đóng năm surviving finding trong Root B:

1. bootstrap dùng bounded application-owned durable precommit, không dùng terminal
   HISTORY làm pre-admission commit;
2. repair dùng terminal HISTORY làm commit sau exact admitted closure revalidation;
3. older lease cleanup monotonic, không rollback/reuse generation head;
4. plural filename/document identity invariant và exact-256 count-neutral escape;
5. repair replay truth xuất phát từ durable state, không disposable runtime receipt.

Terminal HISTORY luôn nghĩa retirement committed. Precommit không current, không
retired, không terminal, bị ordinary exact membership bỏ qua, chỉ có một active
graph-maintenance precommit trong bounded domain và luôn recover/abort hữu hạn sau
runtime loss hoặc plan expiry. Legacy R2.3 ambiguous terminal HISTORY fail closed với
`GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS`, không destructive guess.

F02 là explicit non-goal: không thêm attempt/lease/generation binding, terminal
resolution schema hay Context handoff authority.

## Finite execution graph

Parent có hơn tám executable node nên chỉ là index:

```text
S0 → I1 → G1A → G1B → B1 → L1 → R1 → V1 → C1 → H1
```

Subplan authority:

- [graph maintenance](aos17-r2-4-graph-maintenance-subplan.md): I1, G1A, G1B, B1, R1;
- [lease convergence](aos17-r2-4-lease-convergence-subplan.md): L1;
- [verification/closeout](aos17-r2-4-verification-closeout-subplan.md): V1, C1, H1.

Chỉ một canonical task active. Mỗi semantic node có fresh base, caller-supplied
Capacity envelope, primitive admission, TDD RED khi đổi behavior, watchdog, Final
Review, content commit, durable handoff và Context refresh. Mechanical split được
phép khi Capacity yêu cầu nhưng không đổi semantic ownership.

## Global capacity và execution discipline

- Một behavior concern/node; tối đa `500` positive non-generated source/test line,
  `12` non-generated path và `20` focused executable case/driver.
- Mọi node chạm `.agents/_tools` phải replay `root_cardinality` từ cùng base; generated
  `.agents/_manifest/base-release-manifest.json` phải được claim riêng.
- Hard timeout mặc định `120s`, heartbeat tối đa `15s`, kill process tree, attempt một,
  automatic retry `0`; aggregate trên 10 phút phải shard.
- Hosted dispatch count `0`.
- S0: bảy documentation path, source/test `0`, documentation growth budget `900`,
  runtime `120s`, independent checkpoint là full documentation/capacity review.

Forecast trong subplan không tự cấp write authority. Mỗi node phải freeze exact scope
trong canonical task claim và replay Capacity Gate trước source mutation.

## Architecture challenge

- Mission fit: exact crash recovery, identity và bounded state trực tiếp bảo vệ
  continuity, project isolation và governed autonomy.
- Rejected alternatives: generic database/event sourcing, graph generation winner,
  automatic GC, unbounded history scan, destructive ambiguous-history rollback và
  attempt-handoff schema expansion đều tăng authority/coupling hoặc vi phạm frozen
  non-goal.
- Operational risk: crash-stage ambiguity và precommit limbo được chặn bằng one-slot
  exact state machine, deterministic recovery/abort và runtime-loss oracle matrix.
- Scale/cost: lookup chỉ dùng canonical fixed precommit path, exact ID và bounded
  admission lineage; không global scan.
- Compliance/privacy: không persist raw conversation, chain-of-thought, credential;
  precommit chỉ chứa exact application-owned orchestration bytes/hashes.
- Black swan: tamper, runtime loss, plan expiry, authority drift và later canonical
  drift đều có fail-closed oracles; terminal commit không bị đảo ngược.

## STOP conditions

`STOP_AND_REPORT` khi cần storage/authority domain mới, unbounded scan/permanent
limbo, destructive legacy guess, canonical re-election sau terminal commit, lease
head rollback/generation reuse, transient live count 257 tại exact-bound bootstrap,
certificate #4098, generic adapter authority, F02 schema expansion, gate weakening
hoặc independent `NEW_ROOT`.

Maximum H1 status:
`AOS-17 R2.4 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.4 AUDIT`.
