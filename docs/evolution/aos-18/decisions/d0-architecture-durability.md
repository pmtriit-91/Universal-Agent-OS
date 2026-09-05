# D0 — Architecture / Durability Decision

Decision ID `AOS18-D0-01`; owner/technical decision Codex, 2026-09-05.
Status: DECIDED under TL-AOS18-FULL-GOAL-AUTONOMOUS-EXECUTION-2026-09-05.
Predecessors: [S0](../analysis/s0-authority-reuse-map.md),
[S1](../analysis/s1-epistemic-contract.md), [S2](../analysis/s2-field-privacy-proof.md).
Final canonical phase acceptance vẫn thuộc Team Lead.

## Decision và alternatives

Chọn **derive-on-demand; zero new persistent analytical state**.
Implement opt-in read-only evaluator/diagnostics ở nested `_tools/governed_learning/`;
không learning database, index, annotation store, universal Observation Record, collector,
background worker, normal boot dependency hoặc learning approval authority.
Static versioned synthetic corpus là test source; output JSON là ephemeral analysis,
chỉ lưu selected verification evidence qua existing governed docs/task transaction.
Không tạo durable analytical schema, migration format hoặc historical replay store.

| Alternative | Disposition / evidence |
| --- | --- |
| Per-task observation store | REJECTED: duplicate authority và private-field pressure; roots cấm |
| Sparse annotation ledger ngay | NOT SELECTED: S2 không tìm fact bắt buộc irreducible/necessary/non-unknown |
| Docs-only evaluator | REJECTED: không đủ falsifiable runtime diagnosis/proposal outcome |
| On-demand pure analysis + explicit canonical adapters | SELECTED: tái dùng source/receipts, bounded local evidence, reversible |

Decision không khẳng định mọi learning problem giải được không persistence. Future fact
nếu indispensability được chứng minh phải quay lại governed decision, không silently
collect. Unknown field prevalence, owner utility và real-world causal improvement giữ nguyên.

## Concrete execution boundary

I1 dùng frozen exact synthetic inputs/expected workflows, version/hash, deterministic
oracle comparator, positive controls và counterexamples; không sửa resolver/registry.
I2 dùng explicit canonical plan/handoff/memory subjects để chẩn đoán evidence/dependency/
freshness gaps, recurrence chỉ trong declared comparable corpus. Không suy memory unused
hoặc plan caused failure khi evidence không có. Không auto scan user text.
G1 tạo bounded draft cho existing governed plan/challenge/decision service; caller phải
cung cấp current intent/evidence/policy/approval. Evaluation không persist/apply decision.
G2 kiểm fault/path/privacy/dependency isolation; V1 shadow và cumulative local verification.

Privacy cost: static synthetic text không user-derived; output IDs/hashes có linkage risk
nhưng không outbound collection. Bounded allowlist, no raw payload/exception/title/path,
no session/account identity. Hash không anonymization. No new telemetry instrumentation.

Authority: evidence → optional analysis → proposal → existing decision → existing task/
mutation/release. Không direct learning-to-policy. No shadow pass -> release semantics.

## Failure, migration/recovery và rollback

Missing/corrupt/stale input => analytical UNKNOWN, bounded reason; không invoke repair,
write source, claim task hoặc change existing authority. Ordinary boot/continuation/
recovery không import package này. Optional command failure không trở thành lifecycle gate.
Không analytical state nên migration/backfill/transaction-recovery state mới NOT_APPLICABLE.
Recovery: sửa source bằng authority hiện hữu rồi recompute; invalidated evidence hash
không được reuse. Rollback: reviewed revert optional tools/fixtures/docs và regenerate
working manifest; preserve application state, normal release rollback hiện hữu.
Release manifest là integrity inventory cho static tools, không analytical index; thiếu
release source vẫn được Core integrity detector xử lý theo contract cũ. “Learning absence”
nghĩa không có analytical result/state, không miễn manifest integrity cho code bị xóa.

## Review và conditions

Material risk: correlated oracle expectation. Mitigation independent requirement-derived
labels, adversarial input, negative controls; relation disclosed, no field claim.
Scale/hosted/portability expansion giữ AOS19 và release policy. Không blocker thuộc frozen
roots: no new authority/ceiling/continuity dependency. Any such need STOP_AND_REPORT.
Final Review PASS (correlated self-review): S2 table supports zero persistence, architecture
root bytes unchanged; decision mở quyền implementation I1, không chứng minh I1 completion.

Capacity task `aos18-d0`: file này và `docs/evolution/aos-18/phase-charter.md`, docs <=180,
source/test/data 0, paths 2, cases 0, seconds 120, concurrency 1, allocated 0;
generated Context paths inventory trước transaction. Next I1.
