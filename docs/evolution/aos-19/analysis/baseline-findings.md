# AOS19 B0 — Growth baseline và harness findings

Owner Codex; [E0](acceptance-envelope.md), [machine evidence](../evidence/growth-baseline.json).
B0 source base `f2912d72ae52b630df230c9686fde76032f18d75`; source hashes bind uncommitted
harness bytes trong evidence, Git checkpoint của file này cấp durability sau verification.
Không claim AOS19 pass. Classification `BASELINE_WITH_ESTABLISHED_GAPS`.

## Real-service observations

Growth harness dùng disposable actual Git/Context service, không FakeService. Setup riêng
khỏi measurements, full input tuple và environment ghi trong result. Existing supervisor
120s/10s heartbeat/process-tree termination/zero retry. 8 classifier counterexamples PASS:
valid completion, timeout, missing result, open streams, protocol error, product assertion,
explicit infrastructure failure, incomplete result. Classifier test không proof rằng mọi
infrastructure error đã được phân loại tự động.

| Input | Load | Full current evidence validation | Disposition |
| --- | --- | --- | --- |
| 20 records,1 ref,depth1,2,000 files | .0522/.0502s;4 subprocesses | 1.7174s;143 subprocesses | One local sample PASS |
| 200 records,8 refs,depth32,2,000 files | .1267s;4 subprocesses | no terminal measurement | TIMEOUT_OR_INCOMPLETE_EVIDENCE at120.062s |

Small self peak RSS34,914,304 bytes; no process-tree RSS claim. Source I/O counters chỉ
service.read_bytes, không Git internals; load output2392 bytes. Cold là fresh process nhưng
OS page cache không purge. Không p95, no large/fanout claim. Medium failure consumed;
large/fanout chưa chạy trước diagnosis/remediation vì same unbounded predicate cost risk.

`AOS19-GROWTH-01` material: public validate_manifest cold/current evidence traversal không
hoàn tất medium dưới120s. Source evidence.validate_git_evidence_ref gọi repeated commit,
ancestry/blob/currentness processes từng reference; unlike handoff traversal, validate_manifest
không có deep batch scope. Subprocess count143 cho20 refs supports amplification hypothesis;
chưa chứng minh safe dedup/current snapshot. Owner Codex, R0 finite profiling/parity task;
Root A và whole phase acceptance vẫn incomplete đến full workloads PASS.

`AOS19-HARNESS-01` material: initial harness chỉ report self RSS, limited read counters,
full current validate output chưa bounded public summary; còn cần cold/warm replicated
samples, task/handoff history boundaries và compound tests. Owner Codex B0/F0/V0 shards;
không dùng classifier8/8 thay full envelope. Không gọi public workflow fair nhờ test driver
serialize. E0 byte-limit correction được ghi có provenance, không tăng policy limit.

## NotebookLM evaluation hiện tại

Live server_info: installed0.9.0, configured auth; reports latest0.10.1. Scoped owned AOS13
notebook, completed report: studio_status(include_details=True, artifact_id explicit)
trả report_content='Custom Report' (13 chars),23 source IDs, absent generation prompt,
no content hash/citation map/versioned completeness contract. Đây là reproduced gap của
status route, không chứng minh artifact data bị mất. Không query/create/download corpus,
không raw private content persist, không nâng external answer thành project authority.

PyPI0.10.1 source distribution downloaded read-only vào memory, SHA verified theo PyPI;
24 MCP Python files inspected. tools/studio.py và downloads.py vẫn separate operations,
no artifact_get_content name. Name scan không đủ chứng minh mọi equivalent capability absent;
cần inspect contract/code và targeted retrieval trước implementation decision. Exact source
URL/SHA trong machine evidence. Host package không upgrade/patch. Evaluation đang tiến hành;
implementation conditional, debt chưa resolved và không block Core work. AOS21 field gate giữ.

## Scope và review

Task `aos19-b0-growth-harness`: one concern reproducible growth baseline, source/test<=450,
non-generated paths7, data<=50000 bytes, docs<=220, executable cases<=12 (8 classifier+4
workload drivers), sequential verification commands120s/heartbeat10/process kill. Generated
manifest và Context plan paths riêng. Actual run8 classifier +small+medium, no hidden retry.
New package verification-only, nested tools, root cardinality40→40; không engine behavior delta.
Recovery: remove disposable fixtures, reviewed revert harness/working manifest, preserve
failure evidence. No root/authority/telemetry/store addition. Correlated reviewer stopped usage
before verdict; early source comment chỉ hypothesis abrupt Context crash, F0 phải reproduce.
Final Review evaluates harness reproducibility/claim ceilings, không phase PASS.

Final Review B0 **PASS for bounded baseline checkpoint**, correlated: manifest601 entries
verify-core PASS, governance2/2 PASS, capacity/diff/links PASS. Findings remain OPEN;
this checkpoint preserves failure and does not certify Root A/B or phase exit.
