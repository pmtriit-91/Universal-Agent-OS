# AOS20 R0 — bounded read projection and privacy

Trạng thái: **R0 PARTIAL CONTRACT EVIDENCE**, chưa hoàn tất J1/J2. Projection
Context giữ project, freshness, per-domain state, coherence, UNKNOWN, provenance
giới hạn và next-action code. Current correction bỏ summary/title thay vì truncate
free text. Giới hạn 20 record/task và 64KiB output, số lượng bị ẩn được công khai.

Nhiều domain chỉ được gọi `COHERENCE_UNVERIFIED` nếu chưa có joint witness; source
khác nhau chỉ so sánh khi cùng source identity; conflict project/freshness hoặc
cùng source khác version thành `MIXED`, domain thiếu thành `INCOMPLETE`. Process liveness luôn
`UNKNOWN` vì lease/last-known status không chứng minh process còn sống.

Projection chỉ trả metadata fields theo allowlist, bounded IDs/enums, source paths
đã lọc; không trả arbitrary summary/title/private fields/diagnostics. Identifier
validation và suspicious-label filtering không chứng minh mọi secret đều detect
được; owner-facing metadata vẫn nằm trong local authorized scope. `ok` không cấp
freshness/authority; `freshness_state` của owning loader giữ nguyên STALE/UNKNOWN.

Bằng chứng correction: `test_read_projection.py` 11/11 kiểm all-fresh/no-witness,
stale-success, missing-currentness, cross-project, comparable-version drift,
sensitive summary/title/owner/path, excessive list/output, invalid metadata,
durable/live và nested compatibility. Pure projection fixture, không source observer
atomicity, full privacy audit hay browser evidence. Existing memory_snapshot còn gọi
full doctor/handoff reads; bounded source observation, meaningful current phase và
recovery state là phần việc tiếp theo của Codex R0 trước J1/J2 acceptance.

Final Review correction: source diff thuộc một projection concern; 11 finite cases,
không source authority store hoặc mutation API. PASS cho correction predicates;
phase vẫn REMEDIATION_REQUIRED. Theo dõi broader findings tại
[checkpoint corrections](../analysis/checkpoint-corrections.md).
