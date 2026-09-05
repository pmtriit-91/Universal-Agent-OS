# Process remediation — verification và execution

Owner: Codex. Terminal: `PARTIAL_COMPLETE_WITH_JUSTIFIED_DEFERRALS`.
Lifecycle: implementation đã kiểm chứng local; chờ Team Lead audit độc lập.
Concern: evidence xuyên phase về chi phí thực thi và điều phối executor.
Consumer: task `process-remediation-git-validation` trong [task ledger](../../.agents/project/context/active-tasks.json).
Base: `9b9dea8f802fdb6fbff96d9717fcfb530551a4d6`.
AOS-18 vẫn UNOPENED/paused; F01 không thuộc phạm vi.

## PR1 — Git validation

Outcome: giảm số lần tạo tiến trình khi kiểm tra commit trong một deep traversal,
giữ nguyên thứ tự predicate, error/warning và kiểm tra object mỗi lần sử dụng.
Không cache kết quả commit, không đổi ancestry, dirty-file check hoặc TTL.
Alternative memoize commit-exists bị loại vì có thể che object bị xóa giữa hai lần
kiểm tra; dùng `git cat-file --batch-check` với peel `^{commit}`.
Tiến trình chỉ sống trong traversal, timeout fail closed và không retry.

Acceptance: verdict đầy đủ bằng baseline trên cùng corpus; đếm logical predicates,
unique inputs, processes; negative/malformed/missing object, annotated tag, timeout,
process cleanup, service isolation và successive traversal. Các shard test riêng
không quá 20 case, timeout 120 giây; benchmark heartbeat 15 giây, watchdog 120 giây
kill các Git process đã đăng ký, không tự retry. Tổng verification tối đa 600 giây
cho task này; checkpoint là diff đã review, chưa phải canonical acceptance.
Snapshot implementation đầu tiên chưa có quyền Git. Owner sau đó cấp rõ quyền
commit/push; checkpoint và Context/task closeout dùng transaction hiện có.

Primitive admission trước mutation:

```json
{
  "need": {
    "paths": 7,
    "source_test_lines": 450,
    "cases": 20,
    "seconds": 600,
    "concurrency": 1
  },
  "envelope": {
    "max_paths": 12,
    "max_source_test_lines": 500,
    "max_cases": 20,
    "max_seconds": 600,
    "max_concurrency": 1,
    "allocated_concurrency": 0
  },
  "result": {
    "ok": true,
    "disposition": "admit",
    "reason_codes": [
      "CAPACITY_ADMITTED"
    ],
    "admission_sha256": "be95dcf57c2ff5ac05ff7696d7b7a6670f55eb18d40f40f2417bfc164b4fdf38",
    "remaining": {
      "paths": 5,
      "source_test_lines": 50,
      "cases": 0,
      "seconds": 0,
      "concurrency": 0
    }
  }
}
```

Envelope growth/root-cardinality (replay đúng base và paths):

```json
{
  "schema_version": 1,
  "base_commit": "9b9dea8f802fdb6fbff96d9717fcfb530551a4d6",
  "budgets": {
    "oversized_source_test_lines": 2000,
    "source_test_growth_lines": 500,
    "documentation_growth_lines": 350,
    "data_growth_bytes": 0,
    "max_file_bytes": 1048576
  },
  "paths": [
    {
      "path": ".agents/_tools/context_memory/git_batch.py",
      "artifact_class": "source-test"
    },
    {
      "path": ".agents/_tools/context_memory/evidence.py",
      "artifact_class": "source-test"
    },
    {
      "path": ".agents/_tools/context_memory/test_deep_batch.py",
      "artifact_class": "source-test"
    },
    {
      "path": ".agents/_tools/context_memory/test_commit_batch.py",
      "artifact_class": "source-test"
    },
    {
      "path": "docs/evidence/process-remediation.md",
      "artifact_class": "documentation"
    },
    {
      "path": ".agents/project/context/active-tasks.json",
      "artifact_class": "generated"
    },
    {
      "path": ".agents/project/context/context-manifest.json",
      "artifact_class": "generated"
    },
    {
      "path": ".agents/skills/project-memory/SKILL.md",
      "artifact_class": "generated"
    },
    {
      "path": ".agents/_manifest/base-release-manifest.json",
      "artifact_class": "generated"
    }
  ]
}
```

