# AOS17-R2.3 — Kế hoạch Root-B successor closeout

Trạng thái: **AUTHORIZED — S0 GOVERNANCE FREEZE ACTIVE**

Authority packet: `TL-AOS17-R2.3-FULL-GOAL-FINAL-2026-08-29`.

Provenance ledger (read-only inputs, không phải repository truth authority):

- Team Lead final packet `Team_Lead_Final_Full_Goal_AOS17-R2.3.md`, SHA-256
  `44dcea432ddbb6e3ff8fd26fe8dd5928f76df28ae3dadd0e0b5fe2ccce4bdd95`;
- Red packet `TL-RED-AOS17-R2.2-POST-AUDIT-2026-08-29`, SHA-256
  `3d72b828f167370ee5e15fa191d8d1f13f50349928c7535c7ebd72958011f9b9`;
- Blue packet `TL-BLUE-AOS17-R2.2-ROOTB-COUNTER-2026-08-29`, SHA-256
  `2451db323c529e522ed01d3b6cdaf192a3dc25767961025fc8c8ee13e2829e45`;
- Codex deliberation packet
  `TL-CODEX-AOS17-POST-R2.2-ROOTB-DELIBERATION-2026-08-29`, SHA-256
  `cc90613e3190051a998e7006075d9ddbd4e8e2f0cf51dd063e9770c6cb278342`.

Các file provenance nằm ngoài repository trong Owner audit workspace; final Team
Lead packet là implementation authority duy nhất. Red/Blue/Codex packets chỉ giữ
review lineage/correlation, không thay source, Git, test hoặc runtime evidence.

Exact start HEAD: `a0167adfef5fd27e317d2810170d591d45cdc181`.
Historical compatibility HEAD:
`681ceb53b43a3247c324ae3ea786d1c3194b0c90`.

Đây chỉ là parent coordination index. Genesis, roadmap, phase charter, Context task
ledger, source/runtime evidence, review và handoff giữ authority riêng. Plan không tự
chứng minh implementation, acceptance, release hoặc AOS-18 authority.

## Start gate và causal verification

Start gate đạt trên `main` sạch: Lifecycle `BOUND`, Genesis revision `2`
`confirmed`, Context Memory `FRESH`, active task count `0`, status ceiling
post-R2.2 và AOS-18 chưa mở. Packet R2.3 là Team Lead artifact mới nhất được cung cấp.

Codex đã kiểm lại bằng current source/runtime, không dùng reviewer report làm truth:

- Root A regression floor đạt `32/32` focused case; `4097` vẫn là terminal reserve
  và `4098` invalid.
- Sau HISTORY publish, xóa toàn bộ runtime làm ordinary retirement recovery trả
  `RETIREMENT_RECOVERY_NOT_FOUND` trong khi LIVE và HISTORY cùng tồn tại.
- Failed attempt không có successor vẫn trả `RETIREMENT_PROOF_REQUIRED` ngay cả khi
  canonical handoff validator được chứng minh có thể chấp nhận proof.
- Public plural graph path với injected limit `2` đã persist record thứ `3`;
  same-service issued cache vẫn cấp readiness cho graph đã retire.
- Exact historical R2.1 public fixture tại `681ceb53` persist `258` graph hợp lệ.

Durable S0 reproduction ledger:

| Oracle | Read-only protocol | Observed result | Evidence anchor |
| --- | --- | --- | --- |
| Root A | Chạy hai focused drivers certificate capacity trên current checkout, attempt 1, zero retry | `15/15` và `17/17`, tổng `32/32` | `test_certificate_capacity_transactions.py`, `test_certificate_capacity_compatibility.py` |
| Retirement runtime loss | Temp application state: publish HISTORY, xóa `_runtime/orchestration`, tạo fresh service rồi recover exact transaction | `RETIREMENT_RECOVERY_NOT_FOUND`; LIVE và HISTORY cùng tồn tại | `retirement.py::_recovery_state` đọc bắt buộc runtime `retirement-index.json` |
| Attempt handoff | Failed attempt không successor; canonical handoff validator được stub thành accepted, rồi gọi retirement plan | `RETIREMENT_PROOF_REQUIRED`; accepted handoff không được dispatch | `retirement.py::_snapshot` chỉ duyệt successor branch |
| Graph public capacity | Temp state, inject LIVE limit `2`, persist ba distinct graph qua plural public transaction path | `3/3` persist, zero capacity error | `transactions.py::apply` plural path thiếu graph distinct-create preflight |
| Issued-cache retirement | Issue graph, retire durable record, gọi `ready_set()` trên cùng service | `ok` / `GRAPH_VALID` | `service.py::_authorize_graph` trả cache authority trước durable membership |
| Historical compatibility | Export exact tree tại `681ceb53` vào temp directory và chạy public plural graph fixture | `258` graph persist, zero error | Git object `681ceb53b43a3247c324ae3ea786d1c3194b0c90` |

