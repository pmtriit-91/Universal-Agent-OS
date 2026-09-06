# AOS19 F0 — Context abrupt process death

Owner Codex; [machine evidence](../evidence/context-crash.json), [E0](acceptance-envelope.md).
Verdict **REMEDIATION_REQUIRED** cho Root B. Actual service dùng disposable fixture,
prior canonical upsert acknowledged trước child operation. Child os._exit(73) sau boundary
atomic write thực; không caught Exception injection. Parent khởi tạo successor service,
kiểm state/receipt/prior effect và replay. 4 sequential probes, watchdog120s, zero retries.

| Crash point | Health | New receipt/effect | Replay | Contract |
| --- | --- | --- | --- | --- |
| first target | DEGRADED | 0/1, mixed before/after | STALE_TARGET_HASH | FAIL |
| all targets | FRESH | 0/1 | STALE_TARGET_HASH | FAIL recovery outcome |
| receipt | FRESH | 1/1 | STALE_TARGET_HASH | FAIL reconciliation path |
| after ok ack | FRESH | 1/1 | PLAN_NOT_PENDING | Prior/new ack preserved, no duplicate observed |

1.286–1.523s per probe; all prior acknowledged records preserved. No proof of silent ack
loss trong sample, nhưng boot FRESH không giải quyết pending transaction. Harness ok chỉ
nghĩa probe completed; contract_satisfied riêng. Không compound/fairness/OS matrix claim.

`AOS19-RECOVERY-01` material, owner Codex R0: Context multi-file apply chỉ rollback trong
caught Exception; abrupt exit bỏ finally/rollback, pending plan không replay được. Existing
plan đã có bounded before/after bytes, HEAD/project/core binding và metadata validation.
Không cần second canonical store. Cần bounded interruption ownership marker/journal trong
existing runtime transaction domain trước write; chặn competing writes khi unresolved;
recover dưới same kernel lock, validate source plan/current byte membership/authority,
preserve acknowledged receipt, rollback hoặc finalize có outcome rõ, handle lost response.
Không infer ownership từ matching target bytes đơn thuần (ABA/competing writer risk).
Legacy crash không có trustworthy journal phải explicit fail closed, không guess repair.

Recovery phải replay-safe khi chính recovery bị crash, không rollback applied work;
unknown external effects ngoài sample giữ no blind replay. New runtime journal không
analytical state/authority store. Design là candidate remediation, F0 không implement.
Review correlated; auxiliary reviewer unavailable trước final verdict, không independent PASS.

Task `aos19-f0-context-crash`: source/test<=250 lines, docs<=180, data<=35000,
non-generated5 paths, 4 probes+2 governance cases,120s/command,concurrency1.
Generated working manifest/Context artifacts separately inventoried. Root cardinality40→40.
Final Review phải phân biệt observed gap và hypothesis; packet vẫn active để R0 sửa.

Final Review **PASS for falsification checkpoint**:4 probes completed,2/2 governance,
Core602-entry integrity, capacity/diff PASS; Root B remains REMEDIATION_REQUIRED.
