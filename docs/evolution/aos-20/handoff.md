# AOS20 — Terminal acceptance handoff

Trạng thái: **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**, 2026-09-07.
Team Lead [final decision](decisions/team-lead-final-acceptance.md), packet
`TL-AOS20-FINAL-ACCEPTANCE-ALIGNMENT-2026-09-07`, chấp nhận baseline
`1d30579f153a38d43b53aac48071a493fb4c7e00`, O0 → A0 → C0 → F0 → R0 → V0,
hai roots, XR-01 và local J1–J4; cumulative **PASS_AFTER_REMEDIATION**.
AOS21 **UNOPENED**. Owner canonical acceptance: Team Lead; executor alignment: Codex.
Historical execution/evidence bên dưới giữ nguyên claim ceilings tại thời điểm tạo.

## Verified outcomes và evidence

- O0 materialize [charter](phase-charter.md), current-status và roadmap tại opening
  `6ee96550` + Context `181325b1`; start local/remote `89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`.
- A0 [inventory](analysis/authority-consumer-inventory.md) xác định authority,
  consumers, mutation owners và finite support matrix; C0 [contracts](analysis/interaction-contracts.md)
  bind coherence/currentness, review/effect, recovery, explanation/status, privacy và personalization.
- F0 [failures](analysis/baseline-findings.md) ghi F01–F06; R0 sửa project/domain
  inference, raw projection, unbound recovery, composition và unsupported UI/settings.
  [Cumulative review](analysis/v0-cumulative-review.md) giữ exact dispositions, follow-up,
  historical process deviation và adversarial lenses. Không sửa historical failures.
- V0 [machine evidence](evidence/v0-verification.json): 197/197 trong17 drivers;
  six current baseline observations; CLI effect6; [browser effects](evidence/client-effects.json)
  có exact settings hash/receipt và recovery before-image oracle. Evidence nguồn
  `87634755933f083401b5a2c025b36352d1ea7360`; runtime bytes giữ nguyên tại terminal handoff.
- Cumulative content `910742ab`, governed closeout `95006e21c4d7a3179e8f4dcc1c02501b11ba76b6`.
  Historical terminal content commit `381673cc`; Context closeout `1d30579f`.
  Exact SHA cuối và remote equality thuộc terminal Git verification, không self-reference
  hash nằm trong chính commit. Không cần dựng lại chat để tiếp tục audit.

## Roots, XR-01 và Owner journeys

Root01: bounded allowlisted state/source/hash/interval, domain freshness tách joint
coherence. Unwitnessed joint state COHERENCE_UNVERIFIED; changed MIXED; missing/invalid
INCOMPLETE/UNKNOWN. Process liveness UNKNOWN; durable state chỉ last-known. Current
explanation không thay causal history; receipt lookup historical và không replay.

Root02/XR-01: review bind PROJECT (ID/binding/root fingerprint) + transaction DOMAIN +
PLAN ID/VERSION + EFFECT, code/consumer/preconditions/expiry khi applicable. Owning service
rederives dưới existing lock trước mutation; confirm phải explicit; material substitution,
stale hoặc duplicate không gây effect thứ hai. Settings: snapshot budget/plan expiry là
project policy; active capability override là selection preference, không permission.
Hard safety không nới qua personalization. Recovery review bind exact subject/targets/
state/expected outcome; AOS19 algorithm và no-blind-replay giữ nguyên.

J1 Orient: project, phase/task/recovery, provenance và next safe action trong finite
Context observation. J2: current gates/reasons/scope/consequence và historical receipt
khác temporality. J3: UI/CLI review→confirm→exact settings effect→receipt. J4: review exact
interrupted transaction trước safe recovery; actual Chrome rollback khớp before image.
Đây là local safe journey proof, không nghiên cứu người dùng thật.

| Operation | UI | CLI | MCP Owner surface |
| --- | --- | --- | --- |
| Orient / explain / settings read | SUPPORTED | SUPPORTED | SUPPORTED |
| Reviewed settings apply / historical result | SUPPORTED | SUPPORTED | UNSUPPORTED |
| Reviewed Context recovery | SUPPORTED | SUPPORTED | UNSUPPORTED |