Các protocol trên chỉ mutate temporary directory rồi xóa; không mutate application
state/repository. Đây là start-gate causal evidence, chưa phải V1 acceptance. DR/AC/GL
phải chuyển từng oracle thành focused versioned test/evidence trước khi claim fix.

Không có `NEW_ROOT`. Current application orchestration state không tồn tại, nên
compatibility repair được chứng minh bằng source-backed fixture, không mutation dữ
liệu thật.

## Frozen result contract

R2.3 chỉ đóng ba sub-root của Root B:

1. **RB-S1 durable convergence authority:** exact application-owned HISTORY bundle
   đủ để discover, validate và converge sau runtime loss; runtime chỉ là accelerator.
2. **RB-S2 closure alternative dispatch:** failed/cancelled attempt được retire bằng
   exact admitted successor **hoặc** canonical current durable handoff có timestamp
   không trước `ended_at`.
3. **RB-S3 graph lifecycle gate:** candidate authority tách durable current
   membership; every distinct-create path giữ LIVE=256; `generation` chỉ là label;
   legacy/current over-capacity graph có repair bounded và strictly decreasing.

Graph truth không được bầu bằng generation, timestamp, graph ID hoặc lexical order.
Task ledger vẫn là task truth. HISTORY tombstone không tự cấp current authority.

## Finite execution graph

Parent có hơn tám executable node nên chỉ là index:

```text
S0 → DR1 → DR2 → DR3 → DR4 → AC1 → AC2
   → GL1 → GL2 → GL3 → GL4 → GL5 → V1 → R1 → H1
```

Subplan authority:

- [durable convergence](aos17-r2-3-durable-convergence-subplan.md): DR1–DR4;
- [attempt closure](aos17-r2-3-attempt-closure-subplan.md): AC1–AC2;
- [graph lifecycle/repair](aos17-r2-3-graph-lifecycle-repair-subplan.md): GL1–GL5;
- [verification/closeout](aos17-r2-3-verification-closeout-subplan.md): V1–H1.

Chỉ một canonical task active. Mỗi node có fresh base, caller-supplied capacity
envelope, primitive admission, exact scope, TDD RED khi đổi behavior, watchdog,
Final Review, content commit, durable handoff và Context refresh.

## Global capacity và verification

- Một behavior concern/node; mặc định ≤500 positive non-generated source/test lines,
  ≤12 non-generated path và ≤20 executable case/driver.
- Node chạm `.agents/_tools` replay `root_cardinality` từ cùng base; direct-root
  public name mới không được self-authorize.
- Command ceiling `120s`, heartbeat ≤`15s`, process-tree kill, attempt một và
  zero automatic retry. Aggregate >10 phút phải shard.
- Generated release manifest được khai riêng; không che source/test growth.
- Hosted dispatch count bắt buộc giữ `0`.

S0 scope là chín documentation path, source/test `0`, budget `1400` documentation
growth line, concurrency `1`. Capacity primitive đo net `documentation_growth_lines`
(không phải raw additions); replay tại claim checkpoint `16f903da` trả `ADMITTED`.

Expected writable scope trong các subplan chỉ là routing forecast. Trước mỗi node,
individual canonical claim và caller-supplied Capacity envelope phải freeze exact
path list; forecast không tự cấp write authority.

## Challenge và ruling

Confirmed Genesis giữ continuity → portability → governed autonomy; safety,
constitutional correctness, project isolation và owner sovereignty không bị đánh
đổi. Sáu-axis rubric chỉ được dùng để falsify recovery, authority, correlation,
transaction và completion; nó không tạo roadmap/task authority.

- Generic event sourcing/database bị loại vì tăng ownership và không cần cho exact
  record-centric recovery.
- Generation head/epoch cho graph bị loại vì caller label không phải authority.
- Automatic GC/legacy winner selection bị loại vì không chứng minh current truth.
- Repair dùng bounded cursor/exact ID và strict live-count decrease; archive growth
  dài hạn vẫn thuộc AOS-19.

Ruling S0: thực thi trên canonical `main` vì packet pin exact start/final HEAD,
requires commits/handoffs và Owner cấp full-goal authority. Tách worktree sẽ tạo
branch/merge ngoài frozen execution graph; chi phí nếu ruling sai là cần rebase các
checkpoint local, không có push/external side effect.

## STOP conditions

`STOP_AND_REPORT` khi causal model sai vật chất, xuất hiện independent
`NEW_ROOT`, cần authority/storage domain mới, repair không bounded/finite, phải
rewrite certificate, cần #4098, issued cache không tách được current membership,
handoff cần schema mới hoặc safety/release/test gate phải yếu đi.

Mechanical Capacity overflow dùng `STOP_AND_SPLIT` trong cùng semantic node.

Maximum H1 status:
`AOS-17 R2.3 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.3 AUDIT`.
