# AOS17-R2.7 — Kế hoạch đóng singular bound identity và recovery fail-closed

> **Cho agent thực thi:** Bắt buộc dùng workflow task claim → Capacity admission →
> TDD → verification → Final Review → content checkpoint → durable handoff cho từng
> node. Thực thi inline theo `superpowers:executing-plans`; không dispatch reviewer
> độc lập và phải công khai quan hệ `correlated-codex-self-review`.

**Mục tiêu:** Mọi mutation vào canonical singular orchestration state phải có bound
identifier hiện diện và canonical; recovery phải kiểm identity của đúng bytes liên
quan trước khi restore/delete/finalize.

**Kiến trúc:** Giữ schema `orchestration-<kind>.schema.json` làm canonical identifier
authority. Strict mutation preflight tái dùng schema-derived validator; recovery thêm
một document-aware identity boundary hẹp mà không đổi tolerant path classifier.

**Tech stack:** Python standard library, repository-local transaction/recovery
runtime, JSON evidence và Git/Context Memory governance.

**Spec:** Team Lead packet
`TL-AOS17-R2.7-FULL-GOAL-FINAL-2026-09-04`, SHA-256
`8cde74bed7c0e56a92dfb76526f616f394a31e86b6ffb640240dc75634bb11ec`.

Trạng thái: **AOS-17 R2.7 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.7 AUDIT**.

Exact start HEAD: `792da167a9672fb7a10ab9f63cc10758b7a7b1a0`.

R2.7 không accept R2.6, AOS-17 hoặc Local-Verified Baseline. Ceiling duy nhất sau
H1 là `AOS-17 R2.7 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.7 AUDIT`.
AOS-18 vẫn unopened; hosted dispatch và Codex push đều bằng `0` trong goal này.

## Fresh verification-before-action

Start gate trên `main` sạch đạt `HEAD == origin/main == exact start`, Lifecycle
`BOUND`, Genesis revision `2` confirmed, Context Memory `FRESH`, active task count
`0` và AOS-18 unopened. Isolated temporary runtime tái hiện:

- cả bốn singular target với required ID absent/null đều trả preflight success;
- `graph.json + {}` đi qua raw plan và apply không admission, persist `{}` cùng
  backup-index và applied receipt nhưng không tạo admission/readiness authority;
- recovery delete malformed create, restore canonical backup qua malformed current,
  và restore malformed backup; cả ba đều tạo recovery receipt;
- canonical interrupted singular state vẫn theo recovery semantics hiện hành;
- baseline R2.6 đạt `16/16` oracle, `226/226` focused case, timeout/retry `0`.

Causal model của packet vì vậy được xác nhận. Đây là phần còn lại của F04 và một
recovery consequence phụ thuộc cùng root; không có `NEW_ROOT`.

## Frozen semantics

Authority chain giữ nguyên:

```text
canonical orchestration-<kind>.schema.json
        ↓
shared schema-derived identifier validator
        ↓
strict state mutation identity preflight
        ↓
transaction / service / recovery / certificate / retirement consumers
```

- Canonical singular `graph.json`, `lease.json`, `attempt.json`, `validation.json`
  yêu cầu required kind-specific ID hiện diện và canonical.
- Absent, explicit null, wrong-kind-only, boolean, integer, object/list, empty hoặc
  malformed ID reject bằng `ORCHESTRATION_STATE_TARGET_NONCANONICAL`.
- Direct plural thiếu/null document ID tiếp tục ưu tiên
  `ORCHESTRATION_TARGET_IDENTITY_MISMATCH`; matching malformed stem/ID dùng
  `ORCHESTRATION_STATE_TARGET_NONCANONICAL`.
- Generic non-state JSON, gồm `nested/payload.json`, vẫn legal và authority-neutral.
- `state_record_kind()` và `classify_state_mutation_target()` vẫn tolerant/path-only.
- Recovery chỉ kiểm bytes của current/backup candidate liên quan đến action. Invalid
  singular bound identity trả `RECOVERY_NONCANONICAL_STATE_CONFLICT`, giữ nguyên
  current/backup và không tạo receipt, certificate, currentness hay blessing.

## Rejected alternatives

- Global strictification classifier/state kind bị loại vì phá historical path-only
  consumers.
- Hard-coded kind regex bị loại vì cạnh tranh schema authority.
- Full-record validation cho arbitrary JSON bị loại vì mở rộng ownership.
- Service-only hoặc certificate-only defense bị loại vì quá muộn so với zero-residue.
- Storage, certificate, retirement, capacity, Root A, F02, F05, recursive discovery
  và legacy migration redesign đều ngoài authority.

