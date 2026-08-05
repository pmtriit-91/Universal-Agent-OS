# W6 BR5-TX transaction decomposition plan

Trạng thái: authority phân rã bounded cho node `TX` trong BR5. Parent graph, phase
boundary và resume gate vẫn thuộc
[W6 bloat containment plan](w6-bloat-containment-plan.md).

## Boundary và checkpoint

TX0 là inventory/documentation-only tại base `6a578dedf27bff131d2c27e6a9fae61cf69f0d70`,
sau RS terminal receipt `handoff-9c07e569f4e599ea61990ceb`. Nó không sửa source,
test, schema, manifest payload hay runtime state. Kết quả là `STOP_AND_SPLIT`: TX1 và
TX2 đều chứa nhiều hơn một capacity-safe concern, nên năm nhãn parent trở thành bảy
executable child tuần tự:

`TX1a -> TX1b -> TX2a -> TX2b -> TX3 -> TX4 -> TX5`.

LC/CL/X, legacy migration, P2a2b và hosted CI tiếp tục blocked. Mỗi child chỉ mở sau
terminal handoff và Context Memory refresh của predecessor.

## Inventory tái lập

| Surface | Baseline đã đo |
| --- | --- |
| Public owner | `_tools/agent_os_continuity_transactions.py`, `1.710` dòng, `46` method service và `50` callable tổng |
| Shared facade core giữ lại | `__init__`, path/Git/binding/hash helpers: `67` method-line; facade re-export `strict_document` và public constants |
| Existing drivers | `test-continuity-transactions.py` `423` dòng, `16/16`; transaction-lock `170` dòng, `6/6` |
| Import consumers | `10` file: CLI/MCP và hai driver dùng service/constants; sáu portability/restore owner dùng `strict_document` |
| Topology | Chưa có `continuity_transactions/` hoặc domain topology; root index hiện có ba domain |
| Root cardinality | Direct `_tools` giữ `110`; mọi implementation/shard mới phải nested một tầng |

Hai baseline suite chạy dưới supervisor: transaction `16/16` trong `15.030s`, lock
`6/6` trong `10.846s`; timeout `120s`, heartbeat `5s`, process-tree kill và zero
retry. Đây là read-only baseline, không phải quyền append vào driver cũ.

## Graph hữu hạn và capacity

| Child | Exact method family | Baseline | Module đích | Envelope |
| --- | --- | ---: | --- | --- |
| TX1a | `valid_*`, `render_exact_diff`, `validate_plan` | 228 | `continuity_transactions/plan_validation.py` | tối đa 7 path, 480 growth, module 275, shard 180, topology +12, 8 case |
| TX1b | `validate_backup_index`, `validate_transaction_receipt` | 126 | `continuity_transactions/receipt_validation.py` | tối đa 5 path, 380 growth, module 165, shard 190, topology +12, 8 case |
| TX2a | migration registry, source inventory, critical/source path và descriptor helpers | 128 | `continuity_transactions/catalog_inventory.py` | tối đa 5 path, 400 growth, module 175, shard 190, topology +12, 8 case |
| TX2b | `initial_catalog`, `validate_target`, `projection_for` | 212 | `continuity_transactions/catalog_initialization.py` | tối đa 5 path, 480 growth, module 255, shard 190, topology +12, 8 case |
| TX3 | refresh/migrate catalog, change-set, create/init/refresh/migrate plan | 237 | `continuity_transactions/transition_planning.py` | tối đa 5 path, 480 growth, module 285, shard 175, topology +12, 8 case |
| TX4 | backup read/create, receipt read, repair và rollback planning | 174 | `continuity_transactions/recovery_planning.py` | tối đa 5 path, 440 growth, module 225, shard 190, topology +12, 8 case |
| TX5 | lock bridge, hash verify, restore, apply và transaction listing | 231 | `continuity_transactions/apply_engine.py` | tối đa 5 path, 480 growth, module 275, shard 190, topology +12, 8 case |

