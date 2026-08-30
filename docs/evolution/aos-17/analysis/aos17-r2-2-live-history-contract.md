# AOS17-R2.2 B0 — LIVE/HISTORY retention contract v1

Trạng thái: **FROZEN FOR IMPLEMENTATION**

Authority: `TL-AOS17-R2.2-FULL-GOAL-FINAL-2026-08-27`

Parent: `aos17-r2-2-capacity-closeout-plan.md`

Tài liệu này đóng băng contract kỹ thuật cho Root B trước mọi mutation source. Nó
không phải implementation evidence, không tự chấp nhận AOS-17 và không mở AOS-18.

> **Supersession notice (AOS17-R2.3):** contract này vẫn là historical R2.2
> authority, nhưng các rule dùng numeric graph `generation` để chọn
> current/successor, coi equal-generation là global ambiguity, giới hạn graph repair
> ở đúng legacy `257`, hoặc từ chối repair graph `>257` đã bị supersede bởi
> [R2.3 Root-B successor closeout](aos17-r2-3-root-b-successor-closeout-plan.md).
> R2.3 giữ field `generation` như non-authoritative label, tách candidate/current
> membership và bắt buộc bounded strictly-decreasing repair cho valid historical
> R2.1/current pre-R2.3 overgrowth. Các clause R2.2 khác tiếp tục là historical
> contract/evidence và không bị rewrite.

## Mục tiêu và ranh giới

Root B dùng đúng một họ thiết kế:

`bounded live inventory + explicit immutable terminal history retirement`

- `live_limit_per_kind = 256` cho từng kind `graph`, `lease`, `attempt`,
  `validation`.
- LIVE là state mà runtime hiện hành có thể dùng cho execution, readiness, lease,
  retry hoặc completion.
- HISTORY là audit/provenance immutable của record đã retire. HISTORY không phải
  current execution authority và không làm record trở lại LIVE.
- Không archive tự động theo tuổi, số lượng, pressure hoặc heuristic; không xóa
  evidence tự động.
- Không thêm database/storage engine, background compactor, distributed consensus,
  PKI hoặc ownership domain mới.

Admissions và history vẫn application-owned dưới `project/orchestration`; runtime
journal dưới `_runtime/orchestration` chỉ là diagnostic/recovery state, không phải
membership hay retirement authority.

## Canonical topology v1

LIVE giữ topology tương thích hiện hành:

```text
project/orchestration/
├── graph.json | graphs/<graph-id>.json
├── lease.json | leases/<lease-id>.json
├── attempt.json | attempts/<attempt-id>.json
├── validation.json | validations/<validation-id>.json
└── admissions/<kind>/<record-id>/admission-*.json
```

HISTORY dùng bundle exact theo identity:

```text
project/orchestration/history/<kind>/<record-id>/
├── record.json
├── admissions/admission-*.json
└── retirement.json
```

Lease generation dùng projection head nhỏ, application-owned:

```text
project/orchestration/history/indexes/lease-generation/<task-id>.json
```

`retirement.json` bind tối thiểu:

- project ID, binding hash, Genesis revision/source hash;
- record kind, ID, original canonical target, document SHA-256 và
  `content_sha256`;
- admission count, latest certificate ID/path/hash và ordered lineage digest;
- eligibility disposition cùng durable closure/supersession proof khi cần;
- transaction ID, plan ID, retired-at, privacy floor và self `content_sha256`.

Bundle giữ exact record bytes và exact certificate bytes. Certificate vẫn mang
`target` và canonical admission path cũ; history verifier đối chiếu các giá trị đó
với `retirement.json`, không giả vờ physical history path là canonical path.

Một record ID không được đồng thời là usable LIVE và HISTORY sau terminal recovery.
Nếu cả hai xuất hiện trong crash window, ordinary lookup fail closed và chỉ
retirement recovery được converge. Nếu HISTORY đã tồn tại, việc tái chèn record và
certificate vào LIVE không được tái-authorize record đó.

## LIVE inventory và exact lookup

Live count là số canonical record file của một kind, gồm legacy singular target và
plural directory, không đếm admissions, history hay runtime journal.

