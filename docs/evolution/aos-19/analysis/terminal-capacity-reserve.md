# AOS19 R0 — Reserve terminal capacity trước admission

Owner Codex; task `aos19-r0-terminal-reserve`, authority [E0](acceptance-envelope.md).
Concern Root01 useful progress/capacity, không thêm root hoặc scheduler/store.

## Finding và remediation

F0 real-service probe trên source `e6c3a89e84fb98b46ef6a3cc0ec7b22829238427`:
task history4096segments, `plan_claim_task` vẫn trả ok/claim-task. Existing terminal
append reject `TASK_LEDGER_V2_SEGMENT_LIMIT`. Probe không apply vào real repository;
disposable fixture cho thấy owner work có thể được admit mà không còn chỗ terminalize.
Finding `AOS19-ADMISSION-01` material, owner Codex, gate trước liveness/V0.

Giữ capacity4096, mỗi active/blocked task reserve một terminal segment bằng derived
invariant `history_entry_count + active_task_count <=4096`. Claim mới chỉ admissible
khi tổng hiện tại <4096. Không lưu reservation record riêng; existing task/index là
authority. Planner reject `TASK_TERMINAL_CAPACITY_EXHAUSTED` trước tạo accepted task.
Validator kiểm cùng invariant để persisted/target overcommit không trở thành FRESH;
`TASK_LEDGER_V2_TERMINAL_CAPACITY_OVERCOMMITTED` fail closed cả blocked tasks.
Existing canonical apply kiểm target health dưới lock và rollback invalid target,
giữ stale-plan/byte guards; không bỏ lock hoặc replan mù.

Terminal transition giảm active count một và tăng history một, giữ reserve invariant.
Owner handoff còn active giữ nguyên reservation; new claimant không chiếm slot của
task đang blocked. V1 behavior giữ nguyên. Không tăng limit, delete history hoặc
loại task đã thất bại khỏi eligible denominator. Work ngoài capacity phải được phân
loại trước admission; phase không claim unlimited churn.

Legacy overcommitted v2 state nay DEGRADED, cần explicit inspected recovery/migration
decision; không auto delete history/task hoặc tự mở rộng storage. Canonical workspace
ở khoảng567segments, không có legacy overcommit. Đây là compatibility boundary có
reason code, không giả mọi prior state đều FRESH. Capacity restoration ngoài existing
envelope cần governance; current implementation không hứa giải quyết unbounded history.

## Verification và review

Real Git/Context fixture7/7 PASS:4096reject;4095last-slot plan/apply; reserved slot
không admit task thứ hai; actual handoff hoàn tất;4096history records giữ nguyên và
task effect đúng một lần; persisted blocked overcommit fail closed. Các fixture dùng
actual canonical apply/handoff, không FakeService thay useful-progress oracle.
Task-ledger-v2-transition regression14/14 PASS. Tests bounded <120s, không automatic retry.
Chưa proof fairness hoặc C1–C4; các acceptance đó tiếp tục required.

Final Review **PASS** cho bounded reservation correction, relation correlated.
Exact semantic paths task_ledger/test/topology/analysis/charter; generated manifest/
Context qua canonical workflow. Source/test<=420lines,docs<=180,data<=6000,cases<=12;
root tools40 giữ nguyên. Relevant governance/Core/Capacity phải PASS trước checkpoint.
Không resolver/router/eval behavior change, không AOS18 analytical store, không hosted/
cross-platform/release claim. Rollback reviewed revert và regenerate manifest; không
khuyên revert để tiếp tục admit work ngoài capacity. No AOS19 self-accept/AOS20 opening.

Checkpoint validation: Core610/610, governance2/2, Capacity PASS (growth59source/test,
53docs,371data bytes trước note), diff-check PASS. Không invalidation cho unrelated
runtime suite; matched task-ledger regression đã chạy sau source change.