Equivalence được kiểm bằng shared-service, HTTP, CLI parser/service seam và browser
fixtures; không feature-count parity. Broad diagnostics/history/raw queue/generic apply
không supported Owner UI API. Existing native CLI/MCP orchestration/reasoning vẫn giữ
own contracts; không claim toàn MCP server read-only. UI expose hai budget controls;
CLI còn hỗ trợ reviewed active capability overrides theo consumer allowlist.

## Claim ceiling, review và risks

[Claim matrix](analysis/v0-claim-matrix.md) tách LOCAL-VERIFIED,
SURFACE-CONSISTENCY-VERIFIED, SECURITY-BOUNDARY-VERIFIED và ACTUAL-CLIENT-VERIFIED.
Privacy proof là allowlisting/minimization, bounded output64KiB, no raw diagnostic
surfaces, token/Host/Origin/CSP và fail-closed local contracts; không hostile-host pentest.
Source/inventory chứng minh không new analytical/telemetry store, daemon hoặc authority
DB. Existing transaction plans/receipts không là analytical state.

Cumulative review là correlated executor evidence. Auxiliary source review cũng
correlated; lượt security reviewer cuối không chạy được do usage limit, không có verdict.
No known in-scope technical blockers; unowned material findings0; NEW_ROOT=NO.
Production exploit/hash-collision, globally coherent snapshot, absolute bug-free và
actual liveness không được suy từ probes. Process pre-claim edits ở checkpoint cũ là
**PROCESS-01 — VALID NONBLOCKING HISTORICAL GOVERNANCE DEVIATION**: một số early
recovery/read edits trước canonical task claim không thỏa mutation-time admission.
**NOT RETROACTIVELY COMPLIANT; NONBLOCKING FOR AOS20 LOCAL BASELINE ACCEPTANCE**.
Disclosure không bị xóa hoặc làm yếu; final decision ghi căn cứ acceptance.

| Deferral / not claimed | Owner → gate | AOS20 impact |
| --- | --- | --- |
| ACTUAL-USER-USABILITY, fresh-session comprehension, field maturity | Project Owner → AOS21 evidence/admission | Outside local acceptance |
| HOSTED / CROSS-PLATFORM / multi-environment, AOS17-W6-D2 successor | Project Owner → AOS21 evidence/maturity | Not resolved; no local blocker |
| Verified release/publication/deployment | Project Owner → release-policy after matching evidence | Not performed |
| AOS-NLM-DEBT-001 | Project Owner → at/before AOS21 admission, or explicit activation/material upstream change | DEFERRED; no implementation |
| Broader live/coherent state claim | Owning domain witness; Owner → AOS21 if required | Remains UNKNOWN |

AOS18 D0 remains DERIVE-ON-DEMAND / ZERO NEW PERSISTENT ANALYTICAL STATE; ROUTER-SEM-01
proposal-only. AOS18/AOS19 dossiers, Core/routing/resolver/orchestration implementation
và governed-learning bytes unchanged. No remote/distributed architecture or recovery
algorithm redesign. Package/update and affected regression evidence được reuse theo
matching inputs; không replay unrelated W-real/C1–C4/router suites.

## Git, Context và next action

Historical execution closeout task: `aos20-v0-terminal-handoff`; acceptance alignment:
`aos20-final-acceptance-alignment`. Context/task/handoff/current-phase projection chỉ qua
owning transactions. Final Git verification kiểm normal fast-forward origin/main bằng
final HEAD, clean worktree; final Context kiểm FRESH, zero active tasks và recoverability.
Historical machine candidate/acceptance=false fields không đổi; final decision sở hữu
later acceptance. Actual-client evidence chỉ correlated Chrome localhost isolated fixtures;
không nâng thành actual-user hoặc broader security assurance.

