# AOS15-W2 — Critical set và durable reference envelope

Trạng thái: **DESIGNED — PASS_AFTER_REMEDIATION**

Base commit: `b459fb93b14b73fe4102976c32a137ab483194fb`

Dependency:
[`durable-context-contract-inventory.md`](durable-context-contract-inventory.md).

Final review:
[`w2-final-review.md`](w2-final-review.md) và
[`w2-final-review-addendum.md`](w2-final-review-addendum.md).

## Quyết định

AOS-15 dùng một **application-owned continuity catalog** để khai báo critical set và
durable reference envelope. Catalog chỉ giữ identity, type, path, hash, revision,
dependency, supersession, requirement, lifecycle, load và retention metadata. Nó
không chứa payload hoặc bản sao semantic của Genesis, roadmap, phase, task, decision,
verification hay handoff.

Core sở hữu:

- schema của continuity catalog và envelope;
- record type registry tại `.agents/memory/continuity-record-types.json`;
- recovery profile tại `.agents/memory/continuity-recovery-profiles.json`;
- validator/lifecycle/migration engine;
- application template `.agents/project-template/context/continuity.json` ở trạng
  thái `unbound-consumer`, không có project fact.

Application sở hữu:

- `.agents/project/context/continuity.json`;
- source record thật và archive/receipt liên quan;
- projection `.agents/project/context/continuity-projection.json` được sinh phục vụ
  boot;
- optional project extension registry
  `.agents/project/context/continuity-record-types.json`.

Initializer chỉ được materialize application catalog từ Binding đã verified; không
copy byte từ template. Optional extension chỉ được khai báo type có namespace
`project.<project_id>.*`; nó không được override Core type, authority provider,
recovery-profile role hoặc nới `payload_in_catalog=false` /
`raw_conversation_allowed=false`.

Không tăng `context-manifest.schema.json`, Context Memory store hoặc Genesis schema
chỉ để thêm catalog. W3 có thể index `continuity.json` như một source độc lập sau khi
validator và migration gate tồn tại; source payload hiện tại vẫn giữ nguyên byte.

## Constitution First

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Owner/maintainer cần phục hồi project đúng sau nhiều phiên, máy và schema generation |
| Mission outcome | Chứng minh critical work còn đầy đủ mà không cần chat hoặc memory database cạnh tranh |
| Observable success | Required reference đủ và hợp lệ; missing/stale/corrupt/wrong-project fail closed; state-aware absence được disclosure |
| Mission drift | Catalog phình thành payload store, event journal hoặc authority mới |
| Harm nếu bỏ | Doctor có thể báo `FRESH` dù critical phase/handoff/reference đã mất |
| Capability hiện có | Binding, Context Memory và Genesis validator được reuse; chưa có completeness graph |

Kết luận: **PROCEED** cho contract overlay nhỏ; không rewrite authority hiện có.

## Ba lớp không được trộn

```text
Recovery profile (Core)
  -> role/type nào phải được khai báo

Continuity catalog (Application)
  -> role đó trỏ tới exact source nào

Type-specific authority provider
  -> source có usable như authority hay không
```

Completeness của catalog không tự cấp authority. Một reference tới
`project/genesis.json` chỉ usable khi Genesis doctor trả `confirmed` và projection
khớp. Reference tới roadmap chỉ chứng minh byte/path/revision đúng; roadmap policy
mới quyết định nó có phải phase-order authority hay không.

## Hai trục lifecycle

### Topology completeness

- `complete`: mọi `required` reference tồn tại và graph hợp lệ; mọi `state-aware`
  slot có declaration hợp lệ.
- `incomplete`: thiếu required reference hoặc cardinality không đạt.
- `corrupt`: catalog/schema/hash/graph không thể validation.
- `contaminated`: project/binding/path/symlink thuộc project khác.
- `unsupported`: record type hoặc schema generation chưa có converter/validator.

### Authority readiness

Mỗi reference được type-specific provider derive:

- `available`;
- `missing`;
- `stale`;
- `conflicting`;
- `invalid`;
- `unavailable`.

