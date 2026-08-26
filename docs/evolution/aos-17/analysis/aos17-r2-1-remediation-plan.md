# AOS17-R2.1 — Kế hoạch durable admission và atomic Context currentness

Trạng thái: **AUTHORIZED — G0 GOVERNANCE ACTIVATION**

Authority packet:
`TL-AOS17-R2.1-FULL-GOAL-POST-DELIBERATION-2026-08-25`, SHA-256
`22b7f36f932444cfefb02a5ffb8b6fe9d560287dca5c029196fc40cb9b60439b`.
Exact start HEAD: `1ead543af881cbd321659eba092fa88505847bd1`.

Tài liệu này là execution authority hữu hạn cho R2.1. Nó không thay thế confirmed
Genesis, roadmap phase order, phase charter, canonical Context task ledger, test
evidence hoặc cumulative review.

## Kết luận activation

AOS-17 giữ trạng thái:

`REMEDIATION_REQUIRED — POST-R2 DURABLE ADMISSION / ATOMIC CONTEXT-CURRENTNESS`.

R2 vẫn là historical remediation evidence. ROOT-C về current-state projection giữ
`CLOSED` trừ khi fresh evidence chứng minh regression. AOS-18 vẫn unopened.

Start gate tại exact start HEAD xác minh Lifecycle `BOUND`, confirmed Genesis revision
`2`, Context Memory `FRESH`, clean `main`, Core `516/516`, không có live hoặc legacy
application orchestration state trong source workspace và không có authority mới hơn
packet. Root cardinality giữ `40 → 40`.

## Hai blocker được chấp nhận

### B1 — Durable canonical admission membership

Canonical orchestration record nằm trong `.agents/project/orchestration/**`, nhưng
exact admission hiện cần matching receipt tạm thời dưới
`.agents/_runtime/orchestration/**`. Xóa runtime receipt làm record nguyên vẹn không
còn admitted và không có deterministic durable rehydration path. Runtime receipt
không phải constitutional hay privilege authority; nó là service-issued membership
witness đang nằm sai durability tier.

Crash subcase hiện hành cho phép application record bytes visible trước khi membership
receipt durable. Failure sau record replacement nhưng trước receipt durability chưa
được current rollback branch bao phủ. R2.1 phải làm canonical record và durable
membership hội tụ về một trạng thái recoverable, không mơ hồ.

Independent reproduction trên fresh copy đã xác nhận: khi chỉ bỏ runtime transaction
receipt, semantic admission trả `LEASE_NOT_ADMITTED` cho application record còn nguyên.

### B2 — Temporal Context currentness at canonical visibility

Canonical task authority được revalidate trước orchestration transaction lock, trong
khi Context và orchestration dùng hai lock khác nhau. Context continue/handoff có thể
làm snapshot stale trước khi một progress mutation trở thành canonical; downstream
rejection không đảo ngược mutation đã admitted.

Invariant bắt buộc:

> Với mọi progress-bearing canonical mutation, exact Context/task authority snapshot
> cấp quyền cho mutation phải vẫn current tại linearization point nơi mutation trở
> thành canonically visible.

Đây là bounded same-repository correctness rule, không phải distributed consensus.
Canonical validation `pass` và confirmed state apply/re-admission thuộc race class cần
đánh giá. Cleanup chỉ được chạy khi monotonically giảm authority/progress và exact
admitted lineage cùng safety guard vẫn hợp lệ.

Independent reproduction giữ Context lock trong khi thread orchestration chờ, rồi
continue task trước commit: stale lease vẫn được commit; revalidation sau commit mới
trả `SERVICE_AUTHORITY_STALE`.

## Dependent findings

- Runtime receipt loss/corruption hiện có blast radius lên membership.
- Package/update mới chứng minh byte/application preservation mạnh hơn semantic
  admission continuity.
- Current tests chưa phủ runtime-loss rehydration hoặc Context-to-admission race.
- Recovery semantic timing phải được review trong tích hợp B1/B2; chỉ nâng thành root
  mới nếu fresh evidence độc lập falsify current model.

## Boundary và non-goals

R2.1 không mở crypto/PKI, malicious direct-filesystem writer defense, Git-byte
attestation, distributed/generic transaction framework, remote scheduler, host adapter,
hosted/field proof, global retry-chain depth, AOS-18+, installer, UI, NotebookLM,
publication hoặc vendor work. Không dispatch hosted run. Không suy package baseline
thành verified release hay phase acceptance.

## Finite graph và serial order

Logical graph:

```text
G0

D1 → D2 ─┐
         ├→ I1 → V1 → R1 → H1
T1 → T2 ─┘
```

Do one-active-task invariant, execution theo thứ tự:
`G0 → D1 → D2 → T1 → T2 → I1 → V1 → R1 → H1`.

