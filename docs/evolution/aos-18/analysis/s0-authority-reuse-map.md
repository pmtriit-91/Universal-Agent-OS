# S0 — Authority Reuse Map

Status: VERIFIED source inventory; owner Codex; baseline `3a29fbdf`.
Task `aos18-s0-authority-reuse`; [execution plan](execution-plan.md).

| Subject / concern | Authority hiện hữu | Reuse / gap |
| --- | --- | --- |
| task / handoff | `.agents/_tools/context_memory/task_ledger.py`, active ledger, immutable segments/handoffs | Terminal disposition và evidence refs derive; không suy acceptance/owner outcome từ handed-off |
| attempt / validation / mutation / recovery | `.agents/_tools/multi_agent_orchestration/`, existing versioned records và transaction receipts | Đọc explicit status/reason/evidence; missing evidence UNKNOWN; không ghi authority từ analysis |
| plan / challenge / decision | `.agents/_tools/governed_reasoning/service.py`, contracts/planning/challenge/decision/transactions | Existing normalized receipts, critic relation và decision gates; proposal chỉ input, không decision |
| memory | `.agents/_tools/context_memory/health.py`, evidence.py, stores/source_refs | Freshness/hash/conflict derive; token loading hoặc unused/counterfactual harm không được suy từ stored record |
| routing | `.agents/_tools/agent_os_resolver.py`, agent_os_capabilities.py, routing registries | Exact synthetic inputs chạy deterministic resolver; expected behavior lấy từ intent/workflow contract trước result |
| capability usage | `.agents/_tools/capability_lifecycle/telemetry.py` | Bounded coarse outcome có sẵn, usage_review không chứng minh task completion/causal effect; không mở collection |
| phase / acceptance | roadmap, charter, current-status, Team Lead acceptance và review evidence | Phase subject không phải task; evaluation không sửa phase acceptance |
| eval_case | existing eval harness và committed synthetic fixture | Corpus ID/version/hash + case ID; không replay inferred historical prompts |

Runtime source cho thấy workflow dùng substring trigger và fallback; capability dùng
trigger/token/descriptor score. Chúng là algorithmic observations, không semantic oracle.
ROUTER-SEM-01 cần counterexample về expected intent; field impact vẫn UNKNOWN.

Authority topology giữ nguyên: canonical evidence → read-only evaluation → reviewable
proposal → governed plan/challenge/decision → task/mutation/release authority hiện hữu.
Không cần authority hoặc Observation Record mới. Source/receipt hash là evidence
identity, không tự chứng minh evidence đúng nghĩa hoặc independent.

Gaps cần S1/S2: multi-dimensional outcome, typed comparable episodes, exposure denominator,
causal identification, evaluator relation, privacy cost. Missing task acceptance hoặc
owner utility giữ UNKNOWN; không dùng heuristic bổ sung field observation không tồn tại.

Final Review: PASS (correlated self-review). Map links/path inventory kiểm tồn tại;
no runtime/schema delta; chưa claim S1/D0/evaluator completion. Next S1.
