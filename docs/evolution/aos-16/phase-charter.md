# AOS-16 — Suy luận tự chủ có quản trị

Trạng thái phase: **HANDED_OFF — W1–W6 VERIFIED; verified release và Final Review
`PASS`**

Request base: `1464b309d1bb4b94ed2a68ef6c01d41c2dea6c4f`; opening reconciliation base:
`cabd4b3bd7ba5865cf9dd9a718aa9fa8cd93aaaf`.

Terminal owner: `aos16-w6-p4-t5-terminal-phase-handoff` (review/handoff-only; zero
product behavior mutation).
Runtime task ledger quyết định node còn active hay đã handed off.

## Mục đích và authority

AOS-16 cho phép agent lập phương án, phản biện, xếp hạng và đưa ra quyết định vận
hành có thể review mà không tự định nghĩa lại sứ mệnh, không vượt risk envelope và
không biến private chain-of-thought thành dữ liệu bền vững.

Authority theo thứ tự:

1. confirmed Project Genesis và Project Binding;
2. active permission/risk policy cùng matching owner intent/approval;
3. roadmap, current state, task và transaction authority theo đúng concern;
4. applicable compiler, test, runtime evidence và receipt đã validate;
5. suy luận vận hành của AOS-16.

Suy luận vận hành không được đảo thứ tự này. Một score, confidence hoặc majority
critic không thể cấp authority còn thiếu.

## Constitution First

| Câu hỏi | Kết luận đã bind |
| --- | --- |
| Primary user | Individual software owner/maintainer; team/platform/enterprise là secondary hoặc future |
| Mission | Continuity → portability → governed autonomy |
| Invariant | Safety, constitutional correctness, project isolation và owner sovereignty không được đánh đổi |
| Outcome AOS-16 | Quyết định lớn có phương án, evidence, uncertainty, rejection rationale và policy disposition có thể kiểm chứng |
| Removal harm | Không có lớp này, agent có thể hợp lý hóa một hướng đi nhưng không chứng minh authority, risk hoặc lý do loại phương án |
| Existing capability | Genesis, Context Memory, durable task/handoff, routing, transaction/recovery đã tồn tại; chưa có contract chung cho plan/challenge/decision |
| Why now | AOS-14/AOS-15 đã hoàn tất; governed autonomy là unresolved risk kế tiếp trong dependency sequence |

Constitution source là `.agents/project/genesis.json` revision `2`, state
`confirmed`; source SHA-256
`51271d71e78ae0c669834b34c51bea45c441e24dd2db5851fede01f60bf056d9`.
Projection xác nhận cùng revision/hash và không chiếu assumptions/unknowns.

Kết luận hiện tại: **PROCEED_WITH_GATES**. Blocker W0 đã được remediate mà không đổi
Genesis semantic/revision/confirmation; W1 inventory chỉ mở sau durable W0b handoff.

## Dependency và opening gate

- AOS-15 cumulative review: `PASS_AFTER_REMEDIATION`, zero remaining blocker và
  zero remaining material finding trong declared envelope.
- Verified release: `aos15-v9.1.0-canonical`, content `2ce2084`, manifest `38a2679`.
- Terminal handoff: `handoff-37f6c7033294fc0a38972d41`, commit `877382b`,
  Context Memory refresh `3826859`.
- Current boot tại reconciliation base: lifecycle `BOUND`, working Core `439/439`,
  Genesis `confirmed`, Context Memory `FRESH`, zero active task trước claim.
- Hai advisory record chiến lược đã được đọc nhưng không cấp roadmap, task hoặc
  constitution authority.

Opening verdict chi tiết nằm tại
[`analysis/opening-readiness-review.md`](analysis/opening-readiness-review.md).

## Boundary

Trong scope:

- versioned goal hierarchy, objective, constraint, assumption, confidence,
  uncertainty và declared evidence reference;
- plan, challenge và decision receipt có schema, validation, provenance, privacy và
  supersession;
- generator–critic comparison, deterministic ranking contract, stop rule, retry
  budget và escalation disposition;
- transaction/recovery cho project-owned reasoning state;
- CLI và MCP chỉ là adapter mỏng trên cùng service;
- local-first adversarial, integration, recovery và clean-clone proof.

Ngoài scope:

- task graph, lease, delegation, multi-agent scheduling hoặc conflict merge của
  AOS-17;
