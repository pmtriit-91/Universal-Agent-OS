# AOS17-R2.3 AC1 — Attempt handoff closure contract v1

Trạng thái: **FROZEN FOR IMPLEMENTATION**

Authority: `TL-AOS17-R2.3-FULL-GOAL-FINAL-2026-08-29`

Parent: [R2.3 Root-B successor closeout](aos17-r2-3-root-b-successor-closeout-plan.md)

Tài liệu này version và đóng băng contract kỹ thuật cho AC2. Nó không phải
implementation evidence, không tự retire attempt, không cấp retry/execution authority,
không xác nhận AOS-17 hoàn tất và không mở AOS-18.

## Outcome và authority boundary

Một LIVE attempt ở trạng thái `failed` hoặc `cancelled` chỉ đủ điều kiện retire khi:

`exact admitted successor OR exact valid durable Context handoff`.

Guard không có LIVE validation phụ thuộc vẫn bắt buộc. Handoff dùng nguyên canonical
Context Memory receipt domain hiện hành; AC2 không tạo schema handoff, task ledger,
authority store hoặc timestamp source mới.

Handoff chỉ là terminal-history closure proof. Nó không:

- authorize retry, lease, execution, readiness hoặc currentness;
- biến archived attempt thành current record;
- thay đổi evidence tuple, predecessor relation hoặc task truth;
- thay thế write confirmation, plan integrity, HEAD/state/authority guard;
- làm proof advisory, chat claim hay runtime journal trở thành durable authority.

## Versioned proof contract

`attempt-handoff-closure/v1` dùng closure envelope hiện hành:

```json
{
  "kind": "context-handoff",
  "reference": "project/context/handoffs/handoff-<24-hex>.json",
  "sha256": "<sha256-of-exact-receipt-bytes>"
}
```

Receipt được trỏ tới phải thỏa đồng thời:

1. là exact regular file, không symlink, nằm đúng canonical application-owned
   `project/context/handoffs/` và byte hash khớp `sha256`;
2. qua canonical Context Memory handoff validation hiện hành;
3. `schema_version = 2`, self `content_sha256`, filename/ID và closed field set hợp lệ;
4. `project_id` bằng attempt và current project binding;
5. `task_id` bằng attempt;
6. `base_commit` tồn tại và reachable từ current HEAD;
7. mọi evidence ref có exact path/hash/`git_commit` và git-durable theo current
   Context contract;
8. exact receipt artifact ở current committed Git state; untracked, staged-only,
   changed-after-commit hoặc stale bytes không hợp lệ;
9. `attempt.ended_at` và `handoff.created_at` đều là timezone-aware RFC 3339
   date-time hợp lệ;
10. `handoff.created_at >= attempt.ended_at`, equality được chấp nhận.

Legacy handoff schema v1 có thể tiếp tục tồn tại cho historical Context validation,
nhưng không đủ làm AC2 current attempt-closure authority vì không có per-reference
`git_commit` binding.

## Successor branch

Successor alternative chỉ đạt khi có exact LIVE successor attempt:

- `predecessor_attempt_id` bằng attempt cần retire;
- cùng `project_id` và `task_id`;
- record schema/hash hợp lệ và có exact valid current admission lineage;
- không có duplicate/conflicting successor state.

Numeric/lexical ID, timestamp hoặc caller claim không elect successor. Archived
successor hoặc unadmitted LIVE bytes không đủ authority.

## Guard precedence và stale revalidation

Planning và apply dùng cùng thứ tự fail-closed:

1. safe target, record schema/hash, exact identity và terminal status;
2. no-LIVE-dependent-validation guard;
3. inventory integrity và duplicate/conflict guard;
4. evaluate exact admitted successor;
5. nếu successor alternative không đạt, evaluate supplied handoff envelope, canonical
   receipt/Git/project/task binding rồi temporal rule;
6. validate retirement target admission and current project authority;
7. bind selected closure proof vào plan;
8. dưới orchestration lock, apply re-run toàn bộ applicable record, dependency,
   successor/handoff, Git/HEAD, authority, temporal và byte-hash guards trước write.

Một valid handoff không che duplicate/corrupt LIVE dependency state. Một exact admitted
successor hợp lệ không yêu cầu caller handoff. Nếu caller gửi malformed handoff trong
khi successor branch đã đạt, selected durable closure vẫn là `admitted-successor`; dữ
liệu caller không được persist hay đổi result.