Ordinary operation có record identity phải dùng exact bounded lookup:

1. derive tối đa hai candidate target: legacy singular và plural path theo ID;
2. reject duplicate/conflicting target;
3. load và validate exact record;
4. validate exact admission lineage và project authority;
5. reject nếu cùng ID có verified history tombstone;
6. tiếp tục domain transition dưới orchestration lock.

Exact lookup không scan unrelated records. Unrelated corrupt record không được
silently authorize state, nhưng cũng không làm exact legal terminal operation trên
record khác mất khả năng đóng an toàn.

Global inventory scan chỉ dùng cho doctor, distinct-create capacity preflight,
retirement planning, migration và legacy repair. Scan bound ở 257 live record cho
compatibility v1; `>257`, duplicate ID, cross-project, tamper hoặc ambiguous target
fail closed.

## Distinct-create preflight

Distinct create gồm lease issue/reclaim, attempt create/retry, validation
construction, new graph target và operation làm live file count tăng. Same-ID exact
no-op không phải distinct create. Canonical graph replacement trên cùng target không
tăng live count nhưng phải preserve graph cũ bằng composite supersession transaction.

Preflight chạy dưới orchestration lock, sau safe-path/project authority guards và
trước transaction directory, backup, target hoặc certificate write:

| Live count | Distinct create | Existing exact operation | Retirement |
| --- | --- | --- | --- |
| `0..255` | Cho phép nếu domain guards đạt | Cho phép | Cho phép khi eligible |
| `256` | Reject trước write | Progress/terminal/completion vẫn cho phép | Escape bắt buộc |
| valid legacy `257` | Reject; recoverable | Exact safe operation vẫn cho phép | Giảm về `<=256` |
| conflict / `>257` | Fail closed | Chỉ operation độc lập conflict nếu chứng minh riêng | Explicit repair |

Capacity rejection trả deterministic disposition:

- reason `LIVE_CAPACITY_EXHAUSTED`;
- `kind`, `live_count`, `live_limit`;
- tối đa 32 candidate ID eligible, sort ổn định theo disposition rồi ID;
- `maintenance_action = "retire-terminal-history"`;
- next action hữu hạn; nếu chưa có candidate thì nêu closure/handoff hoặc
  terminalization còn thiếu.

Candidate list chỉ là advisory planning output. Apply retirement revalidate exact
eligibility dưới lock; list không phải write authority.

## Per-kind semantic contract

### Graph

LIVE là canonical graph dùng cho provenance/readiness projection và admitted graph
snapshot còn được caller giữ explicit live. HISTORY là stale/superseded graph,
admissions và supersession proof; history graph không derive ready set hay task truth.

Eligibility:

- plural graph chỉ retire khi có admitted newer graph cùng project với generation cao
  hơn và authority không ambiguous;
- không auto-retire only-current graph;
- multiple-current hoặc equal-generation conflict fail closed;
- confirmed changed `graph.json` replacement composite-history graph cũ trước khi
  publish graph mới. Đây là preservation của explicit replacement, không phải
  age/count auto-archive.

### Lease

LIVE gồm active lease và terminal lease chưa retire. Active-overlap, exact active
lookup, expire/revoke/reclaim giữ semantics hiện hành. HISTORY giữ terminal generation
audit cho `expired` hoặc `revoked`, gồm generation, holder, task binding, timestamps và
admission lineage.

Eligibility:

- chỉ `expired` hoặc `revoked`;
- không có LIVE dependent attempt/validation cùng lease ID/generation;
- durable generation-head update là một phần transaction;
- `active` luôn reject;
- schema value `released` chưa có public transition/currentness semantics nên không
  được emit hoặc tự coi là eligible trong R2.2.

Next generation lấy max giữa exact LIVE leases và verified per-task history head.
Head bind immutable retirement receipt mới nhất và previous head hash; head không biến
archived lease thành current authority. Missing/corrupt head khi history tồn tại fail
closed với explicit rebuild/repair, không scan history vô hạn trong ordinary issue.

### Attempt

