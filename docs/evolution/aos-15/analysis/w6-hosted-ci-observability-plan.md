# W6 P3b2 — Kế hoạch quan sát hosted CI tiết kiệm token và quota

Trạng thái: **P3b VERIFIED BY RUN #116; P3c REVIEW DUE**

Task authority: `aos15-w6-p3b2-hosted-ci-observability-plan`

## Vấn đề cần giải quyết

Run #107 cho đủ bằng chứng để không tiếp tục debug bằng cách mở nhiều trang log và
poll thủ công: Ubuntu pass, macOS chạm timeout của aggregate wrapper, Windows chạm
job timeout. P3b1 đã sửa scheduling mà không bỏ coverage. Chi phí còn lại nằm ở hai
chỗ khác nhau:

1. Actions quota: một full matrix dùng ba hosted runner dù lỗi có thể chỉ nằm ở một
   platform hoặc một step;
2. agent token/quota: UI và raw log trả quá nhiều trạng thái lặp, trong khi quyết
   định chỉ cần terminal status, step duration và failure envelope hữu hạn.

Mục tiêu P3b2 là định nghĩa control plane quan sát nhỏ nhất trước lần dispatch kế
tiếp. Đây không phải platform proof, không sửa workflow và không cấp run authority.

## Kiến trúc được chọn

```mermaid
flowchart LR
    L[Local gate\nfull coverage] --> A{Owner authority\nexact head/base/digest}
    A --> R[Release profile\none 3-OS run]
    R --> W[Quiet wait\ncompact status only]
    W --> S[Per-OS summary\nstatus + durations + failures]
    S -->|all pass| E[P3b evidence\nthen P3c]
    S -->|one or more fail| B[Bounded remediation task\nno automatic rerun]
    B --> D[Optional diagnostic profile\nonly affected OS/concern]
    D --> L
```

Áp dụng tối thiểu cho lần P3b kế tiếp:

- giữ nguyên release acceptance: Ubuntu, macOS và Windows phải pass trong cùng một
  authorized run;
- mỗi OS ghi một JSON summary hữu hạn và một job summary ngắn; summary được tạo cả
  khi step thất bại nhưng không được nuốt exit code;
- observer chỉ đọc trạng thái gọn trong lúc chạy, đọc job list đúng một lần sau
  terminal và chỉ đọc bounded tail của failed step khi summary chưa đủ;
- zero automatic retry và zero browser screenshot/poll loop;
- diagnostic profile là child riêng, chỉ mở sau failure hoặc khi owner chủ động cần
  platform probe; kết quả diagnostic không được dùng làm release acceptance.

## Compact summary contract

Mỗi OS chỉ được emit các field sau:

- run ID/attempt, event, head SHA, range base và workflow digest;
- OS, profile (`release` hoặc `diagnostic`), status/conclusion;
- tên step, started/completed/duration;
- passed/total và danh sách failure hữu hạn: eval/shard/scenario, return code,
  timeout, bounded diagnostic tail hash;
- automatic retry count và cờ redaction.

Không chứa environment dump, token, cookie, raw conversation, full stdout/stderr,
absolute user-home path hoặc secret-shaped value. JSON tối đa `8 KiB/OS`; phần đọc
vào agent tối đa `4 KiB/OS` và `12 KiB/run`. Job summary dùng `GITHUB_STEP_SUMMARY`
để thấy kết quả trên run page mà không mở raw logs. Artifact chỉ giữ compact JSON,
retention đề xuất `5` ngày; action bên thứ ba phải pin exact commit SHA.

## Observation budget

- Sau dispatch lưu đúng run ID/URL rồi dừng UI inspection.
- Trong lúc chạy chỉ lấy `status`, `conclusion`, `updated_at`; interval tối thiểu
  `120s`, tối đa `6` lần trước khi chuyển sang quiet wait dài hơn.
- Sau terminal lấy jobs/steps một lần. Không tải toàn bộ workflow logs khi pass.
- Khi fail, ưu tiên compact summary. Chỉ khi summary thiếu reason code mới lấy một
  failed job/step, tail tối đa `200` dòng hoặc `16 KiB`, tùy ngưỡng nào đến trước.
- Mỗi failure mở đúng một remediation task; không rerun từ cùng phiên quan sát.

GitHub REST có thể cấp run/job status theo trường cấu trúc, nên observer không phụ
thuộc DOM. Credential thuộc host/user session, chỉ cần Actions read và không được
ghi vào repo, artifact, command line receipt hoặc Context Memory. Browser vẫn là
fallback cho một terminal inspection, không phải polling transport mặc định.

