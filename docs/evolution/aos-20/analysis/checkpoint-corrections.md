# AOS20 — Correction của R0 checkpoint evidence

Owner Codex; base `052ff1777c95736ade2bfc3c646b09325c35b58c`.
Đây là addendum cho [settings](../decisions/settings-review-binding.md),
[recovery](../decisions/recovery-review-binding.md) và
[read projection](../decisions/read-projection-privacy.md). Không sửa machine
receipt/handoff lịch sử; không thay frozen roots hoặc C0 acceptance.

## Findings còn mở

- CHECKPOINT-01: verify-core tại base trả CORE_MANIFEST_MISMATCH: 5 file mới,
  5 file đổi so với manifest F0. Những checkpoint trước bỏ bước reconcile manifest.
  Task correction dùng lifecycle builder cho working baseline; không verified release.
- READ-01: `_record` vẫn trả raw summary/owner/ID; giới hạn độ dài không phải
  redaction. `context.ok` còn bị diễn giải thành FRESH và output mới làm mất nested
  records mà UI cũ đọc. Test5 không chứng minh privacy hay hành trình J1/J2 đầy đủ.
  Read correction đã bỏ summary/title, giữ loader freshness, giới hạn metadata và
  khôi phục nested record/task shape; 11/11 projection predicates. Bounded source
  reads và meaningful current-phase/recovery view vẫn Codex sở hữu trước J1/J2.
- SETTINGS-01: test7 chưa cover domain/project/version substitution, duplicate,
  lost-response invalid receipt, registry/code drift hoặc consumer effect thực.
  Review của max_snapshot_bytes chưa chứng minh consumer acceptance; scope claim
  ban đầu chỉ settings file effect. Correction shard16 phát hiện descriptor drift
  và sửa: hash consumer source/code + active descriptor, actual budget/selection
  consumer probes, substitution/duplicate/UNKNOWN receipt. 16/16 + native regression10
  PASS; adapter/client verification vẫn required trước V0.
- RECOVERY-01: test4 dùng byte conflict bị engine cũ chặn; chưa chứng minh guard
  chặn valid state/outcome substitution. Thiếu root binding và bounded meaningful
  operation consequence; review có thể trả outcome dù acknowledged receipt thiếu.
  Correction shard10 fail3→pass10 đã bổ sung root/binding, operation/subject,
  bounded targets và acknowledged-receipt consistency. Valid journal/target/outcome
  substitution có zero-effect oracle; existing recovery16 PASS. HTTP/J4 integration
  vẫn Codex sở hữu; xem [recovery decision](../decisions/recovery-review-binding.md).
- PROCESS-01: recovery/read edits đã xảy ra trước task claim rồi stash để claim.
  Cách làm đó không thỏa mutation-time admission. Các byte đã committed được giữ
  nguyên để truy vết; tất cả correction tiếp theo claim/admit trước source edit.
- HTTP-01: adapter checkpoint làm security fixture11/14 và F0 current probe crash
  do expectations cũ. Task migration riêng đã cập nhật reviewed API/bounded read;
  current security14/14 và HTTP13/13 PASS. F0 probe hiện F01–F05 remediated,
  F06 frontend còn gap; historical baseline evidence giữ nguyên.

## Evidence ceiling và xử lý

7/7 settings, 4/4 recovery và 5/5 projection là kết quả narrow fixtures, không phải
PASS cho toàn bộ C0 contract. Recovery regression16 và HTTP security14 có giá trị
trong predicate của chúng; không chứng minh joint coherence, privacy hoặc actual
browser behavior. Product hiện vẫn REMEDIATION_REQUIRED, AOS20 OPENED / ACTIVE;
AOS21 UNOPENED. R0, adapter integration, meaningful J1–J4 và V0 chưa hoàn tất.

Manifest inventory purity tại base: chỉ các source/test/topology đã committed;
không thêm project-owned data vào release, không runtime output/new analytical store.
Final Review của correction task dựa trên exact diff, lifecycle verify-core và
Context handoff. Các source findings trên không được coi là đã sửa bởi manifest.

Correction validation: build-manifest working-baseline620; verify-core PASS,
missing/extra/changed đều rỗng; vendor/skill integrity PASS. Exact diff chỉ manifest,
addendum này và generated task artifacts. Final Review correction: PASS cho
CHECKPOINT-01 và evidence qualification; không phase PASS.
