# AOS17-R2.6 — Kế hoạch đóng canonical record-identifier admission

Trạng thái: **AOS-17 R2.6 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.6 AUDIT**

Authority packet: `TL-AOS17-R2.6-FULL-GOAL-FINAL-2026-09-03`.

Exact start HEAD: `44d069a5ea8a1cd343596020475dab39d4d07b23`.

Packet SHA-256:
`dfce1ae04d9462cca219abe7b1fdbac6294afb05f4d2c4f65073381eaf546613`.

Đây là parent coordination index, không phải implementation, acceptance hoặc phase
completion authority. Genesis, roadmap, current status, canonical task ledger,
source/runtime evidence, cumulative review và handoff tiếp tục giữ authority riêng.
Không push, không hosted dispatch và không mở AOS-18 trong goal này.

## Start gate và final adjudication

Start gate đạt trên `main` sạch tại exact start HEAD: Lifecycle `BOUND`, Genesis
revision `2` confirmed, Context Memory `FRESH`, active task count `0`, AOS-18
unopened. S0 được claim tại chính start HEAD với task
`aos17-r2-6-s0-governance-freeze`; claim transaction chỉ cập nhật canonical Context
ledger/projection trước content checkpoint.

Team Lead adjudication supersede R2.5 post-audit wait state như sau:

| Finding | Disposition vào R2.6 |
| --- | --- |
| R2.5 | `NOT_ACCEPTED` |
| F04 | `REOPENED_CONFIRMED`, HIGH acceptance blocker |
| F04 certificate-lineage consequence | không reopen bởi malformed-ID witness hiện tại; giữ regression floor |
| F05 | `REMEDIATED_PENDING_FINAL` |
| F01A, F01B, F03, F06, F02, Root A | closed subject to regression |
| NEW_ROOT | `NO` |

Fresh source/runtime evidence xác nhận strict direct-plural classifier mới chỉ kiểm
path shape và filename/document equality, chưa kiểm kind-specific ID schema.
`graphs/bad.json` với `graph_id=bad` có thể qua `plan()`; apply có admission tạo
runtime root và stable lock trước khi schema validation chặn, còn direct apply với
`admission=None` có thể persist malformed target và receipt. Public service validation
mạnh hơn không thay thế transaction defense boundary đã freeze.

## Frozen outcome và semantic ownership

R2.6 chỉ đóng phần còn lại của F04: state mutation target chỉ canonical khi cả path
grammar và bound record identifier đều canonical cho resolved kind.

```text
canonical orchestration-<kind>.schema.json
        ↓
shared kind-aware canonical identifier validator
        ↓
strict mutation-target validation
        ↓
transaction / service / recovery / certificate / retirement consumers
```

Không tạo tập hard-coded graph/lease/attempt/validation regex cạnh tranh. Validator
shared phải derive identifier contract từ schema hiện hữu. Nếu fresh evidence chứng
minh cách này không phù hợp về kỹ thuật thì `STOP_AND_REPORT`, không âm thầm đổi
architecture.

Canonical targets giữ nguyên:

```text
graph.json                  graphs/<canonical-graph-id>.json
lease.json                  leases/<canonical-lease-id>.json
attempt.json                attempts/<canonical-attempt-id>.json
validation.json             validations/<canonical-validation-id>.json
```

Direct plural cần đúng hai components, đúng plural root, canonical record ID và stem
trùng bound/document ID. Singular có explicitly bound malformed ID cũng phải reject.
Malformed ID dùng `ORCHESTRATION_STATE_TARGET_NONCANONICAL`; canonical-shaped
filename/document disagreement giữ
`ORCHESTRATION_TARGET_IDENTITY_MISMATCH`.

Mọi malformed state-ID plan/apply phải reject trước runtime root, stable lock,
transaction directory, backup/index/journal, application target, certificate,
receipt, currentness hoặc authority mutation. Với runtime hợp lệ đã tồn tại, exact
pre-existing snapshot phải không đổi.

## Preserved invariants và non-goals

- `state_record_kind()` vẫn tolerant cho historical interpretation/diagnostics.
- `nested/payload.json` cùng generic non-state JSON vẫn legal, không bị content-
  classify và không tự nhận state membership, inventory, certificate, currentness,
  readiness hoặc execution authority.
- Historical malformed/noncanonical recovery fail closed, preserve bytes, không
  auto-finalize/migrate/bless và không tạo certificate/receipt/currentness.
- Graph detector giữ direct-only/no document read/no recursion và 255/256/257+
  semantics; malformed direct child là explicit conflict. Shared ID validator được
  tái dùng nếu nằm trong bounded S1 scope.
- Không redesign certificate path/schema/lineage hoặc retirement.
- F05 không redesign; clean 256 vẫn count-neutral và unexpected direct child không
  được quay lại composition bootstrap-not-required + capacity-exhausted.
