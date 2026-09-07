# AOS20 V0 — Cumulative Phase Review

Verdict: **PASS_AFTER_REMEDIATION**, 2026-09-07. Owner/reviewer Codex;
critic relation **correlated**, không Team Lead acceptance. Scope từ accepted
[AOS19 checkpoint](../../aos-19/analysis/v0-cumulative-review.md) và
[final acceptance](../../aos-19/decisions/team-lead-final-acceptance.md), qua O0 → V0.
Baseline opening `89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`; review HEAD
`a2c5fa274427e3a797cc873b6f0d65d26368faf9`. Runtime evidence source
`87634755933f083401b5a2c025b36352d1ea7360`; source hashes vẫn là điều kiện reuse.
Lifecycle: terminal review candidate; consumer Team Lead final audit và phase handoff.
Không tự accepted/closed AOS20; AOS21 **UNOPENED**.

## Intent, workstreams và authority

[Charter](../phase-charter.md), [inventory](authority-consumer-inventory.md),
[contracts](interaction-contracts.md), [claim matrix](v0-claim-matrix.md) giữ full
frozen outcome: faithful understanding rồi supported control bind reviewed intent.
J1 có project/phase/task/recovery/source/next action; J2 current gate và historical
receipt tách biệt; J3 exact settings effect; J4 exact interrupted transaction/effect.
Không suy local developer fixtures thành real-user comprehension.

Root01 giữ domain freshness riêng composite coherence; thiếu joint witness vẫn
COHERENCE_UNVERIFIED, changed observation MIXED, missing/invalid INCOMPLETE/UNKNOWN.
Durable task record không chứng minh live process. Root02/XR-01 dùng existing owning
settings/Context services, explicit project/domain/version/effect, confirmation và
revalidation dưới existing lock. UI approval không cấp authority; duplicate/stale/
substitution phải reject. Không thêm authority store, telemetry hoặc recovery engine.

A0 candidate inventory không là feature promise cho mọi native command. Final support
matrix chỉ claim bounded Owner operations: UI/CLI J1–J4, MCP Owner J1/J2/read settings;
MCP Owner J3/J4 unsupported. Existing MCP orchestration/reasoning mutations giữ own
contracts. Bỏ broad raw queue/diagnostics/generic apply và unsupported setting controls
là intentional API boundary correction có fixture migration, không silent parity claim.
J1 đọc Context authority hữu hạn, không full Genesis/history/global project doctor.

## Findings → disposition

| Finding | Sửa cần thiết và current oracle | Disposition |
| --- | --- | --- |
| F01 project roots | HTTP constructor bind all owning services cùng root/project; HTTP18, security14 | RESOLVED_LOCAL |
| F02 plan-id domain inference | Explicit reviewed tuple; generic apply không resolve alternate domain; settings16/recovery10/HTTP18 | RESOLVED_LOCAL |
| F03 raw plan disclosure | Allowlist, bounded output, broad queue unsupported; projection11/security14 | RESOLVED_LOCAL |
| F04 unbound recovery | Subject/target hashes/expected outcome và root binding rechecked dưới lock; recovery10 + actual browser rollback | RESOLVED_LOCAL |
| F05 composition | Bounded source/version intervals, race MIXED, no fresh⇒coherent; observation9 | RESOLVED_LOCAL |
| F06 raw UI / absent consumer | Structured J1–J4, verified budgets/selection filter, hard safety locked; journey12/client16/browser effects | RESOLVED_LOCAL |
| CHECKPOINT-01 | Lifecycle working manifest rebuilt, exact inventory checked; no release claim | RESOLVED_LOCAL |
| READ-01 | Raw free text removed; scoped currentness, phase evidence hashes, bounded sources | RESOLVED_LOCAL |
| SETTINGS-01 | Descriptor/consumer/code binding + actual budget/selection probes + lost response/duplicate oracles | RESOLVED_LOCAL |
| RECOVERY-01 | Valid state/outcome substitution zero effect, root binding and receipt consistency; inherited recovery16 | RESOLVED_LOCAL |
| HTTP-01 | Old adapter expectations migrated in separate task; security14/HTTP18/current baseline observations | RESOLVED_LOCAL |
| PROCESS-01 | Pre-claim edits remain historical deviation; later corrections admitted before edits, no retroactive compliance claim | RECORDED_NONBLOCKING |
| Client follow-up | Input/refresh/failure clears approval; late review generation guard; actual settings receipt/recovery before-image proof | RESOLVED_LOCAL |
| README response bound | Documentation corrected 256→64 KiB to match server; manifest rebuilt | RESOLVED_LOCAL |

Historical [baseline failures](baseline-findings.md), [checkpoint corrections](checkpoint-corrections.md)
and initial [browser evidence](../evidence/browser-journey.json) are preserved.
Their REMEDIATION_REQUIRED/partial claims describe their creation checkpoint; this review
owns the later disposition. No exploit, hash collision or hostile-host isolation inferred.

