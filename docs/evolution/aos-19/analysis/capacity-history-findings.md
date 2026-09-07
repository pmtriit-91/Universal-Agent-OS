# AOS19 F0 — Context capacity và terminal history

Owner Codex; task `aos19-f0-capacity-history`, base
`c5d0617885f17049ab5a2e49ff00b27e938c557b`. Authority [E0](acceptance-envelope.md),
frozen roots tại [charter](../phase-charter.md). Đây là falsification hữu hạn, không
AOS19 exit/acceptance. Không sửa policy hoặc production implementation.

## W-bound

Actual Git/Context service, canonical-shaped synthetic stores/manifest/projection.
Bulk setup nằm ngoài timed authority operation; fixture records có committed source
refs. Hot/warm dùng superseded records để tách store budget khỏi projection budget;
projection dùng active warm records để đo giới hạn độc lập. Không sửa default policy.

| Boundary | Tại giới hạn | Vượt giới hạn một đơn vị |
| --- | --- | --- |
| Hot32768 bytes | load authoritative/FRESH | reject CONTEXT_TIER_BUDGET_EXCEEDED |
| Warm131072 bytes | load authoritative/FRESH | reject CONTEXT_TIER_BUDGET_EXCEEDED |
| Cold5000 records | load authoritative/FRESH | reject CONTEXT_TIER_BUDGET_EXCEEDED |
| Projection16384 bytes | canonical rendered bytes đúng16384, load FRESH | desired projection raise ValueError trước write |

Hot/warm byte predicate tính serialized `records` đúng như engine, không nhầm với
toàn bộ store envelope. Projection16385 bị từ chối, không tự truncate owner content.
Fixture projection attempt đầu phân bổ padding vào một record vượt summary4000,
nên chưa đo được target boundary: INCOMPLETE_EVIDENCE. Sửa fixture phân bố padding
qua các record hợp lệ rồi rerun; không thay acceptance hoặc runtime.

## W-history

Actual task-ledger v2 facade/index cùng immutable segment bytes; mỗi segment chứa một
terminal work item riêng. Handoff-chain audit riêng chưa được thay bằng fixture này.

| Segments | Routine load (s) | Explicit history audit (s) | Validated records |
| --- | --- | --- | --- |
| 32 | 0.0443 | 0.0025 | 32 |
| 512 | 0.0463 | 0.0382 | 512 |
| 4096 | 0.0580 | 0.3140 | 4096 |

Ba routine loads authoritative/FRESH và đọc **0 terminal segment payloads**. Explicit
audit đọc/hash các segment và trả đủ denominator. Thêm một byte vào segment đầu gây
`TASK_LEDGER_V2_SEGMENT_HASH_OR_SIZE_MISMATCH`, trả zero partial history records.
Fixture restore exact before-image cho phép audit lại đủ records. Đây là **fixture
repair**, không proof production recovery C4; C4 còn phải dùng governed repair path.

4097-entry index bị cả current read/explicit audit reject với
`TASK_LEDGER_V2_INDEX_ENTRIES_INVALID`; không truncate hoặc xóa history. At4096
terminal append phải reject `TASK_LEDGER_V2_SEGMENT_LIMIT` trước canonical writes.
Đây là explicit capacity ceiling, không claim unbounded churn/continuity. Active work
admission và completion reserve tại capacity còn phải được kiểm trong liveness work;
không loại failed eligible work khỏi denominator sau khi nó không terminalize được.

## Evidence ceiling và review

Mỗi driver case watchdog120s, heartbeat10s, one attempt, zero automatic retry;
corrected projection và appended-capacity probe là evidence-bound follow-up có trigger.
Eight scenario classes, sixteen at/over or healthy/corrupt observations; không tạo
Cartesian matrix. Runtime output ở ignored `aos19-full` là working evidence; bảng này
giữ selected observations, source/checkpoint bind durable artifact. Final V0 replay
phải dùng exact-source provenance và coverage phù hợp.

Không full memory/I/O claim từ driver này; public growth resource evidence nằm tại
[measurement contract](harness-measurement-contract.md). Không tính fixture source
restoration thành owner recovery. No Root01/Root02/compound PASS từ độc lập W-bound/
W-history. HARNESS-01 remaining owner Codex, gate V0: W-real repeated/cold-warm,
liveness/admission/churn, actual compound fault/recovery và supported environments.

Final Review áp toàn diff: verification-only nested tool/topology, analysis/charter,
generated manifest/Context. Không runtime/eval/router hoặc historical authority rewrite.
Capacity source/test<=480lines,docs<=200,data<=6000,driver<=18cases; root tools40 giữ
nguyên. Correlated review, không independent proof. Rollback reviewed revert harness
và regenerated manifest; preserve application-owned state.

Final Review **PASS** cho bounded falsification checkpoint. Eight scenario classes
đạt expected verdict sau fixture correction. Follow-up4096 append rejection PASS,
load0.0604s/audit0.321s; unchanged final driver/facade/ledger hashes được ghi trong run.
Core609/609, governance2/2, Capacity180source/test+74docs+453data bytes, root40→40,
relative links và diff-check PASS. No product remediation được yêu cầu bởi các
boundary predicates đã đo; reserve/admission/compound còn kiểm riêng, không claim resolved.
