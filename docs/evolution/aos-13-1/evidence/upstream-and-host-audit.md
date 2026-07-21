# Audit upstream và host NotebookLM MCP — AOS-13.1

Ngày kiểm tra: 2026-07-21

## Upstream đã xác minh

- Repository: `https://github.com/jacob-bd/notebooklm-mcp-cli`
- Release mới nhất: `v0.9.0`
- Tag commit: `2f28855b1545ea321568be6e39dc8c2efb338dd5`
- Annotated tag object: `1cad24852323bc973b2e4606e69bab60a61d2975`
- License: MIT
- 0.9.0 thêm `download_all_artifacts`/`nlm download all`, filter type,
  `skip-existing`, xử lý filename đa nền tảng và failure isolation.
- Upstream báo 1.203 automated test pass, 39 skip và có live smoke test tải 18
  artifact. Đây là upstream evidence, không thay thế Agent OS verification.

Nguồn chính:

- [README](https://github.com/jacob-bd/notebooklm-mcp-cli)
- [Release v0.9.0](https://github.com/jacob-bd/notebooklm-mcp-cli/releases/tag/v0.9.0)

## Trạng thái host trước update

- Global package qua `uv tool`: `notebooklm-mcp-cli 0.8.6`.
- Live MCP `server_info`: version 0.8.6, latest 0.9.0, auth `configured`.
- Codex MCP đã được cấu hình bằng `uvx --from notebooklm-mcp-cli notebooklm-mcp`.
- User-level Codex skill chưa cài; Antigravity skill ở 0.8.6.

## Thay đổi host đã thực hiện

- `uv tool upgrade notebooklm-mcp-cli`: 0.8.6 → 0.9.0.
- `nlm skill install codex`: cài upstream skill 0.9.0 tại
  `~/.agents/skills/nlm-skill`.
- `nlm skill update antigravity`: nâng skill Antigravity 0.8.6 → 0.9.0.
- `uvx --from notebooklm-mcp-cli nlm --version`: resolve 0.9.0.
- `nlm doctor`: executable 0.9.0, credential/profile hiện diện và headless auth
  khả dụng. Không lưu account identifier hoặc cookie vào repository.
- Upstream skill cho **Codex** được cài bằng chính `nlm skill install codex`; nó là
  first-class target riêng của upstream, không phải bản sao dành riêng cho
  Antigravity. `nlm skill list` xác nhận cả Codex và Antigravity ở user scope.
- PyYAML được nạp trong isolated `uv` validation environment để chạy
  `skill-creator/scripts/quick_validate.py`; universal NotebookLM skill báo
  `Skill is valid!` và repository không nhận thêm package dependency.

File upstream đã inspect và hash:

| Upstream path | SHA-256 |
| --- | --- |
| `src/notebooklm_tools/data/SKILL.md` | `1d7244317830816cca98a25a92ac0aa359ac5d409c28017642a9047f625699dc` |
| `src/notebooklm_tools/data/references/studio-prompting-guide.md` | `51c26cfbc2dea440f676501cf19fe712bba347640f064bcd3f86ed3cbd68a3f9` |

## Xác minh sau khi khởi động lại Codex

- Live `server_info`: version 0.9.0, latest 0.9.0, update unavailable, auth
  `configured`.
- Tool discovery: đúng 40 NotebookLM MCP tool và có
  `download_all_artifacts` mới của 0.9.0.
- Safe read `notebook_list(max_results=1)`: thành công; title/ID/account data không
  được sao chép vào evidence hoặc Context Memory.

Reconnect gate đã PASS. Gate còn lại chỉ là release checkpoint hai commit và
post-manifest aggregate verification.

Upstream skill được cài global để Codex có tài liệu chuyên sâu, nhưng không được đưa
nguyên byte vào Agent OS release. Universal Agent OS tiếp tục dùng adaptation nhỏ,
policy-aware và pin provenance riêng.
