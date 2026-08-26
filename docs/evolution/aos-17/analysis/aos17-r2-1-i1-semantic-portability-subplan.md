# AOS17-R2.1 I1 — Subplan semantic portability

Trạng thái: decomposition được phép từ accepted T2 handoff
`handoff-6f033e05dd707f10dccb8add`; chưa phải I1 completion evidence.

## Outcome và boundary

I1 chỉ chứng minh trong declared local envelope rằng application-owned orchestration
state giữ cả exact bytes lẫn durable service-issued admission membership khi disposable
`_runtime/orchestration/**` không được mang theo. Clean clone không được diễn giải thành
live distributed migration; package/update không được diễn giải thành installer,
publication hoặc hosted distribution.

Inventory tại HEAD `1b674efcaf6e3010764b100f144d324b092ef1fb` cho thấy hai ownership
boundary độc lập:

1. `multi_agent_orchestration` sở hữu durable admission/re-admission và fresh-service
   semantic consumer;
2. `lifecycle` sở hữu canonical release update apply, explicit rollback và injected
   failure auto-rollback cùng protected application inventory.

Vì vậy Capacity Gate trả `STOP_AND_SPLIT` trước implementation. Gộp hai boundary vào
một claim bị cấm dù tổng diff dự kiến dưới 500 dòng. I1 được tách tuần tự thành I1a và
I1b; mỗi child có claim, commit, Final Review và durable handoff riêng.

## I1a — Application-only clean preservation

Outcome: một fresh service nhận đúng canonical admitted graph/lease/attempt/validation
sau khi chỉ copy `.agents/project/orchestration/**`, không copy runtime cũ và re-evaluate
current canonical task authority; state forged/non-admitted vẫn fail closed.

Exact writable scope:

1. `.agents/_tools/multi_agent_orchestration/test_application_state_preservation.py`
2. file subplan này
3. generated `.agents/_manifest/base-release-manifest.json`

Capacity envelope: tối đa `260` positive non-generated test/doc lines, `10/20` cases,
ba path, một behavior domain. Verification concurrency `1`, zero retry; mỗi command
hard timeout `120s`, aggregate dưới 10 phút. Checkpoint độc lập là content commit rồi
handoff I1a.

Acceptance:

- source service tạo canonical admitted graph, lease, attempt và pass validation;
- application tree được copy byte-exact; source runtime không được copy;
- fresh service re-evaluate đúng current task authority trước semantic read;
- bốn record và lineage được durable membership nhận diện;
- forged schema-valid record thiếu certificate bị reject;
- source/destination runtime không phải membership truth.

### I1a result

I1a PASS trong isolated local fixture. Public service tạo và commit canonical admitted
graph, lease, attempt và `pass` validation; copy chỉ application-owned orchestration
tree giữ exact digest, không mang runtime cũ. Fresh service re-evaluate cùng current task
authority rồi nhận đủ bốn record và admitted lineage từ durable certificate tree;
schema-valid forged lease thiếu certificate bị reject. Runtime được tạo lại chỉ cho lock
và không đổi application digest.

Focused proof PASS `8/8`, predecessor authority-persistence PASS `9/9`, full local
Orchestration registry PASS `471/471` qua `33` driver, concurrency `1`, zero retry.
Driver có `104` dòng, tổng positive test/doc của checkpoint dưới `260`, `8/10` cases và
đúng ba path. Ruff, py_compile, diff check và Core verification PASS với `527` entries.
Final Review: `PASS` cho I1a; kết quả chỉ authorizes I1b.

## I1b — Lifecycle update/apply/rollback semantic preservation

Depends I1a accepted handoff. Outcome: canonical lifecycle update fixture tiếp tục giữ
protected application bytes và fresh-service admission semantics qua successful apply,
explicit rollback và injected failure auto-rollback.

Exact writable scope:

1. `.agents/_tools/lifecycle/test_update_transaction_integration.py`
2. file subplan này
3. generated `.agents/_manifest/base-release-manifest.json`

Capacity envelope: tối đa `260` positive non-generated test/doc lines, `6/20` aggregate
cases, ba path, một ownership boundary. Verification concurrency `1`, zero retry;
subprocess timeout hiện hữu `60s`, outer watchdog `120s`, aggregate dưới 10 phút.
Checkpoint độc lập là content commit rồi accepted I1 handoff.

Acceptance:

- fixture target có durable admitted graph/lease/attempt/validation trước update;
- protected inventory digest không đổi qua apply và cả hai rollback path;
- sau mỗi boundary, disposable orchestration runtime có thể bị xóa và fresh service vẫn
  re-evaluate current task authority rồi nhận đúng durable membership;
- package purity vẫn loại application/runtime scopes khỏi release payload;
- semantic continuity chỉ được claim cho local lifecycle fixture vừa chạy.

### I1b result

I1b PASS trong canonical local lifecycle fixture mà không đổi production update code.
Target được seed qua public Orchestration service với admitted graph, lease, attempt và
`pass` validation. Successful apply, explicit rollback và injected failure auto-rollback
đều giữ protected application inventory digest; sau mỗi boundary, test xóa disposable
orchestration runtime, tạo fresh service, re-evaluate current task authority và nhận lại
đủ durable membership cùng admitted lineage.

Focused update transaction PASS `2/2`. Toàn bộ Lifecycle + release-packaging registry
PASS `97/97` qua `14` driver, gồm manifest-only package purity `1/1`; release payload
vẫn không chứa application/runtime scopes. Diff test có `70` positive lines; cùng phần
ghi nhận này dưới envelope `260`, `2/6` aggregate case và đúng ba path. Ruff (giữ
pre-existing non-executable shebang exception `EXE001`), py_compile, diff check và Core
verification là gate bắt buộc. Final Review: `PASS` cho I1b và complete I1 concern,
nhưng chỉ trong declared local evidence envelope; accepted handoff chỉ authorizes V1.

## Challenge và alternatives

Không chọn chỉ so protected digest: byte equality không chứng minh certificate chain,
binding hoặc semantic admission. Không chọn copy toàn `.agents`: cách đó có thể vô tình
mang runtime receipt cũ và không falsify B1. Không sửa lifecycle production để gọi
Orchestration: semantic verification thuộc test consumer, còn update transaction tiếp
tục project-agnostic và bảo toàn toàn bộ application scopes bằng inventory hash.

Rủi ro chính là test fixture tự cấp authority giả. Mitigation là authority chỉ dùng để
tạo/re-evaluate state trong isolated local fixture; acceptance vẫn đi qua canonical
`OrchestrationService`, record/certificate storage và currentness contract, không gọi
low-level certificate builder. Alternative đáng tin nếu fixture này không thể dùng
service hiện hành là `STOP_AND_REPORT`, không thêm database/ownership domain.

Rollback của mọi thay đổi source là revert exact child commit. Runtime fixture dùng
temporary directory và không chạm state thật. Hosted CI, installer/distribution,
malicious direct-filesystem writer, crypto/PKI và AOS-18 đều ngoài scope.

## I1 exit

I1 chỉ PASS khi I1a và I1b đều có accepted handoff, focused tests cùng full
Orchestration/lifecycle/package regression đều xanh, và Final Review không phát hiện
claim vượt declared local envelope. Accepted I1 handoff chỉ authorizes V1 fresh R2.1
verification; không claim AOS-17 complete hoặc release accepted.
