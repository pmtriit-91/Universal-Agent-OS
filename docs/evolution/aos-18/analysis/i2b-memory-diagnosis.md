# I2b — Memory diagnosis

Status LOCAL-VERIFIED; task `aos18-i2b`, predecessor [I2a](i2a-plan-diagnosis.md).
Runtime `memory_diagnosis.py` reuse Context store/record validation (không doctor/apply),
explicit canonical subject + committed source hash/ancestry; caps 64 records, 128 refs,
128 KiB mỗi file. No directory scan hoặc source text persistence.

Active source refs dedup theo path/hash/commit. Missing/unreadable/uncommitted/non-ancestor
source → UNKNOWN; hash mismatch → bounded MEMORY_SOURCE_HASH_MISMATCH. Archived record
không đặt currentness demand. Subject và observed source bytes được recheck trước result.
Không chứng minh memory đã load, unused, gây hiểu sai hoặc gây failure; memory_usage và
semantic_accuracy UNKNOWN, causal identification NOT IDENTIFIABLE.

Verification: `python3 -B .agents/_tools/governed_learning/test_memory_diagnosis.py`,
8 tests PASS: current không thành used/accepted, missing và stale source, duplicate record,
dedup reference, archived subject, canary redaction, malformed/over-bound input.
No summary/title/arbitrary path được echo. Runtime committed fixture/fault integration
sẽ được kiểm tích lũy ở G2/V1; đây chưa phải hosted/cross-platform claim.

Final Review PASS_AFTER_REMEDIATION (correlated): recheck source bytes để observed source
không bị silent drift trong run. Canonical Context doctor vẫn là health authority;
diagnosis không sửa record hoặc auto-repair. Chưa giải được semantic memory misuse ngoài
observable evidence; unknown là outcome hợp lệ của frozen contract.

Capacity: memory_diagnosis.py, test_memory_diagnosis.py, topology.json, README.md trong
`.agents/_tools/governed_learning/`, file này, charter; generated manifest/Context riêng.
Source/test <=450, docs <=180, data <=12000, cases <=16, seconds 120, concurrency 1,
allocated 0. Root-cardinality same-base và Final Review trước checkpoint. Next I2c.
