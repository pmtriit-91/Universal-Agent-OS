# AOS17-R2.3 — Subplan graph lifecycle/repair GL1–GL5

Trạng thái: **AUTHORIZED — BLOCKED BY AC2 HANDOFF**

Parent:
[R2.3 Root-B successor closeout](aos17-r2-3-root-b-successor-closeout-plan.md).

## Frozen graph authority

Candidate authorization phục vụ build/plan trước persistence và có thể dùng current
Context/Git/ledger authority cùng in-memory issued proof. Current authorization phục
vụ readiness/use sau persistence và bắt buộc exact durable LIVE admission, current
provenance, project/task authority và không có same-ID HISTORY tombstone.

`graph.generation` là schema-compatible projection/revision label; không phải
currentness, successor, task truth hay winner. Không tie-break bằng generation,
timestamp, ID hoặc lexical order.

## Nodes

| Node | Outcome duy nhất | Expected writable scope | Acceptance |
| --- | --- | --- | --- |
| GL1 | Candidate/current split | `service.py`, focused current-membership test, topology, generated manifest | Candidate build works; current use needs durable membership; stale issued cache/history reject; fresh service admits current graph |
| GL2 | Capacity + non-authoritative generation | `transactions.py`, `retirement.py`, focused boundary test, topology, generated manifest | 255→256 pass; public #257 zero-write; no-op/replacement count-neutral; equal generation not global ambiguity |
| GL3 | Bounded canonical legacy bootstrap | New graph-repair module/service method, focused bootstrap test, topology, generated manifest | Canonical derives current authority, not legacy winner; composite count non-increasing; invalid state conflict |
| GL4 | Exact decreasing repair | Graph-repair module, focused historical/current overgrowth test, topology, generated manifest | Bounded cursor/exact ID; every successful archival step strictly decreases count; finite to ≤256; tamper/cross-project conflict |
| GL5 | Adapter/compatibility/portability parity | Existing CLI/MCP/service adapter paths and focused parity/package tests, topology/registry, generated manifest | Only currently exposed surfaces; restart, R2.1/R2.2 fixture, package/update/rollback reason parity |

GL2 có thể split capacity preflight và retirement generation removal thành mechanical
children nếu >500 lines hoặc >20 case; GL3/GL4 không được gộp nếu bootstrap composite
và decreasing loop không review độc lập.

## Repair protocol floor

- Validate exact graph record, admission, project/task authority và history conflict
  trước mutation.
- Cursor/batch không load arbitrary N record; không bless invalid data.
- Preserve exact record/certificate bytes in HISTORY; không issue #4098.
- Bootstrap composite không tăng live count; mỗi archival repair step sau đó giảm
  đúng một live graph.
- At ≤256, normal inventory phải pass và legacy repair mode kết thúc.

Reason floor phân biệt capacity exhausted, current membership required/retired,
legacy repair required/conflict/complete và supersession recovery conflict.

## Verification

Production constant parity, exact historical archive tại `681ceb53`, current
pre-R2.3 bypass fixture, fresh-service/restart và package preservation. Mỗi driver
≤20 case, `120s` timeout, heartbeat `15s`, process-tree kill, zero retry.