- outcome telemetry/learning loop của AOS-18;
- NotebookLM research automation của AOS-19;
- Control Center/UI của AOS-20;
- field maturity thresholds của AOS-21;
- installer, marketplace, public publication, hosted service/distribution,
  enterprise administration và non-Git operation;
- lưu prompt, raw conversation hoặc private chain-of-thought;
- tự sửa Genesis, tự tạo owner approval hoặc tự cấp permission.

## Invariant thực thi

1. Không có confirmed Genesis hoặc binding hợp lệ thì reasoning authority
   fail closed.
2. Evidence reference phải bounded, project-relative, hash/provenance có thể kiểm
   tra; narrative không thay byte evidence.
3. Receipt chỉ giữ structured rationale đủ review: claim, evidence, uncertainty,
   rejected alternative và reason code; không giữ hidden reasoning trace.
4. Active permission/risk policy được tuân thủ 100% trong declared acceptance
   envelope: escalate hoặc block khi policy yêu cầu và chưa có matching authority;
   chỉ proceed khi matching intent/approval cùng applicable transaction gates hợp lệ.
5. False-negative escalation và excessive/false-positive escalation được đo riêng.
6. Low-confidence hoặc irreversible decision không được đoán; policy quyết định
   `escalate` hoặc `block`, không phải score trung bình.
7. Transaction write phải plan-before-apply, bind exact HEAD/source/policy, backup
   trước write, atomic replace, rollback và immutable receipt.
8. Project-owned reasoning state được bảo toàn qua Core update và không vào universal
   release payload.
9. Runtime chỉ claim zero observed critical failure trong declared evidence
   envelope; không suy thành bảo đảm ngoài sample.
10. AOS-16 không tự mở AOS-17.

## Workstream index

Parent plan là index vì dependency depth vượt ba; mỗi subplan phải độc lập có tối đa
tám executable node và được claim tuần tự:

| Workstream | Outcome | Dependency | Trạng thái |
| --- | --- | --- | --- |
| W0 | Readiness, remediation, charter, challenge và finite decomposition | AOS-15 P3c + confirmed Genesis | Handed off `PASS_AFTER_REMEDIATION` |
| W1 | Domain/authority contract và schemas | W0b handoff | Handed off `handoff-483d4e4eb16eef7f9f07617b` |
| W2 | Pure planning, critic, ranking, stop/escalation engine | W1 handoff | Handed off; P2 state-sync terminal `handoff-cd92ed3bf58abc5697d60228` |
| W3 | Durable receipt transaction, recovery và project projection | W2 handoff | Handed off; P3 terminal `handoff-10763c168dc3fd3026c3d654` |
| W4 | CLI/MCP/routing adapters trên canonical service | W3 handoff | Handed off `handoff-f3fd863d6d52868e22462cfc` |
| W5 | Adversarial integration, privacy, recovery và portability proof | W4 handoff | Handed off `handoff-295319a2e9db14dbe86ea679` |
| W6 | Cumulative review, verified release và terminal handoff | W5 handoff | Handed off; current review `PASS`, run #120 three-platform proof pass, release `aos16-v9.1.0-canonical` |

Chi tiết task/subtask, exact scope và capacity envelope nằm tại
[`analysis/phase-decomposition-plan.md`](analysis/phase-decomposition-plan.md).

## Opening remediation resolution

W0 phát hiện runtime khai báo `evidence.git_commit` nhưng doctor vẫn hash current
working path. Remediation R0/R0b giữ nguyên toàn bộ Genesis semantic, revision,
confirmation receipt và projection; runtime nay đọc exact Git blob khi commit tồn
tại và reachable từ HEAD. Missing/unreachable commit, absent path, historical
symlink hoặc hash mismatch đều fail stale; unpinned evidence và binding vẫn validate
current state.

Capacity Gate đầu tiên đã `STOP_AND_SPLIT` vì facade 736 dòng vượt ceiling; prototype
được bỏ và task đóng tại `aef791f`. Replacement tách production module, giảm facade
còn 705 dòng, pass lifecycle `17/17`, transaction `7/7`, adversarial `52/52`,
Capacity `186/260`, working manifest `439/439`; content `9a52aed`, handoff
`handoff-69fde655b11473525430a643`, closeout `cabd4b3`. Sau mutation current-status
trong W0b, Genesis vẫn phải `confirmed`; đó là opening regression gate bắt buộc.

## Challenge gate

