# W6 BR5-LC lifecycle decomposition plan

Trạng thái: authority phân rã bounded cho node `LC` trong BR5. Parent graph, phase
boundary và resume gate vẫn thuộc
[W6 bloat containment plan](w6-bloat-containment-plan.md).

## Boundary và checkpoint

LC0 là inventory/documentation-only tại base
`63981c9e1d357b89b1daee30a18b79434933d05b`, sau TX terminal receipt
`handoff-2193cab3878dab418a5b560c`. LC0 không sửa source, test, schema, manifest
payload hoặc release state. Kết quả challenge là `STOP_AND_SPLIT`: hai nhãn parent
LC2 và LC4 đều vượt một concern/capacity boundary, nên năm nhãn parent trở thành bảy
executable child tuần tự:

`LC1 -> LC2a -> LC2b -> LC3 -> LC4a -> LC4b -> LC5`.

CL/X, legacy migration, P2a2b và hosted CI tiếp tục blocked. Mỗi child chỉ mở sau
terminal handoff và Context Memory refresh của predecessor.

## Inventory tái lập

| Surface | Baseline đã đo |
| --- | --- |
| Public owner | `_tools/agent_os_lifecycle.py`, `1.790` physical line, `50` top-level function, `1.609` function-line |
| Shared facade core giữ lại | `load_json`, `dump`, `sha256_bytes`, `sha256_file`, `canonical_sha256`, `utc_now`, `git_output`; constants/imports và CLI entrypoint |
| Import consumers | verify-manifest, routing sync, package release, migrate, domain, CLI, continuity và genesis fixtures import public names; MCP/evals/update fixtures gọi CLI |
| Existing drivers | release provenance `10` case; update planner `4`; update transaction `2`; cross-project/release/migration suites là read-only regression |
| Topology | Chưa có `lifecycle/` hoặc domain topology; root index hiện có bốn domain |
| Root cardinality | Direct `_tools` giữ `110`; implementation/shard mới phải nested một tầng |

Inventory consumer không tìm thấy facade-level monkeypatch. Compatibility authority
vì vậy là public import identity/signature/output và CLI contract hiện hữu; không tạo
reverse import hoặc wrapper phức tạp để hỗ trợ hành vi chưa tồn tại.

## Graph hữu hạn và capacity

| Child | Exact function family | Baseline | Ordered AST SHA256 | Module đích | Envelope |
| --- | --- | ---: | --- | --- | --- |
| LC1 | `ownership_policy`, `matches_scope`, `classify`, `symlink_within_release`, `collect_release_entries`, `collect_release_entries_at_commit`, `configured_remote_urls`, `verified_release_provenance`, `manifest_entries`, `verify_release_tree` | 345 | `8f87f3858e8ef784c30fb0dcad6a3ce76431ce21962bb444704e6eeb5d35f724` | `lifecycle/release_tree.py` | max 7 path; growth 480; module 390; shard 78; topology +12; 8 case |
| LC2a | `collect_application_entries`, `dirty_agent_paths`, `plan_update` | 133 | `fff50aa6ce8df65d8fab5297fb7fd10b34e62e2cc0ae570a5ddc592732fc0e21` | `lifecycle/update_planning.py` | max 5 path; growth 360; module 180; shard 168; topology +12; 8 case |
| LC2b | path/copy/remove/atomic JSON, backup/restore/digest, `apply_update`, `rollback_update` | 270 | `22097a7bcf08f6644a97e2269a4599a99a7853e0a40ff0629ad3d277f5e918b3` | `lifecycle/update_transaction.py` | max 5 path; growth 480; module 325; shard 143; topology +12; 8 case |
| LC3 | `verify_vendors`, `parse_frontmatter`, `validate_skills`, `verify_core` | 212 | `b4077a8d1bd38720723c1be020884d092edfa1c497dc340015caf8d6427b93fc` | `lifecycle/core_validation.py` | max 5 path; growth 440; module 260; shard 168; topology +12; 8 case |
| LC4a | binding normalization/digests plus path, secret, time, unique-list, pointer, binding/fingerprint and reason-code validators | 318 | `0a62a1e5c91d7a5742fd572f63476e741df3705a9fe8ee239b5d6f2ed2d0397d` | `lifecycle/binding_validation.py` | max 5 path; growth 480; module 365; shard 103; topology +12; 8 case |
| LC4b | `verify_adapter`, `verify_bridge`, `doctor` | 80 | `09a7146e0b43fdc32aa69c7a23da93bb494cbc46ec5dd8250ae7ac10033687c8` | `lifecycle/health.py` | max 5 path; growth 300; module 125; shard 163; topology +12; 8 case |
| LC5 | `purity_scan`, `build_manifest`, `build_adapter_fingerprint`, `main` | 216 | `74ef00d058ca827cd62e6962ea7238bef9ed104844764c35306ad4c2eca3052e` | `lifecycle/builders.py` | max 5 path; growth 440; module 265; shard 163; topology +12; 8 case |