Next canonical action: **AOS21 Codex-first pre-activation admission / architecture audit**.
AOS20 đã accepted/closed theo Team Lead; AOS21 vẫn UNOPENED. Existing deferrals và
UNKNOWN ceilings giữ nguyên; packet này không thực hiện audit hoặc mở AOS21.

## Historical execution semantic path inventory

Inventory dưới đây loại riêng generated Context/task/manifest records; Git diff từ
opening base tới final HEAD giữ đầy đủ exact generated paths.

- `.agents/_tools/agent_os_cli.py`
- `.agents/_tools/agent_os_context_memory.py`
- `.agents/_tools/agent_os_control_center.py`
- `.agents/_tools/agent_os_domain.py`
- `.agents/_tools/agent_os_mcp_server.py`
- `.agents/_tools/agent_os_transactions.py`
- `.agents/_tools/context_memory/recovery.py`
- `.agents/_tools/context_memory/test_recovery_review.py`
- `.agents/_tools/control_center/baseline_probe.py`
- `.agents/_tools/control_center/observation.py`
- `.agents/_tools/control_center/owner_surface.py`
- `.agents/_tools/control_center/read_projection.py`
- `.agents/_tools/control_center/settings_review.py`
- `.agents/_tools/control_center/test_http_semantics.py`
- `.agents/_tools/control_center/test_journey_correction.py`
- `.agents/_tools/control_center/test_observation.py`
- `.agents/_tools/control_center/test_owner_client.py`
- `.agents/_tools/control_center/test_owner_surfaces.py`
- `.agents/_tools/control_center/test_read_projection.py`
- `.agents/_tools/control_center/test_security_contracts.py`
- `.agents/_tools/control_center/test_settings_review.py`
- `.agents/_tools/control_center/topology.json`
- `.agents/control-center/README.md`
- `.agents/control-center/app.js`
- `.agents/control-center/index.html`
- `.agents/control-center/styles.css`
- `docs/context/current-status.md`
- `docs/evolution/aos-20/analysis/authority-consumer-inventory.md`
- `docs/evolution/aos-20/analysis/baseline-findings.md`
- `docs/evolution/aos-20/analysis/checkpoint-corrections.md`
- `docs/evolution/aos-20/analysis/interaction-contracts.md`
- `docs/evolution/aos-20/analysis/v0-claim-matrix.md`
- `docs/evolution/aos-20/analysis/v0-cumulative-review.md`
- `docs/evolution/aos-20/decisions/bounded-observation.md`
- `docs/evolution/aos-20/decisions/http-adapter-semantics.md`
- `docs/evolution/aos-20/decisions/owner-client-journeys.md`
- `docs/evolution/aos-20/decisions/owner-http-boundary.md`
- `docs/evolution/aos-20/decisions/owner-journey-correction.md`
- `docs/evolution/aos-20/decisions/owner-surface-semantics.md`
- `docs/evolution/aos-20/decisions/read-projection-privacy.md`
- `docs/evolution/aos-20/decisions/recovery-review-binding.md`
- `docs/evolution/aos-20/decisions/settings-review-binding.md`
- `docs/evolution/aos-20/evidence/baseline-counterexamples.json`
- `docs/evolution/aos-20/evidence/browser-journey.json`
- `docs/evolution/aos-20/evidence/client-effects.json`
- `docs/evolution/aos-20/evidence/remediated-counterexamples.json`
- `docs/evolution/aos-20/evidence/v0-verification.json`
- `docs/evolution/aos-20/handoff.md`
- `docs/evolution/aos-20/phase-charter.md`
- `docs/roadmap.md`

Final Review terminal docs: governance6/6, phase-review6/6, phase links, authority
alignment và source/inherited hash reuse PASS. Root cardinality opening→terminal vẫn
40→40, no added/removed/approved exceptions, reason_codes/offending_paths rỗng.
Task capacity replay PASS, source/test growth0; exact diff chỉ four declared semantic
docs và generated Context transactions. No new runtime invalidation trigger.