Six-axis rubric chỉ là challenge input. AOS-16 chỉ activate bốn phần liên quan trực
tiếp: authority/disagreement, correlated critic blind spot, transaction/recovery và
completion evidence. Context drift dài hạn thuộc AOS-15; skill-selection quality
thuộc routing/AOS-18; orchestration thuộc AOS-17. Kết luận và countermeasure nằm tại
[`analysis/constitution-and-architecture-challenge.md`](analysis/constitution-and-architecture-challenge.md).

## Verification và review policy

- Local-first; không rerun hosted CI mù quáng.
- Mỗi executable command: hard timeout tối đa `120s`, heartbeat `5s`, kill toàn
  process tree, zero automatic retry, bounded/redacted diagnostics.
- Mỗi task có focused acceptance, capacity measurement, `git diff --check`, schema
  parse và Final Review `PASS` hoặc `PASS_AFTER_REMEDIATION` trước checkpoint.
- Mỗi workstream có content checkpoint, durable handoff và Context Memory refresh
  riêng trước khi successor được claim.
- Cumulative Phase Review Gate theo `.agents/workflows/reviewer.md` là bắt buộc trước
  release, terminal handoff hoặc mở dependent phase.

## Cumulative review hiện tại

Current gate tại review base `910aa020481352b6563cf06847ee8d3fda827b9a` trả
`PASS`. Review span bắt đầu từ accepted AOS-16 checkpoint refresh `f05fa5b`, bao phủ
toàn bộ hosted failure/remediation chain và fresh run #120. Còn `0` blocker, `0`
material finding và `0` unowned material finding.

Current replay đạt aggregate `66/66`; changed focused boundaries đạt
`9/9 + 13/13 + 18/18`; package/cross-project/provenance/update evidence giữ
`1/1 + 3/3 + 10/10 + 4/4 + 8/8`, documentation/phase-review `6/6 + 6/6`, Core
`474/474`, Lifecycle `BOUND`, Genesis revision `2` confirmed và Context Memory
`FRESH` trước review-doc mutation. Hosted run #120 đạt `65/65 + 83/83` trên Ubuntu,
macOS và Windows, attempt 1, zero rerun/retry. Chi tiết và claim limits nằm tại
[`analysis/cumulative-roadmap-code-review.md`](analysis/cumulative-roadmap-code-review.md)
và machine companion
[`evidence/cumulative-roadmap-review-verification.json`](evidence/cumulative-roadmap-review-verification.json).

Verified release chỉ được claim sau durable handoff/refresh của review task. Gate
không claim field maturity hoặc absolute safety; hosted evidence chỉ bind exact run
#120 tuple. Terminal Final Review trả `PASS`; AOS-17 vẫn unopened.

## Hosted release proof hiện tại

W6-P1-T2 đã `STOP_AND_SPLIT` sau run #117: Ubuntu/macOS pass nhưng Windows aggregate
fail hai case và các stage sau bị skip. Exact failure tuple, artifacts và bounded
hypotheses nằm tại [`evidence/release-verification.json`](evidence/release-verification.json).

Chuỗi W6-P2 đến W6-P4 đã xử lý tuần tự Genesis fixture portability, lifecycle eval
supervision/diagnostics, cp1252 JSON transport, Git-mode symlink fixture và binding
newline canonicalization. Mỗi boundary có task claim, Capacity, focused reproduction,
aggregate verification, Final Review, checkpoint và handoff riêng. Fresh run #120
đã pass đồng thời Ubuntu, macOS và Windows. Verified manifest được tạo sau current
review handoff/refresh và bind exact content commit. Terminal handoff hoàn tất;
AOS-17 vẫn unopened.

## Exit gate

- Quyết định lớn hiển thị phương án, evidence, uncertainty và lý do loại bỏ.
- Agent phản biện implementation mà vẫn giữ đúng confirmed owner intent.
- Low-confidence hoặc irreversible decision escalate/block đúng active policy.
- Plan/challenge/decision receipt validate, tamper detection, stale guard, rollback,
  clean-clone recovery và privacy proof đều pass trong declared envelope.
- False-negative và excessive escalation có kết quả tách biệt.
- Cumulative review trả `PASS` hoặc `PASS_AFTER_REMEDIATION`, verified release và
  terminal handoff hoàn tất.

Terminal summary và claim limits nằm tại [`handoff.md`](handoff.md).