`growth` là source/test addition, không lấy facade deletion để che addition. Mỗi
child có documentation ceiling `80`, data `0`, max file `2 MiB`. Module + shard +
topology không được vượt growth ceiling. Nếu không vừa exact envelope thì
`STOP_AND_SPLIT` trước mutation; không tăng ceiling, giảm case hoặc gộp child sau.

LC2 được tách giữa read-only inventory/plan và mutation/rollback transaction. LC4
được tách giữa pure binding contracts và health orchestration. Bảy child vẫn dưới
giới hạn tám executable node của decomposition contract.

### LC1 architecture checkpoint và bounded split

Inventory LC1 tại base `831fe516e43f27a0adfa6b6a8d8265a3eb7576a6` phát hiện
10 function release-tree phụ thuộc bốn helper chung còn nằm trong facade. Chuyển
nguyên AST sẽ phải reverse-import facade, duplicate helper hoặc vượt module ceiling.
LC1 vì vậy `STOP_AND_SPLIT` trước source mutation thành đúng hai leaf; toàn graph đạt
giới hạn tám executable node:

1. **LC1C — shared foundation/domain navigation:** chuyển và facade re-export
   `load_json`, `dump`, `sha256_bytes`, `sha256_file`, `canonical_sha256`, `utc_now`,
   `git_output`; ordered AST SHA256
   `473a65582302e5036be244bcfe7f27f900ea2c1054fd44494a48e915492a1b3d`.
   Scope gồm facade, `lifecycle/shared.py`, focused shard, domain topology, root
   index, file plan hiện tại và working manifest. Ceiling: `320` source/test growth,
   module `90`, shard `180`, docs `80`, đúng `8` case.
2. **LC1R — release tree/provenance:** giữ exact family/hash/module/envelope của row
   LC1, nhưng import helper một chiều từ LC1C. Chỉ mở sau LC1C terminal handoff và
   refresh; LC2a và phần còn lại vẫn blocked.

LC1R inventory tại base `4acf2a1a386db40455d34e774b23388a8cd668d8` replay
family ở cả base LC0, LC1 và HEAD, xác nhận 345 function-line nhưng sửa hash inventory
sai `725bc9…` thành `8f87f3…` theo cùng thuật toán newline-joined `ast.dump` đã dùng
cho LC1C. Ba global contract `FULL_COMMIT`, `FULL_SHA256` và
`FORBIDDEN_UPDATE_SCOPES` được chuyển tới `lifecycle/shared.py`, rồi facade và
release-tree owner cùng import một chiều; không duplicate constant hoặc reverse-import.
Scope LC1R có sáu non-generated path, ceiling gốc `480` và tám case không đổi.

