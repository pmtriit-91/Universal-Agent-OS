# AOS19 E0 — Measurable acceptance envelope

Owner Codex; authority V2 trong [charter](../phase-charter.md). Revision E0-1,
2026-09-06, source baseline `980c864f81e7448ff0ae5fbc0510da6234c9db03`.
Đây là declared acceptance trước F0, không measured PASS. Codex được revise theo evidence,
giữ denominator/invariants; thay workload/budget phải ghi lý do và rerun invalidated predicates.

## Evidence basis và finite workloads

Read-only pre-opening trên Darwin arm64/Python 3.14.6: 2,035 tracked files, 646 handoffs,
4,046 evidence refs (4,023 recoverable), 558 ledger segments, hot/warm/cold 4/6/0;
current validation không handoff 2.966s, uncached handoff traversal 16.261s, 23 legacy
warnings, zero errors/stale/conflict, 12,237-byte projection. Một sample, không p95.
PR1 historical process-remediation corpus: 626 receipts, 3,983 refs, 16.2821s sau batch;
healthy same-semantics optimization tái sử dụng, không so cache hit với miss.

| Workload | Declared finite input / purpose |
| --- | --- |
| W-real | Current repository; record exact HEAD/files/history/refs/segments tại run; 3 fresh-process traversals và 3 warm operations; không mutate source |
| W-context | Disposable Git repo: 20/200/2,000 records, hot <=20/warm <=100, phần còn lại cold; 1 và 8 refs/record; history depth 1/32/128; 2,000/10,000 tracked small files để tách repo growth khỏi record growth |
| W-bound | Existing default budget tại source: hot32768 bytes/warm131072 bytes/cold5000 records, projection16384 bytes; đúng bound và bound+1. Không đổi policy để fixture pass; inspect actual rejection reason |
| W-history | Task v2 index/segment: 32/512/4,096 terminal segments; 4,097 index entries phải reject. Current-authority không cần đọc terminal payload; explicit history phải kiểm hash/corruption |
| W-contend | Same host, 2 và 4 worker processes, 4 legitimate work items/worker; initial denominator 8/16; finite arrival batch, no new arrivals after batch start |
| W-fault | Context and orchestration canonical apply/recovery; crash after first target, all targets, receipt, acknowledgement; recovery interruption/replay; explicit disk/permission failure fixtures |

Synthetic fixture construction có thể bulk tạo canonical-shaped input để tránh đo setup
như runtime; phải baseline validate bằng real service trước timed operation. FakeService
không là evidence scale. Không đưa fixture/benchmark output vào authority stores thật.
Mỗi shard <=20 cases, process watchdog120s, heartbeat<=15s, process-tree kill, zero retry.
Setup/timed operation/cleanup báo riêng. Nếu setup vượt capacity, shard/split; không silently
bỏ large case. Coverage finite, không Cartesian product; W-context kết hợp selected pairs
(20,1,1,2000), (200,8,32,2000), (2000,1,128,10000), (2000,8,128,10000).

## Budgets và measurement semantics

Provisional acceptance targets cho declared local tuple: W-real current orientation <=5s,
uncached deep <=30s mỗi sample; derived từ witnessed 2.966/16.261s với finite headroom,
không phải product-wide SLA. W-context ordinary orientation/continue <=10s mỗi operation;
large explicit audit/recovery <=60s; W-contend 16-work batch <=120s including bounded
contention/recovery; recovery riêng <=30s sau lỗi cuối trong declared fault window.
Các target bảo vệ interactive continuation dưới shard ceiling120s; B0 phải báo actual
baseline và nếu target không đạt, classify finding trước revision/remediation.

Peak process-tree RSS <=512MiB cho synthetic shards; output summary <=64KiB, routine
projection theo current16384-byte policy; diagnostic detail bounded handles khi cần.
Đo elapsed/max và từng sample, RSS/child usage, Git subprocess count, source reads/bytes
và output bytes. 3 samples không gọi p95. Token cost chỉ claim nếu tokenizer/version được
pin; nếu không báo bytes và token UNKNOWN. Không suy byte budget thành token bound.
Cold = fresh Python process, no Agent OS deep-cache receipt; không claim OS page cache cold.
Warm = same declared source with cache/projection available; cache invalidation probes riêng.
Process counts và I/O phải báo observed slope, không chỉ latency trên fast host.
Measurement instrumentation không cache authority predicate hoặc thay effect semantics.

## Eligibility, useful progress và contention oracle

Trước dispatch, ghi immutable input IDs, owner/scope/evidence/dependencies và expected effects.
Eligible = valid current authority, dependencies satisfied, within declared active capacity;
contention không loại work khỏi denominator. Work deemed invalid/overcapacity trước run
thuộc negative control, báo riêng. Useful progress = canonical requested effect verified
và acknowledged, không heartbeat/rejection/attempt creation. Mỗi eligible ID phải terminal
success exactly once trong batch deadline; count attempted/blocked/failed/starved đầy đủ.

Primitive BUSY không tự chứng minh fairness. Caller đã được authorize bounded retry/successor
policy phải currentness/replan khi cần; không tái apply stale plan mù. Verify public workflow,
không test-only serialization rồi claim production fairness. Existing system chưa có path
đạt liveness thì F0 là finding cần R0, không đổi denominator. Fairness claim chỉ finite
arrival batch với at most4 cooperative same-host workers, finite critical sections/faults;
không adversarial perpetual lock holder hoặc distributed scheduler claim.