Boot chỉ load value từ reference `available`. Topology `complete` không đổi
`missing` thành truth. Hai trục được báo riêng để canonical workspace có thể khai báo
Genesis `state-aware` và vẫn giữ `GENESIS_MISSING` mà không làm hỏng Core/Adapter.

## Proposed application catalog

Đường dẫn: `.agents/project/context/continuity.json`.

```json
{
  "schema_version": 1,
  "project_id": "example-project",
  "catalog_id": "continuity-example-project",
  "catalog_revision": 1,
  "record_type_registry": {
    "registry_id": "universal-continuity-record-types",
    "registry_version": 1,
    "registry_sha256": "<sha256>"
  },
  "recovery_profile": {
    "profile_id": "universal-project-continuity",
    "profile_version": 1,
    "profile_sha256": "<sha256>"
  },
  "references": [],
  "created_at": "2026-07-23T00:00:00Z",
  "updated_at": "2026-07-23T00:00:00Z"
}
```

Catalog bind exact ID, version **và SHA-256** của registry/profile đã dùng. Cùng
ID/version nhưng byte khác là drift và phải fail closed. Catalog không có mutable
`state` flag và không tự chứa content hash của chính nó. State được derive;
transaction plan/receipt và export manifest chịu trách nhiệm bind catalog bytes.
Nếu optional application registry tồn tại, catalog phải thêm
`project_record_type_registry` chứa portable path, ID, version và SHA-256; không được
resolve extension chỉ từ filesystem discovery.

## Durable reference envelope

Mỗi item trong `references` có exact field:

| Field | Contract |
| --- | --- |
| `reference_id` | Stable ID duy nhất trong project |
| `record_type` | ID phải có trong Core type registry |
| `profile_role` | Exact role ID do recovery profile khai báo; không suy ra bằng cách parse prose hoặc filename |
| `record_id` | Identity theo type-specific provider; không suy ra từ filename |
| `record_revision` | Integer/string/null theo registry; không dùng Git HEAD làm identity |
| `requirement` | `required`, `state-aware` hoặc `advisory` |
| `lifecycle` | `active`, `superseded` hoặc `archived`; chỉ là record state, không cấp authority |
| `load_policy` | `boot`, `just-in-time` hoặc `explicit-only` |
| `authority_provider` | Phải bằng provider trong registry; catalog không được tự chọn authority mạnh hơn |
| `source` | Portable relative path, SHA-256 hoặc explicit null cho allowed state-aware absence, Git commit, schema ID và schema version |
| `dependencies` | Typed edge tới reference khác |
| `supersedes` | Reference cùng record type bị thay thế; graph không cycle |
| `retention_class` | Giá trị phải được registry cho phép |
| `privacy_class` | `public-metadata`, `project-internal` hoặc `sensitive-reference`; không chứa secret |
| `created_at`, `updated_at` | Date-time của envelope, không thay timestamp source |

`reference_id` và tuple `(record_type, record_id, record_revision)` phải unique trong
catalog. Recovery profile enforce cardinality theo `profile_role`; record cùng type
nhưng khác role, như active phase và historical phase, không được nhập nhằng.

`source.sha256=null` chỉ hợp lệ khi:

1. `requirement=state-aware`;
2. type registry cho phép missing state;
3. source path không tồn tại;
4. authority provider trả đúng derived `missing`;
5. envelope không chứa value hoặc fallback narrative.

Nếu source xuất hiện, catalog trở thành stale và phải refresh qua transaction trước
khi boot dùng nó.

`source.git_commit` là provenance/freshness anchor, không phải record identity. Nó chỉ
được null trong reviewed uncommitted plan. Apply yêu cầu một commit đã tồn tại chứa
đúng `source.sha256`; transaction hai bước được dùng khi source và catalog khởi tạo
cùng checkpoint. Với narrative document không có machine schema, registry có thể chọn
document-hash validator; khi đó `source.schema_id` và `source.schema_version` phải là
explicit null, không được giả lập schema.

### Dependency relation

Allowed edge ban đầu:

- `requires`;
- `generated-from`;
- `evidence-for`;
- `verified-by`;
- `hands-off`.