## Reason-code floor

- `RETIREMENT_PROOF_REQUIRED`: terminal failed/cancelled attempt không có exact
  admitted successor và không có handoff envelope.
- `RETIREMENT_PROOF_INVALID`: path, hash, receipt schema/currentness, Git durability,
  project/task binding hoặc proof shape sai.
- `RETIREMENT_PROOF_TEMPORAL_INVALID`: timestamp thiếu/invalid hoặc handoff
  `created_at < attempt.ended_at`.
- Existing `RETIREMENT_DEPENDENCY_LIVE` giữ precedence khi còn LIVE validation.
- Existing target, admission, authority, stale-plan, changed-state và transaction
  reason code giữ precedence tại guard tương ứng; AC2 không làm yếu chúng.

Temporal reason riêng không tiết lộ receipt payload; diagnostic chỉ cần reason code và
bounded identity/hash metadata hiện hành.

## Negative và boundary oracle cho AC2

Focused driver tối đa 20 executable case phải chứng minh ít nhất:

| Case | Kết quả bắt buộc |
| --- | --- |
| Exact v2 committed handoff, same project/task, created sau end | Plan/apply retire thành HISTORY |
| Handoff `created_at == ended_at` | Hợp lệ |
| Handoff trước `ended_at` | `RETIREMENT_PROOF_TEMPORAL_INVALID`, zero write |
| Missing/invalid attempt or handoff timestamp | Temporal invalid, zero write |
| Wrong project hoặc task | Proof invalid, zero write |
| Wrong receipt byte hash | Proof invalid, zero write |
| Uncommitted/staged-only/changed-after-commit/stale receipt | Proof invalid, zero write |
| Legacy v1 receipt | Proof invalid cho current attempt closure |
| LIVE validation phụ thuộc | `RETIREMENT_DEPENDENCY_LIVE` trước closure dispatch |
| Exact admitted successor không handoff | Existing successor path vẫn retire |
| Unadmitted/duplicate/conflicting successor | Fail closed, không elect bằng ID/time |
| Plan hợp lệ rồi proof/HEAD/attempt đổi | Apply stale/revalidation failure, zero write |
| LIVE attempt count 256, valid handoff | Retirement frees đúng một slot; fresh create kế tiếp hợp lệ |
| Archived attempt sau closure | Không current/execute; explicit retry vẫn cần current lease authority |

Capacity proof phải dùng production `LIVE_RECORD_LIMIT = 256` parity và có thể thêm
injected small-limit fixture để giữ runtime hữu hạn. Verification dùng hard timeout
`120s`, heartbeat tối đa `15s`, process-tree kill và zero automatic retry.

## AC2 exact implementation boundary

Expected non-generated scope:

- `.agents/_tools/multi_agent_orchestration/retirement.py`;
- một focused attempt-handoff driver mới;
- `.agents/_tools/multi_agent_orchestration/topology.json`.

Generated scope là `.agents/_manifest/base-release-manifest.json` trong manifest-only
commit. Nếu AC2 vượt 500 positive source/test lines, 20 case, một behavior concern
hoặc cần sửa canonical Context handoff schema/domain, phải `STOP_AND_SPLIT` hoặc
`STOP_AND_REPORT` theo frozen condition; không nới contract âm thầm.

## Adversarial challenge disposition

- Mission fit: closure giải phóng bounded LIVE capacity và giữ continuity mà không
  đổi safety/currentness lấy throughput.
- Không circular acceptance: contract prose chỉ là authority input; AC2 phải có
  behavioral state/hash/Git/runtime oracle độc lập.
- Outcome đo được: exact receipt bytes, commit reachability, timestamp ordering,
  LIVE/HISTORY membership và live count đều có deterministic assertion.
- Scope hữu hạn: không database, event sourcing, background GC, generic handoff
  redesign hoặc non-Git mode.
- Invariant enforce được: Context validator sở hữu receipt validity; orchestration
  retirement sở hữu closure dispatch và revalidation dưới lock.
- Không suy diễn product truth: Genesis chỉ cung cấp continuity/safety invariants;
  exact alternative và temporal rule đến từ frozen Team Lead authority cùng current
  repository evidence.

Kết luận AC1: repository evidence không phản bác causal model và không có `NEW_ROOT`.
AC2 được phép bắt đầu sau AC1 Final Review/handoff; source behavior hiện hành chưa đổi.
