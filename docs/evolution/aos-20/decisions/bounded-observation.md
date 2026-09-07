# AOS20 R0 — bounded Context observation

Trạng thái: **LOCAL R0 SOURCE OBSERVATION EVIDENCE**, chưa phải J1/J2 hoặc phase
acceptance. `control_center.observation.observe` là read-only adapter dùng validator
Context hiện hữu với cửa sổ tối đa 32 file, 1 MiB/file, 8 giây và tối đa 20 active
tasks / 100 hot records. Nó không enumerate handoff history, receipt history hoặc
tạo cache/authority store.

Observation giữ project binding, source hashes, freshness theo scope, current-phase
record nếu evidence refs còn current, active task schema, interrupted Context journal,
recovery next action và process liveness `UNKNOWN`. Không có joint witness thì
`COHERENCE_UNVERIFIED`; project/source/state drift làm `MIXED` hoặc `INCOMPLETE`.
Free text, raw plans, receipt payloads, secret-like labels và private summaries không
đi vào output. Observation change trong lúc đọc làm kết quả stale/mixed.

`test_observation.py` đạt 9/9: no history/full-doctor scan, phase evidence provenance,
source drift, observed race, oversized/symlink/FIFO rejection, interrupted recovery,
foreign ledger isolation và bounded elapsed time. Đây là repository-local source
evidence; actual browser/HTTP/CLI/MCP surface parity, hosted/cross-platform và
actual-user understanding vẫn chưa được claim.

Final Review workstep: **PASS** cho bounded observer predicates; integration adapters
và J1/J2 UI journey tiếp theo vẫn required.
