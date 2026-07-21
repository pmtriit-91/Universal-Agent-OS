# So sánh kiến trúc, regression và mission drift

- Workstream: `AOS13-W4`
- Trạng thái: `VERIFIED` cho phép so sánh từ W2 và W3
- Base commit: `efbcea58f94a63417736c06703f5ba3f45f4b91c`
- Legacy authority: [W2 — legacy architecture reconstruction](legacy-architecture-reconstruction.md)
- Current authority: [W3 — current architecture assessment](current-architecture-assessment.md)
- Roadmap authority: [Master roadmap](../../../roadmap.md)
- Ngoài phạm vi: NotebookLM synthesis W5, target constitution W6 và implementation
  AOS-14 trở đi

## Kết luận điều hành

Agent OS hiện tại **không đi trật khỏi đường ray cốt lõi đã có bằng chứng**. Các
invariant mission-before-build, source thắng memory, context load có chọn lọc, một
primary capability, Core project-agnostic và tool không đồng nghĩa permission đều
được giữ. Project isolation, integrity, supply chain, transaction, Context Memory,
portability và verification được cải thiện rõ, phần lớn từ prose thành executable
boundary có fixture.

Không có `VERIFIED` regression nào đủ bằng chứng để kết luận một user-critical
capability cũ đang hoạt động tốt đã bị bản hiện tại phá hỏng. Hai mất mát có thật cần
theo dõi là:

1. structured trace/telemetry V8 bị loại và chưa có observability thay thế đủ cho
   orchestration/learning; implementation cũ không an toàn nên không được phục hồi
   nguyên trạng;
2. creative/UI routes và portfolio chuyên biệt bị thu hẹp; việc đó là removal có
   bằng chứng nhưng tác hại thực tế vẫn `UNKNOWN` vì chưa có workload corpus.

Khoảng trống lớn nhất không phải regression mà là **mission debt**: Project Genesis,
durable decision intelligence, multi-agent task graph, long-horizon continuity,
safe learning và real-world maturity chưa từng được legacy implement ở mức đáng tin
cậy và hiện vẫn đang deferred trong roadmap. Đặc biệt, contract input → transformation
→ output mà chủ sở hữu nhớ là quan trọng không tìm thấy trong snapshot cũ và cũng chưa
có ở runtime hiện tại. Đây là capability phải được thiết kế ở AOS-14, không phải file
cũ cần khôi phục mù quáng.

Rủi ro mission drift hiện tại là **implementation imbalance**, không phải mission
reversal: codebase đã đầu tư sâu vào cơ chế an toàn và release nhưng chưa chứng minh
giá trị tự chủ trên task thật. Zero candidate, zero lifecycle receipt và zero usage
observation làm cho nhiều capability mới chỉ ở mức fixture maturity. Nếu tiếp tục xây
UI, connector hoặc skill trước AOS-14–AOS-18, hệ thống có nguy cơ thành platform quản
trị tinh vi nhưng chưa hiểu đủ mục tiêu dự án để tự quyết đúng.

## 1. Phương pháp phân loại

### Trạng thái tiến hóa

| Nhãn | Nghĩa |
| --- | --- |
| `PRESERVED` | Ý nghĩa và behavior cốt lõi vẫn tồn tại |
| `IMPROVED` | Cùng mục tiêu nhưng boundary/evidence/runtime mạnh hơn |
| `REMOVED` | Byte/capability cũ không còn trong active system |
| `REGRESSED` | Behavior có giá trị đã chứng minh bị yếu đi và chưa có replacement tương đương |
| `DEFERRED` | Chưa hoàn thành nhưng roadmap đã đặt sau dependency hợp lý |
| `REJECTED` | Trust surface/claim cũ bị loại có chủ đích và không nên phục hồi nguyên trạng |
| `UNKNOWN` | Thiếu evidence để chấm tác động hoặc lịch sử |

Một item chỉ được gọi `REGRESSED` khi thỏa cả ba điều kiện:

