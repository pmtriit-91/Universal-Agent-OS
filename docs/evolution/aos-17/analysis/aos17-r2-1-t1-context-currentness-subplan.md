# AOS17-R2.1 T1/T2 — Subplan Context-current orchestration

Trạng thái: **AUTHORIZED MECHANICAL DECOMPOSITION — IMPLEMENTATION NOT STARTED**

Parent authority:
`TL-AOS17-R2.1-FULL-GOAL-POST-DELIBERATION-2026-08-25`, SHA-256
`22b7f36f932444cfefb02a5ffb8b6fe9d560287dca5c029196fc40cb9b60439b`.

Dependency: D2 handoff `handoff-4e0903462173c2021019c034`, file SHA-256
`26df62b5dc30f225b5c7613a2f01396db0754b28f8b5cec5f40773624bb0fa64`.

## Inventory và quyết định kiến trúc

Context Memory đã có kernel-backed lock cố định tại
`.agents/_runtime/context-memory/apply.lock`; mọi canonical Context apply giữ lock này
qua toàn bộ byte mutation, post-write doctor, receipt và plan-status update.
Orchestration giữ lock riêng tại `.agents/_runtime/orchestration/apply.lock` qua record
và durable admission-certificate commit. Public service hiện revalidate Context trước
khi gọi transaction, để lại B2 window giữa revalidation và canonical visibility.

Không cần database, distributed transaction hay ownership domain mới. Composition cục
bộ được chọn:

```text
acquire Context lock
→ capture and validate one immutable Context authority snapshot
→ verify exact issued task authority against that snapshot
→ acquire Orchestration lock through the existing transaction API
→ commit exact record + durable admission certificate carrying snapshot identity
→ release Orchestration lock
→ release Context lock
```

Lock-order contract là `context-before-orchestration-v1`. Reverse acquisition bị cấm;
orchestration transaction code không được gọi Context apply khi giữ Orchestration
lock. Durable certificate tiếp tục chỉ chứng minh membership của exact bytes; Context
snapshot hash chứng minh authority tại linearization boundary, không chứng minh task
vẫn current cho một mutation tương lai.

Snapshot tối thiểu bind project/binding/Genesis identity, Context `FRESH`, Context Git
HEAD, active task-ledger bytes/index identity, task/task-scope identity, capability và
acceptance-oracle identity, issued authority hash và lock-order version. Snapshot phải
được capture lại dưới Context lock; so sánh token ngoài lock hoặc rollback sau khi stale
state đã visible đều không đạt acceptance.

## T1 — Snapshot và commit-time currentness primitive

Outcome: một service-issued task authority chỉ có thể làm canonical progress visible
khi exact Context snapshot vẫn current và Context apply bị loại trừ đến sau durable
admission visibility.

Exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/service.py`
2. `.agents/_tools/multi_agent_orchestration/test_context_commit_currentness.py`
3. `.agents/_manifest/base-release-manifest.json` — generated sau purity audit

Capacity envelope: `paths=3`, positive non-generated source/test growth `≤440/500`,
focused cases `≤16/20`, direct `_tools` cardinality `40→40`, command ceiling `120s`,
concurrency `1`, zero automatic retry. Test race dùng bounded thread events/join timeout
`≤5s`; không sleep-poll và không để process con sống sau failure.

Acceptance:

- Context stale, task handoff/continue, ledger/index drift và HEAD drift giữa issuance
  với commit đều block trước record/certificate visibility;
- valid exact snapshot giữ Context lock cho đến khi transaction đã trả terminal result;
- concurrent Context apply thấy deterministic busy thay vì chen vào B2 window;
- Orchestration busy trả bounded failure và luôn nhả Context lock;
- certificate của witness progress mutation mang exact immutable snapshot hash;
- fixed lock-order constant/version được test; không có reverse acquisition hoặc
  Context apply dưới Orchestration lock;
- D1/D2 forged-state, runtime-loss và crash guarantees không yếu đi.

T1 chỉ wire một lease-issue witness đủ chứng minh primitive end-to-end. T2 mới sở hữu
việc phân loại và áp dụng primitive cho toàn bộ public mutation surface; T1 không claim
matrix coverage.

Verification tối thiểu: focused T1, existing Context currentness, service, lease
admission, D2 commit/recovery, transaction-lock tests, Ruff, py_compile, Core,
Lifecycle và full orchestration family trước Final Review.

Checkpoint: content commit, Context continuation, Final Review và durable handoff
riêng. T2 chưa được claim trước accepted T1 handoff.

### T1 Capacity recheck — lease-race expected-code alignment

Sau khi primitive đạt focused `14/14`, 26 driver không liên quan đạt `380/380` nhưng
`test_lease_admission.py::C07` đạt `7/8`: test cũ chỉ nhận loser tại Orchestration
lock hoặc overlap check, trong khi fixed order mới có thể loại loser sớm hơn tại
Context lock bằng `SERVICE_CONTEXT_LOCK_BUSY`. Đây là bounded contention đúng contract,
không phải behavior regression; vẫn chỉ có một winner và một persisted lease.

Capacity Gate vì vậy tách checkpoint test-only, không đổi semantics hay production
source. Exact scope là `test_lease_admission.py`, subplan này và generated manifest;
positive source/test/doc growth `≤40/80`, `paths=3`, driver giữ `8≤20` case, command
ceiling `120s`, concurrency `1`, zero automatic retry. Acceptance yêu cầu C07 nhận
đúng ba bounded loser class `SERVICE_CONTEXT_LOCK_BUSY`, `TRANSACTION_LOCK_BUSY` hoặc
`LEASE_ACTIVE_OVERLAP`, đồng thời vẫn chứng minh chính xác một winner, một loser và một
canonical lease. T1 chỉ được accepted handoff sau khi full family xanh.

## T2 — Progress-vs-cleanup operation matrix

Outcome: mọi public mutation được phân loại fail-closed; stale authority không thể tạo,
gia hạn, tái kích hoạt hoặc hoàn tất canonical progress, trong khi exact admitted stale
lineage vẫn có thể giảm authority hoặc cleanup an toàn.

Exact writable scope dự kiến, phải recheck từ T1 HEAD:

1. `.agents/_tools/multi_agent_orchestration/service.py`
2. `.agents/_tools/multi_agent_orchestration/test_progress_cleanup_currentness.py`
3. `.agents/_manifest/base-release-manifest.json` — generated sau purity audit

Capacity envelope dự kiến: `paths=3`, positive non-generated source/test growth
`≤460/500`, focused cases `≤20/20`, direct `_tools` cardinality `40→40`, command
ceiling `120s`, concurrency `1`, zero automatic retry. Nếu inventory sau T1 cần hơn 20
case hoặc 500 dòng, T2 phải `STOP_AND_SPLIT` thành lease/attempt và
graph/validation/state/recovery scopes trước production mutation.

Progress-bearing candidates bắt buộc re-evaluate: canonical graph apply, lease
issue/heartbeat/renew/reclaim, attempt create/retry, transition vào `running` hoặc
`succeeded`, validation `pass`, confirmed state apply/re-admission giữ progress-capable
state và recovery có thể reactivate progress.

Cleanup candidates bắt buộc chứng minh exact admitted lineage và authority reduction:
lease expire/revoke, attempt cancel/timeout/failed, validation fail/escalate không mở
readiness, orphan cleanup, rollback/delete. Ambiguous operation fail closed; stale
artifact được cleanup không được dùng làm successor/completion authority.

### T2 Capacity replay — `STOP_AND_SPLIT`

Inventory tại HEAD sau accepted T1 cho thấy preliminary envelope không còn hợp lệ:
matrix có bốn behavior boundary độc lập và tối thiểu 31 executable case. Production
surface còn cần `transactions.py` để cleanup lấy đúng context hash từ admitted lineage
ngay trong Orchestration critical section; gom tất cả vào một driver sẽ vượt `20` case
và không thể Final Review coherent. Đây là mechanical Capacity split trong đúng concern
T2, không đổi graph cha và không tạo R2.2.

Operation classification được freeze như sau:

| Surface | Strong currentness tại canonical visibility | Stale-safe với exact admitted lineage | Không mutate |
|---|---|---|---|
| Graph | confirmed canonical apply/re-admission; restore có thể làm graph active trở lại | rollback/delete/noop/finalize không tạo visibility mới | build/simulate/ready-set |
| Lease | issue, heartbeat, renew, reclaim; apply/restore record `active` | expire, revoke; apply/restore `expired` hoặc `revoked` | inspect |
| Attempt | create, retry; transition/apply/restore `pending`, `running`, `blocked` hoặc `succeeded` | cancel, timeout, transition/apply/restore `failed` hoặc `cancelled` | usage và retry-policy |
| Validation | construct/apply/restore `pass` | construct/apply/restore `fail` hoặc `escalate` | relation/evidence planning |
| Recovery | restore bất kỳ progress-capable record nào | delete, noop, terminal/authority-reducing restore; orphan recovery chỉ tạo pure cleanup proposal | plan recovery |

`blocked` được xếp strong vì vẫn giữ khả năng resume; `succeeded` được xếp strong vì
có thể làm completion/ready-set tiến lên. Mọi status/disposition/action ngoài bảng phải
fail closed. Cleanup không dùng current task làm gate, nhưng phải exact-match canonical
record, durable admission certificate, project binding và admitted predecessor lineage.

Fixed composition tiếp tục là `Context → Orchestration`; progress operation giữ Context
lock từ exact snapshot revalidation qua atomic record/certificate commit. Cleanup chỉ
vào Orchestration lock và dùng context hash của durable admitted record, không phát hành
authority mới. Không có đường nào acquire Context sau khi đã giữ Orchestration lock.

T2 được tách tuần tự thành năm checkpoint hữu hạn:

1. **T2a — lease protocol.** Scope: `service.py`, `transactions.py`, new
   `test_lease_progress_cleanup_currentness.py`, generated manifest. Budget positive
   source/test `≤360/500`, `≤16/20` case, four paths, `120s`, concurrency `1`, zero
   retry. Acceptance: heartbeat/renew/reclaim race Context đều fail closed; expire/revoke
   vẫn hoạt động trên exact admitted stale lease; forged/cross-project/tampered cleanup
   bị từ chối; lock release/order deterministic. Final Review và handoff riêng.
2. **T2b — attempt protocol.** Depends T2a. Scope: `service.py`, `transactions.py`, new
   `test_attempt_progress_cleanup_currentness.py`, generated manifest. Budget `≤420/500`,
   `≤20/20` case, four paths, `120s`, concurrency `1`, zero retry. Acceptance: create,
   retry, `running`, `blocked`, `succeeded` require current snapshot; failed/cancel/timeout
   remain stale-safe only on exact admitted lease+attempt lineage; usage/retry-policy are
   read-only and cannot mint state. Final Review và handoff riêng.
3. **T2c — validation protocol.** Depends T2b. Scope: `service.py`, `transactions.py`,
   new `test_validation_currentness_matrix.py`, generated manifest. Budget `≤340/500`,
   `≤16/20` case, four paths, `120s`, concurrency `1`, zero retry. Acceptance: canonical
   `pass` loses every tested Context race; `fail/escalate` remain stale-safe only on exact
   admitted attempt lineage and never satisfy completion. Final Review và handoff riêng.
4. **T2d — graph/state/recovery protocol.** Depends T2c. Scope: `service.py`,
   `transactions.py`, `recovery.py` only if inventory proves a pre-write hook is needed,
   new `test_state_recovery_currentness_matrix.py`, generated manifest. Budget `≤480/500`,
   `≤20/20` case, five paths, `120s`, concurrency `1`, zero retry. Acceptance: graph and
   progress-capable confirmed apply/restore revalidate under Context lock through commit;
   cleanup/delete/rollback remain exact-lineage safe; unknown semantic state fails closed;
   no generic cross-domain transaction or reverse lock. Final Review và handoff riêng.
5. **T2e — matrix integration.** Depends T2d. No production behavior change. Scope:
   this subplan, focused registry/driver only if required, generated manifest. Budget
   `≤180/500` source/test/doc, `≤12/20` aggregate case, three paths, per-command `120s`,
   concurrency `1`, zero retry. Acceptance: every public surface appears exactly once in
   the matrix, all four focused shards and complete Orchestration registry pass, then one
   accepted T2 handoff authorizes I1 only.

Mỗi child task phải replay boot/Capacity từ predecessor handoff và chỉ claim exact scope
của chính nó. Nếu một child chạm trần, chỉ được split tiếp trong cùng row; nếu cần generic
distributed transaction, ownership domain mới hoặc weakening safety gate thì
`STOP_AND_REPORT` thay vì implement.

### T2e integration result

T2e giữ nguyên production behavior và thêm một registry-derived driver cho matrix đã
freeze. Driver đối chiếu trực tiếp AST của facade/recovery với các partition disjoint và
exhaustive cho lease operations, attempt operations/transitions, validation dispositions,
confirmed-state statuses, graph surfaces và recovery actions. Bốn behavioral shard cũng
được yêu cầu hiện diện trong release manifest, nên một surface mới hoặc classification
trùng/thiếu sẽ fail closed thay vì âm thầm thoát khỏi matrix.

Focused replay PASS `64/64` trên bốn shard T2a–T2d. Integration registry PASS `11/11`;
toàn bộ local Orchestration family PASS `463/463` qua `32` driver, concurrency `1`, zero
retry. T2e dùng `129` dòng test cộng phần ghi nhận hữu hạn này, dưới envelope `180`; đúng
ba writable path và `11/12` aggregate case. Ruff, py_compile, diff check và Core manifest
verification là acceptance bắt buộc trước accepted T2 handoff. Final Review: `PASS` cho
T2; handoff kế tiếp chỉ authorizes I1 application-state preservation inventory.

## Boundary và Final Review của decomposition

Không tạo generic transaction framework, crypto/PKI, malicious direct-filesystem
defense, external service, hosted dispatch, retry tự động, AOS-18 work, release claim
hoặc phase-completion claim. D2 certificate schema không được biến thành perpetual
task authority.

Decomposition PASS khi exact T1 scope có một outcome/review boundary, T2 giữ riêng
operation semantics, lock composition dùng hai primitive hiện hữu, từng command có
watchdog hữu hạn và graph parent vẫn giữ `D2 → T1 → T2 → I1`.