`requires` và `generated-from` phải acyclic. `supersedes` là field riêng, không phải
dependency relation: nó phải cùng `record_type`, không self-reference, không cycle và
chỉ có một successor mang `lifecycle=active`; provider phải cross-check lifecycle.
Advisory edge không được nâng requirement hoặc authority của target.

## Critical-set semantics

Critical set là subset explicit của `references`, không phải expression language.
Không cho catalog chứa code, regex selector hoặc arbitrary condition.

- `required`: source phải tồn tại, hash/schema/provider hợp lệ và dependency bắt buộc
  phải resolve; nếu không topology là `incomplete` hoặc `corrupt`.
- `state-aware`: declaration và provider phải hợp lệ; source có thể `missing` nhưng
  missing được disclosure và không có authority value.
- `advisory`: không block completeness, không vào boot mặc định và không thắng
  source có authority cao hơn.

Application transaction thêm hoặc bỏ exact reference khi active phase/task thay đổi.
Bỏ reference không xóa source. Record critical đã supersede chuyển retention state
theo registry và vẫn phục hồi được qua archive.

## Core record type registry

Proposed release-owned path:
`.agents/memory/continuity-record-types.json`.

Mỗi type khai báo:

- `record_type`;
- `canonical_owner`;
- `authority_provider`;
- supported `schema_id` và generation;
- identity/revision rule;
- allowed requirement, load policy, dependency relation và retention class;
- missing-state policy;
- validator/migration provider ID;
- `payload_in_catalog=false`;
- `raw_conversation_allowed=false`;
- extension namespace.

Registry v1 dự kiến hỗ trợ:

| Record type | Authority provider | Requirement mặc định | Load |
| --- | --- | --- | --- |
| `project-binding` | Binding doctor | required | boot |
| `agent-os-release` | Core manifest validator | required | boot |
| `project-genesis` | Genesis doctor | state-aware | boot reasons; value only when confirmed |
| `context-manifest` | Context Memory doctor | required | boot |
| `roadmap` | Git/document hash + governance policy | required | just-in-time |
| `current-status` | Git/document hash + governance policy | required | boot summary |
| `phase-charter` | Git/document hash + phase policy | required while phase active | just-in-time |
| `active-task-ledger` | Task ledger validator | required | boot |
| `handoff-receipt` | Handoff receipt validator | required when referenced by terminal/current transition | just-in-time |
| `verification-artifact` | Type-specific hash/schema validator | required only when a completion claim references it | explicit-only |
| `context-record` | Context Memory record validator | profile-selected | tier policy |

Decision/challenge receipt semantic thuộc AOS-16. W2 chỉ cho phase dossier document
được tham chiếu như governance evidence; không giả lập decision authority trước khi
AOS-16 có contract.

Optional application registry chỉ mở rộng type có namespace project-bound như
`project.<project_id>.*`. Merge validator phải reject collision theo
`record_type`, provider hoặc `profile_role`; Core registry/profile luôn thắng và
extension không được tự đưa role mới vào universal recovery profile.

## Recovery profile

Proposed release-owned path:
`.agents/memory/continuity-recovery-profiles.json`.

Profile `universal-project-continuity@1` yêu cầu role:

1. `project-binding`: exactly one Project Binding;
2. `agent-os-release`: exactly one Agent OS release manifest;
3. `project-genesis`: exactly one state-aware Genesis slot;
4. `context-manifest`: exactly one Context Memory manifest;
5. `roadmap`: exactly one roadmap;
6. `current-status`: exactly one current-status source;
7. `active-task-ledger`: exactly one active-task ledger;
8. `active-phase`: exactly one phase charter khi typed canonical state khai có active
   phase;
9. `current-handoff` / `completion-verification`: exact reference khi typed
   transition hoặc completion claim đang được sử dụng.

Rule 8–9 không dùng expression trong application catalog. Core profile resolver đọc
typed ID từ type-specific provider, cross-check `profile_role`, sinh exact expected
reference delta và đưa vào reviewed plan. Resolver không parse roadmap/current-status
prose để đoán phase hoặc claim. Khi canonical provider không xuất typed ID duy nhất,
resolver trả ambiguity và yêu cầu review; apply catalog delta không sửa source record.

