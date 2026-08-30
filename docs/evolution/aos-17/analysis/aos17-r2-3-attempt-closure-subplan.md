# AOS17-R2.3 — Subplan attempt closure AC1–AC2

Trạng thái: **AUTHORIZED — AC1 CONTRACT FREEZE ACTIVE**

Parent:
[R2.3 Root-B successor closeout](aos17-r2-3-root-b-successor-closeout-plan.md).

## Frozen semantic

Failed/cancelled terminal attempt eligibility là:

`exact admitted successor OR valid durable Context handoff`.

Handoff dùng canonical Context Memory receipt hiện hành; không tạo schema/domain mới.
Proof phải bind exact repository artifact/current Git evidence theo current contract,
same `project_id`, same `task_id` và
`handoff.created_at >= attempt.ended_at`. Invalid/missing timestamp fail closed với
temporal reason riêng. Handoff chỉ đóng terminal history; không authorize retry,
lease, execution hoặc archived attempt.

## Nodes

| Node | Outcome | Expected writable scope | Acceptance |
| --- | --- | --- | --- |
| AC1 | Versioned handoff temporal contract | New attempt-handoff contract artifact và parent/subplan status | Exact fields, precedence, reason floor và negative oracle frozen; zero source behavior mutation |
| AC2 | Successor-or-handoff dispatch | `retirement.py`, focused attempt-handoff test, topology, generated manifest | Correct proof retires; wrong project/task/hash/stale/uncommitted/pre-terminal rejects; live validation blocks; live=256 frees slot |

AC1 versioned contract authority:
[attempt handoff closure contract v1](aos17-r2-3-attempt-handoff-contract.md).

No-live-dependent-validation guard chạy trước closure alternative. Successor proof và
handoff proof đều phải stale-guard lại trong apply transaction. Retry vẫn explicit và
current-authority-bound.

## Verification

Focused driver ≤20 case, production live-limit parity + injected small-limit proof,
`120s` timeout, heartbeat `15s`, process-tree kill, zero retry; Final Review và
handoff riêng cho AC1/AC2.
