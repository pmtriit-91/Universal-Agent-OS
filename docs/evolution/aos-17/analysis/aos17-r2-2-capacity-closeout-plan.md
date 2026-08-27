# AOS17-R2.2 — Kế hoạch closeout bounded-operability

Trạng thái: **AUTHORIZED — G0 GOVERNANCE ACTIVATION**

Authority packet: `TL-AOS17-R2.2-FULL-GOAL-FINAL-2026-08-27`.
Exact start HEAD: `681ceb53b43a3247c324ae3ea786d1c3194b0c90`.

Đây là parent coordination index cho R2.2. Confirmed Genesis, roadmap, phase
charter, canonical Context task ledger, test evidence và cumulative review vẫn giữ
authority riêng. Plan không tự chứng minh implementation hoặc phase completion.

## Start gate và reproduction độc lập

Tại exact start HEAD, `main` sạch; Lifecycle `BOUND`, Core `527/527`, Genesis
revision `2` confirmed, Context Memory `FRESH`, active task count `0`; AOS-18 chưa
mở và packet là Owner/Team Lead authority mới nhất được cung cấp.

Codex đã tái tạo hai root từ source hiện hành, không dùng reviewer report làm runtime
truth:

- **Root A — HIGH/BLOCKER:** lineage `4096` admitted; một legal lease revoke cần
  certificate `4097` nhưng current commit rollback với `APPLY_FAILED_ROLLED_BACK`,
  giữ exact record bytes và 4096 certificate. Liveness terminalization bị chặn,
  integrity vẫn fail closed.
- **Root B — HIGH/BLOCKER cho lease/attempt, completion blocker cho validation,
  MATERIAL cho graph:** inventory đúng 256 đọc hợp lệ; supported lease issue ghi
  record thứ 257; canonical inventory read tiếp theo trả `LEASE_INPUT_INVALID`.
  State tự trở thành globally unreadable cho kind đó.

Không có `NEW_ROOT` tại activation. Closed roots R2/R2.1 chỉ được mở lại khi direct
regression xuất hiện.

## Contract direction được phép

Root A giữ hai ngưỡng tách biệt: `progress_limit=4096`,
`physical_limit=4097`. Slot 4097 chỉ dành cho terminalization được service phân loại
nội bộ. `attempt -> succeeded` là terminalization cho certificate capacity nhưng vẫn
progress-bearing đối với Context-currentness. Exact same-byte reapply chỉ được no-op
sau toàn bộ authority, state, admission và stale guards. Certificate 4098 luôn invalid.

Root B dùng `live_limit_per_kind=256` cùng explicit immutable terminal-history
retirement. Live record giữ execution authority; history chỉ giữ audit/provenance và
không tự tái cấp quyền. Không automatic GC, delete theo tuổi/count, generic database,
generic capacity framework hoặc rewrite immutable admission lineage.

## Finite execution graph

Parent plan có hơn tám executable node nên chỉ là index. Ba subplan hữu hạn:

```text
G0
 ↓
A0 → A1 → A2 → A3
 ↓
B0 → B1 → B2 → B3 → B4a → B4b → B4c → B5
 ↓
V1 → R1 → H1
```

Chỉ một canonical task active tại một thời điểm. Mỗi node phải có fresh base,
caller-supplied capacity envelope, primitive admission, exact scope, focused
verification, Final Review, content commit, durable handoff và Context refresh.

### Subplan A — certificate capacity (4 node)

| Node | Outcome/concern duy nhất | Dependency | Acceptance chính |
| --- | --- | --- | --- |
| A0 | Freeze versioned certificate-capacity contract | G0 handoff | Operation class, reason code, 4096/4097 và no-op semantics không mơ hồ |
| A1 | Constants, schema và verifier parity | A0 | 1..4097 valid, 4098 reject; caller không tự chọn operation class |
| A2 | Under-lock enforcement và same-byte no-op | A1 | Progress không dùng reserve; terminalization dùng tối đa một slot; reject trước journal/write |
| A3 | Recovery, legacy 4096, update và four-kind proof | A2 | Rollback tái dùng reserve; recovery không sinh 4098; legacy terminalize được |

A0 đã freeze `certificate-capacity-contract-v1` tại
`aos17-r2-2-certificate-capacity-contract.md`; contract này là implementation input
cho A1–A3, chưa phải completion evidence.

A1/A2/A3 phải split cơ học nếu source/test growth vượt 500 dòng, hơn 12
non-generated path, hơn 20 case/driver hoặc trộn contract, transaction và recovery
thành checkpoint không review độc lập. Từng split không được đổi capacity semantic.

### Subplan B — bounded live inventory/history (8 node)

| Node | Outcome/concern duy nhất | Dependency | Acceptance chính |
| --- | --- | --- | --- |
| B0 | Freeze per-kind LIVE/HISTORY contract | A3 | Eligibility và query semantics riêng cho từng kind |
| B1 | History/retirement contract và schema | B0 | Application-owned immutable evidence; live bound 256 |
| B2 | Exact admitted-record lookup và distinct-create preflight | B1 | Existing ops không phụ thuộc global enumerate; #257 bị chặn trước write |
| B3 | Explicit retirement transaction/recovery | B2 | History verified trước live removal; crash convergence; không thêm capped certificate |
| B4a | Lease history/generation semantics | B3 | Không retire active/dependent lease; next generation giữ monotonicity |
| B4b | Attempt, validation và completion semantics | B4a | Retry/completion provenance còn đủ; archived state không self-authorize |
| B4c | Graph policy và legacy 256/257 repair | B4b | 256 unchanged; valid 257 recoverable; conflict fail closed |
| B5 | Adapter, recovery, update và portability parity | B4c | Direct/CLI/MCP/apply/recovery giữ cùng disposition và preserved state |