## Acknowledgement, protected set và recovery

A0 request/plan created chưa durable effect acknowledgement. A1 service return ok sau
canonical effect + receipt verification là local transaction acknowledgement; A2 content/
receipt được Git checkpoint là portable committed acknowledgement. Phải inspect từng service
và ghi exact event trong F0; không tự coi receipt tồn tại là user đã nhận response.
Critical set: binding/confirmed Genesis; canonical Context stores/manifest/projection;
active tasks/index/terminal receipts; requested target và previously acknowledged effects;
required Git objects/owned source evidence trong declared recovery envelope.

A1 survive process termination trên local filesystem đã khai báo; A2 fresh clone recovery
bảo toàn committed critical set. Uncommitted work không được giả thành clone-portable.
Partial state trước A1 phải finish hợp lệ hoặc rollback về before-image từ existing plan/
journal; không mixed truth. Ack lost-response replay phải nhận diện prior result hoặc reject
ambiguity với recovery path; không duplicate requested effect. Replayed operation sau
ack phải preserve prior outcome, không silently skip legitimate chưa thực thi.

Fault model: abrupt process exit/kill, one writer crash và at most one recovery crash;
corrupt/truncate one declared target/history record, disk-full/permission failure injection,
stale plan/lease, optional connector unavailable. Fresh successor có remaining disk/source/
backups và at least30s stable interval. Corruption không có authoritative backup phải
fail closed rõ; không fabricate recovery. Supported repair cần user-authorized service path.
External-effect states UNKNOWN => no blind replay; không external effects trong local
fixture claim, không exactly-once external guarantee. Arbitrary power loss/kernel crash,
physical disk loss, network FS và malicious bypass writer ngoài support.

## Compound acceptance — cả hai roots

C1 representative W-context + mid-write process crash; prior ack protected, successor recovery
và requested legitimate continuation đạt deadline.
C2 W-contend4 + recovery writer/second interruption; conflict exclusion, no lost effects,
full denominator progresses after fault window.
C3 16 eligible effects + lost-response replay under contention; semantic effect inventory
exact expected IDs/counts, no skip/duplication; bounded explicit successors.
C4 near-bound W-history + one corrupt terminal record; detect corruption, verified-source
repair/recovery, no historical deletion, continuation within measured budget. Bound+1 rejects.
Root-only PASS không override C1–C4 FAIL/incomplete. Không separate Root C.

## Support/claim matrix và inherited debt

Primary witnessed tuple: Darwin arm64, Python3.14.6, local native filesystem with POSIX flock,
atomic same-directory replace/hard-link; record exact Git/OS/filesystem capability probes
và subprocess termination. Python3.12 Ubuntu/macOS/Windows hosted workflow là candidate
matrix, chưa supported claim cho current source. Pin actual runner image/runtime/capabilities,
không dùng OS label như durability proof. Same-host only, no network filesystem/power loss.
Supported schema tests dùng existing v1/v2 task and V8/V9 working-baseline migration paths;
unknown future schema phải reject. Missing optional connector => Core continuity works;
missing required Git/tool => bounded diagnostic/block, không false healthy operation.

Local predicates require local runtime; cross-platform require actual matching tuples;
hosted require actual hosted execution. Verified release theo current release policy.
AOS17-W6-D2 hosted debt owned project Owner, AOS19 verification gate: restored allocation
and fresh source/workflow/registry tuple; không dùng historical67/83 counts làm current truth.
No automatic dispatch retry. PRODUCT_FAILURE cần observed oracle violation;
INFRASTRUCTURE_FAILURE cần evidence allocation/service failure; TIMEOUT_OR_INCOMPLETE
không PASS. LEGITIMATE_REDISPATCH giữ predecessor/run IDs và justified remediation/restored
environment/currentness, không chỉ hash mới. Nếu unavailable, disclose exact local claim
và owned deferral/exit effect thay vì fake hosted proof; không block unrelated local results.

NotebookLM evaluation required B0: tool/server/upstream pin + scoped existing artifact read;
không assume old0.9.0 gap còn nguyên hoặc upgrade làm solved. Implementation conditional,
no phase dependency. AOS21 giữ field maturity. ROUTER-SEM-01 không thuộc remediation này;
AOS18 D0 zero analytical state preserved. No learning persistence cho benchmark.

## Task boundary và review

Task `aos19-e0-envelope`, hai semantic docs (file này, charter), <=260 docs lines,
source/test/data0, two governance cases, 120s/command, concurrency1; generated Context
transaction artifacts separate exact-inventory. O0 source unchanged; E0 không là fixture PASS.
Final Review correlated: inspect measurability, denominator, acknowledged-work preservation,
compound requirement, inherited debt và zero fabricated evidence. B0 có thể falsify targets;
R0 không được đổi architecture hoặc weaken acceptance để đạt PASS.

Final Review E0 **PASS**: two docs/governance checks2/2, capacity/diff PASS; explicit
unknowns và failure oracles giữ nguyên. Implementation/result claims chưa được cấp.

B0 source correction (không acceptance weakening): E0-1 nhầm hot20/warm100 như policy
limits; đó chỉ là workload record allocation. Actual source defaults32768/131072 bytes
được thay rõ trong W-bound; cold5000/projection16384 không đổi. Byte-bound fixtures phải
use measured serialized records bytes. Correction không tăng runtime limit.
