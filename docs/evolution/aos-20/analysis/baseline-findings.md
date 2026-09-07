# AOS20 F0 — Baseline counterexamples

Verdict: **REMEDIATION_REQUIRED** cho runtime baseline; task falsification này chỉ
record observations, không whole-phase PASS. Owner Codex; C0 giữ acceptance contract.
Evidence: [machine observations](../evidence/baseline-counterexamples.json), probe
`.agents/_tools/control_center/baseline_probe.py`; base `68f2e39bf94153842fd057b5c10f4c79279ca817`.

Command: `python3 -B .agents/_tools/control_center/baseline_probe.py --output <runtime-path>`;
exit0, complete=true, source_unchanged=true, sáu observations, <1s local. Exit0 là
harness completion, không product PASS. Synthetic temp files/HTTP localhost only;
không mutation project thật, secret thật hoặc external request. Source hashes bind
actual measured files; new probe source được checkpoint cùng artifact.

| Finding | Observed evidence | Owner / remediation gate |
| --- | --- | --- |
| F01 project-root mismatch | Real server constructor chấp nhận settings/capability/memory doubles có root khác nhau | Codex R0 HTTP integration: single bound root + cross-project rejection |
| F02 domain inference | Cùng plan-id-only HTTP request chọn settings trước, memory sau khi memory plan file xuất hiện | Codex R0 XR-01: explicit domain/project/review tuple, no fallback |
| F03 raw plan disclosure | Authenticated queue trả arbitrary private field từ synthetic memory plan | Codex R0 projection/privacy: allowlist + bounds, no raw queue |
| F04 recovery target unbound | HTTP confirm-only route gọi current journal B sau review journal A | Codex R0 recovery-control: bind target/state/effect; legacy generic route unsupported nếu thiếu proof |
| F05 composition no witness | Real memory_snapshot combine controlled before-health/after-context và ok=true, thiếu composite verdict | Codex R0 read projection: per-domain provenance + explicit mixed/unverified/incomplete |
| F06 raw UI/setting advertisement | Source có raw diagnostic object và default_mode control; A0 chưa tìm execution consumer cho default_mode | Codex R0 Owner journeys: meaningful minimal fields, only verified effect consumers |

## Evidence ceiling và regressions

F01/F02/F04 dùng service doubles để falsify adapter contract. Chúng **không** chứng minh
hai valid content-addressed plans collision hoặc production engine integrity bypass.
Default launch cùng root chưa bị chứng minh tự ghi sai project. F05 là deterministic
composition counterexample với controlled observations, chưa actual process race trace.
F06 là source evidence, không user-comprehension test. F03 là actual HTTP serialized
synthetic input; không exfiltration incident. Không upgrade observations thành exploit.

Correlated reviewer `/root/aos20_binding_audit` độc lập read task đã xác nhận source
paths cho F01/F02/F04; cùng model/context nên không independent proof. Không Root C
hoặc recovery redesign được finding establish.

Existing security/read-parity14 và settings-transaction10 đã run tại audit baseline,
source owners giữ nguyên (hashes trong machine artifact); không replay để lấy test count.
Các checks này chỉ cover token/Host/Origin/CSP/confirmation/stale/hash/exception rollback,
không thay XR-01, abrupt-crash guarantee, composite coherence hoặc actual browser evidence.

C0 lớp counterexample còn phải exercise trong bounded R0/V0: actual project/effect
substitution, stale view/version, duplicate/lost response/receipt uncertainty, Context
recovery receipt/state drift, historical/current explanation, last-known/live distinction,
insufficient/redacted review, unsupported/degraded adapter và semantic-effect parity.
Không coi sáu probes này là full frozen F0 coverage. Runtime suites chưa invalidated
không chạy lại; added diagnostic được working-baseline manifest kiểm riêng.

## Final Review và next

Final Review workstep: **PASS** cho bounded falsification/evidence task, product remains
REMEDIATION_REQUIRED. Capacity <=260 source/test, <=130 docs, <=14KiB data, six observations;
exact source/topology/manifest/evidence paths declared; root cardinality replay bắt buộc.
No sensitive canary value trong durable result, no private data; no runtime semantics
changed. Baseline failures giữ nguyên khi R0 pass. R0 tasks phải chứng minh actual
service effects và Owner-facing meaning; không chỉ khẳng định adapter result.ok.
