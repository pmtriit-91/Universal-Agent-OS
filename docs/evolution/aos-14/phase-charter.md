# AOS-14 — Project Genesis và Constitution

Trạng thái: **Implementation đang hoạt động; W3 validator đã verify, chưa release**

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
| AOS14-W3 | Hiện thực schema, validator, lifecycle và doctor reason code | Verified |
| AOS14-W4 | Thiết kế project template, boot projection và migration | Verified |
| AOS14-W5 | Tạo adversarial fixture cho sáu trạng thái và package purity | Planned |
| AOS14-W6 | Implement, verify, release và fresh-session recovery | Planned |

W1 xác minh nền tái sử dụng và ranh giới phase. W2 review schema proposal theo claim
group, confirmation receipt và derived lifecycle state. W3 đã thêm Core JSON Schema,
doctor dependency-free chỉ đọc, CLI `agent-os genesis doctor` và fixture tập trung
cho sáu lifecycle state cùng nhánh invalid. Actual Genesis vẫn chưa được tạo; template,
boot projection, migration, full adversarial suite và release còn thuộc W4-W6.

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

## Kết quả W3 và hành động tiếp theo

W3 khóa invalid JSON/schema vào `draft` với `GENESIS_DOCUMENT_INVALID`; state
`conflicting` chỉ dành cho supersession graph lỗi hoặc active singleton claim không
tương thích. Các reason code còn lại là `GENESIS_MISSING`,
`GENESIS_PROJECT_CONTAMINATION`, `GENESIS_CLAIM_GRAPH_CONFLICT`,
`GENESIS_EVIDENCE_OR_CONFIRMATION_STALE` và `GENESIS_CONFIRMATION_INCOMPLETE`.
Focused fixture pass 7/7 cho missing, invalid, contaminated, conflicting, stale,
draft và confirmed. Baseline release AOS-13.2 và manifest của nó không bị rewrite
giữa phase; full manifest/aggregate release gate thuộc W6.

W4 đã review thiết kế tại
`analysis/genesis-template-projection-migration.md`. Template release-owned chỉ là
placeholder `unbound-consumer`; initializer materialize application-owned draft thay
vì copy placeholder. Boot projection application-owned, confirmed-only và source-hash
bound, tách lifecycle khỏi Context Memory. Migration Agent OS tiếp tục preserve
`project/**`; Genesis migration là transaction riêng và apply không đồng nghĩa owner
confirmation.

Bước kế tiếp là AOS14-W5: tạo adversarial fixture cho sáu lifecycle state, unbound
template, partial/stale migration, projection drift và package purity; không tạo actual
confirmed Genesis cho canonical workspace.