1. legacy source chứng minh capability thực sự tồn tại, không chỉ có claim;
2. capability tạo giá trị/risk control có thể quan sát, không phải self-score;
3. current source thiếu hoặc làm yếu capability mà không có replacement tương đương.

“Chưa đạt North Star” không tự động là regression. Capability chưa từng có được phân
loại `DEFERRED` hoặc gap; component cũ nguy hiểm bị loại được phân loại `REJECTED`.

### Evidence maturity band

Scorecard dùng band thay vì điểm cảm tính:

| Band | Bằng chứng tối thiểu |
| --- | --- |
| `ABSENT` | Không có implementation hoặc claim bị source bác bỏ |
| `CONTRACT` | Có policy/template/prototype nhưng chưa có acceptance đáng tin cậy |
| `FIXTURE` | Implementation pass focused/disposable fixture |
| `OPERATIONAL` | Có canonical/consumer evidence và nhiều môi trường phù hợp |
| `LONG_HORIZON` | Có field evidence lâu dài, scale/fault budget và migration nhiều thế hệ |

Band không phải acceptance score hay thang điểm marketing. W4 không dùng self-score
V8 và không tuyên bố mục tiêu 9.2/10 của AOS-21 đã đạt.

## 2. Comparison matrix cấp nguyên lý

| ID | Concern | Legacy đã xác minh | Current đã xác minh | Kết luận |
| --- | --- | --- | --- | --- |
| C01 | Mission before build | Constitution First hỏi persona/mission/success; Planner yêu cầu objective | Skill tương ứng vẫn tồn tại; roadmap/work governance đưa mission vào gate | `PRESERVED`, chưa thành Genesis runtime |
| C02 | Source over memory | Protocol yêu cầu current source thắng memory | Authority order, source hash và stale-memory gate enforce bằng engine | `IMPROVED` |
| C03 | Context economy | JIT skill, một workflow và một capability | Boot nhỏ, progressive disclosure, one-primary policy tiếp tục | `PRESERVED` |
| C04 | Workflow/capability separation | Hai registry độc lập, resolver chọn từng domain | Hai registry còn độc lập; descriptor/policy bổ sung | `IMPROVED` |
| C05 | Core/project separation | Có trong prose nhưng mixed manifest và contamination vi phạm | Ownership policy, binding, fingerprint, derived state, protected digest | `IMPROVED` vật chất |
| C06 | Tool is not permission | Core nói rõ nhưng nhiều writer/MCP side effect yếu gate | MCP read-only; writes dùng approval/transaction; hard settings lock | `IMPROVED` |
| C07 | Architecture challenge | Skill 8 vector tồn tại | Skill rút gọn vẫn đủ 8 vector; governance yêu cầu challenge artifact | `PRESERVED`, automation `DEFERRED` |
| C08 | Knowledge no silent delete | Memory protocol summarize/archive | Context compaction giữ original, archive status và fixture no-delete | `IMPROVED` |
| C09 | Human control | Rule cấm auto action nhưng Git hook chỉ heuristic | Auto-commit/push/daemon hard-locked false; apply cần confirm | `IMPROVED` |
| C10 | Project input/output constitution | Không có direct contract; chỉ ba bề mặt gần nghĩa | Roadmap định nghĩa AOS-14 nhưng runtime chưa có | `UNKNOWN` lịch sử, `DEFERRED` hiện tại |

Kết luận nguyên lý: không có invariant cốt lõi nào trong tập evidence W2 bị current
architecture đảo ngược. Điều còn thiếu chủ yếu là biến nguyên lý thành authority và
automation hoàn chỉnh.

## 3. Comparison matrix cấp runtime

### Boot, integrity và ownership