## Verification and adversarial review

[V0 machine evidence](../evidence/v0-verification.json): 17 drivers, 197/197 predicates;
[current probes](../evidence/remediated-counterexamples.json): six bounded observations;
CLI effect6: real main/argparse, injected owning services in isolated Git fixtures.
[Client effects](../evidence/client-effects.json): seven corrected Chrome localhost checks,
including independent filesystem/receipt checks for settings and recovery; initial9 has
its stated limitations. CE07 used a new fixture after the original server terminated;
this is disclosed, not an unseen successful run.

| Challenge lens | Counterexample / evidence / limit |
| --- | --- |
| Product | A green dashboard could hide uncertainty: explicit UNKNOWN/MIXED and current source scope; no field-comprehension claim |
| UX | Old approval could survive edited input or failed refresh: invalidation/generation guard and browser interaction evidence |
| Architecture | Domain inference could change effect: explicit tuple, service lock revalidation; no Root C required |
| Scale | Full ledger/history on each request could grow unbounded: finite ReadWindow, file/count/output caps; no universal latency guarantee |
| Operations | Lost response could replay: historical receipt lookup or OUTCOME_UNKNOWN_DO_NOT_REPLAY; exact recovery state guard |
| Cost | Repeated full verification unnecessary: input-hash evidence reuse; bounded drivers, watchdog120s/heartbeat10s/zero retry |
| Privacy/compliance | Raw project text/diagnostics could leak: allowlisted projection, no raw queues, textContent rendering, localhost token/Host/Origin/CSP boundaries; no legal compliance certification |
| Black swan | Concurrent source drift/invalid journal/oversize or unsafe files: fail closed/degraded, no blind replay; no arbitrary power-loss/distributed guarantee |

These lenses were challenged separately by the executor; they are not independent
reviewer evidence. A final auxiliary security reviewer could not run due usage limit;
no result attributed to it. Earlier auxiliary source review was also correlated.
Team Lead independent audit remains required for canonical acceptance.

Package1 deterministic manifest-only and update2 apply/explicit rollback/failure rollback
preserve project state; update driver54.808s, package1.842s, no timeout. Recovery16,
transaction10, orchestration adapter20, reasoning MCP16 cover invalidated regression
seams. W-real/C1–C4/router historical suites not replayed because their implementation
predicates remain unchanged. README-only reconciliation does not invalidate runtime
proof; rebuild/verify manifest and docs/governance checks cover its own delta.

## Inherited scope, deferrals and exit

Current source/Git comparison preserves `.agents/core`, `.agents/routing`, resolver,
orchestration implementation, governed-learning and AOS18/AOS19 dossier bytes. AOS18
D0 remains DERIVE-ON-DEMAND / ZERO NEW PERSISTENT ANALYTICAL STATE; ROUTER-SEM-01 remains
proposal-only. Context recovery additions bind review before the existing AOS19 algorithm.
No new analytical/telemetry store; existing transient plans/receipts remain owning
transaction records. Release package inventory excludes project/runtime material.

| Deferred / UNKNOWN | Owner and gate | Effect on AOS20 exit |
| --- | --- | --- |
| Actual non-maintainer comprehension/fresh-session/field maturity | Project Owner → AOS21 admission/evidence gate | Outside local claim; no blocker |
| Hosted/cross-platform/multi-environment proof, AOS17-W6-D2 successor | Project Owner → AOS21 evidence/maturity gate | Not claimed; no blocker |
| Verified release/publication/deployment | Project Owner → release-policy transaction after matching evidence | Not performed; no blocker |
| AOS-NLM-DEBT-001 | Project Owner → at/before AOS21 admission, or explicit activation/material upstream change | DEFERRED, not implemented/resolved |
| Actual process liveness/joint state without witness | Owning domain evidence; Owner → AOS21 if broader claim needed | UNKNOWN remains visible |
| Independent canonical acceptance | Team Lead → final AOS20 audit | Blocks accepted/closed status, not candidate handoff |

Known in-scope technical blockers: **0**; unowned material findings: **0**; NEW_ROOT: **NO**.
The local candidate satisfies frozen roots/XR-01 and J1–J4 within the declared support
matrix. Final task closeout, Context projection and push are required before the terminal
goal claim. Team Lead may accept only the matched local baseline; AOS21 stays unopened.

Final Review task: docs governance6/6 và phase-review6/6 PASS; phase links và exact
scope/capacity replay PASS (0 source/test growth). V0 có 25 source hashes còn khớp;
README là delta duy nhất, đúng replacement 256→64 KiB. Lifecycle build-manifest
`working-baseline628` giữ 627 entries; verify-core PASS, missing/extra/changed rỗng,
vendor integrity9 và skills12 PASS. Bảy inherited scopes khớp opening baseline.
