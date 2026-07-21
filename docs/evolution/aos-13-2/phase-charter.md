# AOS-13.2 — Hardening hành vi NotebookLM và precedence của host skill

Trạng thái: **Đã hoàn thành, verify và release local**

## Mục đích

Khép hai evidence gap được phát hiện sau AOS-13.1 mà không phủ nhận release đã tồn
tại:

1. aggregate eval trước đây chỉ chứng minh routing tới `notebooklm_research`, chưa
   chứng minh chuỗi hành vi MCP/Studio;
2. skill local của Agent OS và `nlm-skill` global của host cùng trigger nhưng có
   policy chọn MCP/CLI mâu thuẫn.

Checkpoint này là hardening hữu hạn trước AOS-14. Nó không thay đổi dependency
sequence AOS-14 → AOS-22, không biến NotebookLM thành authority và không mở lại phần
Skill Assembly đã hoãn.

## Base và authority

- Base commit khi claim task: `3443afd66325e1484496912ae52e09c639734a5d`.
- Release AOS-13.1 vẫn là baseline đã verify: content `9626f00`, manifest `38ce7a6`.
- Audit đầu vào: báo cáo Codex độc lập do owner cung cấp; reconciliation được lưu tại
  [`analysis/audit-reconciliation.md`](analysis/audit-reconciliation.md).
- Behavior universal: `.agents/skills/notebooklm-research/**`.
- Precedence máy đọc được: `.agents/routing/capability-registry.json`.
- Behavioral contract: `.agents/core/contracts/notebooklm-research-trace.schema.json`.
- Fixture corpus: `.agents/evals/notebooklm-behavioral-evals.json`.
- Live evidence: [`live-notebooklm-acceptance.json`](evidence/live-notebooklm-acceptance.json).

## Phạm vi

| ID | Công việc | Trạng thái |
| --- | --- | --- |
| AOS13.2-W1 | Reconcile audit với code, eval và live MCP | Verified |
| AOS13.2-W2 | Định nghĩa repository-local precedence với host-global skill | Verified |
| AOS13.2-W3 | Bổ sung trace contract và adversarial behavioral fixture | Verified |
| AOS13.2-W4 | Chạy live read-only workflow trên notebook AOS-13 hiện hữu | Verified |
| AOS13.2-W5 | Verify aggregate, tạo release hai commit và handoff | Verified |

Task ownership machine-readable thuộc `.agents/project/context/active-tasks.json`;
bảng trên chỉ là index điều hướng.

## Quyết định

- Khi Agent OS `BOUND`, registered repository capability thắng host-global skill ở
  workflow, permission và safety. Skill global chỉ là reference cho tool semantics.
- `conflicts: []` của capability vẫn đúng vì `nlm-skill` không phải capability active
  trong registry; overlap bên ngoài được quản trị bằng `host_skill_precedence`, không
  lạm dụng capability-conflict field.
- Aggregate eval phải chạy một behavioral contract riêng. Routing PASS không được
  diễn giải thành tool-sequence PASS.
- Live acceptance lưu operation order, source alias, result và limitation; không lưu
  raw answer, raw prompt, account identifier hoặc conversation transcript.
- `studio_status` không trả node graph đầy đủ. Semantic follow-up từ node/path được
  owner nhìn thấy là fallback hợp lệ khi được disclosure; nó không được claim là exact
  MCP click.

## Non-goal

- Không sửa, uninstall hoặc fork byte của `~/.agents/skills/nlm-skill`.
- Không thêm dependency runtime, không thay auth profile và không update MCP.
- Không tạo, revise, share, export, download hoặc delete NotebookLM artifact.
- Không tuyên bố một fixture prompt có thể ép mọi model tương lai tuân thủ tuyệt đối.
- Không bắt đầu AOS-14 trước khi checkpoint này được release và handoff.

## Exit gate

- Precedence local/global có contract machine-readable và kiểm thử độc lập.
- Positive trace chứng minh MCP-first, notebook hiện hữu, source scope,
  `conversation_id`, Studio follow-up và durable handoff.
- Negative trace chặn ask-interface không cần thiết, thiếu source scope, mất
  conversation continuity, convenience bulk download và mutation trong read-only.
- Targeted download chỉ PASS trong fixture khi có explicit intent và lý do ngoại lệ
  hợp lệ; không thực hiện download thật trong checkpoint này.
- Live read-only acceptance dùng notebook đã pin, source subset, cùng conversation,
  Studio artifact hiện hữu và không mutation/download.
- Core, skill, routing, package purity và aggregate eval PASS sau manifest refresh.
- Release dùng content commit trước và manifest commit sau; Context Memory/handoff
  đóng phase mà không đưa application record vào release payload.

## Rủi ro còn lại

- Markdown và trace contract cải thiện tính nhất quán nhưng không phải enforcement ở
  tầng model runtime. Multi-session/multi-client field evidence tiếp tục thuộc AOS-21.
- NotebookLM là unofficial API; node-level Studio semantics có thể tiếp tục cần
  browser hoặc semantic fallback.
- Host skill có thể đổi ở version sau. Upstream update cần audit lại protected policy,
  không được tự động thắng local capability.

## Bằng chứng release

- Content commit: `78f2b3d081bc36afc94205e2a7aeb88f423c448b`.
- Manifest commit: `133705f1ecd3747aa5f60dcf2b7c9d837a3c516f`.
- Release ID: `aos13.2-v9.1.0-canonical`.
- Core integrity: 199/199; lifecycle và Adapter: `BOUND`.
- Behavioral fixture: 7/7; fixture cùng live trace: 8/8.
- Router V2: 18/18; Research Lab: 14/14; capability lifecycle: 23/23.
- Aggregate eval sau manifest: 30/30 PASS, gồm package purity và cross-project
  recovery. Đây là local verification; hosted CI chưa được claim cho AOS-13.2.

## Hành động tiếp theo

Context Memory đã được refresh về `FRESH`, handoff receipt đã được ghi và task
AOS-13.2 đã chuyển sang `handed-off`. Phiên kế tiếp mở investigation/design AOS-14
Project Genesis. Không tự suy rộng thành quyền implement AOS-14 runtime trước phase
charter và challenge gate của AOS-14.