| Capability | V8/P2 | V9.1/AOS-12.3 | Kết luận |
| --- | --- | --- | --- |
| Project identity gate | V8 không có; V9 baseline thêm binding state | BOUND/UNBOUND/DEGRADED, fingerprint, remote/marker checks | `IMPROVED` |
| Core integrity | V8 manifest 588 entry trộn owner | 195 release-only entry, 195/195 local | `IMPROVED` |
| Adapter preservation | V8 manifest xung đột local state | Update/package exclude application scopes và verify protected digest | `IMPROVED` |
| Vendor governance | 32 registered skill, full packages/ZIP/hook/script | 8 curated skill, MIT, full commit, allowlist và 9 file hash | `IMPROVED` |
| Portable deployment | Copy tree có thể mang InsureGO memory | Pure package + three unrelated fixture + path tests | `IMPROVED` |
| Global/client mutation | Có global-like hook/optional installer surface | Repository-local bridge/shim; no global mutation | `REJECTED` trust surface cũ |

### Routing và capability portfolio

| Capability | V8/P2 | V9.1/AOS-12.3 | Kết luận |
| --- | --- | --- | --- |
| Workflow count | 10 | 10 | `PRESERVED` inventory |
| One primary result | Có ở deterministic resolver | Có cùng fallback contract và policy filter | `PRESERVED` |
| Semantic routing | Chỉ substring | Trigger + phrase token + positive/negative overlap | `IMPROVED` explanation, semantic reasoning vẫn `DEFERRED` |
| Confidence/evidence | Score + matched trigger | Confidence, evidence, alternatives, exclusions, gap | `IMPROVED` |
| Lifecycle/permission filter | Không có descriptor lifecycle đầy đủ | Active state, override, permission/risk metadata | `IMPROVED` |
| Real routing quality | 5 routing case, không workload thật | Corpus rộng hơn nhưng canonical usage vẫn 0 | `UNKNOWN` operational precision |
| Internal capability breadth | 9, có creative/cinematic/adaptive UI | 7, không route riêng ba capability đó | `REMOVED`; impact `UNKNOWN` |
| Vendor breadth | 32 | 8 | Curated reduction; không thể gọi regression chỉ từ số lượng |

Router V2 là improvement về governance và explainability nhưng không hoàn tất tham
vọng “agent tự hiểu capability gap”. Model/agent judgment hiện nằm ngoài deterministic
helper và chưa có decision receipt gắn với route thực.

### Planning, Git và transaction safety

| Capability | V8/P2 | V9.1/AOS-12.3 | Kết luận |
| --- | --- | --- | --- |
| Plan content | Planner có objective/scope/file/risk/test | Work governance mở rộng authority/phase/task/handoff | `IMPROVED` contract, engine còn `DEFERRED` |
| Blast-radius enforcement | File count/prefix preflight, không đọc exact plan | Domain transaction bind HEAD/hash/diff/protected scope | `IMPROVED` |
| Git safety | Commit-message heuristic, hook có thể bypass | No-auto hard lock; commit/push không nằm trong transaction mặc định | `IMPROVED`; hook cũ `REJECTED` |
| Rollback | Benchmark dùng destructive Git trong branch tạm | Atomic writes, backups, rollback, crash recovery fixture | `IMPROVED` |
| Arbitrary command | Benchmark chạy shell string | Structured engine operation; package/migrate confirm | `REJECTED` unsafe executor cũ |
| One universal journal | Không có | Nhiều transaction service theo domain | `DEFERRED`; không phải regression |

### Memory và continuity

| Capability | V8/P2 | V9.1/AOS-12.3 | Kết luận |
| --- | --- | --- | --- |
| Fact provenance | Markdown rule | Record authority + source path/hash/commit | `IMPROVED` |
| Project contamination | InsureGO memory có thể được đọc | Binding/remote/project checks làm memory sai project DEGRADED | `IMPROVED` |
| Freshness | Reset instruction thủ công | FRESH/STALE/DEGRADED, ancestor-aware refresh | `IMPROVED` |
| Conflict | Không schema/rank check | Same-rank authority conflict detection | `IMPROVED` |
| Active work | Không ledger/handoff schema | Task owner/scope/base/status + handoff hash | `IMPROVED` |
| Concurrency | Không overlap gate | Scope overlap, stale target và lock fixture | `IMPROVED`, task graph `DEFERRED` |
| Compaction | Prose summarize/archive | No-delete compaction fixture và projection budget | `IMPROVED` |
| Completeness | Không critical-record contract | Vẫn chưa có Project Genesis/critical set | `DEFERRED`, không phải regression |
| Long-horizon migration | Không | V8/V9 fixture, schema v1 | `IMPROVED` ban đầu; multi-generation `DEFERRED` |

