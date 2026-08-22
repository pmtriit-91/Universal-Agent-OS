# AOS-17 — Opening Readiness and Architecture Challenge

Ngày: 2026-08-22

## Decision

**Giữ AOS-17 trong roadmap nhưng sửa phạm vi và wording.** Xóa hoặc trì hoãn phase
sẽ để lại khoảng trống thật; giữ nguyên wording cũ sẽ trộn Core contracts với
host-specific spawning, automatic merge và một claim “validator độc lập” không thể
chứng minh.

## Evidence-backed necessity

Task ledger v2 hiện có thể claim scope, bind base commit, reject path overlap, tiếp
tục/handoff và lưu terminal history. Nó không biểu diễn dependency, ready set,
lease expiry/heartbeat, assignment/capacity, attempt/cancellation/retry, validation
oracle hoặc crash-safe orchestration state. AOS-16 cung cấp reasoning transaction
nhưng không sở hữu delegation/scheduling.

Vì vậy AOS-17 là successor đúng dependency: nó giảm manual micro-orchestration mà
không thay constitution. Confidence: **HIGH**, dựa trên current schemas, source,
tests, routing registry và task-ledger runtime.

## Alternatives

| Option | Kết luận | Lý do |
| --- | --- | --- |
| Giữ nguyên roadmap cũ | Rejected | Scope quá rộng; không tách Core/host; “independent validator” và “conflict handling” mơ hồ |
| Bỏ/hoãn AOS-17 | Rejected | Existing ledger không giải quyết dependency, lease, readiness, attempt và validator evidence; owner vẫn điều phối micro-step |
| Giữ phase, revise semantics | Selected | Bảo toàn dependency/purpose nhưng tạo enforceable boundary và measurable exit gate |

## Constitution-first challenge

| Failure mode | Challenge | Resolution |
| --- | --- | --- |
| Mission drift | Tối ưu agent count/throughput có thể lấn continuity và owner sovereignty | Outcome là safe coordination; throughput chỉ là operational metric, không phải constitutional success |
| Circular success | “Validator pass nên task complete” tự tham chiếu nếu validator tự định nghĩa acceptance | Acceptance oracle phải được bind trước attempt và evidence provenance phải validate |
| Unmeasurable outcome | “Điều phối tốt” không có oracle | Đo admission conflict, ready-set determinism, recovery critical set, FN/FP validation và lost-state rate trong declared envelope |
| Scope quá rộng | Scheduler, host spawning, merge, remote service và UI bị gộp | Tách host-neutral Core, thin adapter, non-goals và dependent future phases |
| Invariant không enforce | “Không duplicate” nếu chỉ là prompt instruction | Lease generation, scope/base guards, atomic transaction và adversarial concurrency fixtures |
| Suy diễn product truth | Giả định mọi client hỗ trợ spawn/cancel hoặc validator độc lập | Chỉ claim witnessed adapter/version/platform; unknown host matrix giữ non-blocking |

## Six-axis adversarial review

Rubric sáu câu hỏi là challenge input, không phải authority hay task generator.

- Product/UX: primary user cần giảm micro-orchestration, nhưng escalation bắt buộc vẫn
  là correct behavior. Không hứa “zero owner interaction”.
- Architecture: graph phải project canonical task ledger; service không được tạo
  second router/database. Host adapter là one-way dependency.
- Scale/cost: mọi graph/task/lease/attempt/evidence list có cardinality và byte
  ceiling. AOS-17 không claim thousand-agent scale; AOS-19 mới sở hữu scale proof.
- Operations: lease expiry, heartbeat loss, process crash, stale lock, partial write,
  cancellation và recovery cần deterministic reason/receipt.
- Compliance/privacy: persist structured references/results, không raw prompt,
  conversation, CoT, secret hoặc full unredacted logs.
- Black swan: clock regression, duplicate heartbeat, owner crash, orphan attempt,
  base divergence, symlink/path collision, invalid validator evidence và recovery
  replay đều phải fail closed hoặc recover trong declared envelope.

## Validator independence challenge

Khác role, prompt hay agent ID không chứng minh independence. Validation record phải
khai báo ít nhất context relation, model/tool relation nếu biết, evidence overlap và
acceptance-oracle origin. Hệ thống chỉ claim `independent` khi contract/evidence đáp
ứng tiêu chí versioned; nếu thiếu thì `correlated` hoặc `unknown` và completion policy
có thể yêu cầu thêm oracle/human confirmation.

## Conflict and merge challenge

Path-prefix overlap hiện tại là safety floor, không phải semantic merge engine.
AOS-17 chỉ thêm detection trên task/scope/base/lease/evidence tuple và tạo explicit
resolution plan. Automatic content merge, last-writer-wins hoặc majority arbitration
đều bị reject vì có thể ghi đè owner truth hoặc tạo false completion.

## Host boundary challenge

Repository không chứng minh mọi client có API spawn/cancel/heartbeat đồng nhất.
Core vì vậy chỉ tạo deterministic assignment/execution intent. Adapter phải witness
capability và trả unsupported/fail-closed khi host không có primitive. Không patch
host-global configuration và không dùng UI/MCP làm boot authority.

## Unknowns không blocking opening

- future supported client/host matrix;
- practical concurrency/cost baseline;
- platform-specific cancellation/process-tree semantics ngoài witnessed envelope;
- operational maturity thresholds và field failure distribution.

Các unknown này chặn compatibility/maturity claim tương ứng, không chặn host-neutral
contract work. AOS-21 mới quyết định maturity envelope sau field pilot.

## Opening verdict

`PROCEED_WITH_REVISED_SCOPE`. Blocker `0`, material finding còn mở `0`. W1 inventory
chỉ bắt đầu sau durable W0 handoff; inventory có quyền `STOP_AND_SPLIT` nếu planned
path/capacity hoặc authority ownership khác current evidence.
