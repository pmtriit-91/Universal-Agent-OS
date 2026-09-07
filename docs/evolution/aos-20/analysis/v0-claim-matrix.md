# AOS20 V0 — Matched verification và claim ceiling

Owner Codex; critic relation **correlated**. Evidence tại
[V0 verification](../evidence/v0-verification.json),
[current counterexamples](../evidence/remediated-counterexamples.json) và
[actual client effects](../evidence/client-effects.json). Baseline O0:
`89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`. Đây là evidence candidate,
không Team Lead acceptance hay verified release.

## Claims và proof

| Claim | Evidence đã đạt | Giới hạn |
| --- | --- | --- |
| LOCAL-VERIFIED | 197 predicates trong 17 driver, 6 baseline observations, CLI effect6 | Bounded local repository/fixtures; không absolute bug-free |
| SURFACE-CONSISTENCY-VERIFIED | HTTP18, owner surfaces14, journey12, CLI parser effect6 | Chỉ declared Owner operations; legacy commands giữ own contracts |
| SECURITY-BOUNDARY-VERIFIED | security14; cross-root/domain/version/effect guards; projection11/observation9 | Local contract evidence; không pentest hay hostile-host isolation |
| ACTUAL-CLIENT-VERIFIED | Browser initial9 + corrected effect7; J3 exact file hash/receipt, J4 exact before-image rollback | Chrome localhost, isolated fixture; historical initial9 có limitation riêng |
| ACTUAL-USER-USABILITY | NOT CLAIMED | Owner → AOS21 comprehension/fresh-session gate |
| HOSTED / CROSS-PLATFORM | NOT CLAIMED | Owner → AOS21 evidence/maturity gate |
| VERIFIED RELEASE / PUBLICATION | NOT CLAIMED | Owner → release-policy transaction sau matching proof |
| Joint coherence / actual liveness | UNKNOWN nếu không witness | Không thêm store/daemon để tạo claim |

## Frozen requirements → oracle

| Requirement/counterexample | Oracle |
| --- | --- |
| Individually fresh nhưng mixed/composite invalid | projection11 không suy COHERENT; observation race => MIXED |
| Stale view trước mutation | settings target drift reject, current service checks dưới lock; read mutation_authority=false |
| Cross-project / cross-domain / ambiguous ID | cloned-root rejection, HTTP constructor rejection, explicit legacy apply refusal |
| Plan/version/effect đổi sau review | settings16 tuple substitutions; recovery10 valid journal/target/outcome swaps, zero effect |
| Duplicate / lost response | one receipt/effect; lookup bound historical receipt hoặc OUTCOME_UNKNOWN_DO_NOT_REPLAY |
| Recovery interrupted state | recovery10 + regression16; HTTP rollback và browser exact before-image oracle |
| Historical explanation vs current simulation | receipt temporality và current observation riêng; no replay-as-causality |
| Durable state vs actual process | projection status_basis=DURABLE_LAST_KNOWN, process_liveness=UNKNOWN; browser visible |
| Sensitive diagnostics / insufficient review | allowlist strips free text/raw queues; unsafe/missing/oversize source refuses; unsupported effects không có review |
| Unsupported / degraded | explicit MCP mutation/history limits; invalid fixture source => browser UNKNOWN/INCOMPLETE |
| Settings actual consumer | assembly budget and capability selection oracle; unsupported fields/hard safety reject |
| Adapter semantic divergence | shared services + HTTP18/surface14/journey12/CLI effect6; same real effect/receipt |
| J1 Orient | phase/task/source/next action visible, absent authority UNKNOWN; bounded source validator |
| J2 action/block | owner explain entrypoints share gates/provenance; dirty Git blocked; current vs historical labels |
| J3 Adjust | two UI budgets, CLI reviewed allowlist; exact tuple, explicit confirmation, file hash/receipt |
| J4 Recover | subject/target/hash/outcome review; actual browser rollback and no duplicate mutation |

## Supported operation matrix

| Operation | UI | CLI | MCP |
| --- | --- | --- | --- |
| Orient | `/api/owner/orient` + structured panel | `owner orient` | `context_memory_load` hot |
| Explain current gate | `/api/owner/explain` | `owner explain TOPIC` | `owner_explain` |
| Settings observation | bounded panel | `settings show` | `effective_settings` |
| Settings review/apply/result | exact review + confirmation + historical lookup | `settings review`, `apply-review`, `result` | UNSUPPORTED_READ_ONLY_ADAPTER |
| Context recovery review/apply | exact journal review + confirmation | `memory review-recovery`, `apply-recovery` | UNSUPPORTED_READ_ONLY_ADAPTER |

CLI effect6 dùng actual CLI main/argparse với owning service inject vào isolated Git
fixtures. Đây là adapter-seam proof được disclose, không ambient-root portability proof.
MCP vẫn có existing governed orchestration/reasoning tools; “read-only” chỉ nói Owner
J3/J4, không claim toàn MCP server không có mutation.

## Package, regression và inherited boundaries

Package1 kiểm manifest-only deterministic package và không ship application/runtime scopes.
Update2 kiểm apply/explicit rollback/injected-failure rollback, preserve application history,
admissions/retirement. Package1: 1,842s; update2: 54,808s; mỗi command có watchdog120s,
heartbeat10s, process-group kill khi timeout, zero retry. Các driver khác đều dưới120s.

Context recovery16, transaction10, orchestration adapter20 và reasoning MCP16 là regression
floor vì source/facade imports bị thay. Không replay W-real/C1–C4/router suites không bị
invalidated. Core/routing/resolver, AOS18/AOS19 dossiers, orchestration implementation và
governed-learning bytes khớp baseline. Recovery algorithm giữ AOS19; chỉ thêm review guard.
Manifest working baseline627; không claim release. Không new analytical/telemetry store.

Final Review V0 evidence: PASS. Baseline F01–F06 không còn observed gap; không xem source
probe này là proof toàn phase. Historical failures, checkpoint corrections và browser
limitations được giữ. Cumulative review, terminal status alignment/handoff và push còn
phải hoàn tất trước terminal goal claim.