## Finite execution graph

```text
S0 → I1 → R1 → V1 → V2 → C1 → H1
```

Mỗi node có đúng một active task. Exact base và writable scope được đóng trong claim
và Capacity envelope ngay trước mutation; bảng dưới là immutable semantic allocation,
không tự thay thế executable claim.

| Node | Outcome | Exact provisional writable paths | Capacity / runtime | Acceptance và handoff |
| --- | --- | --- | --- | --- |
| S0 | Governance/evidence lock | ba R2.7 plan/subplan; phase charter; roadmap; current status | 6 docs, ≤1200 doc line, 0 source/test, 120s | start/causal/design lock; docs governance + diff check; handoff I1 |
| I1 | Strict singular ID preflight và transaction/service parity | `contracts.py`; `test_r2_7_singular_identity.py`; topology; generated manifest | 4 paths, ≤480 source/test line, ≤20 case, 120s | O1–O13 mutation floor; zero residue; handoff R1 |
| R1 | Document-aware recovery fail-closed | `recovery.py`; `test_r2_7_recovery_identity.py`; topology; generated manifest | 4 paths, ≤460 source/test line, ≤16 case, 120s | recovery A–D, four-kind parity, byte preservation; handoff V1 |
| V1 | Focused O1–O18 executable evidence | `test_r2_7_focused_verification.py`; R2.7 focused JSON; topology; generated manifest | 4 paths, ≤500 source/test line, 18 oracle, shard timeout 120s | O1–O18 pass, retry/hosted 0; handoff V2 |
| V2 | Integrated local regression | R2.7 verification JSON | 1 data path, ≤64 KiB, aggregate sharded | relevant orchestration + behavioral + portability + package/update/application-state pass; handoff C1 |
| C1 | Fresh cumulative adversarial correlated self-review | cumulative review Markdown + JSON | 2 paths, ≤480 doc line, ≤64 KiB | `PASS`/`PASS_AFTER_REMEDIATION`; `NEW_ROOT=false`; handoff H1 |
| H1 | Terminal authority/evidence/context alignment | current status; roadmap; charter; handoff; parent plan | 5 docs, ≤220 doc line, 120s; Context transaction separate | ceiling exact; doctors green; active task 0; no push/AOS-18 |

Nếu bất kỳ node vượt Capacity thì `STOP_AND_SPLIT` trước production mutation. Một
mechanical successor được phép giữ nguyên semantic ownership; không mở behavior domain.

## Execution outcome

S0–C1 cùng mechanical V1P split đã có bounded content checkpoint, Final Review và
durable handoff. V1 đạt O1–O18 `18/18`, `128/128`; V2 đạt effective direct
orchestration `1005/1005` trên `76/76` driver, behavioral `67/67`, portability
`83/83` trên `11/11` shard và package/update/application-state `13/13`. C1 fresh
falsification đạt `235/235` trên `15/15` driver, verdict
`PASS_AFTER_REMEDIATION`, `NEW_ROOT=false`. H1 chỉ terminal-align; Team Lead giữ
acceptance authority và AOS-18 vẫn unopened.

## Verification discipline

- Mỗi code node: viết test fail đúng causal witness, chạy RED một lần, implement nhỏ
  nhất, chạy focused GREEN và affected regression một lần.
- Driver dùng hard timeout, heartbeat tối đa `15s`, process-tree kill, attempt một và
  automatic retry `0`. Không rerun same content chỉ để lấy green.
- Node chạm `.agents/_tools` phải replay root-cardinality từ resolved base và rebuild
  `.agents/_manifest/base-release-manifest.json` bằng canonical manifest workflow.
- Claim “zero observed critical failure” chỉ áp dụng declared local envelope.
- Rollback là revert content checkpoint của node và canonical Context handoff; không
  tự cleanup/migrate state lịch sử.

## STOP conditions

`STOP_AND_REPORT` nếu cần global classifier/state-kind change, arbitrary JSON content
classification, recursive discovery, automatic legacy cleanup/blessing, certificate
path/schema hoặc retirement/capacity/Root-A/F02 redesign, breaking reason taxonomy,
new authority domain, `NEW_ROOT`, AOS-18 authority hay architecture ngoài singular
identity + dependent recovery. Divergent remote không rõ nguồn cũng phải dừng.
