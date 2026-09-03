# AOS17-R2.5 — Kế hoạch đóng canonical mutation-target grammar

Trạng thái: **AOS-17 R2.5 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.5 AUDIT**

Authority packet: `TL-AOS17-R2.5-FULL-GOAL-FINAL-2026-09-01`.

Exact start HEAD: `c7d34ed3de9262d32c568bded70e968dba29ee9e`.

Packet SHA-256:
`95a9d39394d1f070d1db49d2e6a1ac80cfec1e910ecacdd5b28e4daad822f1f2`.

Đây là parent coordination index, không phải implementation, acceptance hoặc phase
completion authority. Genesis, roadmap, current status, task ledger, source/runtime
evidence, cumulative review và handoff tiếp tục giữ authority riêng. Không push,
không dispatch hosted và không mở AOS-18 trong goal này.

## Start gate và evidence lock

Start gate đạt trên `main` sạch tại exact start HEAD: Lifecycle `BOUND`, Genesis
revision `2` confirmed, Context Memory `FRESH`, active task count `0`, current status
vẫn là `AOS-17 R2.4 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.4 AUDIT`
trước claim, AOS-18 unopened và packet R2.5 là Team Lead packet mới nhất trong audit
workspace. `.agents/project/orchestration` không tồn tại, nên không có actual current
application state cần migration, delete, relocate hoặc blessing.

Fresh source/runtime deliberation tại exact start HEAD giữ causal model:

| Finding | Evidence hiện hành | Disposition |
| --- | --- | --- |
| F04 | tolerant classifier cùng transaction/service admission chấp nhận nested/shadow state-shaped target; durable target/certificate nằm ngoài canonical inventory/currentness | `OPEN_CONFIRMED`, HIGH |
| F04-C1 | noncanonical certificate và canonical target cùng record ID dùng chung lineage directory, làm canonical apply fail closed | dependent HIGH consequence |
| F05 | nested direct child dưới `graphs/` làm exact-256 detector trả “not required” trong khi canonical apply capacity-blocked | `REOPENED_DEPENDENT`, HIGH |
| Fresh-service authority | noncanonical record không trở thành current/readiness/execution authority | fail-closed preserved |
| NEW_ROOT | không có evidence về root độc lập hoặc authority domain mới | false |

## Frozen outcome và invariants

R2.5 chỉ đóng mutation admission grammar và dependent exact-256 detector conflict:

1. tolerant classification tách khỏi exact mutation admission;
2. một shared parser/validator sở hữu canonical state mutation grammar;
3. transaction plan và apply-time revalidation reject noncanonical state-shaped
   target trước mọi runtime residue, target hoặc certificate write;
4. service/internal mutation/recovery dùng cùng contract hoặc chứng minh closed
   canonical construction;
5. recovery preserve unknown bytes và fail closed, không finalize/bless/migrate;
6. exact-256 detector phân biệt unexpected direct child bằng explicit conflict;
7. generic non-state nested transaction vẫn giữ compatibility hiện hành.

Exact grammar:

```text
graph.json                  graphs/<graph-id>.json
lease.json                  leases/<lease-id>.json
attempt.json                attempts/<attempt-id>.json
validation.json             validations/<validation-id>.json
```

Plural target có đúng hai components và filename stem bằng document record ID.
Nested plural, deep nested, shadow singular, singular-under-plural và extra depth đều
không phải canonical mutation target.

Không global-tighten `state_record_kind()`, không recursive inventory, không storage
rewrite, không certificate path/schema redesign, không automatic legacy handling và
không thay F02/Root-A semantics.

## Finite execution graph

Parent có chín executable node nên chỉ là index:

```text
S0 → C1 → T1 → S1 → B1 → V1 → V2 → C2 → H1
```

Subplan authority:

- [mutation boundary](aos17-r2-5-mutation-boundary-subplan.md): C1, T1, S1, B1;
- [verification và closeout](aos17-r2-5-verification-closeout-subplan.md): V1, V2,
  C2, H1.

Chỉ một canonical task active tại một thời điểm. Mỗi semantic node có fresh base,
caller-supplied Capacity envelope, primitive admission, TDD RED khi đổi behavior,
hard watchdog, Final Review, content checkpoint, durable handoff và Context refresh.
Mechanical split chỉ được dùng khi Capacity yêu cầu và không đổi semantic ownership.

## Global capacity và test discipline

- Một behavior concern/node; tối đa `500` positive non-generated source/test line,
  `12` non-generated path và `20` executable case/driver.
- Node chạm `.agents/_tools` replay `root_cardinality` từ cùng resolved base;
  `.agents/_manifest/base-release-manifest.json` là generated scope riêng.
- Hard timeout `120s`, heartbeat tối đa `15s`, kill toàn process tree, attempt một,
  automatic retry `0`; aggregate trên mười phút phải shard.
- Hosted dispatch `0`.
- S0 scope: ba plan/subplan, phase charter, roadmap và current status; source/test
  `0`, documentation growth budget `900`, runtime `120s`; independent checkpoint là
  full authority/capacity/contradiction review.

Forecast trong subplan không tự cấp write authority. Mỗi node phải freeze exact scope
trong canonical task claim và replay Capacity Gate trước source mutation.

## Challenge và rejected alternatives

- Mission fit: exact mutation authority và deterministic recovery bảo vệ continuity,
  project isolation, application-owned bytes và governed autonomy.
- Global strict classifier bị loại vì recovery/diagnostics và generic transaction
  compatibility cần tolerant interpretation.
- Service-only enforcement bị loại vì direct/manually constructed plan vẫn phải bị
  apply-time revalidation chặn.
- Certificate-only enforcement bị loại vì quá muộn và không bảo vệ planning/runtime
  residue boundary.
- Recursive scan, automatic cleanup/migration và certificate path redesign bị loại vì
  vượt authority, cost và preservation boundary.
- Black-swan focus: manually constructed plan, pre-fix recovery, same-ID lineage,
  unexpected direct child tại exact capacity và accidental generic-path regression.

## STOP conditions

`STOP_AND_REPORT` khi strict grammar cần global classifier change, recursive/unbounded
discovery, destructive legacy handling, certificate storage redesign, new authority
domain, F02/Root-A semantic change, AOS-18 authority hoặc independent `NEW_ROOT`.

Maximum H1 status:
`AOS-17 R2.5 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.5 AUDIT`.