`growth` là source/test growth, không lấy facade deletion để che addition. Mỗi child
có documentation ceiling `80`, data `0`, max file `2 MiB`. Nếu module + proof không
vừa exact envelope thì `STOP_AND_SPLIT` trước mutation; không tăng ceiling, giảm case
hoặc gộp child sau.

## Scope và compatibility contract

TX1a là umbrella duy nhất được thêm domain navigation. Exact writable scope ban đầu
của nó gồm:

1. public facade;
2. `continuity_transactions/plan_validation.py`;
3. nested focused shard tương ứng;
4. `continuity_transactions/topology.json`;
5. `module-topology-index.json`;
6. restore target-analysis shard đang khóa exact root-domain set.

TX1b–TX5 chỉ sở hữu facade, module mới, focused shard và domain topology; path thứ
năm chỉ được thêm khi inventory của chính child chứng minh một impacted proof cụ thể.
Generated task/context/projection và working manifest được kê riêng, không tính làm
non-generated scope.

## TX1a inventory checkpoint và nested split

Inventory-only TX1a tại base `da0174694d630f71419dd70532e98cfbe114d7a0`
không sửa source/test. Sáu method chiếm đúng `228` dòng; ordered-group AST SHA256 là
`013b78aa46a4f2b72280af70c005eee9a5c079d51a2169aef62d6deecdd870a1`:

| Method | Dòng | AST SHA256 |
| --- | ---: | --- |
| `valid_time` | 8 | `0649338eede280cc56667fc9e7b6b93027b5fd68e8774c6934a3aae59ee00094` |
| `valid_hash` | 4 | `bdcc29820e5c66fd7c139c75386bb8c57a2cb85acd2861faada43c0e06c94387` |
| `valid_generation` | 2 | `13243fd42c4503deccf713d63d5f5449f6c14a62aac90d48966e380db1ecc6d2` |
| `valid_critical_set` | 7 | `b0c33fd1b286d5e4b520cd2880c600b06516da24a0c4ee287a32a1af2d88920a` |
| `render_exact_diff` | 20 | `a3593e7286af69aba3f82a540187517b6655465a3f425559dc154478d403c37f` |
| `validate_plan` | 187 | `fa8ac18b089fcdf15718c5245addd5ee28d9b2379da0e2e4967fe56c21c3c9cd` |

`validate_plan` dispatch qua `binding`, `project_path`, `target_bytes`, năm method
local và hai helper tương lai của TX2a (`critical_set`, `catalog_source_paths`). Nó
còn cần 32 contract symbol dùng chung. Contract baseline gồm `155` assignment/function
line, hash `e270208a21ee3bc542a9e14520a9a4063bbe01abe8c33e1aa7e7ce18c1da8e5a`;
riêng public `strict_document` có hash
`d4323d74b54285d2c316743a5bc37467800bea5329c6218cce0ed807130c0c9e`.
Giữ các symbol ở facade sẽ buộc reverse/circular import; chuyển contract và sáu
method cùng lượt sẽ vượt growth envelope. Vì vậy TX1a là `STOP_AND_SPLIT` thành hai
leaf tuần tự, không đổi parent graph:

1. **TX1a-C — contract/domain foundation:** đúng bảy writable path: facade,
   `continuity_transactions/contracts.py`, focused `test_contracts.py`, domain
   topology, root topology index, impacted restore target-analysis shard và working
   manifest. Ceiling: `440` source/test growth, module `225`, shard `160`, docs `80`;
   facade phải re-export exact public symbols và `strict_document`.
2. **TX1a-V — plan validation:** đúng năm writable path: facade,
   `continuity_transactions/plan_validation.py`, focused `test_plan_validation.py`,
   domain topology và working manifest. Ceiling giữ `480`, module `275`, shard `180`,
   docs `80`; exact tám case, signature/decorator/AST/reason order, identity/MRO và
   instance monkeypatch đều là blocking proof.