Generated task/projection là transaction do Context service tạo; không chỉnh tay
project-owned authority. Manifest là working baseline, không phải release claim.

## Kết quả

PR1 đã qua focused verification; chưa canonical acceptance.

| Chỉ số cùng corpus | Trước | Sau |
| --- | ---: | ---: |
| Deep traversal, giây | 66,3666 | 16,2821 |
| Tiến trình Git | 5.200 | 762 |
| Logical commit predicates | 4.440 | 4.440 |
| Unique commit input | 620 | 620 |
| `cat-file -e` / `--batch-check` processes | 4.440 / 0 | 0 / 1 |
| Errors / warnings | 0 / 23 | 0 / 23 |
| Process còn sống sau run | 0 | 0 |

Cùng 626 receipt, 3.983 evidence reference, 3.960 recoverable reference.
Toàn bộ serialized result (bao gồm valid receipts và chi tiết warning) bằng byte,
SHA-256 `c660307e65dc915f7211aa617d565d880821fa86b576d7adfea81ac26c7aa4d6`.
Đây là hai lượt native có instrument đếm Popen/predicate trên macOS/Python 3.14.6,
không phải p95, hosted, cross-platform hoặc số liệu tốc độ suy nghĩ của model.
Benchmark gọi `validate_handoffs()` trực tiếp, luôn deep; không so cache miss với hit.
Giảm 75,47% elapsed và 85,35% số process trong envelope này.

Reproduction: gọi `ContextMemoryService().validate_handoffs()` với wrapper đếm
`subprocess.Popen` và `evidence.commit_exists`; lưu result bằng sorted JSON, so byte
trước/sau trên cùng Git/corpus. Watchdog 120 giây, heartbeat 15 giây, zero retry.
Runtime script/metrics ở `.agents/_runtime/process-remediation/`, không thuộc release.

Focused checks: `test_commit_batch.py` 14/14, `test_deep_batch.py` 8/8,
`test_evidence_batch.py` 8/8, `test_deep_cache.py` 8/8, `test_deep_receipt.py` 5/5.
Commands dùng `python3 -B .agents/_tools/context_memory/<file>`.

Regression phát hiện và sửa: Git giữ replacement refs trong tiến trình batch;
fixture thêm replacement giữa traversal từng cho false-positive. Batch hiện dùng
physical objects (`GIT_NO_REPLACE_OBJECTS=1`); kiểm storage trước/sau mỗi request,
fallback về lệnh cũ với loose/packed/custom replacement hoặc storage không rõ.
Không cache absence của replacement hay existence verdict. Object bị xóa/khôi phục,
replacement đổi giữa exchange, tag peel và dirty current evidence đều được test.
Pipe chưa close được phát hiện qua ResourceWarning và đã sửa; mock timeout ban đầu
sai signature được sửa trước final test để thực sự kiểm timeout thay vì thread error.

Không claim atomic snapshot dưới arbitrary concurrent ref/storage mutation hoặc
ABA; ancestry/blob reader và transaction/currentness barrier hiện hành vẫn giữ vai
trò cũ. Fallback cho replacement/reftable/oversized packed refs ưu tiên semantics
hơn tốc độ. Batch không tạo authority cache xuyên task/session.


## Các workstep tiếp theo và admission

Năm workstep hữu hạn, cùng owner `codex`, cùng base ở trên; exact writable scope và
ownership thuộc task ledger. Đây không phải một claim gộp năm behavior concern.
Generated paths dùng cùng danh sách PR1; mỗi claim qua Context plan/apply riêng.