LIVE gồm pending/running/blocked và terminal attempt còn cần retry,
completion/handoff. HISTORY giữ exact failed/cancelled/succeeded record, evidence refs,
retry relation, admissions và durable closure proof.

Eligibility:

- `failed`/`cancelled`: sau khi successor relation hoặc durable handoff proof tồn tại;
- `succeeded`: sau durable completion/handoff proof và không còn LIVE validation phụ
  thuộc;
- non-terminal attempt không retire.

Archived failed/cancelled predecessor hỗ trợ explicit retry qua exact verified history
lookup. Authority successor vẫn đến từ current active lease + current Context
transaction; archived predecessor không self-authorize execution. Archived succeeded
attempt không dùng như current completion proof.

### Validation

LIVE là immutable validation còn cần cho completion, conflict hoặc escalation; exact
duplicate vẫn là guarded no-op. HISTORY giữ exact validation, evidence/conflict set,
producer-validator relation, admissions và durable completion/handoff/superseding
resolution proof.

Eligibility:

- `pass`: sau durable completion/handoff và không còn current completion dùng nó;
- `fail`/`escalate`: sau durable handoff hoặc superseding resolution;
- archived validation chỉ là audit evidence, không re-authorize completion.

Validation retire trước attempt khi cả hai đóng sau cùng handoff; attempt retirement
sau đó bind exact validation-history receipt. Không cần atomic multi-record database
transaction.

## Durable closure proof

Caller string hoặc chat claim không đủ. Closure/supersession proof phải là exact
repository/application-owned artifact có path, SHA-256 và semantic validator, ví dụ:

- Context Memory handoff receipt đã qua canonical handoff validation;
- completion/handoff artifact được machine contract hiện hành validate;
- admitted newer graph hoặc immutable superseding resolution.

Retirement plan bind proof hash và apply revalidates. Proof mất, stale, cross-project
hoặc không bind record/task thì `RETIREMENT_PROOF_REQUIRED` hay guard cụ thể fail trước
history/live write.

## Retirement transaction và crash convergence

V1 dùng explicit plan/apply với confirmation, project authority, HEAD/state, exact
record/admission hashes và stale guards. Candidate safe order:

1. lock + exact live/admission/eligibility revalidation;
2. stage exact record, full admission lineage và retirement receipt dưới runtime;
3. fsync và verify staged bundle;
4. atomically publish immutable history bundle;
5. update verified generation head nếu là lease;
6. remove exact live record và canonical admission directory;
7. write terminal runtime diagnostic receipt.

Copy tối đa 4097 certificate file là bounded explicit maintenance cost; ordinary
operations không trả chi phí này. Không dùng hard-link làm portability authority.

Crash states:

- trước publish: LIVE pair còn nguyên; stage có thể discard/retry;
- history published + LIVE còn nguyên: recovery revalidate equality rồi finish
  removal; ordinary operation fail closed cho duplicate live/history;
- history published + live record removed nhưng admissions còn: recovery remove exact
  matching admissions;
- history complete + LIVE absent: finalized dù runtime tree đã mất;
- mismatch/corruption ở bất kỳ window nào: `RETIREMENT_RECOVERY_CONFLICT`, không xóa.

Recovery không append admission certificate. Runtime deletion không xóa history,
retirement receipt, generation head hoặc audit authority. Corrupt history bundle chỉ
poison exact ID hay dependent head; unrelated LIVE lookup vẫn operable.

## Legacy 256/257 contract

Exact 256 valid không cần byte migration. Existing exact operations,
terminalization, completion và retirement tiếp tục; distinct #257 bị chặn trước write.

R2.1 có thể tạo valid 257. Maintenance inventory validate từng record/admission:

- all valid, unique, same authority: `LEGACY_OVER_CAPACITY_RECOVERABLE`;
- block distinct create, allow exact safe operation và explicit retirement;
- sau retirement về `<=256`, state trở lại normal;
- tamper, duplicate, cross-project hay target ambiguity:
  `LEGACY_INVENTORY_CONFLICT` và fail closed.

Không silently delete, bless hoặc migrate invalid 257. V1 không hứa repair cho `>257`
vì source R2.1 không thể tạo trạng thái đó qua supported path.

