# AOS18 — kế hoạch thực thi toàn phase

Authority: TL-AOS18-FULL-GOAL-AUTONOMOUS-EXECUTION-2026-09-05; owner Codex,
final canonical acceptance thuộc Team Lead. Baseline `3a29fbdf73dbe042babfc6e0a7c0d8be334fa7e8`.
Status: ACTIVE; [charter](../phase-charter.md) và [roadmap](../../../roadmap.md)
giữ purpose/roots/sequence. Packet supersede giới hạn opening-only cho execution mới;
không rewrite opening evidence thành implementation evidence.

## Index và các sub-plan hữu hạn

Index chín node không là một task claim. Ba sub-plan nối theo predecessor:

1. Contract: S0 authority reuse → S1 epistemic contract → S2 field/privacy proof → D0.
2. Evaluation: I1 frozen ROUTER-SEM-01 evaluator → I2 routing/plan/memory diagnosis.
3. Governance/exit: G1 proposal integration → G2 privacy/recovery/isolation → V1.

Mỗi node có task riêng (implementation có thể tách thêm trước mutation), một outcome,
exact paths, base và capacity primitive; chỉ advance khi predecessor đã review/commit.
No schema/storage/engine trước D0. D0 được Codex quyết định trong frozen roots.
Không self-accept phase, không AOS19, không tự chuyển evaluation sang authority.

## Acceptance độc lập với giải pháp

| Node | Evidence cần có |
| --- | --- |
| S0 | Authority reuse map dựa trên source, derived/irreducible/unknown gaps |
| S1 | Outcome dimensions, subject identity, claim/causal/recurrence/independence semantics |
| S2 | Candidate fact classification, necessity và privacy proof trước collection |
| D0 | Decision có alternatives, persistence, isolation, migration/recovery/rollback |
| I1 | Exact synthetic corpus, oracle độc lập với resolver output, deterministic evaluator falsifiable |
| I2 | Routing/plan/memory diagnosis có denominator/comparability/gaps, không scalar success |
| G1 | Reviewable improvement input vào existing governed decision path; không auto-apply |
| G2 | Privacy và absent/corrupt/stale learning không phá ordinary continuity |
| V1 | Shadow/regression, current-source cumulative review, handoff local evidence |

## Capacity và checkpoint

S0 task `aos18-s0-authority-reuse`: outcome authority reuse. Exact semantic scope:
`docs/evolution/aos-18/analysis/execution-plan.md`,
`docs/evolution/aos-18/analysis/s0-authority-reuse-map.md`,
`docs/evolution/aos-18/phase-charter.md`, `docs/context/current-status.md`, `docs/roadmap.md`.
Primitive need/max: paths 5, source_test_lines 0, cases 2, seconds 120, concurrency 1,
allocated 0; docs growth 250, data growth 0, max file bytes 1048576.
Generated claim/refresh/continue/handoff riêng: active-tasks, context-manifest,
hot/warm, Project Memory; receipt/index/segment exact paths được plan inventory trước apply.
Các node sau khai báo envelope tại artifact riêng trước claim; source/test tối đa 500,
12 non-generated paths, driver tối đa 20 cases. Không mở rộng ceiling khi vượt.
Verification command timeout 120s, heartbeat <=15s, process-group kill, zero retry;
shard tổng <=10 phút. Trước mỗi checkpoint: full workstep diff/Capacity/Final Review.
Content commit rồi canonical refresh/continue/handoff và generated commit khi cần
để evidence bind committed source; không manual edit generated authority.

## Challenge và risk

Mission: owner hiểu evidence và unknown trước behavioral change. Reuse authority
tránh control plane thứ hai; alternative universal per-task record bị frozen roots cấm.
Rủi ro lớn nhất là deterministic score bị hiểu thành semantic truth, field prevalence
hoặc acceptance. Mitigation: independently specified oracle, typed dimensions,
synthetic/field separation và explicit uncertainty. Privacy: không đọc/persist raw task
text để học; chỉ whitelist facts cần claim. Scale/hosted proof giữ AOS19 owner/gate.
Black-swan: corrupted learning không được chặn boot/task/recovery; kiểm fault injection
và dependency topology tại G2. Không cần architecture review council; targeted reviewer
chỉ khi thêm counterexample/evidence, relation cùng model phải ghi correlated.
Rollback từng task qua reviewed revert và normal Context recovery; không destructive reset.
STOP_AND_REPORT khi cần root/authority/causal ceiling mới; STOP_AND_SPLIT khi vượt Capacity.
