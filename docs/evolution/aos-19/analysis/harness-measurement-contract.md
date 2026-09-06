# AOS19 R0 — Public output và resource accounting

Owner Codex; task `aos19-r0-harness-metrics`, base
`ee46d046714bc68172769462ab57fb78e0235e45`. Finding
[`AOS19-HARNESS-01`](baseline-findings.md), frozen [E0 envelope](acceptance-envelope.md).
Concern là độ đúng của measurement/verdict; không sửa runtime behavior hoặc E0 budget.

## Oracle và bề mặt được đo

B0/R0 đã đo returned object của `validate_manifest`, gồm toàn bộ validated stores.
Đó là kết quả phục vụ engine/caller chuyên biệt, không phải summary public của CLI
`doctor` hoặc routine `load`. Các số payload674306–6742306 bytes được giữ nguyên
trong [batching evidence](current-evidence-batch-decision.md); không diễn giải lại thành
public output failure đã được reproduce. Nếu consumer gọi full validation API để lấy
detail thì phải xử lý payload riêng; không claim mọi API result đều <=64KiB.

Harness mới đo `doctor()` đầy đủ và `load('hot')`. Doctor phải `ok=true,state=FRESH`;
load phải `ok=true,authoritative=true,freshness_state=FRESH`. `ok=true` với STALE không
được tính PASS. Mỗi operation kiểm latency <=60s doctor/<=10s load, summary<=65536
bytes, conservative RSS bound<=512MiB và resource completeness. Missing accounting
trả `TIMEOUT_OR_INCOMPLETE_EVIDENCE`; không promote thành PASS.

Workload tuples giữ nguyên. Fixture dùng actual Git/Context service, committed source
refs, structural/hash validation trước measurement; timed doctor kiểm full semantic
evidence. Setup báo riêng. Fixture hooks directory rỗng ngăn hook effects trong measured
operations. Existing optional LFS filters không được gọi khi không có applicable
attributes. Tuple local được quan sát không có Git external-helper configuration áp
dụng cho measured commands; không claim arbitrary consumer process topology.

Exact relevant source hashes và working manifest hash được ghi trong mỗi run. So sánh
trước/sau run, source drift làm incomplete. Working HEAD là provenance baseline,
không giả thành committed source proof; checkpoint cùng source tạo durable binding.
Output runtime logs không là project authority; selected measurements trong artifact này.

## Resource semantics

`resources.py` chỉ dùng trong isolated benchmark worker trên POSIX. Nó thu `wait4`
rusage của mỗi direct child, bao gồm cả poll/wait/termination paths; thiếu child receipt
thì incomplete. Scoped instrumentation luôn restore Python subprocess/wait functions,
không thay canonical state hoặc production scheduler. Runtime khác không hỗ trợ trả
incomplete; không giả cross-platform PASS.

RSS bound = lifetime maximum của worker + tổng child lifetime maxima lớn nhất trên các
interval creation→reap chồng nhau. Đây là upper bound bảo thủ cho declared worker/direct
Git-child graph, không sampled peak, không universal descendant accounting. Counterexample
hai child cùng allocate24MiB kiểm bound không bỏ child. Không cộng tất cả sequential
children thành peak giả. PID reuse/nested helpers ngoài measured bounded topology cần
instrumentation phù hợp trước mở rộng claim; không dùng metric này chứng minh chúng.

CPU seconds và filesystem input/output operations lấy từ self delta + reaped children.
Filesystem counters phụ thuộc OS/page cache; zero không có nghĩa không đọc dữ liệu.
Logical source bytes/read count được báo riêng qua service.read_bytes, không bao gồm
mọi direct file read của Python/Git. Memory/I/O interpretation phải giữ các giới hạn này.
Không claim tokenizer/token count hoặc OS page-cache cold; không p95 từ một sample.

## Observations

Local Darwin arm64/Python3.14.6; mỗi workload một fresh worker, load→doctor→load,
watchdog120s, heartbeat10s, zero automatic retry. Warm load dùng cùng process/source;
không gọi đây là W-real three-sample acceptance.

| Workload | Load đầu/cuối (s) | Doctor (s) | Doctor bytes | Doctor RSS upper bound | Child accounting |
| --- | --- | --- | --- | --- | --- |
| Small | 0.0524 / 0.0511 | 0.1561 | 589 | 51134464 | 10/10 |
| Medium | 0.1266 / 0.1269 | 2.6362 | 589 | 54050816 | 24/24 |
| Large | 0.2743 / 0.2737 | 5.4521 | 589 | 60932096 | 10/10 |
| Fanout | 0.8204 / 0.8309 | 38.3818 | 589 | 86458368 | 24/24 |

Routine load2392 bytes ở small/large,7012 ở medium/fanout; từng measured operation FRESH,
complete accounting và trong budgets. Fanout supervisor terminal exit0 sau51.692s;
không timeout, source hashes trước/sau giữ nguyên. Bốn workload public đều PASS.

## Validation và remaining scope

Classifier/oracle15/15 PASS gồm stale load, bad doctor state, at-bound và output/memory/
latency bound+1, incomplete resource evidence. Resource8/8 PASS gồm real allocation,
poll, terminate, unreaped child, exception restoration, unsupported environment,
concurrent memory và nonnegative I/O/CPU. Đây là correlated self-review, không independent
acceptance. Core608/608 và governance2/2 PASS, no timeout/automatic retry.

HARNESS-01 chưa đóng toàn bộ: W-real repeated samples, history/boundary/churn và compound
coverage tiếp tục do Codex sở hữu, gate V0. Không phase PASS hoặc AOS19 acceptance.
Task giới hạn source/test490lines, docs200lines, data6000bytes, <=18cases/driver;
root tools40 giữ nguyên. Generated Context/manifest theo existing governed transaction.
Rollback reviewed revert verification-only helpers; không sửa application-owned authority.
Không runtime/eval/router behavior change, không hosted/cross-platform/release claim.

Final Review **PASS** cho bounded measurement checkpoint, relation correlated.
Exact diff chỉ verification helpers/tests/topology, analysis/charter và generated records.
Resource bound có topology ceiling được ghi rõ, mọi missing result fail incomplete;
không có claim runtime progress/recovery được suy từ resource tests. Capacity PASS
(source/test growth186, docs<200, data277), root cardinality40→40. Relative links và
diff-check PASS. Next task tiếp tục remaining HARNESS-01 và cross-root work.