- Root A giữ `4096 progress → 4097 physical terminal reserve → NO #4098`.
- Không đổi F01A/F01B/F03/F06/F02, storage architecture, capacity policy hoặc replay.
- `TL-GOV-01` là separate bounded governance requirement trước AOS-18 activation,
  không thuộc production/source remediation R2.6.

## Finite execution graph

Parent có đúng tám executable node nên chỉ là coordination index:

```text
S0 → C1 → T1 → S1 → V1 → V2 → C2 → H1
```

Subplan authority:

- [implementation](aos17-r2-6-implementation-subplan.md): C1, T1, S1;
- [verification và closeout](aos17-r2-6-verification-closeout-subplan.md): V1, V2,
  C2, H1.

Chỉ một canonical task active tại một thời điểm. Mỗi production node phải freeze
exact writable scope, base commit, non-generated source/test estimate, focused case
budget, timeout/watchdog, checkpoint và handoff trước mutation. Capacity vượt trần
thì `STOP_AND_SPLIT`; mechanical successor không đổi semantic ownership.

## Capacity và execution discipline

- Một behavior concern/node; tối đa `500` positive non-generated source/test line,
  `12` non-generated path và `20` executable case/driver.
- Node chạm `.agents/_tools` phải replay `root_cardinality` từ resolved base;
  `.agents/_manifest/base-release-manifest.json` là generated scope riêng.
- Hard timeout `120s`, heartbeat tối đa `15s`, kill toàn process tree, attempt một,
  automatic retry `0`; aggregate trên mười phút phải shard.
- Hosted dispatch `0`; push `0` nếu không có authority riêng.
- S0 exact scope là ba plan/subplan, phase charter, roadmap và current status; source/
  test growth `0`, documentation growth tối đa `1200` line, `6` documentation path,
  hard timeout `120s`, Final Review và durable handoff độc lập.

Forecast trong subplan không tự cấp write authority. Canonical task claim của từng
node mới là exact write authority.

S0 Final Review đạt trên claim checkpoint `d6466319`: Capacity `ADMITTED` với
documentation growth `309/1200`, source/test growth `0/0`, đúng `6/6` declared path;
documentation governance `6/6`, phase-review contract `6/6` và `git diff --check`
đều pass. Đây chỉ là governance checkpoint cho C1 claim, chưa phải implementation.

## Challenge và rejected alternatives

- Full-document service validation không đủ vì normal plan, `_validate`, manually
  constructed hash-consistent plan và direct apply phải là independent defense.
- Hard-coded regex mới bị loại vì cạnh tranh schema authority và dễ drift bốn kind.
- Global strict `state_record_kind()` bị loại vì phá tolerant historical semantics.
- Content classification generic JSON bị loại vì mở rộng orchestration ownership.
- Certificate-only validation quá muộn so với zero-runtime-residue invariant.
- Recursive inventory, storage rewrite, cleanup/migration/blessing và capacity/
  certificate redesign đều ngoài authority.
- Black-swan focus: matching malformed stem/document, singular bound malformed ID,
  raw apply without admission, pre-existing runtime immutability, same-ID lineage,
  exact-256 detector composition và four-kind parity.

## STOP conditions và claim ceiling

`STOP_AND_REPORT` nếu cần global strict classifier, content classification, recursive
discovery, automatic legacy handling, certificate redesign, capacity/Root-A/F02
change, new authority domain, independent `NEW_ROOT`, AOS-18 authority hoặc breaking
reason-code change không thể giữ trong bounded scope.

Maximum H1 status:
`AOS-17 R2.6 REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD POST-R2.6 AUDIT`.

## Execution closeout

S0–C2 cùng các bounded mechanical T1 splits đã hoàn tất canonical claim, Capacity
admission, implementation/verification tương ứng, Final Review, content checkpoint,
durable handoff và Context refresh. H1 align năm documentation authority surfaces
cùng canonical Context projection đến đúng frozen ceiling.

- V1: O1–O16 `16/16`, `226/226` case trên `18/18` driver; current R2.5 focused
  regression `16/16`, `102/102`.
- V2: full orchestration `980/980` trên `74/74` driver; behavioral `67/67`;
  portability `83/83` trên `11/11` shard; package/update/application-state `13/13`.
- C2: fresh falsification `175/175` trên `11/11` driver, one attempt, zero automatic
  retry/timeout, verdict `PASS_AFTER_REMEDIATION`, `NEW_ROOT=false`, reviewer relation
  `correlated-codex-self-review`.
- F04 và dependent certificate-lineage consequence được remediate/prevent cho new
  mutations trong declared envelope; F05 được remediate trong declared envelope;
  closed roots cùng Root A không regression.

H1 không tạo acceptance authority. Team Lead post-R2.6 audit vẫn là next gate;
hosted dispatch và Codex push giữ `0`, Owner publication được ghi riêng, AOS-18 vẫn
unopened. `TL-GOV-01` và `STARTUP-OPT-01` tiếp tục là future/out-of-scope concerns.
