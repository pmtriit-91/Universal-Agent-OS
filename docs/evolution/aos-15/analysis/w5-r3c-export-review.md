# AOS15-W5 R3c — Final Review export

Trạng thái: **PASS_AFTER_REMEDIATION**

Task: `aos15-w5-r3c-export`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Verification:
[`aos15-w5-r3c-export-verification.json`](../evidence/aos15-w5-r3c-export-verification.json).

## Kết luận

R3c đã tách provider-driven context/recovery closure, deterministic inventory và
manifest, bounded Git provenance, bundle inspection, destination/plan, apply
preparation, cleanup targeting và export receipt binding khỏi canonical facade.

Facade giảm từ 4.313 xuống 2.926 dòng. Export mixin có 1.493 dòng và 14 method.
Dependency tiếp tục một chiều: facade kế thừa export mixin, export mixin dùng
retention constants/foundation nhưng không import ngược facade. `inspect_bundle` vẫn
phục vụ restore qua inheritance, nên R3d có thể tách restore mà không sao chép bundle
validator.

Không đổi bundle bytes/hash/project binding, provider authorization hoặc
`external-unverified` semantic. Public reason code, JSON shape, CLI/MCP surface và
canonical import giữ nguyên.

## Boundary và cách tách

`apply_portability`, `publish_artifact` và `validate_portability_receipt` vẫn điều
phối cả export/archive nên không chuyển nguyên khối sang export module. R3c đưa phần
riêng của export vào:

- `prepare_export_apply`;
- `export_cleanup_target`;
- `validate_export_portability_receipt_artifact`;
- toàn bộ bundle inventory, provenance và `inspect_bundle`.

Facade chỉ chọn domain helper rồi thực hiện transaction/publish chung. Restore write,
backup và rollback vẫn thuộc R3d.

## Verification

- `py_compile`: PASS cho 4 source module.
- Ruff `F821,F401,I001,UP035`: 0 diagnostic.
- Pyright exact-target: 4 file, 0 error/warning/info.
- Import/AST boundary: facade 29 direct method; export 14; retention/archive 9;
  foundation 28; không internal module nào import facade.
- Targeted: export `32/32`, path-security `9/9`, retention/archive `17/17`, restore
  regression `23/23`.
- Aggregate: exact parity `83/83`; case-set hash và ordered registry hash khớp R2.
- Dual timeout self-test: hai probe bounded, `streams_closed=true`, zero retry.

## Final Review finding

### `W5-R3C-F01` — Public helper trở thành unused sau extraction

Mức ban đầu: `material`.

Sau khi export callers chuyển module, Ruff đánh dấu `artifact_entry_id` và
`lexical_absolute` không còn được facade dùng nội bộ. Xóa chúng sẽ làm hỏng
compatibility surface, trong đó export shard import trực tiếp `artifact_entry_id`.
Remediation giữ cả hai dưới dạng explicit same-name re-export và sắp import theo gate.

Trạng thái: **resolved**.

## Review toàn scope

| Mặt review | Kết quả |
| --- | --- |
| Objective/scope | PASS — chỉ export extraction và authority R3c |
| Public contract | PASS — facade/reason code/JSON shape giữ nguyên |
| Bundle integrity | PASS — byte/hash/file-set/path/tamper cases sạch |
| Provider/provenance | PASS — closure, Git authority và project binding sạch |
| Receipt semantic | PASS — external export vẫn `external-unverified` |
| Failure/recovery | PASS — publish cleanup, path-security và timeout guard sạch |
| Backward behavior | PASS — aggregate exact parity `83/83` |
| R3d/W6 boundary | PASS — không chuyển restore write hoặc thêm deferred behavior |

Không còn blocker hoặc material finding trong R3c. Verdict:
**PASS_AFTER_REMEDIATION**.

## Checkpoint và next action

R3c chưa tạo commit riêng vì W5 source vẫn chưa source-freeze; manifest và content
checkpoint chỉ được tạo sau integrated remediation tại R5.

Task kế tiếp là `aos15-w5-r3d-restore`, chưa claim tại thời điểm review.