| Node | Exact concern | Dependency | Acceptance chính | Trạng thái |
| --- | --- | --- | --- | --- |
| G0 | Kích hoạt governance, claim và align current authority | start gate | B1/B2, graph, boundary và Context current-phase durable | Active |
| D1 | Durable service-issued admission membership contract | G0 handoff | Exact membership; forged/cross-project/tampered/replay state fail closed | Blocked |
| D2 | Crash-consistent record + membership commit/recovery | D1 handoff | Mọi declared crash point hội tụ deterministic; runtime loss không xóa membership | Blocked |
| T1 | Context snapshot và commit-time currentness | D2 handoff | Progress chỉ visible khi exact task authority còn current tại linearization point | Blocked |
| T2 | Progress-vs-cleanup authority matrix | T1 handoff | Stale state không tiến triển nhưng safe authority-reducing cleanup còn thực hiện được | Blocked |
| I1 | Semantic portability/update preservation | D2 + T2 handoff | Application-only preservation giữ admission semantics; forged state vẫn reject | Blocked |
| V1 | Fresh adversarial và aggregate verification | I1 handoff | 25-case R2.1 matrix cùng relevant R1/R2/full regression pass từ registry | Blocked |
| R1 | Cumulative review toàn normative AOS17 history | V1 handoff | Current reviewer verdict; mọi material finding có owner hoặc stop | Blocked |
| H1 | Terminal handoff và status alignment | R1 accepted handoff | Clean tree, task count 0, doctors đạt, zero hosted dispatch | Blocked |

Capacity inventory sau D1 xác nhận D2 phải `STOP_AND_SPLIT` theo hai checkpoint cơ
học `D2a → D2b`; semantic concern, dependency ra T1 và exit gate của D2 không đổi.
Exact scope, crash matrix và capacity envelope nằm tại
[`aos17-r2-1-d2-crash-protocol-subplan.md`](aos17-r2-1-d2-crash-protocol-subplan.md).
D2 chỉ hoàn tất sau accepted handoff của cả D2a và D2b.

Mỗi node phải làm fresh inventory, claim đúng một task, khai exact writable scope,
Capacity Gate, smallest implementation, focused và broader checks, Final Review,
content commit, durable handoff, Context refresh và clean successor. Mechanical
Capacity split được phép trong cùng accepted concern; semantic expansion phải
`STOP_AND_REPORT`.

## Design guardrails

- Schema-valid record bytes cộng current Context không tự tạo membership.
- Durable service-issued certificate hoặc equivalent membership fact được phép trong
  existing orchestration ownership domain; không tạo generic database/domain mới.
- Membership-at-admission và current authority-for-new-progress là hai fact khác nhau.
- Mutable index chỉ có thể là reconstructible projection/cache; runtime chỉ giữ
  temporary plan, lock, journal, backup hoặc diagnostic role.
- Preferred temporal proof là fixed `Context → Orchestration` lock order với immutable
  authority snapshot; fresh call-graph evidence có thể chọn equivalent bounded design.
- Không dùng token-only compare nếu Context còn có thể mutate trước visibility; không
  dựa vào post-write rollback để hợp thức hóa stale visibility window.
- Không weaken forged-state rejection, graph provenance, ready-set canonical/simulation
  split, exact conflict, completion eligibility, retry, transaction, recovery hoặc
  claim ceiling.

## G0 Capacity và verification envelope

Exact writable scope:

1. `docs/evolution/aos-17/analysis/aos17-r2-1-remediation-plan.md`
2. `docs/evolution/aos-17/phase-charter.md`
3. `docs/roadmap.md`
4. `docs/context/current-status.md`

Primitive capacity: `paths=4`, `source/test=0`, `focused cases=0`,
`command ceiling=120s`, `concurrency=1`; verdict `ADMITTED`. Growth ceiling là `320`
positive documentation lines. Admission SHA-256:
`1fccd24338ea6d13ba271f084b3e4afd5b13af4c467a1b394e78e6d69a2c3000`.

G0 acceptance yêu cầu documentation authority nhất quán, no phase-order drift,
no completion/release/AOS18 claim, Context update qua canonical transaction và clean
handoff. D1 chỉ được claim sau accepted G0 handoff.

## Deliberation provenance và reviewer relation

Red, Blue, Codex và Team Lead input đều đã được xem trước khi Team Lead freeze packet.
Codex đã độc lập tái hiện B1/B2 và được quyền phản biện packet bằng fresh repository
evidence. Provenance này là role-based/correlated review; không tự claim independent
validator separation.

## Stop conditions

Stop khi evidence phủ định B1/B2, cần ownership domain/database mới, generic/distributed
transaction, crypto/PKI, malicious-writer defense, weakening safety/release/test gate,
phát hiện material defect ngoài authority hoặc cần external/irreversible owner action.
Capacity overflow chỉ `STOP_AND_SPLIT` theo mechanical child task, không mở semantic.

Maximum terminal status Codex được ghi là
`R2.1 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.1 AUDIT`.
