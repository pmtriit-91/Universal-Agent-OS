# AOS15-W5 R4 — Final Review integration/remediation

Trạng thái: **PASS_AFTER_REMEDIATION**

Task: `aos15-w5-r4-integration-remediation`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Verification:
[`aos15-w5-r4-integration-remediation-verification.json`](../evidence/aos15-w5-r4-integration-remediation-verification.json).

## Kết luận

R4 đã hội tụ CLI, Context Memory, continuity W3/W4 và portability W5 trên current
source. CLI tiếp tục là adapter mỏng gọi canonical
`ContinuityPortabilityService`; Context Memory compaction/projection remediation
pass đủ `55/55`; W3 pass `36/36`, W4 pass `16/16`, còn hai specification defer giữ
đúng authority; W5 aggregate giữ exact parity `83/83`.

R4 không phát hiện blocker/material nào cần sửa schema, test hoặc projection ngoài
write scope. Thay đổi source duy nhất trong R4 là import hygiene ở CLI và Context
Memory: bỏ một import chết, sắp import deterministic và lấy `Callable` từ
`collections.abc`. Không đổi behavior hoặc JSON contract.

Source freeze đã được tuyên bố cho 32 release-owned path code/test/schema/policy và
operator documentation, tổng 804.120 byte/19.605 dòng. Canonical inventory digest là
`96bf81ca0564e79ee6da5e28e3aa8b85b0baa5be1c04504a898727f47bf9f8a3`.
R5 phải từ chối closeout nếu một path/hash trong inventory này thay đổi mà không mở
lại remediation.

## Integration boundary

- CLI gọi facade canonical; không import trực tiếp implementation mixin.
- JSON ingress tiếp tục dùng bounded regular-file reader.
- Context Memory là semantic owner của compaction và Project Memory projection.
- W3/W4 doctor/transaction source không bị sửa trong R4.
- Mười hai JSON Schema pass official meta-schema validation bằng `jsonschema
  4.26.0` trong virtualenv cô lập ngoài repository.
- `.agents/_manifest/base-release-manifest.json`,
  `.agents/project/context/context-manifest.json`,
  `.agents/project/context/hot.json` và
  `.agents/skills/project-memory/SKILL.md` không thuộc source freeze; đây là exact
  `REGENERATE_AT_CLOSEOUT` scope của R5.
- Task ledger và human-facing authorities còn được phép đổi trạng thái trong R5;
  chúng không phải lý do sửa lại frozen runtime source.

## Verification

- `py_compile`: PASS cho CLI và Context Memory runtime.
- Ruff `F821,F401,I001,UP035`: 0 diagnostic sau remediation.
- Pyright exact-target: 2 file, 0 error/warning/info.
- JSON Schema meta-validation: `12/12`.
- Context Memory: `55/55`, gồm semantic compaction và projection-only repair.
- Continuity W3: `36/36`.
- Continuity transaction W4: `16/16`; hai case defer được giữ nguyên.
- W5 aggregate: exact parity `83/83`, zero timeout/retry.
- Supervisor ngoài repo: leader-alive và leader-exited descendant đều bị terminate
  ở hard timeout một giây; zero retry.

## Final Review findings

### `W5-R4-F01` — Integration runtime còn static import debt

Mức ban đầu: `material`.

Focused gate phát hiện import order không deterministic ở hai runtime, `overview`
không còn consumer và `Callable` còn dùng đường import deprecated. Remediation chỉ
chạm import, sau đó static và toàn bộ integration regressions đều pass.

Trạng thái: **resolved**.

### `W5-R4-F02` — Meta-schema gate thiếu dependency cô lập

Mức ban đầu: `follow-up` từ R1.

Homebrew Python từ chối `pip --user` theo PEP 668. R4 không dùng
`--break-system-packages`; thay vào đó tạo virtualenv tạm ngoài repo và cài
`jsonschema 4.26.0`, rồi kiểm đủ 12 schema.

Trạng thái: **resolved**.

### `W5-R4-F03` — Supervisor tạm xử lý `EPERM` chưa fail-safe

Mức ban đầu: `material` đối với verification harness, không phải product runtime.

Probe đầu làm lộ macOS có thể trả `EPERM` khi query process group ngay sau SIGTERM.
Helper tạm đã xử lý trạng thái này, sau đó cả probe leader-alive và
leader-exited-descendant đều timeout có kiểm soát, terminate process group và trả
exit `124`.

Trạng thái: **resolved**.

## Review toàn scope

| Mặt review | Kết quả |
| --- | --- |
| Objective/scope | PASS — đúng 8 write-path, không mở rộng ngầm |
| CLI boundary | PASS — adapter mỏng gọi facade canonical |
| Context Memory | PASS — compaction/projection `55/55` |
| W3/W4 regression | PASS — `36/36` và `16/16` |
| Schema parity | PASS — meta-schema `12/12`, runtime parity pass |
| W5 integration | PASS — exact parity `83/83` |
| Source freeze | PASS — 32 path bind exact hash |
| W6 boundary | PASS — sáu deferred gate không bị overclaim |

Không còn blocker hoặc material finding trong R4. Verdict:
**PASS_AFTER_REMEDIATION**.

## Checkpoint và next action

R4 không commit riêng. Exact next task là `aos15-w5-r5-closeout`, chưa claim tại
thời điểm review. R5 phải review toàn dirty surface, rebuild manifest đúng một lần,
regenerate Context Memory projection/application artifacts theo canonical workflow,
chạy final gates và chỉ sau đó tạo content checkpoint.
