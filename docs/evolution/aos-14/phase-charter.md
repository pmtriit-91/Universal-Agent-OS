# AOS-14 — Project Genesis và Constitution

Trạng thái: **Verified và local release hoàn tất**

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
| AOS14-W1 | Inventory contract tái sử dụng và khóa phase boundary | Re-audited/Verified |
| AOS14-W2 | Thiết kế Genesis schema, field authority và supersession | Re-audited/Verified |
| AOS14-W3 | Hiện thực schema, validator, lifecycle và doctor reason code | Remediated/Verified |
| AOS14-W4 | Thiết kế project template, boot projection và migration | Re-audited/Verified |
| AOS14-W5 | Tạo adversarial fixture cho sáu trạng thái và package purity | Remediated/Verified |
| AOS14-R1 | Re-audit integrity W1–W5 và sửa authority/validation gap | Verified |
| AOS14-W6 | Implement, verify, release và fresh-session recovery | Verified |

W1 xác minh nền tái sử dụng và ranh giới phase. AOS14-R1 audit lại W1–W5 và phát hiện
trust model inline confirmation, value-only basis, empty truth, bare project decision,
schema/runtime parity và non-executable assurance gap. W2–W5 đã được sửa theo durable
application-owned confirmation receipt, evidence-bound claim basis, semantic/budget
gate và adversarial coverage. W6 đã implement template, projection,
migration/confirmation transaction và recovery. Actual Genesis của canonical
workspace vẫn không được tạo hoặc xác nhận.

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

## Kết quả W3/R1/W6 và hành động tiếp theo

W3/R1 khóa strict JSON/schema vào `draft` với `GENESIS_DOCUMENT_INVALID`; state
`conflicting` chỉ dành cho supersession graph lỗi hoặc active singleton claim không
tương thích. Các reason code còn lại là `GENESIS_MISSING`,
`GENESIS_PROJECT_CONTAMINATION`, `GENESIS_CLAIM_GRAPH_CONFLICT`,
`GENESIS_EVIDENCE_OR_CONFIRMATION_STALE`, `GENESIS_CONFIRMATION_INCOMPLETE`,
`GENESIS_REQUIRED_VALUE_EMPTY`, `GENESIS_EXTENSION_VALIDATION_REQUIRED` và
`GENESIS_BOOT_BUDGET_EXCEEDED`. Focused fixture pass 9/9. Baseline release AOS-13.2
và manifest của nó không bị rewrite giữa phase; full canonical manifest/release gate
thuộc W6.

W4 đã review thiết kế tại
`analysis/genesis-template-projection-migration.md`. Template release-owned chỉ là
placeholder `unbound-consumer`; initializer materialize application-owned draft thay
vì copy placeholder. Boot projection application-owned, confirmed-only và source-hash
bound, tách lifecycle khỏi Context Memory. Migration Agent OS tiếp tục preserve
`project/**`; Genesis migration là transaction riêng và apply không đồng nghĩa owner
confirmation.

W5/R1 dùng corpus `evals/project-genesis-adversarial.json` và harness
`_tools/test-project-genesis-adversarial.py`. Kết quả là 46/46 fixture thực thi PASS
cho lifecycle, receipt/evidence forgery, semantic completeness, graph, strict JSON,
secret/path/symlink safety, boot budget, ba domain và release selection. 6/6 contract
migration/projection được ghi rõ là non-executable specification trước W6. Actual
`project/genesis.json` và confirmation ledger bị loại khỏi release selection; unbound
template path vẫn release-owned.

Audit authority:
[`analysis/w1-w5-integrity-audit.md`](analysis/w1-w5-integrity-audit.md).

Predicted-release snapshot R1 với 205 release entry pass full aggregate 32/32; canonical
workspace vẫn 24/32 vì 8 gate phụ thuộc manifest AOS-13.2 chưa rebuild. Đây là
pre-release regression evidence, không phải release receipt.

W6 thêm placeholder `project-template/genesis.json`, projection schema, transaction
engine và CLI tách `plan/apply-migration`, `plan/apply-confirmation`,
`plan/apply-projection` cùng explicit recovery. Plan khóa Git HEAD, verified Binding
và fingerprint, source revision/hash, evidence và exact diff. Runtime ghi backup cùng
write-ahead receipt trước atomic replace, post-apply chạy source doctor và rollback
nếu state sai. Migration receipt luôn ghi `semantic_confirmation_performed=false`;
owner confirmation dùng durable application-owned receipt bind toàn bộ claim basis.

Focused W6 fixture pass 7/7: initializer không copy placeholder, migration giữ draft,
confirmation là transaction riêng, confirmed projection khớp source, clean clone
phục hồi không cần chat, interrupted transaction được recovery byte-for-byte và plan
bị sửa sau review không thể giữ nguyên plan ID.
Adversarial corpus hiện pass 52/52 executable; sáu migration/projection contract trước
đây không còn là specification-only. Boot contract và lifecycle doctor đã tích hợp
source/projection health nhưng không hạ lifecycle chỉ vì canonical workspace chưa có
actual Genesis.

Canonical release `aos14-v9.1.0-canonical` dùng implementation commit `78175aa`,
content commit `15858b5` và manifest commit `5d9389f`. Manifest có 209 release-owned
entry, không có unclassified path; lifecycle `BOUND`, Core 209/209 và aggregate
33/33 PASS tại manifest commit. Receipt machine-readable nằm tại
`evidence/w6-verification.json`.

Fresh-session fixture phục hồi confirmed Genesis từ clean clone mà không cần lịch sử
chat. Canonical workspace vẫn cố ý giữ actual Genesis ở trạng thái `missing`; quyền
tiếp tục roadmap không bị diễn giải thành owner semantic confirmation. Phase đã đạt
exit gate và handoff sang việc mở AOS-15 Context Continuity.