LC2a inventory tại base `67a298cb009dcc839e49d9740248bdf679fb543b` replay cùng
thuật toán trên LC0, LC1, LC1R và HEAD, xác nhận family ổn định `133` function-line
nhưng sửa hash plan sai `f05f14…` thành `fff50a…`. Architecture challenge không có
blocker: owner mới import một chiều từ release-tree/shared, giữ direct facade identity,
read-only CLI semantics và protected-state boundary. Scope dùng đúng năm non-generated
path, trong đó plan hiện tại là durable remediation; không thêm impacted proof thứ sáu,
không đổi ceiling `360` hoặc mở LC2b.

LC2b inventory tại base `d7eaa8c1e9ce8561a8dd1703867e4f9e41cbabb2` replay cùng
thuật toán trên LC0, LC1, LC1C, LC1R, LC2a và HEAD, xác nhận family ổn định `270`
function-line nhưng sửa hash plan sai `8e444a…` thành `22097a…`. Architecture
challenge phát hiện transaction gọi `verify_core` thuộc LC3 chưa mở; owner vì vậy
dùng callback binder fail-closed được facade compose sau định nghĩa verifier, không
reverse-import facade, duplicate Core validation hoặc đổi thứ tự phase. Scope dùng
đúng năm non-generated path, giữ ceiling `480`, tám focused case và tiếp tục block LC3.

LC3 inventory tại base `ef7f31ac3f1cbd3aa4b1a0bc1bcda6dce6404da3` replay cùng
thuật toán trên các checkpoint LC0, LC1, LC1C, LC1R, LC2a, LC2b và HEAD, xác nhận
family ổn định `212` function-line nhưng sửa hash plan sai `83b094…` thành
`b4077a…`. Architecture challenge không có blocker: owner mới chỉ import một chiều
từ release-tree/shared, facade re-export direct identity và tiếp tục compose callback
binder của LC2b để giữ live verifier. Scope dùng đúng năm non-generated path, giữ
ceiling `440`, tám focused case; LC4a và các child sau vẫn blocked tới terminal handoff.

LC4a inventory tại base `e32c5f164fa034131b8d02c8990ae88834b5bf2d` replay trên
tám checkpoint từ LC0 tới LC3, xác nhận mười validator ổn định `318` function-line
nhưng sửa hash plan sai `007720…` thành `0a62a1…`. Architecture challenge không có
blocker: owner mới import một chiều từ shared, facade giữ direct identity và các
consumer health/builder không đổi. Scope dùng đúng năm non-generated path, ceiling
`480`, tám focused case; LC4b/LC5 vẫn blocked tới terminal handoff.

LC4b inventory tại base `23cae4fedcda2a60289b045cc2d86ea3c12079fa` replay trên
chín checkpoint từ LC0 tới LC4a, xác nhận ba health orchestrator ổn định `80`
function-line nhưng sửa hash plan sai `caab01…` thành `09a714…`. Architecture
challenge không có blocker: owner mới import một chiều từ core-validation,
binding-validation và Genesis source/projection, còn facade giữ direct identity.
Doctor precedence, project-root semantics, Genesis disclosure và CLI/MCP parity được
khóa bằng tám focused case. Scope dùng đúng năm non-generated path, giữ ceiling `300`;
LC5 vẫn blocked tới terminal handoff và refresh của LC4b.

LC5 inventory tại base `51bb51f087c45d2ff9268f0ecac6c8bbe09ce3cb` replay trên
mười checkpoint từ LC0 tới LC4b, xác nhận bốn builder/CLI function ổn định `216`
function-line nhưng sửa hash plan sai `6d7bbf…` thành `74ef00…`. Architecture
challenge không có blocker: owner mới import một chiều từ toàn bộ owner đã mở,
facade giữ direct identity và CLI entrypoint, không có consumer monkeypatch cần
callback binder. Formatter-scoped exact transfer giữ nguyên AST/text family và đưa
module về `261/265`; worst-case module + shard + topology là `431/440`. Scope dùng
đúng năm non-generated path, tám focused case và không mở CL/X hoặc hosted CI.

## Scope và dependency contract

LC1 là umbrella duy nhất tạo domain navigation. Exact writable scope ban đầu gồm:

