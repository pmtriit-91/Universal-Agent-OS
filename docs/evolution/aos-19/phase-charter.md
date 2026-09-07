# AOS19 — Scale, resilience và portability

R0 current-evidence batching: [decision/evidence](analysis/current-evidence-batch-decision.md).
Medium timeout được remediate ở traversal; large/fanout đã có bounded measurements.
Output/memory/I/O completeness, liveness và compound envelope vẫn cần V0; không phase PASS.

R0 harness: [public measurement contract](analysis/harness-measurement-contract.md)
kiểm authoritative freshness, public summary và direct-child resource accounting;
remaining HARNESS-01 coverage vẫn owned Codex tới V0.

F0 [capacity/history findings](analysis/capacity-history-findings.md): Context defaults
at/over và terminal history32/512/4096/4097 đã falsify; fixture repair không thay C4.

NotebookLM required [debt evaluation](analysis/notebooklm-debt-evaluation.md) COMPLETE:
targeted report retrieval đã verify; optional implementation/debt closure vẫn DEFERRED
với owner/gate, không Core dependency hoặc AOS21 field claim.

R0 [terminal capacity reserve](analysis/terminal-capacity-reserve.md) sửa admission
nhận task khi không còn slot terminalize; full liveness/compound vẫn cần verify.

R0 [bounded submission](analysis/bounded-submission-decision.md): public confirmed
new-record path,16-work contention failure đã remediate backoff; compound/V0 còn required.

Trạng thái: **ACCEPTED / CLOSED — LOCAL-VERIFIED BASELINE**, ngày 2026-09-07, theo Team Lead final acceptance. Technical blockers: `0`; `NEW_ROOT=NO`.
Authority: `TL-AOS19-V2-FULL-GOAL-EXECUTION-2026-09-06`, Owner cho phép V2 Codex-first
bounded technical autonomy, opening, implementation trong frozen roots, governed
transactions, bounded commit/push `origin/main`, claim-relative hosted verification.
Exact start local/remote `b3cd93e81c749dec987dae846f1a278212e34c7b`.
[Roadmap](../../roadmap.md) sở hữu purpose/order/exit; [current state](../../context/current-status.md)
chiếu tiến độ; task ledger hiện hữu sở hữu owner/scope. Team Lead giữ final acceptance.
AOS18 accepted/closed local-verified; AOS20 **UNOPENED**.

## Frozen essence và outcomes

**PHASE ESSENCE:** Preserve useful progress and canonical owner work under declared
 growth/contention, and recover correctly under declared faults/environments,
 with bounded cost and claim-matched evidence.
**HUMAN OUTCOME:** Owner có thể tiếp tục công việc hợp lệ, biết kết quả nào đã được
bảo toàn và cách phục hồi mà không âm thầm mất, lặp hoặc bỏ sót công việc.
**AGENT OUTCOME:** Trong envelope được đo, tiếp tục đúng authority với bounded cost,
chứng minh useful progress và reconcile acknowledged/partial/replayed state khi lỗi.
Safe-but-no-progress hoặc boot-success-with-silent-loss đều FAIL.

## Hai frozen roots

`AOS19-PAR-ROOT-01` — **BOUNDED CONTINUITY UNDER GROWTH AND CONTENTION**.
Sở hữu repository/history/Context/task/handoff/evidence growth; orientation/continuation;
cold/warm; latency/memory/filesystem-I/O/subprocess/output/context cost; capacity/admission;
conflict safety, overload rejection, bounded waiting/retry, useful-progress liveness,
starvation/fairness, active-set so với history/churn. Eligibility định nghĩa trước outcome;
không loại failed/starved request khỏi denominator vì contention. Heartbeat/retry/rejection
không tự là useful progress. Không tăng limit/xóa history/cache authority để manufacture PASS.

`AOS19-PAR-ROOT-02` — **RECOVERABLE EXECUTION ACROSS DECLARED ENVIRONMENTS**.
Sở hữu acknowledgement/durability, interrupted/partial commit, replay/retry correctness,
acknowledged canonical state, no silent loss/duplication/skip, fault recovery, environment
capabilities, portability/degraded mode, optional connector isolation và evidence provenance.
External effect UNKNOWN phải chặn blind replay; không exactly-once claim chưa chứng minh.

**Cross-root boundary:** growth/contention × fault/recovery. Representative/near-capacity/
over-capacity cases cover load+crash, contention+recovery, retry/replay+contention,
large-history+corruption/recovery tại ack/write/receipt/recovery boundaries. Không Cartesian
brute-force. Roots PASS riêng nhưng compound FAIL => phase FAIL. Không Root C.

## Support và claim ceiling

Repository-local, Git-backed, same-host concurrency. E0 chọn tuples theo locking,
replace/rename/hard-link, path/case/Unicode, permissions, process termination, Python/Git,
schema/client/tool và offline/connector properties. Không distributed/multi-host shared
state, network filesystem, arbitrary power loss, mọi runtime/OS/filesystem/client.
Local claim cần local evidence; hosted/cross-platform cần actual matching environment.
Verified release theo [release policy](../../release-policy.md), publication/deployment riêng.
Không hosted gap block unrelated local-only claim; không local PASS promotion.
Hosted classification: PRODUCT_FAILURE / INFRASTRUCTURE_FAILURE /
TIMEOUT_OR_INCOMPLETE_EVIDENCE / LEGITIMATE_REDISPATCH. Giữ consumed predecessor,
justification/remediation/restored environment, currentness và zero blind/automatic retry.

