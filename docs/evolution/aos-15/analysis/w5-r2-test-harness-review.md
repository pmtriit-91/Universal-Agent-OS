# AOS15-W5 R2 — Final Review test harness

Trạng thái: **PASS_AFTER_REMEDIATION**

Task: `aos15-w5-r2-test-harness`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Rescue plan:
[`w5-rescue-plan.md`](w5-rescue-plan.md).

Verification:
[`aos15-w5-r2-test-harness-verification.json`](../evidence/aos15-w5-r2-test-harness-verification.json).

## Kết luận

Mega-test 2.411 dòng đã được tách thành supervisor 880 dòng, năm shard vật lý và
support module 277 dòng. Shard lớn nhất có 776 dòng. Mỗi shard chạy trong process
riêng, có hard timeout tối đa 120 giây, heartbeat 5 giây, emit scenario cùng case ID
trước thao tác dài, fail-fast và không auto-retry.

Toàn bộ 83 case hiện hành được giữ lại. Đây là baseline thực của monolith hash
`69f479f1...`, được inventory bằng AST trước khi tách; con số `78` trong historical
verification không còn bind current source. Aggregate cuối đạt `83/83`; tập case
khớp exact baseline
`a1348e12a9e7777c20bcc857a6f4ec7eea69d9675e822976a9391d0948e837be`
và ordered registry hash là
`c55ed233053776e5d4e62f8a58943c63bf3ceda1bfcd8de8f888b88b163b27f8`.

Năm shard hiện có import tường minh và có thể được import/gọi trực tiếp mà không cần
supervisor inject namespace. `py_compile`, Ruff `F821`, Pyright exact-target và
representative direct-module call đều sạch. Đây là lý do các dấu đỏ trong IDE được
đóng bằng static evidence, không chỉ bằng runtime path của supervisor.

R2 không sửa production service, CLI, schema, policy, manifest hoặc historical
evidence. Hash của các path frozen vẫn khớp R1 inventory. Kết quả này là
characterization baseline cho P3, không phải W5 closeout hoặc verified release.

## Cấu trúc shard

| Shard | Case | Final runtime | Timeout | Retry |
| --- | ---: | ---: | ---: | ---: |
| `retention-archive` | 17 | 4,066 giây | 120 giây | 0 |
| `path-security` | 9 | 15,601 giây | 120 giây | 0 |
| `cli-integration` | 2 | 4,134 giây | 120 giây | 0 |
| `export` | 32 | 23,953 giây | 120 giây | 0 |
| `restore` | 23 | 53,273 giây | 120 giây | 0 |
| **Aggregate** | **83** | **101,027 giây cộng dồn** | **theo shard** | **0** |

Shard chậm nhất là `restore`, còn biên hơn 66 giây so với hard timeout. Không shard
nào im lặng quá heartbeat window trong run cuối.

## Cách chạy

```text
python3 .agents/_tools/test-continuity-portability.py --list-shards
python3 .agents/_tools/test-continuity-portability.py --shard export
python3 .agents/_tools/test-continuity-portability.py --group restore
python3 .agents/_tools/test-continuity-portability-export.py
python3 .agents/_tools/test-continuity-portability.py
python3 .agents/_tools/test-continuity-portability.py --self-test-timeout
ruff check --select F821 .agents/_tools/test-continuity-portability*.py .agents/_tools/test_continuity_portability_support.py
pyright --project .agents/_tools/test-continuity-portability.pyrightconfig.json --outputjson
```

Không truyền selector sẽ chạy aggregate theo thứ tự cố định. Timeout hoặc failure sẽ
dừng selection tại shard hiện tại; supervisor không retry. Progress đi qua `stderr`,
còn JSON result cuối đi qua `stdout`, nên automation có thể lưu receipt mà terminal
vẫn quan sát được tiến độ.

Pyright mặc định auto-exclude `.agents/**`; vì vậy R2 dùng config exact-target và bắt
buộc `filesAnalyzed == 7`. Exit code `0` với `0 files` không được tính là pass.
Full Ruff chỉ còn `EXE001` do các file có shebang nhưng giữ mode `0644`, đúng convention
hiện hữu của repository; undefined-name gate `F821` và full rule set với
`EXE001` được loại trừ đều pass.

## Guard P2 được giữ nguyên

- `path-security` giữ toàn bộ guard symlink/reparse cho runtime, plan, staging, lock,
  archive, receipt và bounded descriptor read.
- `export` giữ exact Git provenance, byte preservation, privacy signature, path
  traversal/drive/UNC, bundle symlink, forged catalog và cleanup failure.
- `restore` giữ provider-authorized target, Core verify-only, backup-before-write,
  durable rollback-ready backup, exact rollback và false-receipt cleanup.
- `cli-integration` vẫn chứng minh bounded JSON ingress và delegation tới canonical
  portability service.
- `retention-archive` giữ no-delete, confirmation, hold, deterministic manifest,
  durable receipt và schema/runtime parity.

Aggregate có 0 failed case và 0 harness error. Sáu gate W6 vẫn là non-executable
metadata, không được đổi thành pass.

## Final Review findings

### `W5-R2-F01` — parity mới chỉ dựa vào count

Mức ban đầu: `material`.

Draft supervisor kiểm `83` và registry sinh từ shard, nhưng hai bên có thể cùng drift
mà không phát hiện một case bị thay. Remediation bind SHA-256 của tập 83 case gốc và
aggregate chỉ pass khi count, uniqueness và hash cùng khớp.

