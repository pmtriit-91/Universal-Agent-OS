# AOS-17 W6 — Remediation subplan cho local acceptance

Trạng thái: **ACTIVE SUBPLAN — planning task T3c**

## Authority và failure basis

Subplan này phụ thuộc durable handoff
`handoff-c34f9791f11bb4c2e964ce91`. T3b đã consume một tuple aggregate `66/67`:
`project-genesis-derived-lifecycle` là failure duy nhất, return code `124`, timeout
đúng default `30s`, process tree đã terminate, attempt một, zero retry. Portability
standalone không chạy theo fail-fast. Direct child sau đó pass `18/18` trong
`8.86s`; kết quả này chỉ loại assertion regression hiện hành, không chứng minh nguyên
nhân timing duy nhất.

Current source, registry và evidence xác minh:

- command/case semantics của Genesis lifecycle không cần đổi;
- registry case chưa khai báo `timeout_seconds`, trong khi Genesis transaction sibling
  và canonical lifecycle supervision contract dùng bounded `120s`;
- global default vẫn là `30s`, automatic retry vẫn bằng `0`;
- CI pattern đã versioned: bounded eval aggregate loại monolithic portability, sau đó
  portability aggregate chạy riêng dưới per-shard watchdog.

Không claim runtime defect, hosted/multi-platform proof, aggregate PASS, field maturity
hoặc AOS-18 authority từ các dữ kiện này.

## Workstream và dependency

Workstream: `W6-P1 integrated evidence`.

Dependency hữu hạn:

`T3c planning handoff → T3d lifecycle envelope handoff → T3e fresh composite handoff → W6-P2 cumulative review`.

Mỗi node phải có một active Context task, một base commit, một content checkpoint,
Final Review và handoff riêng. Failure tiêu thụ tuple của node; không rerun mù hoặc
nới scope/envelope trong cùng task.

## T3d — Explicit Genesis lifecycle eval envelope

Task ID: `aos17-w6-p1-t3d-genesis-lifecycle-envelope`.

Exact writable scope:

- `.agents/evals/agent-os-evals.json`
- `.agents/_manifest/base-release-manifest.json`
- `docs/evolution/aos-17/evidence/local-aggregate-verification.json`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Capacity Gate: xác minh case/command hiện hành, sibling precedent và exact four-path
   scope; dừng nếu cần đổi runner, child suite hoặc global policy.
2. Thêm duy nhất `timeout_seconds: 120` cho
   `project-genesis-derived-lifecycle`; không đổi command, expected result, global
   default hoặc retry.
3. Rebuild authorized working manifest với release ID riêng cho node.
4. Chạy một canonical selected eval invocation cho đúng case, attempt một, zero retry.
5. Chạy focused diagnostics/governance/Core/lifecycle checks, Final Review, content
   checkpoint và durable handoff.

Capacity envelope:

- `1` non-generated registry path + `1` generated manifest + `2` evidence/status path;
- ≤ `4` positive registry line, zero Python/source/test line;
- `1/1` executable case, ceiling `120s`, heartbeat `5s`, process-tree kill;
- zero hosted dispatch, zero automatic retry.

Acceptance:

- selected canonical eval `1/1`, return code `0`, `timed_out=false`, attempt `1`,
  automatic retry `0`;
- registry vẫn `68` case và chỉ target case đổi timeout từ implicit `30` sang explicit
  `120`;
- manifest/Core đủ entry, lifecycle `BOUND`, Genesis confirmed;
- evidence nói rõ credible alternative timing còn tồn tại và không claim assertion fix.

Verification và Final Review:

- parse JSON + registry selection;
- eval diagnostics contract, documentation governance và phase-review contract;
- Core manifest/lifecycle doctor;
- `git diff --check`, exact scope/capacity replay;
- verdict chỉ `PASS`/`PASS_AFTER_REMEDIATION` khi không còn blocker/material finding.

Handoff riêng phải bind exact content commit, selected invocation result, registry và
manifest SHA-256; T3e chưa eligible trước durable handoff này.

## T3e — Fresh composite local acceptance

Task ID: `aos17-w6-p1-t3e-composite-local-acceptance`.

Exact writable scope:

- `docs/evolution/aos-17/analysis/phase-decomposition-plan.md`
- `docs/evolution/aos-17/analysis/w6-local-acceptance-remediation.md`
- `docs/evolution/aos-17/evidence/local-aggregate-verification.json`
- `docs/context/current-status.md`

Subtasks hữu hạn:

1. Pin current Git head, registry SHA-256 và manifest SHA-256; xác minh T3d handoff.
2. Invocation A: chạy canonical bounded eval aggregate loại đúng
   `continuity-offline-portability`.
3. Chỉ khi A pass `67/67`, invocation B chạy canonical standalone portability
   aggregate dưới eleven per-shard supervisors.
4. Xác minh union cover đủ `68` registry ID, attempt/retry/timeout/result cho cả hai
   invocation, rồi replay Core/lifecycle/Genesis/Context doctors.
5. Final Review, content checkpoint và durable handoff; nếu failure thì
   `STOP_AND_SPLIT`, không rerun tuple.

Capacity envelope:

- `4` documentation/evidence path; zero source/registry/manifest mutation;
- ≤ `260` positive documentation/data line;
- invocation A `67` case; invocation B `83` portability case trong `11` shards;
- mỗi child/shard ceiling ≤ `120s`, trừ exact versioned restore-admission exception
  đã có authority; heartbeat `5s`, process-tree kill;
- attempt một cho từng terminal invocation, zero automatic retry, zero hosted dispatch.

Acceptance:

- A `67/67`; B `83/83`; union của A với excluded registry ID đúng `68/68`;
- không có unobserved failure, leaked descendant hoặc automatic retry;
- orchestration adversarial/portability shards vẫn được aggregate cover;
- Core/lifecycle/Genesis/Context doctors đạt `BOUND`/confirmed/`FRESH` tại checkpoint;
- claim chỉ là local declared envelope, không suy thành hosted/multi-platform/field
  maturity.

Verification và Final Review:

- compact terminal summaries của A/B và immutable tuple hashes;
- JSON/diff, documentation governance, phase-review contract;
- lifecycle/Core, Genesis và Context doctors;
- exact scope/capacity replay, claim-boundary challenge và zero unowned finding;
- handoff riêng mới mở W6-P2 Cumulative Phase Review Gate.

## Stop conditions

Dừng và split khi base/scope drift, case command hoặc result semantics phải đổi,
runner/global timeout/retry cần mutation, any invocation fail, process tree không bị
kill, observed paths/cases vượt envelope, doctor không đạt hoặc evidence không thể
phân biệt observed fact với inference. Không dispatch hosted và không mở AOS-18.