### Research, UI, clients và verification

| Capability | V8/P2 | V9.1/AOS-12.3 | Kết luận |
| --- | --- | --- | --- |
| Candidate admission | Optional fetch/full vendor surface | Zero-execution static gates, state machine, receipts | `IMPROVED` ở fixture |
| Real connectors | Optional fetch không đủ trust | Connector registry isolated nhưng chỉ local input | Unsafe fetch `REJECTED`; real connectors `DEFERRED` |
| Skill integration | Chủ yếu thủ công | One-approval plan/apply/recover/rollback engine | `IMPROVED` ở fixture; dogfooding `UNKNOWN` |
| User settings | Raw files | Shared domain + settings transaction + local UI | `IMPROVED` |
| UI acceptance | Không Control Center | HTTP security/parity, chưa browser UX E2E | `IMPROVED`; UX maturity `DEFERRED` |
| MCP | 6 tool, có write/exposure | 25 read-only tool | `IMPROVED` safety/capability |
| Client portability | Không governed bridge | 4 bridge entry; chỉ Codex fresh recovery verified | `IMPROVED`; non-Codex `DEFERRED` |
| Eval | 10 case hẹp | 27 aggregate case gọi nhiều fixture/fault suite | `IMPROVED` |
| Multi-OS CI | Không evidence trong snapshot | Hosted Ubuntu/macOS/Windows checkpoint | `IMPROVED` |
| Field maturity | Self-score, không acceptance | Một Codex recovery; 0 lifecycle/usage observation | `IMPROVED` evidence discipline, vẫn `CONTRACT/FIXTURE` ở nhiều domain |

## 4. Regression register

### R-01 — Safe orchestration observability chưa được thay thế

- Legacy evidence: V8 có structured trace/telemetry JSONL nhưng writer nhận arbitrary
  metadata/notes và không redaction secret/source/prompt.
- Current evidence: raw writer bị loại; chỉ còn activation receipt metadata có
  redaction boundary, canonical observation bằng 0.
- Classification: `REGRESSED` về diagnosability breadth, đồng thời `IMPROVED` về
  privacy/safety.
- Severity: material risk cho AOS-18, không blocker AOS-13.
- Không được làm: phục hồi V8 writer nguyên byte.
- Correct follow-up: AOS-18 phải định nghĩa event schema nhỏ, redaction, retention,
  usefulness metric và opt-in/owner visibility trước khi học từ outcome.

### R-02 — Creative/UI routing breadth bị thu hẹp

- Legacy evidence: `creative_ui`, `cinematic_experience`, `adaptive_design_ui` có
  route riêng ở V8; current registry không có ba ID đó dù creative guidance còn file.
- Classification: `REMOVED`; user harm `UNKNOWN`.
- Severity: follow-up, không blocker.
- Lý do chưa gọi regression: không có before/after workload corpus chứng minh current
  routing làm task UI kém hơn; số capability lớn hơn không tự chứng minh chất lượng.
- Correct follow-up: chỉ đánh giá khi AOS-21 có field corpus hoặc AOS-22 nhận capability
  gap từ usage evidence. Không khôi phục chỉ vì hoài niệm hoặc GitHub popularity.

### R-03 — Benchmark/performance signal bị mất nhưng implementation cũ không hợp lệ

- Legacy evidence: benchmark tool có snapshot/branch, nhưng chạy validation bằng
  `shell=True` và dùng destructive cleanup; metric lines/imports quá thô.
