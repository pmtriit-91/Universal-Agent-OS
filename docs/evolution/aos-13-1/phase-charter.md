# AOS-13.1 — Phổ quát hóa NotebookLM Research Runtime

Trạng thái: **Đã hoàn thành, verify và release local**

## Mục đích

Đưa mô hình nghiên cứu NotebookLM trực tiếp vào release-owned capability để mọi
consumer Agent OS đều có cùng cách vận hành, thay vì phụ thuộc tài liệu riêng của
canonical repository hoặc trí nhớ của một phiên agent.

Checkpoint này nằm giữa AOS-13 và AOS-14. Nó không thay đổi dependency sequence
AOS-14 → AOS-22; nó hoàn thiện research runtime dùng để hỗ trợ các phase đó.

## Vấn đề cần giải quyết

- Skill release hiện hành chủ yếu mô tả tạo Studio artifact, chưa nói đủ rõ rằng
  notebook, corpus và Studio là môi trường nghiên cứu tương tác trực tiếp.
- Provenance vẫn pin `notebooklm-mcp-cli` 0.8.7 trong khi host đã phát hiện 0.9.0.
- Codex chưa có upstream NotebookLM skill ở user scope; Antigravity có bản 0.8.6.
- Live MCP process của phiên hiện tại vẫn chạy 0.8.6 cho tới khi Codex reconnect hoặc
  restart, dù executable/`uvx` mới đã resolve 0.9.0.
- Upstream skill hữu ích nhưng quá lớn và có policy không phù hợp hoàn toàn: nó yêu cầu
  hỏi người dùng chọn CLI/MCP khi cả hai tồn tại, trong khi Agent OS cần tự chọn MCP
  trước; nó cũng mô tả bulk download và Git workflow không thể trở thành quyền mặc
  định của universal capability.

## Authority và bằng chứng

- Live tool schema và `server_info`: authority cho MCP đang callable trong phiên.
- [`jacob-bd/notebooklm-mcp-cli`](https://github.com/jacob-bd/notebooklm-mcp-cli):
  upstream implementation và hướng dẫn cài đặt.
- Tag `v0.9.0`, commit `2f28855b1545ea321568be6e39dc8c2efb338dd5`, license
  MIT: provenance được pin cho adaptation.
- [`upstream-and-host-audit.md`](evidence/upstream-and-host-audit.md): trạng thái host,
  version, skill installation và giới hạn reconnect.
- [`docs/notebooklm-research-operating-model.md`](../../notebooklm-research-operating-model.md):
  governance authority của canonical source workspace.
- `.agents/skills/notebooklm-research/**`: behavior được đóng gói cho consumer.

## Quyết định tích hợp

Giữ `adapt-local-skill`, không `vendor-pin` toàn bộ upstream skill:

- lấy live-schema-first, auth lifecycle, conversation follow-up, source scoping,
  Studio prompting và bounded polling;
- thêm direct-research-first, Studio-as-exploration, semantic fallback và
  export-by-exception của Agent OS;
- không nhập upstream meta workflow, global installer, bulk-download default hoặc
  quyền Git/cleanup;
- MCP là đường chính; CLI chỉ là fallback chẩn đoán hoặc capability-gap;
- external mutation vẫn cần user intent tương ứng; delete luôn cần xác nhận trực tiếp.

## Workstream

| ID | Công việc | Trạng thái |
| --- | --- | --- |
| AOS13.1-W1 | Audit upstream 0.9.0, live MCP và host installation | Verified |
| AOS13.1-W2 | Nâng global CLI/MCP và skill của Codex/Antigravity | Verified |
| AOS13.1-W3 | Cập nhật universal skill và direct-research reference | Verified |
| AOS13.1-W4 | Refresh provenance, routing, decision và eval coverage | Verified |
| AOS13.1-W5 | Verify, release checkpoint hai commit và fresh-client test | Verified |

Task ownership machine-readable thuộc `.agents/project/context/active-tasks.json`;
bảng này chỉ là index điều hướng.

## Non-goal

- Không tải toàn bộ notebook, source hoặc Studio artifact vào Git.
- Không biến NotebookLM thành boot, binding, runtime hoặc completion authority.
- Không tự động tạo, share, delete, export hoặc bulk-download chỉ vì tool hỗ trợ.
- Không nhập nguyên upstream skill hoặc cho upstream policy override Core.
- Không bắt đầu implementation AOS-14 trong checkpoint này.

## Exit gate

- Release skill mô tả direct MCP research, follow-up, Studio exploration, fallback,
  provenance và mutation boundary mà không cần đọc docs canonical repository.
- Upstream 0.9.0 được pin bằng full commit, license và file hash đã inspect.
- Routing nhận cả yêu cầu direct notebook research và Studio exploration; negative
  case không tự chọn NotebookLM cho local repository facts.
- Global `nlm` và user-level skills báo 0.9.0.
- Sau reconnect, `server_info` của phiên mới báo 0.9.0, auth usable và surface 40 tool;
  unavailable connector vẫn không ảnh hưởng Agent OS boot.
- Core, vendor, skill, routing và aggregate eval pass.
- Release hoàn tất checkpoint hai commit: content commit trước, manifest commit trỏ
  đúng content commit sau. Không claim release trước gate này.

## Verification hiện tại

- Skill validation: 12/12.
- Vendor/provenance validation: 9 file vendor và 2 research record hợp lệ.
- Routing sync không phụ thuộc manifest: PASS.
- Router V2: 18/18; Skill Research adversarial gates: 14/14; capability lifecycle:
  23/23.
- Ba route NotebookLM gồm Studio artifact, direct research và Studio exploration đều
  PASS trong aggregate runner.
- Decision receipt và lifecycle receipt mới khớp content hash.
- Sau khi khởi động lại Codex, live `server_info` báo 0.9.0, latest 0.9.0, auth
  `configured`; phiên có đúng 40 NotebookLM MCP tool và gồm
  `download_all_artifacts`. Safe read `notebook_list(max_results=1)` thành công mà
  không lưu notebook metadata vào repository.
- `skill-creator` quick validator đã PASS bằng PyYAML trong isolated `uv` validation
  environment; không thêm dependency vào project hoặc Agent OS release.
- Content commit `9626f00b9faceb3eefcf91d2be0b6a5305ca4a79` chứa chính xác
  các byte release-owned của checkpoint. Manifest commit
  `38ce7a6aba6f5ade48512cda38d65d511777cd97` phát hành release ID
  `aos13.1-v9.1.0-canonical` và trỏ provenance về đúng content commit.
- Core 196/196, lifecycle và Project Adapter `BOUND`, routing sync PASS và aggregate
  release eval 29/29 PASS tại manifest commit. Release package purity và publication
  readiness regression cũng nằm trong aggregate PASS.
- Xác minh live sau khi khởi động lại Codex là fresh-client reconnect smoke test cho
  MCP 0.9.0; nó không được diễn giải thành hosted CI hoặc cross-account acceptance.

## Hành động tiếp theo

Ghi final handoff và cập nhật Context Memory để đóng AOS-13.1. Sau checkpoint này,
phase kế tiếp là investigation/design AOS-14 Project Genesis; không tự động suy rộng
thành quyền implement AOS-14 ngoài scope được người dùng giao.
