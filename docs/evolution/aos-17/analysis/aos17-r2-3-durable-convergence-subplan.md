# AOS17-R2.3 — Subplan durable convergence DR1–DR4

Trạng thái: **AUTHORIZED — BLOCKED BY S0 HANDOFF**

Parent:
[R2.3 Root-B successor closeout](aos17-r2-3-root-b-successor-closeout-plan.md).

## Contract

Durable recovery bắt đầu từ exact `record_kind + record_id`, không từ runtime
transaction index. Shared primitive chỉ được discover/validate exact HISTORY bundle,
retirement receipt, original target, admission lineage và application-owned state.
Nó không phải generic recovery/event framework và không scan arbitrary N record.

## Node graph

| Node | Outcome duy nhất | Expected writable scope | Acceptance/checkpoint |
| --- | --- | --- | --- |
| DR1 | Exact durable history discovery | `durable_history.py`, focused discovery test, topology, generated manifest | Exact kind/ID lookup; receipt/admission/target/authority validation; read-only; bounded |
| DR2 | Ordinary retirement rehydration | `retirement.py`, focused durable-recovery test, topology, generated manifest | HISTORY+LIVE/admission combinations converge or conflict after runtime deletion; archived state never current |
| DR3 | Lease pending/anchor/head convergence | `retirement.py`, focused lease convergence test, topology, generated manifest | Pre/post-publish crash matrix; no reuse/double advance/fabricated head; next generation legal |
| DR4 | Graph supersession durable recovery | `graph_supersession.py`, focused durable graph-recovery test, topology, generated manifest | Every meaningful window converges/conflicts without runtime; old graph never current |

Exact filenames may receive a mechanical split when inventory proves a Capacity Gate
threshold; semantic ownership không đổi. New test drivers cap at 20 case each.

## Durable state classification

- HISTORY valid + exact LIVE + exact/subset admissions: finish only the proven
  interrupted operation.
- HISTORY valid + LIVE absent + exact residual admissions: remove exact residuals.
- HISTORY valid + LIVE/admissions absent: terminal finalized.
- HISTORY valid + changed LIVE, unknown/tampered admissions: conflict, zero mutation.
- No HISTORY: pending cleanup only when original LIVE/admissions, anchor/head và
  absence of successor all remain exact; otherwise conflict.

DR3 additionally binds pending, anchor and head to the same retirement receipt and
preserves monotonic next generation. DR4 may rollback or finish only from exact
old/new canonical state; HISTORY never elects graph truth.

## Verification envelope

Mỗi node: focused ≤20 case, `120s` hard timeout, heartbeat `15s`, process-tree
kill, zero retry; Final Review kiểm recovery safety, compatibility, portability,
privacy và Root A #4097/#4098 floor trước handoff.