- Current evidence: tool đó bị loại; có timeout/fault/cross-platform fixture nhưng
  chưa có scale/performance budget.
- Classification: old implementation `REJECTED`; performance maturity `DEFERRED` đến
  AOS-19, không phải confirmed regression.

### R-04 — Mission-before-build chưa thành hard project contract

- Legacy evidence: Constitution First, Project Overview và Planner có ba phần gần
  nghĩa nhưng không có direct input/output schema.
- Current evidence: cùng hạt nhân còn đó, work governance ghi field, AOS-14 đã được
  đặt dependency nhưng chưa implement.
- Classification: persistent gap `DEFERRED`; claim “bị xóa” là `UNKNOWN`, không phải
  regression.

### R-05 — Agent-native automation chưa theo kịp platform governance

- Legacy evidence: advanced loop/planner/reviewer tồn tại dưới dạng instruction;
  không có task graph/delegation engine đáng tin cậy.
- Current evidence: durable task/handoff và overlap gate có, nhưng generator–critic,
  plan decision, subagent selection, lease/retry/cancel chưa runtime hóa.
- Classification: `IMPROVED` nền coordination nhưng autonomy `DEFERRED`; không phải
  legacy regression.

## 5. Mission-drift assessment

### Primary user và outcome

Theo owner-confirmed roadmap, primary user là người duy trì nhiều dự án qua nhiều
phiên/agent và có thể quay lại sau thời gian rất dài. Outcome không phải “có nhiều
skill”, mà là agent phục hồi đúng project truth, hiểu mục tiêu, tiếp tục an toàn, tự
phản biện/chọn hướng và tạo handoff bền vững mà không bắt chủ sở hữu nhớ cấu trúc nội
bộ.

### Alignment đã xác minh

| North Star concern | Current alignment |
| --- | --- |
| Không lạc project | Binding/fingerprint/remote/contamination gate mạnh |
| Không lạc state | Current status + Context Memory freshness + task/handoff |
| Không tin chat/memory mù quáng | Source/Git/runtime authority cao hơn |
| Không làm hỏng application | Ownership exclusion + protected digest + rollback |
| Không bắt nhớ skill path | Registry/card/router/UI đã có nền |
| Không vendor bừa | Pin/license/allowlist/static gate |
| Có thể copy sang project khác | Pure package + three fixture + client bridges |

### Drift và tension

1. **Platformization risk — material risk.** `_tools` là phần lớn executable surface,
   trong khi canonical workspace chưa có usage evidence. Thêm engine/UI trước khi
   đo user outcome có thể tối ưu governance machinery thay vì agent effectiveness.
2. **Safety–autonomy tension — cần W6 quyết định.** Owner muốn tự động hóa phán quyết,
   plan và delegation; Core hard-lock vẫn yêu cầu approval cho activation/write nhạy
   cảm. Đây không phải lỗi: autonomy phải vận hành bên trong owner-defined risk
   envelope. W6 cần nói rõ hành động nào tự động, hành động nào luôn cần approval.
3. **“100% recovery” ambiguity — blocker cho claim, không blocker nghiên cứu.** Không
   có versioned critical-record set nên không thể đo 100%. AOS-14/15 phải chuyển câu
   này thành completeness contract hữu hạn và test được.
4. **Tooling before meaning — material risk.** Router và memory biết cách chọn/lưu,
   nhưng chưa có Genesis authority để biết điều gì là outcome quan trọng nhất.
5. **Skill breadth distraction — đã được roadmap kiểm soát.** AOS-22 bị hoãn đúng để
   tránh quay lại portfolio lớn trước khi capability gap có operational evidence.

### Phán quyết

- Mission reversal: **không có bằng chứng**.
- Fundamental architecture drift: **không**; layering và authority tiến đúng hướng.
- Implementation imbalance: **có, mức material**; safety/release vượt meaning/
  autonomy/learning.
- Scope bloat risk: **có, được kiểm soát một phần** bằng phase ordering và skill
  assembly deferral.
