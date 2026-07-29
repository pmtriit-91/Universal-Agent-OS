# AOS15-W5 R3b — Final Review retention/archive

Trạng thái: **PASS_AFTER_REMEDIATION**

Task: `aos15-w5-r3b-retention-archive`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Verification:
[`aos15-w5-r3b-retention-archive-verification.json`](../evidence/aos15-w5-r3b-retention-archive-verification.json).

## Kết luận

R3b đã tách retention eligibility/hold, archive manifest, Git provenance, durable
inspection, plan/apply preparation, cleanup targeting và archive receipt binding khỏi
canonical facade. `ContinuityPortabilityService` vẫn là public entrypoint và kế thừa
`ContinuityRetentionArchiveMixin` trước foundation; mixin chỉ phụ thuộc foundation,
không import ngược facade.

Facade giảm từ 5.234 xuống 4.313 dòng. Mixin mới có 1.020 dòng và 9 method; foundation
giữ nguyên 1.268 dòng. Tổng source tăng 99 dòng so với R3a do module contract,
compatibility re-export và ba helper tách nhánh archive ra khỏi điều phối
export/archive dùng chung.

Không thêm prune, delete-live-source hoặc age/count executor. Public reason code, JSON
shape, CLI/MCP surface và canonical imports không đổi.

## Boundary và cách tách

Hai method `apply_portability` và `validate_portability_receipt` chứa cả export lẫn
archive nên không được chuyển nguyên khối sang module R3b. Facade giữ orchestration
chung, còn mixin sở hữu:

- `prepare_archive_apply` cho build lại manifest, xác minh archive root và chọn
  destination;
- `archive_cleanup_relative` cho rollback target thuộc archive;
- `validate_archive_portability_receipt_artifact` cho durable artifact binding.

Cách tách này giữ R3c có thể di chuyển export mà không tạo circular import hoặc làm
archive module sở hữu behavior ngoài domain.

## Verification

- `py_compile`: PASS cho 3 source module.
- Ruff `F821,F401,I001,UP035`: 0 diagnostic.
- Pyright exact-target: 3 file, 0 error/warning/info.
- Import/AST boundary: facade 40 direct method; mixin 9; foundation 28; không module
  nội bộ nào import facade.
- Targeted: retention/archive `17/17`, path-security `9/9`, export `32/32`.
- Aggregate: exact parity `83/83`; case-set hash và ordered registry hash khớp R2.
- Dual timeout self-test: hai probe bounded, `streams_closed=true`, zero retry.

## Final Review finding

### `W5-R3B-F01` — Compatibility re-export vướng unused-import gate

Mức ban đầu: `material`.

Import block đầu tiên giữ ba constant public `ARCHIVE_ENTRY_FIELDS`,
`ARCHIVE_FIELDS`, `ARCHIVE_SUMMARY_FIELDS`, nhưng Ruff nhận chúng là unused. Remediation
đổi thành explicit same-name re-export ở các import block riêng, không xóa public
surface. Static gate và shard imports sau đó đều pass.

Trạng thái: **resolved**.

## Review toàn scope

| Mặt review | Kết quả |
| --- | --- |
| Objective/scope | PASS — chỉ retention/archive extraction và authority R3b |
| Public contract | PASS — facade/reason code/JSON shape giữ nguyên |
| No-delete/holds | PASS — 17/17 retention/archive gồm critical holds và preserve-original |
| Provenance | PASS — archive Git catalog/payload và receipt reopen/tamper cases sạch |
| Failure/recovery | PASS — path-security, archive cleanup và dual timeout guard sạch |
| Complexity | PASS — facade giảm 921 dòng; dependency một chiều |
| Backward behavior | PASS — aggregate exact parity `83/83` |
| W6 boundary | PASS — không thêm prune, age/count hay sáu deferred behavior |

Không còn blocker hoặc material finding trong R3b. Verdict:
**PASS_AFTER_REMEDIATION**.

## Checkpoint và next action

R3b chưa tạo commit riêng vì W5 source vẫn đang ở rescue snapshot chưa source-freeze;
commit một phần sẽ không tự chứa toàn bộ path untracked, còn rebuild manifest sớm sẽ
vi phạm boundary một lần tại R5.

Task kế tiếp là `aos15-w5-r3c-export`, chưa claim tại thời điểm review.