| Task suffix sau `process-remediation-` | Outcome | Need paths / source-test lines / cases / seconds |
| --- | --- | --- |
| `git-validation` | Git transport giữ evidence semantics | 7 / 450 / 20 / 600 |
| `validation-composition` | Routing reuse vendor/skill trong invocation | 2 / 150 / 8 / 120 |
| `executor-contract` | Handle, bounded output, reviewer intake | 3 / 0 / 0 / 120 |
| `genesis-composition` | Một fresh source doctor mỗi composition | 6 / 150 / 8 / 300 |
| `eval-integration` | Đăng ký ba regression shard | 1 / 0 / 3 / 120 |

Mỗi primitive dùng max paths 12, source/test lines 500, cases 20, seconds 600,
concurrency 1, allocated concurrency 0. Tất cả admission trả `CAPACITY_ADMITTED`.
Các số need là trần dự kiến trước mutation, không phải runtime measurement.
Workspace inventory cuối lấy union exact scopes của năm task và bốn generated paths
trong PR1; cùng base và growth budgets như PR1, bổ sung riêng data budget 2.048 byte
cho eval integration. Inventory union chỉ phục vụ closeout, không cấp scope cho task.
Root-cardinality giữ 40 direct files, không thêm exception. Không task nào vượt 12
non-generated paths, 500 source/test lines hoặc 20 case/driver.

PR2: `validate-routing-sync.py` lấy vendor/skill result từ chính `verify_core()` vừa
chạy. Khi `--skip-manifest` hoặc Core trả sớm vì manifest missing, standalone checks
vẫn chạy. Tests 5/5 giữ shape, failures, error order và revalidation mỗi invocation.
Logical vendor/skill evaluation trong default routing giảm từ 2 xuống 1 mỗi loại;
không bỏ standalone CLI hoặc CI check khác environment/oracle.

PR3: governance và executor workflow quy định giữ handle đến exit, phân biệt wait
với runtime, bounded reads, predicate-bound reuse và packet theo authority links.
Bỏ quota “ít nhất hai lỗi” và yêu cầu chứng minh tuyệt đối không thể có bug; giữ
counterexample, material dissent, critic relation và validation trách nhiệm parent.
Đây là behavioral contract của executor, không phải sửa mã nội bộ Codex harness.
Hiệu quả giảm reconstruction/lỗi điều phối ngoài các run đã quan sát chưa được định
lượng; cần pilot thật, không suy ra từ số rule hoặc số agent.

PR4: `GenesisService.health()` tự gọi source doctor mới rồi kiểm projection; không
nhận externally supplied health hay lưu verdict. Lifecycle, CLI, governed reasoning
và orchestration callers dùng cùng composition. Standalone `projection_status()`
vẫn tự kiểm source. Cumulative cProfile trên lifecycle: source doctor 2 → 1 calls,
4,3173 → 2,1445 giây; toàn doctor 5,2951 → 3,2554 giây trong hai run local này.
Toàn bộ source/projection JSON bằng baseline. Tests mới 5/5 gồm changed evidence,
missing source/projection và tampered projection. Các transaction mutation barrier
khác giữ nguyên, không reuse snapshot giữa plan/apply hoặc giữa invocation.

PR5: ba shard mới được đăng ký vào `.agents/evals/agent-os-evals.json`, chạy qua
runner có watchdog, heartbeat và zero retry hiện có; không tạo runner production mới.
Đăng ký chạy 3/3 PASS; sau sửa failure isolation, commit shard chạy lại 1/1 PASS.
Regression bổ sung: blob transport bị abort không được làm commit predicate trả
COMMIT_MISSING giả; hai channel giữ trạng thái lỗi riêng. Fixture Genesis ban đầu
so path `/var` với `/private/var`; đã sửa assertion theo resolved root của service.
Temporary eval spec ban đầu trùng ID authority bị runner từ chối trước execution;
đã sửa ID theo domain, không bypass validation hoặc automatic retry.

## Verification và Final Review

Acceptance mở rộng 9/9 shard PASS qua runner: Genesis health, derived lifecycle,
transaction/projection/recovery, adversarial/package boundary; governed authority;
orchestration authority và service transactions; Context evidence extraction và
handoff validation. Không timeout, không retry, mỗi shard có hard timeout 120 giây.
Source/test growth được kiểm bằng Capacity Gate; review toàn bộ diff gồm file mới,
caller parity, mutation boundaries, portability, privacy, docs placement và claim
ceiling. Đây là self-review correlated, Team Lead chưa canonical accept.

