# AOS17-R1 — Kế hoạch remediation hữu hạn

Trạng thái: **ACTIVE — E1; G0–B2 handed off; E2/E3 chưa claim**

Authority mở lane: Team Lead adjudication ngày `2026-08-24`, đã được kiểm lại tại
HEAD `7eb646acd929ce1fb0ce428881ac148d3263dff8`. Packet là intent; Context Memory
task ledger vẫn là executable task authority. Trạng thái current của AOS-17 là
`REMEDIATION_REQUIRED`. Claim `COMPLETE — LOCAL-VERIFIED BASELINE; FINAL REVIEW
PASS` trước đây chỉ còn là lịch sử hợp lệ trong envelope đã chứng minh và bị đình
chỉ như current completion authority. AOS-18 vẫn unopened.

## Boundary

R1 chỉ sửa tám concern đã tái hiện trên supported local canonical paths:

1. canonical authority composition và cross-task scope overlap;
2. canonical persistence validation;
3. execution success so với canonical completion eligibility;
4. mandatory exact conflict composition;
5. direct-create retry-policy bypass;
6. CLI/MCP parity với service boundary;
7. topology public-facade metadata;
8. recovery evidence/wording precision.

Ngoài scope: host adapter, distributed scheduler/lock, global retry-depth, aggregate
state hash mới, real-host attestation, AOS-18+, UI/Control Center, vendor/model,
publication và recovery architecture mới. Hosted AOS-17 CI bị cấm cho đến khi có
canonical authority mới; không dispatch lại vì quota hiện hành.

## Finite graph và dependency

`G0 → A1 → A2 → (D, F tuần tự) → B1 → B2 → E1 → E2 → E3`

D và F là sibling về dependency nhưng mutation phải tuần tự. Mỗi node chỉ claim sau
fresh HEAD, `BOUND / confirmed / FRESH`, Capacity replay và predecessor handoff.
Scope dưới đây là provisional cho successor; fresh inventory có quyền thu hẹp hoặc
`STOP_AND_SPLIT`, không có quyền mở rộng concern.

| Node | Exact concern | Provisional non-generated scope | Envelope | Acceptance / verification / handoff |
| --- | --- | --- | --- | --- |
| G0 | Kích hoạt lane và đồng bộ authority | remediation plan, parent plan, charter, roadmap, current status | 5 docs; ≤300 dòng; 0 case | Current state khớp; docs/phase review; Final Review; content commit; terminal G0 handoff |
| A1 | Authority, cross-task overlap, topology facade | `authority.py`, `service.py`, `test_authority.py`, `test_service.py`, domain/root topology index | ≤360 source/test dòng; ≤10 case | Fabricated/stale task và overlap khác ID fail closed; facade metadata đồng nhất |
| A2 | Persistence validation | `service.py`, `contracts.py`, `test_service_transactions.py`, `test_cli_mcp.py`, `test_portability_recovery.py`, topology | ≤420 dòng; ≤9 case | Arbitrary JSON không thành canonical truth; atomicity/guards/backup/rollback/receipt giữ nguyên |
| D | Exact conflict bắt buộc | `validation.py`, `test_validation_conflicts.py`, `test_service.py` | ≤120 dòng; 2 case | Omitted conflict input không thể tạo PASS khi canonical evidence mâu thuẫn |
| F | Initial-create/retry boundary | `service.py`, `test_service.py` | ≤100 dòng; 4–5 case | Public create chỉ initial; predecessor-bound successor chỉ qua canonical retry |
| B1 | Completion eligibility | `service.py`, optional nested `test_completion.py` | ≤280 dòng; 8–12 case | Raw success hoặc caller completed IDs không tạo completion/readiness; composed proof có thể |
| B2 | CLI/MCP parity | `agent_os_cli.py`, `agent_os_mcp_server.py`, `test_cli_mcp.py` | ≤160 dòng; ≤4 case | Adapter thin, không ambient authority hoặc completion bypass |
| E1 | Fresh R1 evidence và recovery precision | new machine evidence, charter, parent plan, roadmap, current status | 0 source/test; ≤240 dòng docs; ≤32 KiB data | Fresh composition/adversarial/local recovery; phân biệt orchestration recovery và Git-durable Context |
| E2 | Cumulative/Final Review | cumulative review Markdown/JSON, charter, roadmap, current status | 5 path; ≤360 dòng; ≤32 KiB data | Review đúng historical range + R1; zero unowned material finding trước handoff |
| E3 | R1 terminal handoff | handoff, charter, roadmap, current status, generated Context transaction paths | ≤120 dòng docs; ≤8 KiB generated | Tối đa `REMEDIATION IMPLEMENTED — AWAITING TEAM LEAD ADJUDICATION`; zero active task |

Current execution tại source `97fec23`: G0, A1, A2, D/DR, F, B1 và B2 đều đã
content commit, Final Review, terminal handoff và Context refresh. E1 chỉ ghi fresh
local composition cùng recovery-layer precision; E2 vẫn phải review toàn historical
range + R1, còn E3 không được claim trước khi E2 có verdict hợp lệ.

Mọi release-owned mutation phải thêm generated
`.agents/_manifest/base-release-manifest.json` vào exact claim và rebuild working
manifest. Direct `.agents/_tools` root phải giữ cardinality theo topology ratchet.
Nếu Capacity chỉ buộc chia cơ học trong cùng concern/acceptance/boundary, dùng
`STOP_AND_SPLIT`; schema/owner/module/architecture mới hoặc concern ngoài R1 là
`STOP_AND_REPORT`.

## Verified negative baseline trước mutation

- Caller-created task/authority có thể tới graph/lease/attempt trong service dù
  canonical Context ledger không có task đó; hai fabricated task ID có overlapping
  parent/child scope còn nhận lease/attempt đồng thời.
- Initialized service/CLI/MCP plan/apply có thể persist arbitrary dictionary.
- Omitted conflict list cho phép validation PASS dù exact scanner tìm conflict.
- Public direct create chấp nhận predecessor-bound successor mà canonical retry sẽ
  reject vì tuple/state/lease/clock guard.
- Attempt `succeeded` không evidence và caller-supplied completed IDs vẫn có thể làm
  readiness tiến lên.
- Root topology gọi `authority.py` là public facade, domain topology/routing gọi
  `service.py`; recovery wording cũ chưa tách hai evidence layer.

Các negative reproduction phải chạy lại trong node sở hữu trước fix. Đây là
technical baseline, không phải completion evidence.

## Node contract và terminal bound

Mỗi node: fresh boot → Capacity/root-cardinality → một canonical claim → negative
reproduction → smallest fix → focused và required local regression → reviewer Final
Review → content commit → durable handoff → Context refresh → zero active/stale task.
Không automatic retry và không hardcode historical aggregate count làm acceptance.

E3 không được tự phục hồi `COMPLETE`, `FINAL REVIEW PASS` hoặc `VERIFIED RELEASE`.
Quyền adjudicate cuối cùng thuộc Team Lead; canonical hosted proof tiếp tục deferred.
