# AOS-15 W6 — Opening và decomposition plan

Trạng thái: **P0a HANDED_OFF; P0b ACTIVE; behavior implementation BLOCKED**

Base mở plan: `e9c386b96d63d7f2fd0edb87379d79d0fbc911de`  
Task hiện tại: `aos15-w6-p0b-capacity-enforcement`
Decision: [`AOS15-D-W6-BOUNDED-001`](../decisions/w6-bounded-execution-strategy.md)

## Outcome và boundary

W6 phải đóng đúng sáu gate còn lại của AOS-15:

1. Windows reserved-name, case-fold và Unicode path collision;
2. dependency-ordered restore;
3. stale-lock recovery;
4. multi-generation portability;
5. partial-loss recovery;
6. clean-clone release proof.

Non-goal: không mở AOS-16/AOS-17, không tạo actual Genesis, không refactor W5 ngoài
nhu cầu trực tiếp của một gate, không xây generic backup product và không claim
hosted/cross-platform result từ local simulation.

## Capacity envelope của parent plan

Parent plan này chỉ là index điều phối. Nó không được dùng làm một implementation
claim. Normative threshold nằm trong `docs/work-governance-contract.md`.

- Mỗi task có đúng một behavior concern và tối đa 12 non-generated writable path.
- Dự kiến non-generated diff tối đa 500 dòng; chưa ước lượng được thì inventory-only.
- Test driver tối đa 20 case; driver trên 1.000 dòng phải được shard trước khi thêm
  case.
- Mỗi child command hard timeout tối đa 120 giây, heartbeat tối đa 15 giây,
  process-tree kill và zero automatic retry.
- Verification dự kiến quá 10 phút phải được tách shard; full integration không chạy
  trong từng implementation task.
- Mỗi task có Final Review, commit và durable handoff độc lập.

Vượt một ngưỡng là `STOP_AND_SPLIT`, không phải lý do tăng ceiling.

## Dependency graph

```text
SP0 Control plane
  P0a governance + decision + parent index
    -> P0b capacity enforcement projection
      -> P0c W6 bounded harness/registry
        -> SP1 Safety contracts
             P1a Windows path collision
             P1b dependency-ordered restore
             P1c stale-lock recovery
        -> SP2 Recovery proofs
             P2a multi-generation portability
             P2b partial-loss recovery
             P2c clean-clone proof
        -> SP3 Release
             P3a local integration + source freeze
             P3b authorized hosted/cross-platform evidence
             P3c cumulative review + AOS-15 closeout
```

SP1 task có thể chạy tuần tự sau P0c. SP2 phải dùng contract ổn định từ SP1; P2c phụ
thuộc P2a và P2b. SP3 chỉ mở khi cả SP1 và SP2 đã handoff.

## Sub-plan registry

| Sub-plan | Executable node | Outcome hữu hạn | Trạng thái |
| --- | --- | --- | --- |
| SP0 Control plane | P0a | Capacity Gate, challenge decision, parent index | Handed off at `e27fb87` |
| SP0 Control plane | P0b | Boot/planner/reviewer projection và focused drift fixture | Active |
| SP0 Control plane | P0c | Registry cho đúng sáu deferred case, shard/timeout baseline; không đổi behavior | Blocked by P0b |
| SP1 Safety | P1a | Fail closed cho Windows reserved/case-fold/Unicode collision | Blocked by P0c |
| SP1 Safety | P1b | Restore plan/apply theo dependency DAG, cycle/missing edge fail closed | Blocked by P1a |
| SP1 Safety | P1c | Stale-lock detection/recovery không phá live owner | Blocked by P1b |
| SP2 Recovery | P2a | Migrate nhiều generation mà không mất semantic/unknown field | Blocked by SP1 |
| SP2 Recovery | P2b | Phục hồi partial loss theo criticality, không nâng incomplete state thành authority | Blocked by P2a |
| SP2 Recovery | P2c | Clean clone khôi phục exact critical set không cần chat | Blocked by P2b |
| SP3 Release | P3a | Local integration, exact source freeze và bounded aggregate | Blocked by SP1+SP2 |
| SP3 Release | P3b | Hosted evidence trên platform được roadmap yêu cầu | Blocked by P3a + external authority |
| SP3 Release | P3c | Cumulative Phase Review Gate, release/closeout/handoff | Blocked by P3b |

Mỗi sub-plan tối đa ba executable node. Trước khi claim từng node, agent phải bổ sung
exact path scope, LOC estimate, case budget, timeout budget và acceptance matrix.
Nếu một node cần hơn một behavior domain, nó phải tách tiếp thành `a`, `b`, `c`;
không sửa parent scope để hấp thụ phần phát sinh.

## Acceptance theo sub-plan