## Staged execution

### P3b2a — Compact result producer

Một behavior concern: tạo summary JSON/Markdown deterministically từ kết quả eval
hiện có, kể cả failure/timeout, giữ exit status gốc. Scope/budget phải được inventory
trước; focused tests bắt buộc chứng minh redaction, byte ceiling và Windows newline.

Claim đầu đã `STOP_AND_SPLIT` tại Capacity `526/480`. Child P3b2a1 chỉ cô lập
primitive: module summary và focused test không phụ thuộc runner; eval runner,
portability runner và portability topology trở về exact pre-binding content. Hai
runner binding lần lượt thuộc P3b2a2 và P3b2a3. Focused primitive đạt `10/10`,
diagnostics regression `18/18`, portability CLI `2/2`, static/governance/provenance
và Core `435/435` sạch. Final Review `PASS`; Capacity `17/40` source-test,
`28/90` docs, zero data và root cardinality `40/40`.

P3b2a2 đã dừng tại checkpoint inventory sau khi phiên implementation không để lại
caller-supplied Capacity envelope và primitive admission có thể recovery. Theo
Capacity Gate, verdict bắt buộc là `STOP_AND_SPLIT`; focused contract hiện pass
`11/11`, diagnostics regression `18/18`, Ruff/Pyright/compile/JSON/diff sạch và Core
`435/435`, nhưng các kết quả này không được nâng thành implementation `PASS`. Exact
dirty scope gồm eval runner, compact-summary focused test, eval topology và generated
manifest; root cardinality giữ `40/40`, zero workflow mutation và zero hosted
dispatch. P3b2a2a phải cô lập runner binding khỏi acceptance expansion; P3b2a2b chỉ
được claim sau handoff đó để sở hữu CLI integration acceptance và topology edge, mỗi
child có fresh envelope/admission, Final Review và handoff riêng.

P3b2a2a đã cô lập đúng boundary: eval runner giữ summary arguments/emission và
aggregate topology khai báo dependency mới lên summary primitive; focused summary
test trở lại `10` primitive contract và không gọi runner, còn runner edge của focused
acceptance được giữ cho P3b2a2b. Capacity `ADMITTED` tại zero positive source-test
growth, budget `80` source-test/`140` docs, zero data và root cardinality `40/40`.
Focused primitive `10/10`, diagnostics `18/18`, direct runner summary smoke `1/1`,
Ruff/Pyright/compile/JSON/diff sạch. P3b2a2b vẫn phải thêm acceptance bền vững dưới
claim riêng; zero workflow mutation và zero hosted dispatch.

P3b2a2b đã thêm đúng hai CLI integration contract vào focused summary shard: success
phải emit summary và exit `0`; invalid case selection phải emit failure summary và
giữ exit `2`. Focused topology khai báo runner edge trực tiếp. Capacity `ADMITTED`
tại `34/100` source-test growth, documentation trong budget `140`, zero data và root
cardinality `40/40`; focused `11/11`, diagnostics regression `18/18`, Ruff/Pyright/
compile/JSON/diff sạch. Final Review `PASS`; không đổi runner behavior, portability,
workflow hoặc hosted state.

P3b2a3 bind cùng primitive vào W5 portability runner sau terminal refresh của
P3b2a2b. Runner emit summary sau aggregate result và trả nguyên source exit `0`, `2`
hoặc `124`; focused acceptance riêng chạy real success shard và synthetic
failure/timeout tại đúng boundary `main()` để không cần fault injection production.
Topology khai báo dependency primitive và acceptance edge. Capacity được admit trên
base `482bc89` với budget `260` source-test, `180` docs, zero data và root
cardinality `40/40`; actual `199/260` source-test và `33/180` docs. Focused `3/3`,
summary `11/11`, diagnostics `18/18`, full W5 `83/83`, static/governance/Core sạch.
Final Review `PASS`; zero workflow mutation và zero hosted dispatch.

### P3b2b — Workflow summary binding

P3b2b bind producer vào job matrix hiện có mà không đổi coverage hoặc release
acceptance. Eval và portability step ghi hai summary pair với profile `release`,
range base từ required input và digest của exact workflow blob; hai test step không
dùng `continue-on-error`, nên source failure vẫn quyết định job. Publication vào
`GITHUB_STEP_SUMMARY` và upload JSON chạy `always()` nhưng non-masking; artifact giữ
`5` ngày, missing summary được ignore và `actions/upload-artifact` pin exact SHA
`ea165f8d65b6e75b540449e92b4886f43607fa02` (`v4.6.2`). Focused workflow contract
đạt `12/12`; Capacity được admit trên base `b533327` với budget `220` source-test,
`180` docs, zero data và root cardinality `40/40`. Final Review
`PASS_AFTER_REMEDIATION`: workflow digest đổi từ worktree hash sang raw Git blob để
không lệch CRLF trên Windows, artifact paths bỏ dotfile để không bị action loại;
summary/portability/diagnostics, static, YAML,
governance, supply-chain và Core đều sạch. Actual `108/220` source-test, `36/180`
docs; zero hosted dispatch.

