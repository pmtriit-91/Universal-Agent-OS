# AOS15-W3 — Final Review Gate

Trạng thái: **PASS_AFTER_REMEDIATION — chờ checkpoint Git và durable handoff**

Task authority: `aos15-w3-continuity-doctor`.

Base commit: `73f63b99e0e291810b13bf8bf8d8515fb27b88d0`.

Design authority:
[`critical-set-reference-envelope-proposal.md`](critical-set-reference-envelope-proposal.md).

Verification:
[`aos15-w3-continuity-doctor-verification.json`](../evidence/aos15-w3-continuity-doctor-verification.json).

## Kết luận

W3 đã implement contract read-only cho continuity catalog v1: schema/envelope strict,
Core record type registry, recovery profile, unbound consumer template, topology
doctor, type-specific authority readiness, CLI/MCP surface và fixture executable.
Doctor tách rõ topology `complete`/`incomplete`/`corrupt`/`contaminated`/
`unsupported` khỏi readiness `available`/`missing`/`stale`/`conflicting`/`invalid`/
`unavailable`; topology complete không tự cấp authority.

Canonical workspace chưa có `.agents/project/context/continuity.json`, nên doctor trả
`UNCONFIGURED` cùng `CONTINUITY_CATALOG_MISSING`. Đây là trạng thái dự kiến: W3 không
được materialize application catalog, migrate source, tạo Genesis hoặc sửa authority
thay chủ sở hữu.

## Ranh giới đã review

- Catalog chỉ lưu identity, revision, path, hash, dependency, supersession,
  lifecycle, load, retention và privacy metadata; strict shape cùng privacy scan
  reject payload, raw conversation, prompt, reasoning và secret.
- Core registry/profile được bind bằng exact ID, version và raw-file SHA-256. Cùng
  ID/version nhưng byte drift fail closed.
- Project extension chỉ dùng namespace `project.<project_id>.*`, không được collision
  với Core type hoặc dùng Core provider.
- Source path phải portable, repository-relative, không traversal, Windows/UNC,
  absolute path hoặc symlink escape.
- Source hash được chứng minh từ reachable Git commit và exact current HEAD blob;
  working/staged drift không trở thành authority.
- Dependency `requires`/`generated-from` và supersession graph phát hiện dangling,
  cycle, cross-type successor, duplicate active successor và role/cardinality lỗi.
- Type-specific provider reuse Binding/Core manifest/Genesis/Context Memory/task
  ledger/handoff validation thay vì cho catalog tự khai authority.
- Doctor không ghi file. Projection chỉ là bounded preview từ boot reference
  `available`; projection thật chưa được materialize.

## Finding và remediation

### `W3-FR-01` — duplicate identity tuple có thêm `profile_role`

Mức: `material`.

W2 khóa uniqueness theo `(record_type, record_id, record_revision)`. Bản đầu của
runtime vô tình thêm `profile_role`, cho phép cùng record identity xuất hiện qua hai
role. Runtime đã bỏ `profile_role` khỏi tuple; fixture C29 và schema/runtime parity
được chạy lại.

### `W3-FR-02` — registry thiếu revision rule executable

Mức: `material`.

Proposal yêu cầu identity và revision rule theo type, nhưng registry ban đầu chỉ có
`identity_rule`. Registry hiện khai `revision_rule` cho mọi Core type; doctor
cross-check JSON revision khi provider có typed field và trả
`CONTINUITY_RECORD_REVISION_MISMATCH` khi drift. C08 có fixture riêng.

### `W3-FR-03` — task-ledger provider bỏ sót structural error

Mức: `material`.

Tuple kết quả `validate_tasks()` đã bị unpack sai khiến structural error có thể bị
coi như stale list và bỏ qua. Mapping đã được sửa thành `errors`, `stale`,
`conflicts` riêng; corrupt ledger có fixture fail-closed.

### `W3-FR-04` — failure boundary chưa đủ chặt

Mức: `material`.

Review tìm thấy catalog có thể được đọc toàn bộ trước size gate, missing Core contract
có thể làm hash path ném exception, và source commit chưa bị buộc reachable từ
`HEAD`. Doctor hiện giới hạn read 1 MiB, áp profile catalog/projection budget, trả
structured error khi contract mất và yêu cầu commit là ancestor hiện hành.

Không còn blocker hoặc material finding mở trong scope sau remediation.

## Verification sạch sau remediation

- Continuity focused: `36/36`, `non_executable=0`.
- Context Memory regression: `39/39`.
- Core working manifest: `223/223`, release ID
  `aos15-w3-continuity-doctor-working`.
- Aggregate Agent OS: `43/43`.
- CLI và MCP đều trả cùng trạng thái canonical `UNCONFIGURED` có cấu trúc, không ghi
  application state.
- `git diff --check`: PASS.

Không claim hosted CI hoặc verified release mới. Manifest hiện là
`working-baseline`.

## Hành động kế tiếp

W3 implementation đã đủ điều kiện tạo content checkpoint khi chủ sở hữu yêu cầu
commit. Sau checkpoint, Context Memory phải được refresh/handoff bằng exact Git
evidence trước khi W4 được claim. W4 vẫn giữ scope migration, continuation/rebase,
backup, rollback và repair; W5 vẫn giữ retention/export/restore.