Trạng thái: **resolved**.

### `W5-R2-F02` — chạy file shard trực tiếp có thể no-op

Mức ban đầu: `material`.

Draft đầu chỉ cho phép `--shard` qua entrypoint; gọi file shard vật lý trực tiếp sẽ
parse rồi thoát `0` mà không chạy test. Mỗi shard hiện delegate ngược về supervisor
cùng selector của nó. Direct run `cli-integration` đạt `2/2`.

Trạng thái: **resolved**.

### `W5-R2-F03` — timeout Windows chưa kill toàn process tree

Mức ban đầu: `material`.

POSIX dùng process group; Windows dùng `taskkill.exe /PID <pid> /T /F` có timeout 5
giây và fallback terminate/kill. Local timeout probe kill intentional sleeper sau
1,084 giây, báo đúng scenario/case, một attempt và zero retry.

Trạng thái: **resolved trong source và local runtime**. Hosted Windows chưa được
witness nên không có Windows runtime claim; follow-up `W5-R2-FU01` thuộc R5 nếu
closeout cần claim đó.

### `W5-R2-F04` — completion vượt budget mặc định tám path

Mức ban đầu: `material`.

Task dùng 17 physical path: tám path kỹ thuật/static gồm supervisor, năm shard,
support module và Pyright config; chín path còn lại là review, evidence và authority
synchronization đã khai trong task scope. Chủ sở hữu đã cấp quyền thực thi toàn bộ
R2. Escalation được ghi rõ thay vì âm thầm nới production scope; không production,
schema hoặc manifest path nào được thêm vào R2.

Trạng thái: **resolved bằng consolidation và explicit budget escalation**.

### `W5-R2-F05` — shared fixture load nằm ngoài timeout

Mức ban đầu: `material`.

Draft supervisor import W4 fixture ở parent process trước khi tạo worker, để lại một
cửa sổ chưa được timeout bảo vệ. Runtime hiện chỉ load W4 bên trong worker sau
`supervisor_start`, emit `worker_boot` trước fixture load và tính toàn bộ thời gian
này vào hard timeout của shard.

Trạng thái: **resolved**.

### `W5-R2-F06` — shard phụ thuộc dynamic namespace injection

Mức ban đầu: `material`; finding này đã reopen R2.

Cả năm shard ban đầu dùng tên không khai báo và chỉ chạy vì supervisor inject toàn bộ
`globals()`. `py_compile` và direct entrypoint delegation không quan sát được defect
nên runtime vẫn xanh trong khi Pylance báo hàng trăm lỗi. Baseline Ruff `F821` ghi
285 diagnostic.

Support chung hiện nằm tại
`.agents/_tools/test_continuity_portability_support.py`; từng shard import tường minh
stdlib, production dependency, context và helper cần dùng. Supervisor chỉ import
`initialize_w4`, không còn sao chép globals vào module. Static gate cuối đạt Ruff
`F821` 0 diagnostic, Pyright phân tích đúng 7 file với 0 error/warning/info, và năm
representative direct-module call đạt `5/5` không `NameError`.

Trạng thái: **resolved**.

### `W5-R2-F07` — leader thoát nhưng descendant giữ pipe có thể treo supervisor

Mức ban đầu: `blocker`; finding do independent source review phát hiện.

Vòng giám sát cũ chỉ kiểm timeout khi leader còn sống. Nếu leader thoát nhưng
descendant giữ stdout/stderr pipe, supervisor có thể chờ vô hạn; process-tree cleanup
cũng return sớm. Timeout check hiện độc lập với `poll()`, heartbeat có
`worker_exited`, POSIX luôn signal original process group và Windows luôn thử bounded
`taskkill /T /F`.

Dual self-test hiện kiểm cả leader còn sống và parent thoát sau khi spawn descendant
30 giây. Hai probe đều `timed_out=true`, `streams_closed=true`, một attempt, zero
retry và hoàn tất khoảng 1,1 giây; không còn sleeper sau test.

Trạng thái: **resolved**.

## Review toàn scope

| Mặt review | Kết quả |
| --- | --- |
| Objective và scope | PASS — chỉ test/static surface cùng R2 review/evidence/authority |
| Case parity | PASS — 83 unique ID, exact baseline set hash |
| Module isolation | PASS — explicit imports, no namespace injection, direct calls `5/5` |
| Backward behavior | PASS — toàn bộ characterization case hiện hành xanh |
| Security/privacy | PASS — P2 guards và synthetic secret fixture giữ nguyên |
| Failure/recovery | PASS — dual timeout self-test, process-tree kill, fail-fast, zero retry |
| Portability | PASS có giới hạn — local macOS witnessed; Windows source path chưa hosted witness |
| Cost/complexity | PASS — supervisor 880 dòng; shard lớn nhất 776; support 277 |
| Authority | PASS — historical evidence không bị sửa hoặc dùng làm current proof |

Không còn blocker hoặc material finding trong scope R2. Kết quả Final Review:
**PASS_AFTER_REMEDIATION**.

## Next action

R2 đã complete. R3a là task kế tiếp theo plan nhưng chưa được claim; không bắt đầu
production extraction trong transaction R2, không rebuild manifest và không cập nhật
historical W5 closeout evidence. Lifecycle và Context Memory chỉ được refresh/seal ở
R5 trên source freeze, nên W5 tổng thể vẫn `REMEDIATION_REQUIRED` và W6 vẫn bị chặn.