AOS18 D0 derive-on-demand/zero new persistent analytical state giữ nguyên;
ROUTER-SEM-01 chỉ nonblocking governed proposal, không routing correction authority.
AOS-NLM-DEBT-001 evaluation REQUIRED tại B0, implementation CONDITIONAL trên reproduced
gap/upstream reality/bounded owner need/architecture fit. Connector không boot/recovery/
phase-wide authority; AOS21 giữ field/fresh-session maturity. Không full debt closure giả.

## Dependency graph và execution governance

O0 opening → E0 measured acceptance envelope → B0 baseline/harness + NotebookLM evaluation
→ F0 roots/compound falsification → R0 evidence-driven remediation → V0 matched verification,
cumulative review và terminal handoff. O0 không claim implementation. R0 có thể không cần
code khi predicate đã có evidence; không tạo work cho ceremony. Đây là coarse index;
mỗi behavior concern có exact bounded task, capacity, Final Review, checkpoint và handoff.
Codex tự chọn workload/budget/algorithm/fixture/tuples theo evidence; revision không được
hạ acceptance để đạt PASS, phải rerun invalidated evidence. Không chờ ordinary TL checkpoint.

Closest cumulative gate: [AOS18 review](../aos-18/analysis/cumulative-phase-review.md)
PASS_AFTER_REMEDIATION được [Team Lead accept](../aos-18/decisions/team-lead-final-acceptance.md).
V0 gate đã được Team Lead chấp nhận; acceptance record tại [Team Lead decision](decisions/team-lead-final-acceptance.md). Hosted/cross-platform/release và AOS21 field evidence giữ nguyên claim ceiling. AOS20 vẫn unopened; next canonical action là Codex-first pre-activation architecture audit.

## Challenge và stop boundary

Revalidation: reuse canonical Context/task/lease/admission/transaction/recovery/package
engines; không second store/authority, hidden telemetry hoặc learning database. Alternative
Root C rejected: compound correctness là acceptance giữa hai roots. Mission fit là owner
continuity/portability/governed autonomy. Product/UX risk: safe rejection che starvation;
architecture/scale risk: history traversal và contention; operations/black-swan risk: partial
ack/receipt, unsupported filesystem; privacy/cost: synthetic bounded data, no raw private
collection hoặc blind hosted loops. Codex sở hữu measurement/remediation; TL giữ scope gate.
First-pass/reconciliation là correlated với implementation context, không independent proof.

STOP_AND_REPORT khi root/authority/privacy ceiling contradiction, cần Root C/distributed
scope, product intent không suy an toàn, sovereignty decision hoặc required evidence không
khả dụng mà không valid narrower claim/deferral. Routine bugs/timeout không tự là blocker:
triage, bounded remediation, preserve failure evidence. Capacity vượt => STOP_AND_SPLIT.
Recovery của workstream qua canonical tasks/handoffs và reviewed Git revert, preserve data.

## O0 task và review

Task `aos19-o0-opening`, Codex; ba semantic paths charter/current-status/roadmap.
Capacity: docs <=230 lines, source/test/data 0, cases 2, 120s/command, concurrency 1.
Generated separately: canonical Context claim/refresh/continue/upsert/handoff exact plan paths,
ledger/index/new segment/new receipt/hot/warm/manifest/project-memory projection. Không manual edit.
Content checkpoint rồi generated handoff checkpoint. Final Review và governance checks trước commit.
Next: E0 measured acceptance envelope; opening không đợi Team Lead audit.

Final Review O0: **PASS**, correlated source/diff review; 2/2 cumulative-phase-review-enforcement
và portable-documentation-governance PASS, relative links/diff/capacity PASS. Zero new
blocker/material; không runtime/manifest/architecture redesign. Historical AOS18 evidence giữ nguyên.

E0: [measurable acceptance envelope](analysis/acceptance-envelope.md) sở hữu concrete
workloads/budgets, useful-progress denominator, acknowledgement/protected set, failure/support
matrix và compound oracles. Targets không achieved claim; B0/F0 phải falsify trước closeout.

B0 [baseline findings](analysis/baseline-findings.md): small actual-service workload PASS;
medium validation TIMEOUT_OR_INCOMPLETE_EVIDENCE120s. AOS19-GROWTH-01/HARNESS-01 owned
Codex R0/F0, no whole-phase PASS. NotebookLM evaluation current route gap, debt chưa resolved.

F0 [Context crash findings](analysis/context-crash-findings.md) **REMEDIATION_REQUIRED**:
actual abrupt exit leaves mixed/pending state, no public reconciliation path. AOS19-RECOVERY-01
owned Codex R0; prior acknowledged work preserved trong4 probes, không toàn Root B PASS.

R0 [Context recovery decision](analysis/context-recovery-decision.md) bổ sung bounded
interruption reconciliation trong existing transaction domain; không new authority/root/store.
Verification và compound follow-up quyết định resolution, không implementation tự claim PASS.
