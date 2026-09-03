# Handoff AOS17-R2.5 — Canonical mutation-target closeout

Ngày: 2026-09-03

Trạng thái: **AOS-17 R2.5 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.5 AUDIT**

Đây là terminal implementation handoff của bounded lane AOS17-R2.5, không phải phase
acceptance hoặc release promotion. Team Lead giữ quyền post-R2.5 audit trên exact
final HEAD trong `CODEX_AOS17_R2_5_FULL_GOAL_RETURN`. AOS-18 chưa mở; hosted proof
tiếp tục deferred-owned sang AOS-19.

## Authority và review gate

- Full Goal packet: `TL-AOS17-R2.5-FULL-GOAL-FINAL-2026-09-01`; exact start HEAD
  `c7d34ed3de9262d32c568bded70e968dba29ee9e`; packet SHA-256
  `95a9d39394d1f070d1db49d2e6a1ac80cfec1e910ecacdd5b28e4daad822f1f2`.
- Confirmed Genesis revision `2`, source SHA-256
  `51271d71e78ae0c669834b34c51bea45c441e24dd2db5851fede01f60bf056d9`.
- V2 evidence checkpoint `15cbe04f758c618e38fe9b3b7ae40b8f4853380f`;
  durable handoff `handoff-f34544404dfdf430b2ce5f1d`.
- C2 review checkpoint `34b82e0c11ef9a052ec4026e3ecc47639b4b764c`;
  durable handoff `handoff-66a7771c24ea3b235da49dd6`.
- C2 verdict là `PASS_AFTER_REMEDIATION`, Final Review `PASS`, `NEW_ROOT=false`.
  Reviewer relation là `correlated-self-review`; role count không được quảng bá
  thành independence.
- H1 chỉ đồng bộ năm documentation authority surfaces và canonical Context
  transaction; không mutate source, test, workflow hoặc release policy.

## Logical node matrix

| Node | Kết quả | Content commit | Durable handoff |
| --- | --- | --- | --- |
| S0 | Freeze causal graph, scope, STOP boundary và status ceiling | `9fce5fc4` | `handoff-97b59461f4dcd045b8191318` |
| C1 | Shared strict mutation-target grammar | `1cb2dffe` | `handoff-0613069758be073bfff827f5` |
| C1A | Reconcile generated manifest after Capacity split | `90223507` | `handoff-1c29e4df8783e8138e508366` |
| T1 | Transaction plan/apply/internal-commit enforcement | `c50f1882` | `handoff-fc2595ba6d0b429eae9377b5` |
| T1A | Align bounded transaction fixtures | `22bfc494` | `handoff-88caa4871879b0342a4dd6e6` |
| S1 | Service, recovery và certificate boundary alignment | `44f07f71` | `handoff-2bf2a380c1d1e42db62e9c0c` |
| B1 | Exact-256 unexpected-child explicit conflict | `4495a3a6` | `handoff-724ecf95e7eb51e9d0b8c77f` |
| V1 | Fresh O1–O16 focused verification | `6463e39d` | `handoff-df49eca562e616db96565cd3` |
| V2 | Integrated local regression/portability/package verification | `15cbe04f` | `handoff-f34544404dfdf430b2ce5f1d` |
| C2 | Fresh cumulative adversarial review | `34b82e0c` | `handoff-66a7771c24ea3b235da49dd6` |
| H1 | Human/machine terminal authority alignment | Git commit chứa artifact này | Canonical Context handoff theo sau content checkpoint |

C1A và T1A là mechanical Capacity splits trong cùng frozen concern. T1 đã
`STOP_AND_SPLIT` trước fixture mutation; không có `STOP_AND_REPORT`, root mới hoặc
authority-domain expansion.

## Canonical mutation-target contract

Canonical state mutation targets chỉ gồm:

```text
graph.json                  graphs/<graph-id>.json
lease.json                  leases/<lease-id>.json
attempt.json                attempts/<attempt-id>.json
validation.json             validations/<validation-id>.json
```

Plural form có đúng hai path components và filename stem phải bằng document record
ID. Nested plural, deep nested, shadow singular, singular-under-plural và extra depth
đều reject trước durable application mutation. Generic non-state nested transaction
giữ compatibility hiện hành. `state_record_kind()` vẫn tolerant để diễn giải
historical/recovery state; R2.5 không global-tighten classifier.

Enforcement dùng cùng shared contract tại:

- `contracts.py`: target classification/validation, document, certificate và
  retirement-receipt binding;
- `transactions.py`: plan, `_validate`, apply pre-runtime admission,
  `_prepare_certificate` và `_commit_record`;
- `service.py`: public plan/apply pre-guards;
- `recovery.py`: plan, candidate và apply fail-closed boundary;
- `graph_repair.py`: structured direct-child detector và bootstrap/repair route.

## Finding dispositions và compatibility

