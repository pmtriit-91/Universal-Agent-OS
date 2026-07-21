# Checklist release private beta

Checklist này tập trung vào bằng chứng. Dấu check không phải release authority; mỗi
mục phải gắn commit, CI run, transaction receipt hoặc host setting tương ứng.

- [x] Manifest AOS-12.3 đã xác minh trỏ tới content commit
  `c9cadc6e395fabc8f0dd215266d1d020f27f74bb`.
- [x] Core, routing, vendor, skill, toàn bộ behavioral eval và whitespace đều pass.
- [x] Ubuntu, macOS và Windows pass trong
  [hosted CI run #9](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686308734)
  trên manifest commit `5eb148cba83343c36fbe98d8e7482167f3b43a79`.
- [x] Checkpoint documentation/Context Memory cuối của AOS-12.3 cũng pass Ubuntu,
  macOS và Windows trong
  [hosted CI run #10](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686455959)
  trên commit `04d5f1b0a513c517483e0258d80fb2cb5a0b2eaf`.
- [x] Sau host hardening, restricted Actions policy được kiểm tra bởi
  [hosted CI run #11](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686877044);
  Ubuntu, macOS và Windows đều pass trên commit
  `140b42d8c0bd24882f344bdea0361cdef7b7f035`.
- [x] Fixture Node, Python và documentation đều báo `BOUND` cùng `FRESH`.
- [x] Receipt apply và rollback cho migration V8 và V9 working-baseline đều pass.
- [x] Kiểm tra reproducible package và protected application inventory đều pass.
- [x] Fresh-session recovery của Codex đã được chứng kiến trong phiên sol-light mới và
  báo `PASS` mà không mutation. Bản
  [tóm tắt bằng chứng đã redaction](evidence/fresh-codex-recovery-2026-07-19.md) được
  bind với
  [handoff receipt `handoff-92a32d1a7d35e2fc15eb42bc`](../.agents/project/context/handoffs/handoff-92a32d1a7d35e2fc15eb42bc.json).
  Shim ngoài Codex vẫn được gắn nhãn phụ thuộc client tới khi được chứng kiến riêng.
- [x] GitHub repository visibility được quan sát là `Private` trên host UI có đăng
  nhập ngày 2026-07-19.
- [x] Không có source hoặc memory của consumer project trong release manifest.
- [x] `SECURITY.md` cho private beta và third-party notice được quản trị đều tồn tại.
- [x] External workflow action dùng full commit SHA bất biến và checkout không lưu
  credential.
- [x] Publication audit local chỉ đọc, redaction giá trị trùng secret và tách
  engineering blocker khỏi host/manual approval gate.
- [x] Aggregate eval local của AOS-12.3 pass 27/27, gồm publication readiness và MCP
  read-only parity.
- [x] Security setting của private repository host đã được review và gia cố: selected
  Actions allowlisting, full-SHA enforcement, workflow token chỉ đọc, fork workflow
  bị tắt, Dependency graph, Dependabot alert và malware alert. Bản
  [host evidence đã redaction](evidence/host-security-hardening-2026-07-19.md) ghi giới
  hạn chủ động mà không lưu credential hoặc ephemeral host token.
- [x] Acceptance run tùy chọn cho Claude và Gemini đã được thử trên disposable
  consumer sạch. Điều kiện credit và OAuth bên ngoài ngăn completion, nên không client
  nào bị đánh dấu verified sai; Antigravity cũng vẫn cần bằng chứng.
- [ ] Chủ sở hữu đã chọn project license. Automatic blocker hiện tại:
  `PROJECT_LICENSE_MISSING`.
- [x] Private host visibility và security setting hiện tại đã được xác minh lại. Vẫn
  cần public-boundary review riêng nếu publication được activate.
- [ ] Public publication đã được chủ sở hữu phê duyệt riêng; hiện vẫn bị tắt.