B3 và B4a/B4b/B4c là các behavior boundary riêng; không được gộp chỉ vì cùng dùng
history receipt. Một small retention module và một receipt schema trong orchestration
ownership được phép; generic storage owner là STOP condition.

Contract B0 đã freeze tại
[`aos17-r2-2-live-history-contract.md`](aos17-r2-2-live-history-contract.md). Contract
chọn application-owned immutable bundle, exact LIVE lookup, explicit retirement,
lease-generation head và legacy 257 repair; nó chưa phải implementation evidence.

### Subplan verification/closeout (3 node)

| Node | Outcome | Dependency | Acceptance chính |
| --- | --- | --- | --- |
| V1 | Fresh focused, aggregate, behavioral, portability và package proof | B5 | Registry-derived counts, bounded shards, attempt một, zero automatic retry |
| R1 | Cumulative adversarial review toàn normative AOS-17 qua R2.2 | V1 | `PASS`/`PASS_AFTER_REMEDIATION`; reviewer relation disclosed |
| H1 | Terminal alignment và handoff | accepted R1 | Clean tree, zero active task, doctors đạt, zero hosted dispatch |

Maximum Codex-set status tại H1 là
`R2.2 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.2 AUDIT`.

## Capacity và verification contract

- Default implementation envelope: một behavior concern; tối đa 500 positive
  non-generated source/test lines, 12 non-generated path và 20 focused cases.
- Mọi release-owned task liệt kê generated manifest riêng và replay direct
  `.agents/_tools` root cardinality từ cùng base; direct-root name mới không được tự
  authorize.
- Command ceiling mặc định 120 giây, heartbeat tối đa 15 giây, kill toàn process
  tree và zero automatic retry. Aggregate trên 10 phút phải shard độc lập.
- Expensive disk capacity test có thể dùng injected lower limit nhưng phải có exact
  production-constant/schema parity oracle.
- Không hardcode aggregate final count; V1 lấy count từ final registry.
- Hosted dispatch count bắt buộc giữ `0` theo owner defer hiện hành.

G0 exact writable scope là plan này, phase charter, roadmap và current status; positive
documentation growth ceiling `420`, source/test `0`, four path, concurrency `1`.
Primitive growth admission tại claim checkpoint `14e3e6ed` trả `ADMITTED`.

## Challenge và risk disposition

Genesis alignment giữ continuity → portability → governed autonomy; safety,
constitutional correctness, project isolation và owner sovereignty không phải
throughput trade-off. Sáu câu hỏi adversarial chỉ được dùng để falsify context drift,
validator correlation, dispute authority, routing, transaction/recovery và completion;
rubric không tạo task hoặc roadmap authority.

- Product/UX: explicit retirement là maintenance surface; reason payload phải đưa ra
  next action hữu hạn, không đẩy người dùng vào dead end.
- Architecture/scale: hai root dùng unit khác nhau và không được hợp nhất thành generic
  capacity engine; archive growth dài hạn thuộc AOS-19 nếu current bounded escape đạt.
- Operation/cost: 4096 lineage và 256 inventory tests phải dùng injected limits khi
  phù hợp để giữ verification bounded, nhưng production constants vẫn được test.
- Compliance/privacy: history/receipt không chứa raw conversation, prompt, credential
  hoặc private chain-of-thought; package/update phải bảo toàn application-owned data.
- Black swan: crash giữa history publish/live removal, corrupt unrelated archive,
  runtime loss và legacy over-capacity phải fail locally, không poison unrelated live
  state hoặc tự promote authority.

## Dependent corrections và non-goals

R2.2 phải reconcile `recover_orphans`, lease schema state `released`, graph certificate
field wording, succeeded-attempt dual classification và retirement không phát hành
certificate 4098. Nếu source không có public `released` transition/currentness thì
boundary phải được thu hẹp; không invent behavior.

Out of scope: hosted/real-host proof, non-Git architecture, AOS-18+, UI/NotebookLM,
installer/publication/vendor work, PKI, distributed consensus, malicious-root repair,
generic DB/segmented ledger và automatic destructive GC.

## STOP conditions

`STOP_AND_REPORT` khi fresh evidence đổi root cause/semantic scope/ownership/safety,
phát hiện independent material/blocker root, terminalization cần hơn một reserve,
retirement không giữ generation/retry/completion provenance, legacy 257 repair không
bounded, cần generic storage/domain mới hoặc phải weaken existing safety/release/test
gate. Capacity overflow thuần cơ học dùng `STOP_AND_SPLIT` trong cùng concern.

## Reviewer provenance

Red, Blue, Codex và Team Lead đã qua reviewer loop trước freeze. Codex reproduction
ở start gate là source/runtime evidence riêng; reviewer relation toàn goal vẫn là
role-based/correlated, không tự claim independent validation. R1 phải falsify lại
toàn diff và current runtime trước H1.