- Cần rollback current architecture: **không**.
- Cần khóa target constitution trước implementation tiếp: **có**; đây là exit gate
  W6 và dependency AOS-14.

## 6. Scorecard maturity theo North Star

| Dimension roadmap | Legacy band | Current band | Evidence/gap quyết định band |
| --- | --- | --- | --- |
| Project Genesis | `CONTRACT` | `CONTRACT` | Có mission/template nhưng chưa schema/lifecycle confirmed |
| Context continuity | `CONTRACT` | `FIXTURE` | Current có engine, canonical FRESH và 24-case fixture; chưa long horizon |
| Work governance | `CONTRACT` | `CONTRACT+` | Durable policy/task/handoff đang dùng; portable record framework chưa có |
| Decision intelligence | `CONTRACT` | `CONTRACT+` | Challenge/router explanation có; chưa generator–critic/decision receipt runtime |
| Multi-agent orchestration | `ABSENT` | `CONTRACT` | Scope overlap/handoff có; chưa task graph/delegation/lease runtime |
| Safety và ownership | `CONTRACT` nhưng vi phạm | `OPERATIONAL` | BOUND, 195/195, protected scope, rollback và canonical use |
| Reliability | `CONTRACT` | `FIXTURE+` | Nhiều failure fixture + hosted CI; chưa soak/field fault budget |
| Scale và efficiency | `CONTRACT` | `CONTRACT` | Có budget/timeout; chưa load/large-context target |
| Explainability và UX | `CONTRACT` | `FIXTURE` | Shared domain/UI/HTTP test; chưa owner/browser usability evidence |
| Portability | `ABSENT` do contamination | `OPERATIONAL-` | 3 fixture, 3 OS, Codex recovery; chưa 3 real project/multi-client |
| Evolvability | `CONTRACT` | `FIXTURE` | Update/migration/schema exists; chưa multi-generation semantic migration |

Hai kết luận không được trộn:

- **Engineering foundation:** đã đủ mạnh để tiếp tục có kiểm soát; safety, integrity,
  release và transaction không cần “đập đi xây lại”.
- **North Star maturity:** chưa gần 10; năm dimension meaning/decision/multi-agent/
  scale/learning vẫn ở band `CONTRACT` hoặc thấp hơn. Mục tiêu 9.2/10 chỉ có thể được
  đánh giá ở AOS-21 sau field evidence, không thể đạt bằng thêm tài liệu hoặc feature.

## 7. Architecture challenge record

### Product

- Finding: system giải quyết đúng pain “mất context qua phiên”, nhưng chưa định nghĩa
  observable project outcome ở cấp Genesis.
- Classification: material risk.
- Mitigation: AOS-14 trước mọi autonomy rộng.

### UX

- Finding: Control Center và Vietnamese-first governance giảm cognitive load, nhưng
  người dùng vẫn cần hiểu phase/receipt và UI chưa qua usability/browser E2E.
- Classification: follow-up AOS-20/AOS-21.

### Architecture

- Finding: authority/ownership rõ; rủi ro là ba transaction service và governance
  record dạng docs có thể tiến hóa không đồng bộ.
- Classification: material risk AOS-15/AOS-19; chưa là blocker.

### Scale

- Finding: projection/context/candidate budget có, nhưng không có evidence cho hàng
  nghìn record hoặc nhiều agent concurrent thật.
- Classification: follow-up AOS-19.

### Operations

- Finding: doctor/receipt/rollback tốt; orchestration observability và task rebase còn
  thiếu.
- Classification: material risk AOS-15/AOS-18.

### Cost

- Finding: Python standard library và optional connector giữ runtime cost thấp;
  document/tool complexity tạo maintenance cost tăng nếu phase không khóa authority.
- Classification: follow-up; dùng one-authority rule và schema generation.

### Compliance

- Finding: supply-chain/privacy boundary mạnh; public publication vẫn block vì thiếu
  project license và non-Codex evidence.