## Deferral có chủ sở hữu và gate

- Cross-task/session authority cache, tăng TTL hoặc thay full doctor bằng quick
  load: **REJECTED** trong remediation này; không có invalidation proof cho checker,
  object availability, worktree, task, permission và environment cùng lúc.
- Owner Codex, follow-up process-remediation sau Team Lead audit: bundle memory
  snapshot/tasks/handoff count chỉ khi profile đúng consumer chứng minh lợi ích và
  có parity test cho FRESH lẫn corrupt/invalid receipts. `receipts` tổng và số valid
  receipts không thể thay nhau trong degraded state; không thay API chỉ để giảm call.
- Owner Codex, cùng follow-up: current evidence dedup và batch ancestry cần input
  snapshot/budget proof riêng. 620 ancestry inputs còn lại là unique; không đổi sang
  unbounded history traversal. 23 legacy warning giữ nguyên, không sửa evidence cũ.
- Owner Team Lead, audit/pilot điều phối kế tiếp: đo false positive, lỗi bắt được và
  kết quả acceptance trên task thật; phân biệt independence theo claim/oracle.
  Chưa có dữ liệu để claim cải thiện “khả năng tư duy” hoặc lỗi scheduler của host.
- Hosted/cross-platform và release không thuộc claim local; AOS-18/F01 vẫn paused.

## Trạng thái bàn giao kỹ thuật

Owner đã cấp explicit commit/push authorization cho remediation; canonical acceptance
vẫn chờ Team Lead audit sau push. Closeout: kiểm final diff, commit implementation,
refresh Context, rebind năm task cùng owner, tạo handoff với committed evidence,
commit authority/projection, kiểm health và push fast-forward lên `origin/main`.
Generated scope bổ sung do refresh/handoff: hot/warm/cold stores nếu plan thực sự
thay đổi, task-ledger index, năm exact receipt và năm exact segment do planner sinh;
inventory từng plan trước apply, giữ chúng tách khỏi source/test. Không sửa engine,
roadmap, phase charter, AOS-18/PAR-02/F01 hoặc immutable historical evidence.
Diff `current-status.md` đã bỏ thay đổi ngày chung ở header; chỉ thêm block riêng của
process-remediation. Mọi nội dung phase có sẵn giữ nguyên byte so với base.

Diagnostics tại snapshot implementation trước Git closeout: lifecycle `BOUND`, Genesis `confirmed`, projection PASS; manifest
working-baseline 581 entries; integrity-routing, cumulative-review enforcement
fixture và documentation-governance fixture 3/3 PASS. Fixture PASS không phải phase
cumulative acceptance. Python/JSON syntax và `git diff --check` PASS.
Capacity union: source/test growth 487 dòng, data growth 719 byte; root direct files
40 → 40, approved exceptions rỗng, reason/offending paths rỗng. Docs nằm trong budget
350 dòng; không tính generated authority/manifest vào source/test growth.
Context doctor: `STALE / CONTEXT_EVIDENCE_UNCOMMITTED`, 0 errors, 0 conflicts,
7 stale references ở bốn path đã sửa, 23 historical warnings không đổi, 5 active tasks.
Snapshot trước Git authorization: 17 tracked paths sửa + 4 file mới; chưa commit/push.
Project-owned thay đổi chỉ là task ledger, Context manifest và Project Memory
projection do năm claim transaction sinh; hot/warm/cold và handoff cũ không bị sửa.

Team Lead cần audit độc lập: negative/failure parity của batch fallback và cleanup,
Genesis/CLI/orchestration authority composition, coverage khi manifest thiếu,
Capacity trên từng task cùng aggregate inventory, docs authority boundary, và
worktree checkpoint/currentness trước canonical acceptance. Không dùng report này
để mở AOS-18, thực thi F01 hoặc chứng minh hosted/field readiness.
