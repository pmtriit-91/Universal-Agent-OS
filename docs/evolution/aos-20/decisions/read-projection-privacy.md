# AOS20 R0 — bounded read projection and privacy

Trạng thái: **LOCAL R0 CHECKPOINT — bounded implementation evidence**. Projection
J1/J2 của Context giữ project, freshness, authority, per-domain state, coherence,
UNKNOWN, provenance giới hạn và next safe action. Projection có giới hạn 20 record,
summary 240 ký tự và source reference allowlist.

Nhiều domain chỉ được gọi `COHERENCE_UNVERIFIED` nếu chưa có joint witness; source
khác nhau hạ xuống `MIXED`, domain thiếu thành `INCOMPLETE`. Process liveness luôn
`UNKNOWN` vì lease/last-known status không chứng minh process còn sống.

Projection loại bỏ raw private fields, remote URLs, raw diagnostics, mutation
authority và conversation. `memory_snapshot` dùng projection này trước khi trả về
Control Center, CLI hoặc client caller hiện tại.

Bằng chứng `test_read_projection.py` kiểm coherence, UNKNOWN, non-authority và
redaction với synthetic private input. Đây là contract/projection evidence; browser,
HTTP integration và actual-user understanding còn phải được kiểm ở checkpoint sau.