- F04: `REMEDIATED_IN_DECLARED_ENVELOPE`. Mutation mới không thể persist
  noncanonical state target/certificate/runtime transaction qua declared call sites.
- Same-ID certificate consequence:
  `DEPENDENT_CONSEQUENCE_PREVENTED_FOR_NEW_MUTATIONS`. Rejected noncanonical attempt
  không tạo certificate; same-ID canonical target vẫn admissible. Pre-existing
  target-mismatch certificate vẫn fail closed, không bị filter, bless hoặc migrate.
- F05: `DEPENDENT_REMEDIATED_IN_DECLARED_ENVELOPE`. Nested/unexpected direct child
  cộng exact 256 canonical graph trả `GRAPH_NONCANONICAL_STATE_CONFLICT`, không trả
  bootstrap-not-required; clean exact 256 vẫn bootstrap count-neutral.
- Recovery gặp historical noncanonical target trả
  `RECOVERY_NONCANONICAL_STATE_CONFLICT`, giữ current/backup bytes và không tạo
  receipt, certificate hoặc currentness mới.
- Direct-child detector chỉ enumerate direct entries, không traverse descendants.
  Clean 255 là below-capacity; clean 256 và historical 257+ đi đúng bootstrap/repair
  route; unexpected direct child luôn là explicit conflict.
- Start gate xác nhận `.agents/project/orchestration` không tồn tại; không có actual
  current application state cần delete, relocate, bless hoặc migrate.

## Fresh verification envelope

- Mandatory O1–O16: `16/16` trên `95/95` underlying driver case.
- Full orchestration: `936/936` trên `72/72` driver, attempt một, automatic retry
  `0`, timeout `0`.
- Closed-root regression: F01A `11/11`, F01B `5/5`, F03 `8/8`, F06 `7/7`, F02
  `18/18`.
- Root A: `32/32`, cross-version `4/4`; không tạo hoặc cần certificate `#4098`.
- Behavioral: `67/67`; portability `83/83` trên `11/11` shard; package/update/
  application-state preservation `13/13`.
- C2 fresh falsification: `113/113` trên `7/7` driver, zero retry/timeout,
  `PASS_AFTER_REMEDIATION`.
- Focused evidence:
  [`evidence/aos17-r2-5-focused-verification.json`](evidence/aos17-r2-5-focused-verification.json),
  SHA-256 `241bea1db8b8dbac635f307277e573de477d0eb85f2f52872c483fa882d665d9`.
- V2 evidence:
  [`evidence/aos17-r2-5-verification.json`](evidence/aos17-r2-5-verification.json),
  SHA-256 `2b6c070da610f09994b83c8990f91849ea6640b0cf9ffa679eddcaa1afaa53a1`.
- Cumulative review:
  [`analysis/cumulative-phase-review.md`](analysis/cumulative-phase-review.md) và
  [`evidence/cumulative-phase-review.json`](evidence/cumulative-phase-review.json).

Development tuple ban đầu ghi O8 `15/16` dù production driver `95/95`, vì oracle
đếm lock/empty runtime infrastructure directory như application artifact. Oracle chỉ
được sửa trên content tuple mới để đo durable non-lock file/transaction residue và
`GRAPH_CURRENT_MEMBERSHIP_REQUIRED`; không rerun cùng content, automatic retry `0`.

Runtime chỉ được claim **zero observed critical failure trong declared local evidence
envelope**; không suy thành guarantee ngoài sample.

## Claim limits và known risks

- `phase_complete=false`, `team_lead_acceptance=false`,
  `accepted_local_verified_baseline=false`, `verified_release=false`,
  `aos18_opened=false`, `published_or_deployed=false`.
- Hosted Ubuntu/macOS/Windows proof vẫn absent theo Owner Directive; owner là project
  owner, target là AOS-19 và R2.5 hosted dispatch count là `0`.
- Local/offline evidence không chứng minh malicious-filesystem-writer defense,
  distributed consensus, non-Git operation, arbitrary unbounded historical growth,
  real-host field maturity hoặc absolute safety.
- Direct graph-child enumeration có chi phí tuyến tính theo finite direct directory
  cardinality; R2.5 không claim arbitrary unbounded-history performance guarantee.
- Context doctor có `23` historical unrecoverable references từ AOS-13/AOS-14; đây
  là informational legacy warning, không phải current R2.5 error. Final Context phải
  `FRESH` và active task count `0` sau terminal handoff/refresh.
- Cumulative reviewer dùng cùng repository, platform, oracles và substantial
  context; Team Lead phải audit exact final HEAD trước mọi acceptance.

## Next action

Sau durable H1 Context handoff, canonical current-phase proposal, Context refresh và
final doctors/verifiers, trả `CODEX_AOS17_R2_5_FULL_GOAL_RETURN` để Team Lead audit
exact final HEAD. Không push, không dispatch hosted CI, không self-accept AOS-17 và
không mở AOS-18.