## Reason-code floor

- `LIVE_CAPACITY_EXHAUSTED`
- `LIVE_INVENTORY_CONFLICT`
- `LEGACY_OVER_CAPACITY_RECOVERABLE`
- `LEGACY_INVENTORY_CONFLICT`
- `ORCHESTRATION_RECORD_RETIRED`
- `RETIREMENT_NOT_ELIGIBLE`
- `RETIREMENT_PROOF_REQUIRED`
- `RETIREMENT_HISTORY_CONFLICT`
- `RETIREMENT_RECOVERY_CONFLICT`
- `HISTORY_BUNDLE_INVALID`
- `HISTORY_NOT_CURRENT_AUTHORITY`

Existing authority, admission, path, stale, confirmation và transaction reason codes
giữ precedence. Capacity/retirement không che integrity hoặc authority failure.

## Finite implementation decomposition

### B1 — contract/schema primitives

Canonical constants, history/retirement schemas, validator and focused parity tests.
Envelope: tối đa 600 positive source/test lines, năm path kể cả manifest, 20 case.
Không có retirement write.

### B2 — exact lookup và live preflight

Exact two-target lookup, bounded maintenance inventory, distinct-create preflight và
actionable candidates under lock. Envelope: tối đa 700 lines, năm path, 24 case. Nếu
lookup và preflight vượt envelope, split B2a/B2b cùng contract.

### B3 — retirement plan/apply/recovery

Application-owned bundle transaction, crash convergence và localized corruption.
Envelope: tối đa 900 lines, sáu path, 24 case; split plan/apply và recovery nếu Capacity
Gate yêu cầu, không đổi byte-order invariant.

### B4a — lease history/generation

Terminal-only eligibility, dependent guard, generation head, issue/reclaim parity.
Envelope: tối đa 700 lines, sáu path, 20 case.

### B4b — attempt/validation/completion

Durable proof validator, sequential validation/attempt retirement, exact archived
predecessor retry và completion non-reauthorization. Envelope: tối đa 900 lines, bảy
path, 24 case; split theo attempt và validation/completion owner được phép.

### B4c — graph và legacy repair

Composite canonical supersession, stale graph retirement, 256/257 classification và
repair. Envelope: tối đa 800 lines, sáu path, 24 case.

### B5 — adapters/recovery/release parity

Direct, CLI, MCP, confirmed apply, recover-orphans, fresh service và canonical
package/update/rollback proof. `released` chỉ narrow/document unsupported, không invent
transition. Envelope: owner-aligned shards; mỗi shard tối đa 500 lines, 20 case và
manifest riêng nếu release-owned content đổi.

Mỗi node: exact claim → Capacity Gate → pre-fix proof → focused test → applicable
aggregate → Final Review → content/manifest commit → durable handoff → Context refresh.
Hosted dispatch giữ zero.

## Adversarial challenge disposition

- **Mission drift:** Không thêm UI, service, public archive API hay retention product.
- **Circular success:** History không tự chứng minh eligibility; apply bind admitted
  record, authority và durable closure/supersession proof độc lập.
- **Outcome đo được:** 255→256 pass; #257 reject trước write; exact op tại 256/valid
  legacy 257 pass; retirement frees slot; corrupted/fabricated history fails locally.
- **Scope quá rộng:** Một filesystem bundle + một lease generation head, không generic
  storage engine hay background compactor.
- **Invariant enforceability:** History tombstone + removal canonical admissions ngăn
  archived state tái-authorize; exact lookup không scan unrelated corruption.
- **Product truth:** Đây là technical remediation trong confirmed Core scope, không
  tạo feature/market commitment hay thay Genesis maturity truth.
- **Black swan:** 4097-file retirement là explicit bounded maintenance cost. Nếu test
  chứng minh không khả thi trong Capacity Gate, STOP_AND_REPORT thay vì hard-link,
  silent deletion hoặc unbounded database.

Kết luận challenge: không có NEW_ROOT; design giữ accepted Root B và cần triển khai
tuần tự B1→B5 trước V1/R1.