## Authority và load boundary

```text
Continuity doctor
  -> validate Binding + exact registry/profile ID/version/hash + catalog schema
  -> validate exact reference set/cardinality
  -> validate path/hash/schema/project/dependency/supersession/lifecycle
  -> dispatch type-specific doctor
  -> report topology + per-reference readiness
  -> build bounded boot projection from available boot references only
```

Không fallback đọc raw file value khi provider trả stale/conflicting/invalid.
Không đưa full graph, archive hoặc evidence payload vào boot. Projection
`.agents/project/context/continuity-projection.json` phải bind project, catalog
revision/hash và exact registry/profile hash. Nó tối đa 64 KiB; overflow trả reason
code thay vì truncate.

## Compatibility matrix

| Input generation | Plan được phép | Điều cấm |
| --- | --- | --- |
| Pre-Context Memory | Tạo draft catalog từ Binding/repository evidence; report required refs missing | Không claim fresh recovery |
| Context Memory v1, pre-Genesis | Index existing v1 bytes; Genesis state-aware missing; tạo exact gap report | Không tạo Genesis hoặc owner truth |
| AOS-14 Context v1 + Genesis v1 | Tạo overlay catalog; không rewrite source | Không bump source schema chỉ để đồng bộ |
| AOS-15 catalog v1 current | No-op, refresh hash hoặc projection regeneration | Không đổi revision khi bytes semantic không đổi |
| Known older catalog generation | Registered migration plan + semantic receipt + backup | Không apply nếu converter/rollback thiếu |
| Unknown future generation | Preserve bytes, return `CONTINUITY_GENERATION_UNSUPPORTED` | Không drop unknown field hoặc downgrade |
| Corrupt/partial/wrong-project | Quarantine/report/recovery plan | Không overwrite source hoặc gọi `FRESH` |
| V8 arbitrary traces | Historical evidence import only khi explicit, redacted và typed | Không phục hồi trace writer/event journal |

Existing Context Memory và Genesis source giữ schema v1 trong W2. Catalog generation
v1 là overlay mới, không phải tuyên bố payload đã migrate.

## Migration receipt requirement cho W4

Receipt phải bind:

- project/binding/fingerprint;
- source và target generation;
- registry/profile ID, version và SHA-256;
- before/after catalog hash;
- exact source inventory hash;
- preserved unknown-field blob/hash hoặc explicit unsupported result;
- critical-set before/after;
- semantic completeness result;
- backup index và rollback verification;
- no payload deletion;
- no owner confirmation;
- raw conversation stored = false.

JSON parse success hoặc checksum mới không đủ chứng minh semantic preservation.

## Adversarial acceptance matrix

W3–W6 fixture phải biến các case sau thành executable:

| ID | Tình huống | Expected |
| --- | --- | --- |
| C01 | Duplicate `reference_id` | corrupt |
| C02 | Wrong `project_id`/binding | contaminated |
| C03 | Absolute, traversal, Windows/UNC hoặc symlink escape | contaminated/corrupt |
| C04 | Missing required source | incomplete |
| C05 | State-aware Genesis missing đúng provider | complete topology, authority unavailable |
| C06 | State-aware envelope tự chèn Genesis value | schema invalid |
| C07 | Source xuất hiện nhưng hash vẫn null | stale |
| C08 | Source hash/revision/schema drift | stale/unsupported |
| C09 | Unknown record type/provider mismatch | unsupported/corrupt |
| C10 | Unsupported future generation | preserve bytes, block migration/authority |
| C11 | Dangling required dependency | incomplete |
| C12 | `requires`/`generated-from` cycle | corrupt |
| C13 | Cross-type hoặc cyclic supersession | corrupt |
| C14 | Duplicate active successor | conflicting |
| C15 | Required reference bị archive/remove | incomplete; source không bị xóa |
| C16 | Handoff receipt thiếu/tampered/wrong task | incomplete/corrupt |
| C17 | Completion claim thiếu verification ref | incomplete |
| C18 | Catalog chứa payload, raw conversation, prompt hoặc secret | reject |
| C19 | Catalog/projection vượt budget | block với reason code |
| C20 | Migration drop unknown field/provenance | rollback/fail |
| C21 | Partial migration hoặc crash | recover/rollback byte-for-byte |
| C22 | Concurrent catalog plan sau HEAD/source drift | stale-plan reject |
| C23 | Restore bundle đúng hash nhưng sai project | contaminated |
| C24 | Context Memory stale nhưng confirmed Genesis valid | lifecycles độc lập; không trộn result |
| C25 | Catalog complete nhưng provider conflicting | topology complete, authority unavailable |
| C26 | Clean clone với full critical set | exact recovery không cần chat |
| C27 | Registry/profile giữ ID/version nhưng byte/hash đã drift | corrupt; block authority và migration |
| C28 | Application extension override Core type/provider/profile role | reject |
| C29 | Duplicate record identity hoặc sai cardinality theo `profile_role` | corrupt/incomplete |