- Classification: intentional blocker cho publication, không blocker private work.

### Black swan

- Finding: corrupt memory, stale plan, partial write, connector outage và wrong project
  đã có fixture; compromised client bỏ qua bridge, multi-generation corruption và
  real concurrent agents chưa được chứng minh.
- Classification: material risk/follow-up AOS-15, AOS-17, AOS-19, AOS-21.

## 8. Quyết định và boundary chuyển sang W5/W6

1. **Giữ nguyên:** ownership split, derived lifecycle, manifest purity, vendor pin,
   one-primary routing, Context Memory authority, two-phase transaction, read-only
   MCP và repository-local client bridge.
2. **Không phục hồi:** mixed manifest, opaque/full vendor package, arbitrary shell
   benchmark, commit-message hook, write-capable MCP hoặc unredacted telemetry.
3. **Phải giải quyết trước autonomy:** Project Genesis và critical-record contract.
4. **Phải bổ sung sau Genesis:** durable decision/work record, task graph, safe
   observability và outcome learning theo phase AOS-15–AOS-18.
5. **Chỉ phục hồi capability breadth khi có evidence:** creative/UI route hoặc skill
   khác chờ field gap/AOS-22.
6. **W5 không được sửa phán quyết này bằng authority ngoại vi:** NotebookLM được dùng
   để tìm blind spot và synthesis; mọi khác biệt phải quay lại W2/W3/Git evidence.
7. **W6 phải khóa tension:** owner constitution và autonomy/risk envelope trước khi
   chấp nhận implementation AOS-14.

## 9. Claim ledger W4

| ID | Claim | Kết luận |
| --- | --- | --- |
| W4-C01 | Current system đã đảo ngược mission cũ | `REJECTED` |
| W4-C02 | Safety, project isolation và integrity được cải thiện | `VERIFIED` |
| W4-C03 | Router V2 đã đạt semantic agent reasoning | `REJECTED` |
| W4-C04 | Direct project input/output contract bị xóa khỏi legacy | `UNKNOWN` |
| W4-C05 | Project Genesis là capability gap hiện tại | `VERIFIED`; `DEFERRED` AOS-14 |
| W4-C06 | Context Memory giải quyết phần lớn contamination/freshness/handoff gap P2 | `VERIFIED` ở fixture/canonical |
| W4-C07 | Context Memory đảm bảo 100% long-horizon recovery | `REJECTED` hiện tại |
| W4-C08 | Loại V8 trace là safety improvement | `VERIFIED` |
| W4-C09 | Current có observability thay thế tương đương | `REJECTED`; regression breadth R-01 |
| W4-C10 | Thu hẹp creative/UI capability chắc chắn làm chất lượng kém hơn | `UNKNOWN` |
| W4-C11 | Autonomous decision và multi-agent runtime từng hoàn thiện ở legacy | `REJECTED` |
| W4-C12 | Current engineering foundation đủ để tiếp tục thay vì rewrite toàn bộ | `VERIFIED` trong scope W2/W3 |
| W4-C13 | Current North Star maturity đã gần 10 | `REJECTED`; thiếu field/long-horizon evidence |
| W4-C14 | Phase ordering AOS-14 → AOS-21 xử lý đúng dependency chính | `VERIFIED` về logic dependency; acceptance tương lai vẫn `UNKNOWN` |

## 10. Hành động tiếp theo

W4 không tạo implementation task. Sau checkpoint/handoff:

1. W5 tạo NotebookLM architecture-evolution notebook và Studio artifacts từ source
   manifest đã pin;
2. đối chiếu từng external synthesis claim với W2/W3/W4, ghi conflict hoặc blind spot;
3. W6 dùng owner-confirmed intent, comparison result và challenge record để đề xuất
   target constitution cùng risk envelope;
4. chỉ sau khi AOS-13 exit gate pass mới mở implementation AOS-14.

Không thay đổi Core/runtime, không lắp skill và không đổi roadmap phase order trong
W4.