### SP0 — Control plane

- P0a: governance có threshold bắt buộc; decision ghi alternative/challenge; roadmap,
  phase charter và current status không mâu thuẫn.
- P0b: release-owned projection nhắc và enforce inventory/stop-and-split; focused
  behavioral fixture chặn mega-claim giả lập; manifest parity sạch.
- P0c: đúng sáu W6 case được đăng ký mà chưa đánh dấu pass; từng shard có selector,
  progress, timeout và kill descendant; baseline cũ không regress.

### SP1 — Safety contracts

- P1a: collision được normalize theo target Windows semantics trước mọi write; không
  làm yếu POSIX path containment.
- P1b: restore order xuất phát từ dependency graph; missing/cycle/ambiguous edge fail
  closed trước apply; rollback boundary giữ nguyên.
- P1c: lock live không bị chiếm; stale lock chỉ recover bằng evidence bounded; crash
  giữa recovery không để state giả-complete.

### SP2 — Recovery proofs

- P2a: ít nhất hai migration hop qua registered generation, preserve unknown field và
  fail closed generation không hỗ trợ.
- P2b: synthetic critical-record loss trả reason code đúng; repair không tự tạo owner
  truth hoặc raw conversation.
- P2c: fresh clone từ reachable Git evidence khôi phục critical set và xác định đúng
  state-aware Genesis `missing`.

### SP3 — Release và closeout

- P3a: focused suite + Context Memory + Continuity + lifecycle/aggregate pass trên
  exact frozen source; zero timeout/retry.
- P3b: evidence phân biệt local simulation với hosted Windows/macOS/Linux; không có
  platform claim thiếu run authority.
- P3c: Cumulative Phase Review Gate trả `PASS` hoặc `PASS_AFTER_REMEDIATION`, không
  còn blocker/material finding chưa có owner; AOS-15 handoff hoàn chỉnh trước AOS-16.

## Verification và terminal safety

Mọi command có khả năng chạy test dùng supervisor đã chứng minh:

- heartbeat định kỳ;
- timeout kill cả process group và descendant giữ pipe;
- bounded stdout/stderr tail có redaction;
- zero automatic retry;
- stop-on-first-failure trong focused task;
- aggregate chỉ chạy ở P3a/P3c, không lặp ở mỗi edit.

Failure không kích hoạt “thử thêm một full run”. Agent ghi shard/case, elapsed time,
source hash và next bounded diagnostic trước khi tiếp tục.

## Current boot card

- W5 final seal: commit `e9c386b`, transaction
  `continuity-tx-9f8da7710427d9eb42e65569`; topology complete, 6/6 required
  available, Genesis state-aware missing.
- P0a content: `6bada65`; handoff commit `e27fb87`, receipt
  `handoff-f6cb726d0b03135331e38769`.
- Active task: `aos15-w6-p0b-capacity-enforcement`.
- Mutation chỉ được phép trong exact enforcement projection/fixture scope của P0b;
  sáu W6 behavior gate vẫn chưa được claim.
- Exact next action sau handoff P0b: claim P0c bounded harness/registry; chưa claim
  sáu implementation gate.

## P0b Final Review checkpoint

Capacity envelope thực tế giữ đúng một concern, 12 non-generated writable path và
dưới 500 dòng source/test diff; focused driver có 10 case. Generated task projection
và working manifest được liệt kê riêng.

Final Review tìm thấy một material off-by-one: projection ban đầu dùng “met or
exceeded”, chặt hơn normative rule chỉ dừng khi vượt trần. Wording đã đổi thành
“crossed” và fixture thêm case chống tái diễn. Kết quả sau remediation:

- Capacity enforcement `10/10`;
- phase-review contract `6/6`;
- documentation governance `6/6`;
- Ruff và Pyright sạch trên focused fixture;
- skill validation `12/12`;
- working manifest `251/251`, lifecycle/Adapter `BOUND`.

Một aggregate run có watchdog đã kết thúc trước outer timeout và không để process con,
nhưng tool channel detach trước khi trả JSON/exit code. P0b không dùng run đó làm
evidence PASS và không auto-retry. Focused acceptance ở trên vẫn đủ cho concern P0b;
aggregate bounded đầy đủ tiếp tục thuộc integration checkpoint P3a.

Verdict pre-checkpoint: **PASS_AFTER_REMEDIATION**. Context Memory sẽ được refresh từ
content commit trước durable handoff.

## Stop conditions

Dừng và tạo handoff thay vì tiếp tục nếu base drift, scope overlap, source vượt
capacity envelope, watchdog không kill được descendant, authority mâu thuẫn hoặc
verification không thể bind exact source. Quyền “full” của owner cho phép thực thi
trong scope, không cho phép bỏ các stop condition này.