1. public facade;
2. `lifecycle/release_tree.py`;
3. `lifecycle/test_release_tree.py`;
4. `lifecycle/topology.json`;
5. `_tools/module-topology-index.json`;
6. một impacted exact-domain proof nếu inventory LC1 chứng minh;
7. working manifest generated/release state nếu Core refresh yêu cầu.

LC2a–LC5 chỉ sở hữu facade, module mới, nested focused shard và domain topology;
path thứ năm chỉ được thêm khi inventory của child chứng minh impacted proof cụ thể.
Generated task/context/projection/receipt và working manifest được kê riêng theo
class, không dùng để mở rộng non-generated source scope. Các driver lớn hiện hữu là
`NO_APPEND`; parity mới nằm trong nested shard có selector, progress và case ID ổn
định.

Facade dùng direct re-export để `from agent_os_lifecycle import <public-name>` vẫn
trả cùng function object với owner module. Signature, defaults, CLI flag, exit code,
JSON shape, ordering và reason precedence phải giữ nguyên. Owner module không import
ngược facade. Dependency direction cố định:

```text
release_tree <- update_planning <- update_transaction
release_tree <- core_validation <- health
binding_validation <- health
release_tree/core_validation/binding_validation/health/update_* <- builders
agent_os_lifecycle facade -> mọi owner đã mở
```

Trong thời gian extraction, function chưa chuyển tiếp tục gọi facade re-export.
Sau khi chuyển, cross-owner call dùng import một chiều đã khai trong topology. Không
đổi public path, không thêm package requirement và không tăng direct `_tools`
cardinality.

## Risk controls và acceptance chung

| Risk | Control bắt buộc |
| --- | --- |
| Git tree/provenance đổi byte hoặc order | ordered AST/signature proof, symlink/export attributes và exact HEAD fixtures |
| Public import hoặc CLI bị gãy | facade-owner identity, direct-import consumers, CLI flags/exit/JSON parity |
| Update chạm application-owned state | plan hash, protected digest, injected failure và byte-exact rollback |
| Core/vendor/skill validation đổi precedence | malformed lock/frontmatter/manifest cases và exact reason order |
| Binding lộ secret hoặc nhận path xấu | relative-path, timestamp, pointer, digest và redaction adversarial cases |
| Doctor/build command tự mutation | `--confirm` boundary, purity proof, no push/deploy và manifest atomicity |
| Facade nhỏ nhưng graph khó tìm | stable entrypoint + one-hop root index + domain topology |

Mỗi child phải có Capacity admission, architecture challenge, Final Review, content
commit, terminal handoff và refresh riêng. Verification tối thiểu gồm focused shard,
relevant existing regression, CLI/MCP/direct-import proof, Ruff/format/Pyright exact
scope, manifest provenance, portable paths, root cardinality và lifecycle/Core/Adapter.
Mọi executable command dùng timeout `120s`, heartbeat tối đa `5s`, process-tree kill
và zero automatic retry. Hosted GitHub Actions chỉ `workflow_dispatch`; LC không gọi.

## LC0 verdict và exact next

LC0 Final Review: **PASS_AFTER_REMEDIATION**. Challenge đã tách LC2/LC4,
khóa dependency một chiều, re-export identity, root-index impact và budget từng
child trước source mutation. Capacity LC0: đúng một non-generated documentation
path, `121/260` dòng; source/test/data `0`. Governance và phase review `6/6`,
portable paths `12/12`, provenance `10/10`; lifecycle/Core/Adapter lần lượt
`BOUND`, `341/341`, `BOUND`, Context Memory `FRESH`. `23` historical handoff
reference không thể phục hồi vẫn là pre-existing nonblocking warning; LC0 không mở
rộng scope sang provenance migration. Không có source mutation hoặc finding mở.

Exact next sau terminal handoff và refresh của LC0 chỉ là claim/capacity replay LC1
trên refreshed base. LC2a–LC5 và mọi node ngoài LC vẫn blocked.
