# AOS16-W0 — Constitution và architecture challenge

Trạng thái: **PASS_AFTER_REMEDIATION — W0b handoff pending**

Input authority: confirmed Genesis revision `2`, roadmap AOS-16, current Git/runtime
evidence và work-governance contract. Hai Context Memory record chỉ là advisory
challenge input.

## Constitution challenge

| Failure mode | Kết quả falsify | Resolution |
| --- | --- | --- |
| Mission drift | “Tự chủ” có thể bị hiểu thành tối ưu bất kỳ objective nào | Goal/objective phải subordinate Genesis; conflict trả `block`/`escalate` |
| Circular success | “Quyết định tốt vì engine chọn nó” không đo được | Acceptance dùng policy conformance, evidence validity, counterexample và outcome riêng; score không tự chứng minh |
| Outcome không đo được | “Better direction” thiếu oracle tuyệt đối | Đo contract-level: option disclosure, evidence coverage, stale/tamper rejection, false-negative/false-positive escalation |
| Scope quá rộng | Generator–critic dễ kéo task orchestration, telemetry, UI | Explicit non-goal AOS-17/AOS-18/AOS-20; runtime chỉ xử lý một bounded decision envelope |
| Invariant không enforce được | Văn bản “không vượt authority” có thể bị bỏ qua | Validator bắt confirmed Genesis, binding, policy disposition và applicable transaction gate trước `proceed` |
| Product truth suy diễn | Confidence/majority có thể biến assumption thành truth | Claim type giữ `fact/assumption/unknown`; chỉ source authority hợp lệ nâng truth class |

Không có maturity threshold consumer/client/scenario/day được thêm vào Genesis hoặc
AOS-16 exit gate.

## Six-axis adversarial challenge

| Trục | Finding | Mức | AOS-16 response |
| --- | --- | --- | --- |
| Context drift | Receipt có thể bind state cũ rồi vẫn được dùng | Blocker | Exact source/policy/Genesis/HEAD guards; stale receipt reject; long-run repair vẫn thuộc AOS-15 continuity |
| Auditor independence | Generator và critic cùng context/model có correlated blind spot | Blocker | Receipt disclosure `independence_level`; critic không được tự cấp authority; counterexample fixture và independent runtime oracle bắt buộc |
| Disagreement/authority | Score hoặc majority có thể thắng owner intent | Blocker | Fixed authority order; disagreement với constitution/policy trả `block`, uncertainty/risk trả `escalate`; owner confirmation không được tổng hợp giả |
| Skill/tool routing | AOS-16 có thể trở thành router thứ hai | Boundary risk | Chỉ ghi declared capability evidence; selection vẫn thuộc capability registry/routing; quality learning deferred AOS-18 |
| Transaction/recovery | Crash giữa plan và receipt có thể tạo quyết định “nửa tồn tại” | Blocker | plan-before-apply, lock, backup, atomic replace, immutable receipt, rollback và stale guards |
| Completion evidence | Self-score dễ tạo ảo giác hoàn tất | Blocker | Acceptance contract + applicable test/runtime evidence + Final Review; irreversible/approval-bound state vẫn cần owner |

## Architecture risks bổ sung

| Vector | Risk | Gate |
| --- | --- | --- |
| Product | Objective function trở thành constitution thứ hai | Objective chỉ là task-local input; Genesis conflict fail closed |
| UX | Receipt quá dài hoặc lộ hidden reasoning | Structured bounded rationale; no raw prompt/CoT; reason codes và evidence refs |
| Architecture | Ba receipt type drift schema/runtime | Shared primitives + schema/runtime parity fixture |
| Architecture | “Critic” bị hiểu là một agent độc lập | Field independence/correlation disclosure; tên role không chứng minh independence |
| Scale | Candidate/evidence cardinality không giới hạn | Hard item/byte/depth budgets và rejection reason codes |
| Operations | Retry che lỗi hoặc tiêu tốn budget | Caller-declared retry budget, zero implicit retry, terminal stop reason |
| Cost | Mọi quyết định đều chạy full challenge | Risk tier quyết định required checks; low-risk path vẫn phải validate authority |
| Compliance | Evidence/rationale chứa secret, personal data hoặc transcript | Forbidden payload scan, bounded diagnostics, hash/reference thay raw content |
| Black swan | Reversible flag sai khiến destructive action proceed | Irreversibility là conservative input; missing/unknown classification escalates |
| Black swan | Policy và Genesis cùng valid nhưng mâu thuẫn | Constitution/invariant cao hơn policy; deterministic conflict code và block |

## Chọn kiến trúc ở mức phase

Chọn một canonical deterministic service với ba immutable artifact type:

1. `plan receipt`: normalized goal, option set, constraints, assumptions,
   uncertainty, budget và evidence refs;
2. `challenge receipt`: critic findings, counterexamples, independence disclosure,
   rejected/required remediation;
3. `decision receipt`: ranking summary, selected/rejected options, policy
   disposition `proceed/escalate/block`, stop reason và bindings tới hai receipt
   trước.

CLI và MCP chỉ là adapters. Project-owned receipts/state nằm dưới project
preservation boundary; schemas/runtime/routing/evals nằm trong release-owned Core.
W1 inventory phải đóng exact path/ownership/schema trước source mutation.

## Blocker phát hiện trong Final Review W0

Genesis đã bind current-status như evidence của `why_now` và `unknowns`. Vì
current-status là mutable present-state authority, mọi update hợp lệ của nó làm
Genesis stale. Đây là circular authority coupling: constitution cần current state để
giữ evidence, còn current state không thể tiến nếu muốn giữ constitution confirmed.

Không được giải bằng cách bỏ doctor, sửa receipt bất biến, coi working-tree drift là
harmless hoặc tự apply confirmation. Remediation đã giữ owner semantic authority và
kích hoạt semantics của Git commit đã nằm sẵn trong confirmed claim basis. Exact
historical blob được validate; stale/tamper, unreachable commit, absent path và
symlink vẫn fail closed. Genesis source/receipt/projection không đổi.

## Decision

**PASS_AFTER_REMEDIATION**. Technical lifecycle gap đã đóng tại `9a52aed` và durable
handoff `handoff-69fde655b11473525430a643`; current-status có thể tiến trong khi
Genesis giữ `confirmed`. W1 inventory-only đủ điều kiện sau W0b handoff. Kết luận này
không cấp quyền tự xác nhận product truth, không activate năm strategic proposal và
không mở AOS-17.