### P3b3 — Authorized startup-failure evidence

Owner đã authorize đúng một release dispatch trên terminal head `cc9dba8`, range
base P3a `72d5eabb7004ea6dbeac4b4057cf68bc270b8146` và workflow SHA-256
`ad7dd5e6f49f959452ff75004ecaee5961d70cde7ad0ab05c7a461cc8bb3abe5`.
Run [#108](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31557437743)
được tạo đúng một lần nhưng kết thúc `startup_failure` trong `1s`, zero job,
zero check-run, logs endpoint `404` và zero automatic rerun. GitHub UI annotation
và Actions permissions API cùng xác nhận selected-actions policy chỉ allow
`actions/checkout@*` và `actions/setup-python@*`; vì vậy pinned
`actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02` bị chặn trước
scheduler. Đây là security-policy mismatch, không phải failure của source, test hay
ba platform.

P3b3 chỉ ghi evidence và split remediation. P3b4 phải xin owner authority riêng để
thêm `actions/upload-artifact@*` vào selected patterns trong khi giữ
`allowed_actions=selected`, `sha_pinning_required=true`, exact workflow pin và
bounded JSON artifact contract. Không loại upload để lách gate và không rerun theo
authority đã consumed; sau policy mutation phải pin và authorize một release
dispatch mới.

### P3b4 — Selected-actions policy remediation

Owner đã authorize P3b4 và tiếp tục ủy quyền tự xử trí công việc dự án. Trên base
`dec7af4`, Capacity Gate admit exact năm documentation/evidence path với zero
source/workflow mutation. Actions API `PUT` trả `204` lúc
`2026-08-12T02:59:05Z`; read-back giữ `allowed_actions=selected`,
`sha_pinning_required=true`, `github_owned_allowed=false`,
`verified_allowed=false` và chỉ nối `actions/upload-artifact@*` sau hai pattern cũ.
Workflow vẫn manual-only, pin upload action tại full SHA và giữ digest
`ad7dd5e6…`; P3b4 không dispatch hoặc rerun.

Security-policy mismatch của run #108 đã được remediate ở repository boundary nhưng
chỉ hosted execution mới chứng minh scheduler và ba platform. Sau terminal handoff
và refresh, pin exact terminal head, P3a range base cùng workflow digest rồi dùng
continuing owner authority cho đúng một release dispatch mới, zero automatic rerun.

### P3b5 — Run #109 Windows failure evidence và remediation split

Sau P3b4 terminal refresh, exact tuple head `8e8076d`, P3a range base `72d5eab` và
workflow digest `ad7dd5e6…` được dispatch đúng một lần thành run
[#109](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31559108488),
attempt `1`, zero rerun. Scheduler tạo đủ ba job và upload đủ ba redacted artifact,
chứng minh selected-actions blocker đã resolve. Linux pass aggregate `62/62` và
portability `83/83`; macOS cũng pass `62/62` và `83/83`. Windows chạy `733s` rồi
fail aggregate `51/62`; portability bị skip theo upstream failure và không được
claim pass.

Bounded artifact cùng targeted log/annotation diagnosis xác định ba owner boundary:

1. Context Memory suite vượt `120s`; aggregate runner chưa kill toàn descendant tree
   hoặc heartbeat theo eval, rồi bốn eval kế tiếp timeout `30s` có dấu hiệu cascade.
2. Năm Continuity Core group fail các assertion state/drift vì fixture text bytes có
   thể theo CRLF của host trong khi Git evidence blob là canonical LF.
3. Transaction-lock `live-owner-excluded` gặp Windows `PermissionError` errno `13`
   vì contender đọc metadata trong byte-range đang mandatory-lock trước khi thử
   kernel lock.

Architecture challenge loại phương án tăng timeout/rerun, bỏ Git evidence comparison
hoặc catch rộng `PermissionError`. Parent P3b6 trả `STOP_AND_SPLIT` thành P3b6a eval
process supervision, P3b6b canonical fixture bytes và P3b6c Windows lock ordering;
mỗi child có Capacity, Final Review, content/handoff/refresh riêng. Warning Node 20
của pinned upload action là follow-up, không phải nguyên nhân failure và không được
trộn vào ba remediation này.

### P3b6a — Eval process supervision

P3b6a thay `subprocess.run(timeout=...)` của command eval bằng một supervisor giữ
đúng `1` attempt và `0` automatic retry. Windows tạo process group mới rồi timeout
bằng `taskkill /T /F`; POSIX tạo session mới rồi signal toàn process group bằng
`SIGTERM`/`SIGKILL`. Hai stdout/stderr pipe được drain song song; heartbeat JSON
privacy-bounded phát mỗi `5s` chỉ mang case ID, elapsed time và retry metadata.

Suite Context Memory `55` case giữ nguyên command/expected result nhưng có hard
envelope `300s` thay cho `120s`; job timeout `20m`, workflow và hosted action pin
không đổi. Focused contract chứng minh descendant không thể ghi sentinel sau timeout,
heartbeat đúng shape, partial diagnostic vẫn redacted; aggregate diagnostics pass
`20/20`, compact summary `11/11`. Đường chạy thật Context Memory qua runner pass
`1/1`, và bounded aggregate pass `62/62` trong `224.118s`. Đây là local remediation,
không phải hosted proof và không cấp quyền rerun #109.

### P3b6b — Continuity fixture canonical bytes

P3b6b chuyển fixture JSON và hai initial documentation source sang direct UTF-8/LF
bytes để Windows không thể đổi byte stream thành CRLF trước commit. Focused parity
case dùng chính commit/digest trong catalog để so worktree với raw `git cat-file`
blob; không normalize newline ở phía kiểm chứng. Baseline pass `5/5` dưới default và
`core.autocrlf=true`; Continuity Core aggregate pass `41/41`. Evidence comparison,
workflow và retry/dispatch policy không đổi; đây vẫn là local remediation, không
thay thế hosted Windows proof.

### P3b6c — Windows transaction-lock ordering

P3b6c bỏ metadata read trước kernel ownership trên existing lock file. Contender
giờ thử `msvcrt.locking(..., LK_NBLCK, 1)` trước, nên live Windows owner được phân
loại `TRANSACTION_LOCK_BUSY`; chỉ sau khi chiếm kernel lock mới validate metadata và
ghi owner mới. Legacy/empty/corrupt metadata vẫn fail closed trước mọi successful
acquisition, không thêm broad `PermissionError` catch hoặc lock bypass.

Focused trace chứng minh thứ tự `kernel-lock → metadata-read`, primitive giữ `10/10`,
Context Memory adoption `6/6`, Continuity transaction adoption `6/6` và stale-lock
aggregate pass đủ `4/4` proof. Workflow, action pin và retry/dispatch policy không
đổi; hosted Windows proof chỉ được mở sau terminal handoff/refresh và local replay.

### P3b7 — Run #110 và exact timeout-envelope split

Terminal P3b6 head `5e3ef20`, P3a base `72d5eab` và workflow digest
`ad7dd5e6…` được dispatch đúng một lần thành run
[#110](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31674285716),
attempt `1`, zero rerun. Linux pass `62/62 + 83/83`; macOS pass
`62/62 + 83/83`. Windows pass `56/62` rồi sáu command eval không liền kề cùng timeout
ở implicit default `30s`; portability bị skip. Ba compact artifact đều redacted,
bind exact tuple, retention `5` ngày và upload thành công.

Không còn failure thuộc process contamination, fixture CRLF hay lock ordering của
P3b6. Sáu command giữ nguyên đều pass local trên exact head; command chậm nhất
`20.188s`. Chúng là `v8-v9-migration-transactions`, `update-transaction-recovery`,
`release-manifest-provenance`, `continuity-catalog-lifecycle`,
`continuity-core-dependency-handoff-contracts` và
`continuity-core-privacy-terminal-contracts`.

Architecture challenge loại tăng global default, tăng job timeout, blind rerun,
đổi production/expected result hoặc nhận `56/62` là pass. P3b8 chỉ sở hữu sáu entry
registry cùng focused contract: đặt explicit `90s`, giữ global default `30s`, case
set/command/expected result/workflow không đổi, heartbeat `5s`, attempt `1`, zero
retry. Sau P3b8 terminal refresh mới replay local acceptance và pin một exact tuple
mới; run #110 không được rerun.

Final Review P3b7: **PASS**. Evidence giữ đủ bốn attempt, bind run #110 vào exact
head/base/workflow và không lưu raw log/secret. Capacity `ADMITTED`: actual `0/0`
source-test, `70/180` documentation, `6240/32768` data. Documentation/phase
`6/6 + 6/6`, whitespace/manual-CI `12/12`, portable paths `12/12`, provenance
`10/10`, publication `4/4`, capacity governance `10/10 + 6/6`, growth
`9/9 + 12/12`, Core `436/436` và lifecycle `BOUND`; zero source/workflow/dispatch.

### P3b8 — Exact Windows eval envelopes

P3b8 thêm `timeout_seconds: 90` chỉ vào exact sáu registry entry từ run #110. Focused
contract giữ nguyên sáu argv/expected result, global implicit default `30s`, Context
Memory `300s`, attempt `1` và zero retry; pass `13/13`, aggregate diagnostics
`21/21`. Exact-six replay qua production runner pass `6/6` trong `44.412s`, không
timeout/kill process tree. Full aggregate pass `62/62` trong `222.709s`; portability
pass `83/83` trong `151.687s`, zero retry. Manifest working baseline giữ `436` entry với release ID
`aos15-w6-p3b8-exact-windows-eval-envelopes`; workflow/job timeout/action pin không
đổi và chưa dispatch hosted CI.

Final Review P3b8: **PASS**. Capacity `ADMITTED`: actual `51/100` source-test,
`39/140` documentation, `1396/32768` data; direct `_tools` root `40/40`. Exact-six,
full aggregate và portability đều pass; documentation/phase `6/6 + 6/6`,
workflow/whitespace `12/12`, portable paths `12/12`, provenance `10/10`, publication
`4/4`, capacity/growth governance, Ruff/Pyright, Core `436/436` và lifecycle `BOUND`
đều sạch. Zero production/workflow/dispatch/retry mutation.

### P3b9 — Run #111 và migration fixture Git timeout split

Terminal P3b8 head `2d0fb97`, P3a base `72d5eab` và workflow digest
`ad7dd5e6…` được dispatch đúng một lần thành run
[#111](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31677046255),
attempt `1`, zero rerun. Linux và macOS pass đủ `62/62 + 83/83`; Windows pass
`61/62` trong bounded aggregate `867.609s`, rồi skip portability. Ba compact
artifact đều redacted, bind exact tuple, retention `5` ngày và upload thành công.

P3b8 đã đạt hosted remediation proof: năm command còn lại từ run #110 đều pass và
`v8-v9-migration-transactions` không exhaust outer `90s`. Targeted stream filter của
job log, không persist raw log, bind failure vào `initialize_git → git add .` tại
`migration/test_agent_os_migrations.py`: inner `subprocess.run` ném
`TimeoutExpired` sau `30s`; return code outer là `1`, `timed_out=false`.

Architecture challenge loại tăng outer/global/job timeout, blind rerun, tăng timeout
mọi fixture Git command, sửa production migration hoặc suppress exception. P3b10 chỉ
được cho exact `git add .` explicit inner `90s`, giữ helper default `30s`, command,
expected result, eval registry, workflow, attempt `1` và zero retry. Rollback chỉ bỏ
override exact-call cùng focused contract; run #111 không được rerun.

Final Review P3b9: **PASS**. Evidence bind đủ năm attempt vào exact tuple, phân biệt
aggregate elapsed với per-eval envelope và không persist raw log/secret. Capacity
`ADMITTED`: actual `0/0` source-test, `67/180` documentation, `5415/32768` data.
Documentation/phase `6/6 + 6/6`, workflow/whitespace `12/12`, portable paths
`12/12`, provenance `10/10`, publication `4/4`, capacity/growth
`10/10 + 6/6 + 9/9 + 12/12`, Core `436/436` và lifecycle `BOUND`; zero source,
workflow, dispatch hoặc rerun mutation.

### P3b10 — Exact migration fixture Git supervision

P3b10 đổi helper fixture `git()` thành parameter `timeout_seconds` với default
`30s`, rồi truyền `90s` duy nhất cho exact `git add .` trong `initialize_git`.
Command order/bytes giữ nguyên; init, hai config, commit và mọi caller khác tiếp tục
dùng `30s`. Production migration, eval registry, outer `90s`, workflow/job timeout,
expected result và retry không đổi.

Focused contract gọi thật helper qua mocked subprocess và pass `3/3`: exact add nhận
`90s`, mọi command khác giữ `30s`, toàn sequence byte-exact. Migration integration
pass `3/3`; production runner exact eval pass `1/1` trong `3.351s`, attempt `1`,
zero retry/timeout. Full aggregate pass `62/62` trong `375.355s`; portability pass
`83/83` trong `265.682s`, zero retry. Working manifest có `437/437` entry với release
ID `aos15-w6-p3b10-migration-fixture-git-supervision`.

Final Review P3b10: **PASS**. Capacity `ADMITTED`: actual `90/160` source-test,
`47/140` documentation, `2295/32768` data; direct `_tools` root `40/40`.
Focused/integration/exact/full/portability đều pass; documentation/phase
`6/6 + 6/6`, workflow/whitespace `12/12`, portable paths `12/12`, provenance
`10/10`, publication `4/4`, capacity/growth và root-cardinality gates, Ruff/Pyright,
Core `437/437` và lifecycle `BOUND` sạch. Zero production/eval-registry/workflow/
dispatch/retry mutation; không còn blocker/material finding trong P3b10 scope.

### P3b11 — Run #112 và exact continuity margin split

P3b10 đóng tại content `632f8eb`, handoff `21feb88`, refresh `9522280`. Terminal
replay trên exact head pass migration `1/1` trong `4.069s`, aggregate `62/62` trong
`227.606s` và portability `83/83` trong `136.422s`, zero retry. Exact tuple được
dispatch đúng một lần thành run
[#112](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31682512242),
attempt `1`, zero rerun. Linux và macOS pass đủ `62/62 + 83/83`; Windows đạt
`59/62` trong `834.406s`, rồi skip portability. Ba compact artifact đều redacted,
bind exact tuple, retention `5` ngày và upload thành công; raw log không được persist.

P3b10 được `HOSTED_REMEDIATION_CONFIRMED`: migration eval đã pass. Ba failure mới
là `continuity-catalog-lifecycle`, `continuity-core-identity-path-contracts` và
`continuity-core-payload-drift-contracts`; chúng timeout đúng `90/30/30s`, process
tree được terminate, attempt `1`, zero retry. Ở run #111 ba command từng pass sau
heartbeat cuối `80.9/25.2/25.2s`; run #112 đạt `85.8/25.3/25.1s` trước timeout,
tức envelope còn ít hơn một heartbeat `5s`. Exact-source diagnostic giữ nguyên
registry pass `3/3` trong `31.337s` trên macOS.

Architecture challenge loại tăng global default, tăng mọi explicit envelope, tăng
job timeout, blind rerun #112, bỏ/skip case hoặc đổi command/result/Continuity
behavior. P3b12 chỉ được đặt `120s` cho aggregate catalog và `60s` cho hai focused
entry, cùng focused contract giữ global default `30s`, argv/result, heartbeat,
process-tree kill, attempt `1`, zero retry và workflow/job timeout. P3b11 phải
content/handoff/refresh trước khi claim P3b12; run #112 không được rerun.

Final Review P3b11: **PASS**. Capacity `ADMITTED`: actual `0/0` source-test,
`70/180` documentation, `8705/32768` data. Documentation/phase `6/6 + 6/6`,
workflow/whitespace `12/12`, portable paths `12/12`, provenance `10/10`, publication
`4/4`, capacity/growth `10/10 + 9/9 + 12/12`, Core `437/437` sạch. Zero source,
workflow, dispatch hoặc rerun mutation; blocker còn lại có exact owner P3b12.

### P3b12 — Exact continuity eval margins

P3b12 đổi đúng ba registry envelope theo run #112: catalog aggregate `90→120s`,
identity và payload focused từ implicit `30s` thành explicit `60s`. Focused contract
khóa tám evidence-bound entries cùng argv/result và exact timeout; vẫn chứng minh
global default `30s`, Context Memory `300s`, attempt `1`, zero retry; pass `13/13`,
diagnostics aggregate `21/21`. Không đổi production source, case set, workflow hoặc
job timeout.

Exact-three production-runner replay pass `3/3` trong `32.098s`; full aggregate pass
`62/62` trong `210.337s`; portability pass `83/83` trong `144.38s`, zero retry.
Working manifest giữ `437/437` entry với release ID
`aos15-w6-p3b12-exact-continuity-eval-margins`. Hosted proof chỉ được mở sau Final
Review, content/handoff/refresh và terminal local replay.

Final Review P3b12: **PASS**. Capacity `ADMITTED`: actual `26/120` source-test,
`43/140` documentation, `1548/32768` data. Exact-three/full/portability,
documentation/phase `6/6 + 6/6`, workflow/whitespace `12/12`, portable paths
`12/12`, provenance `10/10`, publication `4/4`, capacity/growth, Ruff/Pyright, Core
`437/437` và lifecycle `BOUND` sạch. Zero production/workflow/dispatch/retry
mutation; không còn blocker/material finding trong P3b12 scope.

### P3b13 — Run #113 và Windows retention archive split

Terminal replay trên head `8e5953a` pass `3/3 + 62/62 + 83/83`, rồi exact tuple được
dispatch đúng một lần thành run
[#113](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31687055212),
attempt `1`, zero rerun. Linux/macOS pass `62/62 + 83/83`; Windows bounded evals
pass `62/62` trong `814.953s`, hosted-confirm P3b12, nhưng portability dừng ở
`retention-archive`: `apply_portability` trả không có receipt, scenario dereference
cứng và phát `KeyError: 'receipt'`. Đây là failure không timeout; compact evidence
chưa expose reason code của apply result nên nguyên nhân sâu vẫn `UNKNOWN`.

Architecture challenge trả **STOP_AND_SPLIT** sang P3b14. Không rerun #113, không
tăng timeout, không catch/nuốt `KeyError`, không bỏ năm proof chưa chạy và không đổi
archive behavior trước khi capture exact apply reason. P3b14 chỉ được sở hữu Windows
retention archive apply boundary cùng focused fail-closed scenario contract; giữ bảy
case ID, shard `120s`, attempt `1`, zero retry, workflow và retention semantics.

Final Review P3b13: **PASS_AFTER_REMEDIATION** sau khi post-commit replay sửa exact
capacity actual: `0/0` source-test, `52/90` documentation, `6351/12288` data;
documentation/phase, portability,
provenance, publication, workflow/whitespace, capacity/growth và Core `437/437`
sạch. Zero source/workflow/dispatch/rerun; blocker có exact owner P3b14.

### P3b14 — Canonical Windows fixture và archive fail-closed

Focused diagnostic tái hiện exact apply failure: transaction fixture writer dùng
`Path.write_text`, nên Windows tạo CRLF cho `project/adapter-fingerprint.json`; với
`core.autocrlf=true`, Git blob lại canonicalize thành LF. Preflight bind digest
worktree CRLF nhưng staged archive verifier đọc blob LF, trả
`PORTABILITY_PUBLISH_FAILED` với nested
`RETENTION_ARCHIVE_GIT_AUTHORITY_MISMATCH`; scenario cũ dereference receipt vắng mặt.

Remediation chỉ đổi shared test fixture sang canonical `json_bytes` qua
`Path.write_bytes` và bắt scenario kiểm `ok + artifact_manifest + receipt` trước mọi
dereference. Failure path giữ bounded outer reason cùng nested error; modeled
Windows contract khóa việc không gọi text writer. Production archive, retention
semantics, workflow, case IDs, `120s` shard, attempt `1` và zero retry không đổi.

Focused pass `8/8` ở cả default và `core.autocrlf=true`; transaction regressions
`63/63`, aggregate `62/62` trong `244.73s`, portability `83/83` trong `280.727s`,
zero retry. Ruff/Pyright/compile và Core `437/437` sạch. Final Review là
**PASS_AFTER_REMEDIATION** vì compile/focused replay đã bắt và sửa hai blocker cục bộ
trước full suite. Chưa dispatch hosted run trong P3b14 working transaction.

### P3b15 — Run #114 và Windows outer job ceiling

P3b14 handoff/refresh `4e6d6bf`/`72d0b5c`; terminal replay pass
`8/8 + 8/8 + 62/62 + 83/83`. Exact tuple được dispatch đúng một lần thành run
[#114](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31692165092),
attempt `1`, zero rerun. Ubuntu pass `62/62 + 83/83` trong `112s`; macOS pass đủ
trong `322s`. Windows pass bounded evals `62/62` trong `809.469s`; portability tiếp
tục pass `retention-policy-bounds 9/9` và `retention-archive 8/8` trong `11.438s`,
hosted-confirm P3b14. Job sau đó bị GitHub cancel đúng outer ceiling `20m11s` khi
`restore-admission-and-backup-guards` đang ở `102.6/120s`; stack là
`KeyboardInterrupt`, không phải assertion failure hay inner timeout.

P3b15 giữ Ubuntu/macOS ở `20m`, gán riêng Windows `45m` bằng matrix timeout. Trần
`45m` đủ cho một lượt hiện tại và vẫn tránh GitHub default `6h`; mọi per-eval,
per-shard `120s`, heartbeat, process-tree kill, case/command/result, attempt `1`,
zero retry và production behavior không đổi. Polling hosted chuyển sang nhịp thưa:
chỉ đọc run/job compact state, đọc artifacts một lần khi terminal và chỉ stream exact
log pattern nếu compact summary vắng mặt.

### P3b16 — Run #115 và exact restore shard margin

P3b15 content/handoff/refresh `9a4ee13`/`eda3371`/`ac14d9a`; terminal replay pass
`12/12 + 62/62 + 83/83`. Run
[#115](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31712245100)
được dispatch đúng một lần, attempt `1`, zero rerun. Ubuntu/macOS pass đủ. Windows
chạy `21m48s`, qua trần cũ `20m` và pass bounded `62/62`, nên P3b15 được
hosted-confirmed. Portability pass `60/83` rồi đúng
`restore-admission-and-backup-guards` timeout `120s`: bốn scenario đầu pass trong
khoảng `80.5s`, scenario ba case cuối bị ngắt mà không có assertion failure.

P3b16 tăng riêng shard này lên `180s`; mười shard khác giữ `120s`. CLI `--timeout`
vẫn là diagnostic override toàn selection; summary ghi mapping thực tế. Heartbeat,
process-tree kill, fail-fast, one attempt, zero retry, 83 case và production restore
không đổi. Focused contract `5/5`, exact shard `8/8` trong `30.958s` và full
portability `83/83`; run #115 đã consumed, không rerun.

Run [#116](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/31716954881)
trên exact head `5792782`, base P3a `72d5eab` và workflow digest `306350…` đã pass
cả Ubuntu, macOS và Windows. Mỗi OS đạt `62/62 + 83/83`, release profile, redacted,
source return code `0`, attempt `1`, zero retry. Windows hoàn tất trong `22m13s`;
P3b đạt `PASS`. Không dispatch thêm; next gate là reviewer P3c.

### P3b2c — Optional targeted diagnostic profile

Chỉ claim sau một hosted failure còn mơ hồ. Profile chọn đúng một OS/concern và phải
ghi `diagnostic`; không được satisfy P3b. Không tạo ma trận OS×shard mặc định.

### P3b release evidence

Sau P3b16 Final Review, content/handoff/refresh và terminal replay trên clean head mới
được pin exact tuple cho đúng một release profile mới. Nếu pass, ghi P3b evidence rồi chạy
Cumulative Phase Review Gate trước P3c; nếu fail, không rerun tự động, ghi terminal
summary và mở remediation hữu hạn.

## Architecture challenge

| Class | Finding | Resolution |
| --- | --- | --- |
| Blocker | `always()` summary có thể vô tình nuốt exit code | Producer và upload tách khỏi test step; Final Review kiểm job vẫn fail |
| Blocker | Diagnostic run có thể bị nhầm thành release proof | `profile` nằm trong summary/evidence; chỉ `release` ba OS cùng run được accept |
| Material | Artifact/log có thể rò secret hoặc tốn storage | Allowlist field, redaction test, `8 KiB/OS`, retention `5` ngày |
| Material | Thêm action làm tăng supply-chain surface | Pin exact commit SHA và provenance check |
| Material | REST observer cần credential private-repo | Host-owned Actions-read credential; zero persistence trong repo |
| Follow-up | Concurrency có thể tránh duplicate manual run | Chỉ xét khi workflow có nguy cơ dispatch trùng; không tự cancel release run |

Các phương án bị loại:

- chỉ tăng timeout: giảm triệu chứng nhưng không giảm token/log và không tạo failure
  envelope;
- full OS×shard matrix: nhiều job, nhiều startup/storage và tăng bề mặt quan sát;
- self-hosted Windows/macOS runner: chi phí vận hành, update và secret boundary vượt
  nhu cầu P3b;
- tiếp tục poll UI/raw log: không deterministically bounded và lặp dữ liệu.

## Gate trước implementation

Owner đã duyệt architecture. P3b2a được tách theo Capacity Gate thành P3b2a1
primitive, P3b2a2 eval binding và P3b2a3 portability binding; P3b2b vẫn là child
hữu hạn riêng. Mỗi child có capacity envelope và Final Review riêng. Không dispatch
hosted workflow trong P3b2/P3b2a*/P3b2b; dispatch vẫn cần authority exact mới sau
terminal refresh.

Nguồn nền chính thức:

- [Workflow commands và job summaries](https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions)
- [Workflow artifacts và retention](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts)
- [REST endpoints cho workflow runs](https://docs.github.com/en/rest/actions/workflow-runs)
- [REST endpoints cho workflow jobs](https://docs.github.com/en/rest/actions/workflow-jobs)
- [Workflow syntax cho matrix/fail-fast](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax)

Các contract repo-local và evidence run #107 vẫn là authority cho acceptance của
dự án.