Không được ghi specification-only case là pass. W3/W4/W6 phải báo riêng executable và
non-executable count.

## Architecture challenge

| Vector | Finding | Mức | Resolution |
| --- | --- | --- | --- |
| Product | Critical set có thể bị hiểu thành lưu mọi thứ | Blocker resolved | Explicit subset; raw chat/event journal ngoài scope |
| UX | Hai trục topology/readiness khó hiểu | Material risk | Owner summary: “đủ reference chưa” và “source nào usable”; reason/next action riêng |
| Architecture | Catalog có thể tự khai authority | Blocker resolved | Provider/type registry release-owned; catalog value không cấp authority |
| Architecture | Catalog overlay drift khỏi Context/Genesis | Material risk | Source hash + provider doctor; refresh qua transaction |
| Architecture | Proposed Core path có thể nằm ngoài release ownership | Blocker resolved | Đặt registry/profile trong release-owned `.agents/memory/**` |
| Architecture | Role/cardinality bị suy ra từ narrative hoặc filename | Blocker resolved | Explicit `profile_role`; typed provider ID; ambiguity fail closed |
| Architecture | Cùng registry/profile version nhưng byte khác | Blocker resolved | Catalog/projection/receipt bind exact SHA-256 |
| Scale | Handoff/archive graph tăng lớn | Material risk | JIT load, exact current critical subset, archive explicit-only |
| Operations | Resolver sinh sai expected reference delta | Blocker | Plan exact diff + profile fixture + no source mutation |
| Operations | Schema migration thành destructive rewrite | Blocker | Preserve bytes, backup, semantic receipt, rollback |
| Operations | Template bị copy thành application truth hoặc extension override Core | Blocker resolved | Initializer materialize từ verified Binding; namespace/collision gate |
| Cost | 29-case matrix tăng release time | Follow-up | Focused suites W3/W4; aggregate ở W6 |
| Compliance | Path/hash catalog vẫn có thể lộ identifier | Material risk | Project-internal default, secret scan, portable relative paths |
| Black swan | Complete topology bị hiểu nhầm là all authority ready | Blocker resolved | Separate states; boot only loads `available` |
| Black swan | Confirmed Genesis bị Context stale hạ quyền sai | Blocker resolved | Independent providers/lifecycles; aggregate report không merge authority |

Kết luận challenge: **ACCEPTED_WITH_GATES** cho implementation W3.

## Decision và non-goal

Chấp nhận:

- một continuity catalog application-owned;
- một Core type registry và recovery profile;
- shared envelope nhỏ, payload ở canonical source;
- explicit critical set;
- topology/readiness tách biệt;
- overlay adoption trước source-schema migration.

Không chấp nhận:

- universal journal;
- payload duplication;
- arbitrary condition language;
- catalog tự khai authority;
- implicit Genesis creation/confirmation;
- destructive compaction/migration;
- boot full graph;
- Decision Engine hoặc Task Graph automation sớm.

## Handoff sang W3

W3 được phép thiết kế/implement schema, registry, profile và read-only doctor cho
catalog v1 cùng các case C01–C19, C24–C25 và C27–C29 liên quan
lifecycle/graph/ownership. W3 chưa được implement write migration,
continuation/rebase, export/restore hoặc retention action; chúng thuộc W4/W5.
