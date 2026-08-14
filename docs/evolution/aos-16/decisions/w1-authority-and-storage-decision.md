# AOS16-D-W1-AUTHORITY-STORAGE-001

Trạng thái: **ACCEPTED**

Ngày: 2026-08-14

Execution owner: `Agent OS Codex`

Task: `aos16-w1-p1-t1-inventory`

## Quyết định

AOS-16 bổ sung một canonical service `governed_reasoning` để normalize request,
phản biện, xếp hạng, quyết định disposition và quản lý receipt. Service luôn đứng
dưới confirmed Genesis, Project Binding, current user intent, active permission/risk
rules và transaction gates.

Service không cấp permission. `proceed` chỉ có nghĩa các authority reference được
khai báo và kiểm tra trong transaction hiện tại cho phép tiếp tục; nó không cho phép
CLI/MCP hoặc caller vượt host/tool policy hay thực hiện external/irreversible write
mà thiếu matching approval.

## Authority resolution

Thứ tự bắt buộc:

1. Binding xác nhận đúng project.
2. Genesis doctor trả constitutional authority `available`, source state
   `confirmed`, projection cùng revision/hash.
3. User intent và approval có scope khớp operation hiện tại.
4. Repository/host permission, risk hard lock và transaction gate áp dụng đều pass.
5. Roadmap/current task cho phép concern đang xử lý.
6. Evidence, uncertainty, scoring và critic output chỉ hỗ trợ lựa chọn sau các gate.

Xung đột ở lớp 1–4 trả `block`; thiếu dữ kiện risk/irreversibility hoặc approval cần
owner trả `escalate`; chỉ thiếu chất lượng option/evidence có thể trả structured
`block` để caller bổ sung. Majority, confidence và aggregate score không override
bất kỳ lớp authority nào.

## Ownership và lifecycle

- Core owns schema, engine, default policy/scaffold, validators và adapters.
- Application owns actual policy overlay, receipt, index và projection tại
  `.agents/project/reasoning/**`.
- Runtime owns expiring plan, lock, backup và transaction receipt tại
  `.agents/_runtime/governed-reasoning/**`.
- Release manifest excludes actual project/runtime state; update preserves actual
  project state byte-for-byte.
- Durable project receipt là immutable. Correction tạo successor có `supersedes`;
  không rewrite receipt cũ. Index/projection có thể rebuild từ valid receipts.

## Contract split

Giữ năm schema riêng:

1. `governed-reasoning-request.schema.json`;
2. `governed-plan-receipt.schema.json`;
3. `governed-challenge-receipt.schema.json`;
4. `governed-decision-receipt.schema.json`;
5. `governed-reasoning-policy.schema.json`.

Request không phải receipt và không tự tạo authority. Ba receipt có common identity,
project/source/policy binding, content hash, timestamps, privacy attestations và
supersession, nhưng giữ required fields riêng. Policy là restrictive overlay với
explicit fallback; unknown/unavailable policy fail closed.

## Transaction contract

Mutation sequence cố định:

`inspect → plan → review exact diff → explicit confirm → lock → revalidate guards → backup → atomic replace → verify → immutable receipt`.

Plan bind ít nhất project ID, HEAD, Binding hash, Genesis revision/source hash,
policy hash, source receipt hashes, expiry, exact changes và content hash. Apply stale
ở bất kỳ guard nào thì zero project write. Failure sau write phải rollback từ
validated backup; recovery không dùng backup sai hash/project.

## Privacy contract

Cho phép structured objective/claim, bounded rationale, alternative, evidence ref,
uncertainty, confidence và reason code. Cấm raw conversation, prompt transcript,
private chain-of-thought, secret value, environment dump và unbounded tool log.
Evidence lưu reference/hash/provenance; không sao chép payload nguồn nếu không có
contract riêng.

## Hệ quả

- CLI/MCP chỉ gọi cùng service và trả cùng reason semantics.
- Context Memory có thể tham chiếu receipt/handoff nhưng không sở hữu reasoning
  receipt và không suy completion từ nó.
- AOS-17 task graph, AOS-18 telemetry, AOS-19 NotebookLM, AOS-20 UI và AOS-21 field
  thresholds không được kéo vào implementation này.
- Future non-Git hoặc hosted mode cần decision mới; AOS-16 chỉ support Git-backed,
  local-first operation đã được Genesis xác nhận.

## Reversal trigger

Đảo quyết định chỉ khi schema fixtures chứng minh năm contract không thể giữ trong
capacity envelope, hoặc transaction proof chứng minh flat immutable receipt store
không thể recovery/rebuild an toàn. Khi đó phải dừng task hiện hành, ghi evidence và
claim một replacement task; không âm thầm đổi storage hay authority order.
