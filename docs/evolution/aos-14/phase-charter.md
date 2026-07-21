# AOS-14 — Project Genesis và Constitution

Trạng thái: **Investigation/design đang hoạt động; runtime chưa implement**

## Mục đích

Biến định nghĩa dự án từ narrative rời rạc thành contract machine-readable, có
authority và lifecycle rõ ràng. Một agent mới phải phục hồi đúng project identity,
problem, primary user, input, transformation, output, desired outcome, success,
failure, scope và invariant trước khi đề xuất thay đổi quan trọng.

## Base và authority

- Base khi mở phase: `6b973588be37b6c3b44a05ecf1393d6ce796d7bc`.
- Roadmap authority: `docs/roadmap.md`.
- Constitution design authority đã review:
  `docs/evolution/aos-13/analysis/target-constitution-proposal.md`.
- Challenge và dependency gate:
  `docs/evolution/aos-13/analysis/target-constitution-challenge.md` và
  `docs/evolution/aos-13/analysis/dependency-sequence-review.md`.
- Task ownership machine-readable thuộc
  `.agents/project/context/active-tasks.json`; bảng dưới chỉ là index điều hướng.

## Ranh giới authority

| Loại fact | Authority | Agent được làm gì |
| --- | --- | --- |
| Product truth có ảnh hưởng cao | `user-confirmed` | Phục hồi nguyên nghĩa; hỏi owner nếu thiếu hoặc mâu thuẫn |
| Fact kiểm chứng được từ repository | `git-evidence` | Suy ra kèm source/hash và đánh dấu chưa phải owner confirmation |
| Quyết định dự án đã ghi nhận | `project-decision` | Dùng trong phạm vi quyết định và cơ chế supersession |
| Research hoặc lịch sử | `research-only` / `historical` | Chỉ dùng làm advisory evidence, không nâng thành constitution |
| Assumption hoặc unknown | Không có authority vận hành | Ghi rõ, không âm thầm biến thành fact |

Owner kiểm soát mission, primary user, desired outcome, non-goal và risk ceiling.
Agent được tối ưu cấu trúc, suy luận fact có bằng chứng, lập kế hoạch, kiểm thử và thực
hiện reversible work trong scope đã cấp. Agent không tự xác nhận constitution và
không tự thay đổi mission.

## Workstream

| ID | Công việc | Trạng thái |
| --- | --- | --- |
| AOS14-W1 | Inventory contract tái sử dụng và khóa phase boundary | Verified |
| AOS14-W2 | Thiết kế Genesis schema, field authority và supersession | Verified |
| AOS14-W3 | Thiết kế validator, lifecycle và doctor reason code | Planned |
| AOS14-W4 | Thiết kế project template, boot projection và migration | Planned |
| AOS14-W5 | Tạo adversarial fixture cho sáu trạng thái và package purity | Planned |
| AOS14-W6 | Implement, verify, release và fresh-session recovery | Planned |

W1 chỉ xác minh nền tái sử dụng và ranh giới phase. W2 đã review schema proposal theo
claim group, confirmation receipt và derived lifecycle state. `Verified` ở W1/W2
không có nghĩa Core schema, validator, fixture hoặc runtime AOS-14 đã tồn tại.

## Contract tối thiểu phải thiết kế

- Identity, problem, primary user và why-now evidence.
- Input, core transformation, output và desired user outcome.
- Success metrics, acceptance evidence và explicit failure conditions.
- Scope, non-goal, invariants, constraints, assumptions và unknowns.
- Authority theo field, evidence reference, confirmation và supersession.
- Deterministic state: `missing`, `draft`, `confirmed`, `stale`, `conflicting`,
  `contaminated`.

## Exit gate

- Core sở hữu schema, validation, lifecycle, template, projection và reason code;
  application sở hữu Genesis instance thực tế.
- Agent mới chỉ dùng Genesis có state `confirmed` và evidence còn hợp lệ làm
  constitutional authority.
- Mâu thuẫn giữa Genesis với implementation, roadmap hoặc record cùng authority được
  hiển thị, không tự hòa giải.
- Wrong-project, stale evidence, same-rank conflict, partial migration và consumer
  contamination đều có adversarial fixture.
- Release manifest và package-purity test chứng minh không có actual Genesis data của
  canonical workspace hoặc consumer lọt vào universal payload.
- Fresh session phục hồi đúng confirmed Genesis mà không cần lịch sử chat.

## Non-goal

- Không thiết kế Decision Engine AOS-16, Task Graph AOS-17 hoặc Control Center AOS-20.
- Không dùng Project Genesis để thay Project Binding hay Context Memory.
- Không biến `project-overview.md`, README, NotebookLM hoặc Project Memory projection
  thành authority hiến định ngầm.
- Không nhét actual Genesis instance của canonical workspace vào Core manifest.
- Không claim owner confirmation từ việc owner cho phép tiếp tục roadmap.

## Challenge gate

Kết quả W1: **ACCEPTED_WITH_GATES**.

- Blocker nếu schema chỉ có trạng thái toàn-record nhưng không giữ authority/evidence
  theo field; việc merge sẽ che mất mâu thuẫn quan trọng.
- Blocker nếu `confirmed` có thể được agent tự gán hoặc được suy ra chỉ từ Git.
- Blocker nếu boot chấp nhận stale/contaminated Genesis để tiện tiếp tục.
- Blocker nếu actual project data nằm trong release-owned path hoặc manifest.
- Material risk: schema quá lớn gây bỏ điền; W2 phải định nghĩa required core nhỏ và
  extension có kiểm soát.
- Material risk: owner confirmation fatigue; flow phải hỏi theo delta có ảnh hưởng
  cao, không hỏi lại fact đã xác nhận và chưa drift.
- Material risk: supersession graph vòng hoặc dangling; W3/W5 phải validation và có
  fixture riêng.

## Hành động tiếp theo

Sau khi W2 được review/checkpoint, mở AOS14-W3 để hiện thực hóa Core schema và thiết
kế validator/lifecycle/doctor reason code. W3 phải giữ state derived, confirmation
receipt-backed và application ownership; không tự tạo actual confirmed Genesis.