Mỗi leaf claim/generated state riêng và terminal handoff riêng. TX1a-V chỉ mở sau
TX1a-C refresh; TX1b và phần còn lại vẫn blocked. Nếu leaf vượt ceiling/path count
thì tiếp tục `STOP_AND_SPLIT`, không nới budget hoặc giảm proof.

TX1a inventory Final Review: **PASS_AFTER_REMEDIATION**. Challenge đã phát hiện
contract/validation không thể cùng nằm trong envelope mà vẫn giữ import một chiều;
nested split và facade re-export đã giải quyết blocker trước mutation. Capacity cuối
`ADMITTED`: documentation `41/80`, source/test `0`, data `0`; governance và phase
review `6/6`, portable paths `12/12`, provenance `10/10`, lifecycle/Adapter `BOUND`
và Core `324/324`. GitHub Actions không được gọi.

- Giữ nguyên flat import, `ContinuityTransactionService`, CLI/MCP command, public
  constants và facade-level `strict_document` identity; implementation có thể sang
  contract owner nhưng facade phải re-export vì sáu owner ngoài TX import trực tiếp.
- Mỗi module là standalone mixin/helper, không import ngược facade và không kế thừa
  sibling owner. Facade import một chiều; dispatch xuyên concern đi qua `self`.
- Focused proof khóa exact method AST/signature tại base của từng child, public
  identity/MRO, instance monkeypatch, return/reason precedence và source owner.
- Domain topology khai cả direct import lẫn dependency được gọi qua `self`. Shard
  kiểm tra required subset, không khóa equality khiến child sau phải sửa proof cũ.
- Hai driver hiện hữu là `NO_APPEND`; mọi parity mới nằm trong nested shard có selector,
  progress, watchdog và case ID ổn định.

## Risk controls và acceptance chung

| Risk | Control bắt buộc |
| --- | --- |
| MRO hoặc monkeypatch đổi dispatch | exact identity/MRO + instance patch proof cho từng owner |
| Root index phá restore proof | TX1a sửa impacted exact-domain assertion trong cùng claim |
| Plan/receipt validation đổi reason order | AST parity, malformed/rehashed/wrong-project cases và exact order |
| Migration làm mất critical set/unknown field | giữ C20, generation, provenance và reference-byte semantics |
| Backup/rollback vượt target | safe path/storage mapping, before-write backup và byte-exact restore |
| Apply treo hoặc lock rò | confirmation trước mutation, kernel lock exclusion/release, injected rollback |
| Facade nhỏ nhưng graph khó tìm | stable entrypoint + one-hop root index + domain topology |

Mỗi child phải có Capacity admission, architecture challenge, Final Review, content
commit, terminal handoff và refresh riêng. Verification tối thiểu gồm focused shard,
hai baseline suite read-only, impacted CLI/MCP/import proof, Ruff/format/Pyright exact
scope, manifest provenance, portable paths, root cardinality và lifecycle/Core/Adapter.
Mọi executable command dùng timeout `120s`, heartbeat tối đa `5s`, process-tree kill
và zero automatic retry. Hosted GitHub Actions chỉ `workflow_dispatch` và không được
TX gọi.

TX0 Final Review: **PASS_AFTER_REMEDIATION**. Challenge đã đưa root-index equality
proof vào exact TX1a scope, khóa `strict_document` ở facade, đổi topology assertion
sang required subset và đồng bộ max-file ceiling `2 MiB`. Capacity cuối
`ADMITTED`: documentation `108/160`, source/test `0`, data `0`; documentation và
phase-review `6/6`, portable paths `12/12`, manifest provenance `10/10`, lifecycle
`BOUND`, Core/Adapter `324/324`. GitHub Actions không được gọi.

Exact next sau terminal handoff của inventory này chỉ là claim/capacity replay
TX1a-C trên refreshed base. TX1a-V, TX1b–TX5 và mọi node ngoài TX vẫn blocked.
