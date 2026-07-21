# Dựng lại kiến trúc Agent OS cũ — P0 đến P2

- Workstream: `AOS13-W2`
- Trạng thái: `VERIFIED` cho reconstruction từ tập bằng chứng đã pin
- Base commit: `5a2fa75f3fe2caf0321e9f2ff3094db434e8a4bb`
- Evidence authority: [source manifest](../evidence/source-manifest.json)
- Phạm vi: P0 hồi cứu V1–V7.7.6, P1 snapshot V8.0.7 và P2 chuyển tiếp V9

## Kết luận điều hành

Kiến trúc cũ không phải một khối prompt tùy tiện. Từ narrative P0 và source P1 có
thể dựng lại một đường phát triển nhất quán: prompt tĩnh → mở rộng skill → điều chỉnh
hành vi → quality/memory → thinking layer → routing và runtime tooling. Hạt nhân tốt
nhất của hệ thống cũ là **mission trước implementation**, **source trước memory**,
**load ít nhưng suy luận đủ sâu**, **một authority cho mỗi routing domain** và **tách
Core khỏi Project Adapter**.

Snapshot V8.0.7 chứng minh năm lớp kiến trúc, hai registry routing, mười workflow,
resolver xác định, preflight, MCP wrapper, manifest và mười behavioral eval thật sự
tồn tại. Tuy nhiên, snapshot cũng chứng minh khoảng cách lớn giữa contract và khả năng
enforce: routing vẫn là substring matching; blast radius không bị chặn theo exact
approved plan; trace nhận `notes`/`metadata` tùy ý mà không có content redactor; Git
hook chỉ dò vài chuỗi trong commit message; benchmark chạy shell string; và integrity
manifest trộn release-owned bytes với Project Adapter/Project Memory đang chứa dữ
liệu InsureGO.

V9 là một lần **tách ownership và thu nhỏ trust surface**, không phải viết lại toàn
bộ trí tuệ điều phối. Nó giảm `.agents` từ 590 xuống 123 file, thêm lifecycle engine,
binding schema, base release manifest, vendor lock và root bridge, đồng thời giữ
nguyên mười workflow cùng thuật toán resolver V8. Working baseline V9 vẫn cố ý bảo
toàn application-owned contamination và ở trạng thái `UNBOUND`; AOS-4 sau đó mới
bind LiveTube và thay dữ liệu nhiễm bằng evidence của đúng repository. Vì vậy,
checkpoint V9 baseline không được hiểu là context migration đã hoàn tất.

Không tìm thấy contract có bằng chứng trực tiếp tên là “project input/output”. Điều
người dùng nhớ có họ hàng rõ với ba bề mặt V8 đã xác minh: Constitution First hỏi
persona/mission/success metric; Project Overview ghi purpose/users/modules/stack/
constraints; Planner xuất objective/scope/files/risks/tests. Việc từng có một contract
input/output mạnh hơn rồi bị xóa vẫn là `UNKNOWN`, không được suy diễn thành fact.

## Quy tắc bằng chứng

| Nhãn | Nghĩa trong báo cáo này |
| --- | --- |
| `VERIFIED` | Có byte ở commit Git đã pin hoặc phép đếm/đối chiếu trực tiếp từ byte đó |
| `INFERRED` | Narrative hồi cứu nhất quán nhưng chưa có snapshot Git trực tiếp |
| `UNKNOWN` | Chưa đủ bằng chứng để xác nhận hay bác bỏ |
| `REJECTED` | Claim mạnh hơn điều source thực tế có thể chứng minh |

Không dùng điểm tự chấm 8.6–9.2 trong báo cáo V8 làm maturity evidence. Không dùng
tên file, README claim hoặc NotebookLM để tuyên bố runtime behavior. NotebookLM chưa
được dùng ở W2; synthesis độc lập thuộc W5.

## P0 — Dòng tư tưởng trước snapshot Git trực tiếp

P0 chỉ có retrospective narrative nên toàn bộ phần này là `INFERRED`, trừ khi một
khái niệm tiếp tục xuất hiện trong source V8 của P1.

| Thời kỳ | Reconstruction | Trạng thái |
| --- | --- | --- |
| V1–V3 | Prompt/rule tĩnh lớn; chi phí context cao, khó thích nghi và khó scale | `INFERRED` |
| V4–V6 | Tách kiến thức thành nhiều skill nhưng từng load quá rộng, tạo context pollution và entropy | `INFERRED` |
| V7.0–V7.6 | Chuyển trọng tâm sang behavior: source-of-truth, tool discipline và capability routing | `INFERRED` |
| V7.7–V7.7.4 | Quality gates, memory maintenance, tool-neutral verification, vendor curation và capability registry | `INFERRED` |
| V7.7.5–V7.7.6 | Thinking layer: Constitution First, Architecture Challenge và task documentation theo yêu cầu | `INFERRED` |
| V7.8–V8.0.7 | Dọn duplicate/phantom path, hợp nhất routing, thêm preflight, MCP, trace và eval | P0 narrative `INFERRED`; snapshot cuối P1 `VERIFIED` |

Các lesson lặp lại xuyên narrative là có giá trị định hướng, nhưng lý do lịch sử của
chúng chưa thể tái hiện độc lập: không load toàn bộ skill, không tự gọi tool chỉ vì
tool tồn tại, không tạo dual router, không nhét fact dự án vào Core, không vendor
package thiếu curation và không build trước khi xác định mission.

### Hạt nhân constitution đã tìm lại

Source V8 tại commit `2884e059` xác minh ba bề mặt bổ sung cho nhau:

1. `skills/thinking/constitution-first/SKILL.md` yêu cầu xác định Persona #1,
   mission, success criteria và product strategy; năm câu hỏi kiểm tra người được
   phục vụ, mission được hỗ trợ, metric được cải thiện, mission drift và giá trị nếu
   bỏ proposal.
2. `project-template/project-overview.md` dành chỗ cho project name, product purpose,
   main users, main modules, tech stack và non-negotiable constraints.
3. `workflows/planner.md` yêu cầu plan có objective, scope, expected related files,
   risks và cách test.

Ba bề mặt này giải thích hợp lý ký ức “xác định điểm mấu chốt của dự án trước khi
xây”. Nhưng không bề mặt nào ở snapshot P1 định nghĩa rõ một schema input →
transformation → output → acceptance cho toàn project. Claim rằng contract đó từng
tồn tại nguyên vẹn rồi bị xóa được giữ ở trạng thái `UNKNOWN` để W4 đánh giá như một
candidate gap, không phải regression đã chứng minh.

## P1 — Kiến trúc V8.0.7 đã xác minh

### Mô hình năm lớp

| Lớp | Byte thực tế | Trách nhiệm được xác minh | Vấn đề được xác minh |
| --- | --- | --- | --- |
| Core OS | `.agents/AGENTS.md`, `core/**` | Mission, authority, boot, mode, context, safety và behavior rules | Phần lớn enforcement vẫn dựa vào agent/client tuân thủ Markdown |
| Routing | `routing/capability-registry.json`, `routing/workflow-registry.json` | Chọn workflow riêng với capability/skill; một primary result | Resolver chỉ chấm trigger substring; không có semantic model, conflict graph hay permission filtering |
| Project Adapter | `project/**`, `skills/project-memory/**` | Local test config, preference và project memory | Dữ liệu InsureGO nằm trong snapshot LiveTube; chưa có binding/fingerprint gate |
| Skills/Vendor | `skills/**`, `vendor/**`, `_vendor/**` | Procedure chuyên biệt và package bên thứ ba on-demand | Portfolio rất lớn, có ZIP opaque, full upstream tree, hook/script/meta-router và provenance không đồng nhất |
| Tooling/History/Telemetry | `_tools/**`, `_manifest/**`, `_telemetry/**`, `evals/**` | Preflight, resolver, MCP, trace, manifest, benchmark và eval | Manifest trộn ownership; nhiều tool ghi state hoặc chạy shell nhưng approval/enforcement chưa transaction hóa |

Mô hình “Shield + Sword” là mô tả phù hợp với source: Core/routing giữ policy, còn
vendor skill cung cấp workflow. Nó là một abstraction hữu ích, nhưng không tự tạo
security boundary; boundary thực phụ thuộc vào caller và tool implementation.

### Luồng điều phối V8

```text
User task
   ↓
.agents/AGENTS.md + bootstrap + runtime-state
   ↓
Boundary/self-critique và context triage
   ↓
workflow-registry ──→ một workflow
   ↓
capability-registry ──→ một capability hoặc vendor skill
   ↓
JIT load path/skill + inspect source/dependencies
   ↓
preflight/path validation
   ↓
authorized implementation + project checks
   ↓
manifest/routing/eval checks; optional trace/telemetry
```

Đây là luồng **contractual** đã hiện diện trong boot documents. Chỉ các bước được
tool cụ thể kiểm tra mới được coi là hard evidence. Việc agent luôn chạy đầy đủ chuỗi
trong mọi client là `UNKNOWN` vì không có client-interception acceptance evidence ở
snapshot.

### Inventory định lượng

| Chỉ số tại `2884e059` | Giá trị xác minh |
| --- | ---: |
| Tổng file dưới `.agents` | 590 |
| Tổng raw blob bytes | 7,444,155 |
| Core | 14 file |
| Routing | 7 file |
| Workflows | 10 file |
| Skills | 124 file |
| Vendor | 362 file |
| Tools | 15 file |
| Capability nội bộ | 9 |
| Vendor skill đăng ký | 32 |
| Slash command entry gồm `_policy` | 9 |
| Behavioral eval | 10 |
| MCP tool | 6 |
| Manifest entry | 588 |

Chín capability nội bộ là `fast_ui_fix`, `standard_feature`, `creative_ui`,
`cinematic_experience`, `architecture_refactor`, `security_review`,
`adaptive_design_ui`, `quality_gates` và `memory_maintenance`. Mười workflow là
planner, executor, reviewer, fast loop, advanced loop, debugging, refactoring,
creative experience, frontend runtime verification và Git commit.

### Routing thực tế

`agent_os_resolver.py` chuẩn hóa prompt/file/error thành chữ thường, rồi tìm từng
trigger như substring. Một match bắt đầu ở 70 điểm (`55 + 15 × số match`, tối đa
100); tie-break dùng mode rank và ID. Không match thì fallback sang planner/executor/
reviewer/debugging và `standard_feature`.

Kết luận:

- `VERIFIED`: resolver trả một workflow và một capability theo thuật toán xác định,
  có matched trigger, score, fallback warning và prompt hash.
- `REJECTED`: claim “semantic routing” nếu được hiểu là semantic embedding, model
  reasoning hay meaning-aware classifier. Source chỉ có keyword/substring scoring.
- `UNKNOWN`: routing precision trên workload thực; bộ eval chỉ có năm routing case
  và không có ambiguous/conflict/negative corpus đủ rộng.

### Preflight, blast radius và Git safety

`v8_preflight.py` kiểm tra mode file limit, blocked prefix, path tồn tại, registry
schema, `.agentignore` minimum và eval registry. Khi quá file limit, “soft gate” dùng
trung bình lines/file và imports/file; đây không phải metric chứng minh blast radius
hay coupling architecture.

- `VERIFIED`: tool có thể block số file vượt limit hoặc path bị cấm.
- `REJECTED`: claim preflight hard-enforce exact file list của một approved
  `implementation_plan.md`; script không đọc plan và không chặn filesystem write.
- `REJECTED`: claim Complexity Density/Coupling Index đủ chứng minh refactor an toàn;
  hai phép chia thô không đo dependency graph hay behavior.
- `VERIFIED`: `git-safety-hook.sh` chặn commit message khớp vài cụm từ như
  `auto-commit`.
- `REJECTED`: claim hook ngăn agent tự commit. Hook không biết actor, có thể bỏ qua
  bằng message khác hoặc `--no-verify`, và còn cần được cài vào `.git/hooks`.

`run-benchmark.py` có branch tạm, clean-worktree precondition, snapshot `.agents` và
cleanup. Tuy vậy nó nhận validation command dạng string và chạy với `shell=True`, sau
đó dùng `reset --hard`/`clean -fd` trong branch tạm. Đây là trust surface lớn, phù hợp
để loại khỏi portable runtime cho tới khi command descriptors và transaction engine
được kiểm soát.

### MCP, telemetry và eval

MCP V8 có sáu tool: preflight, routing validation, routing resolution, telemetry
record, trace record và optional skill fetch. Ba tool sau có side effect hoặc material
filesystem exposure, nên MCP không phải read-only.

Trace collector có structured span và giới hạn `notes` 500 ký tự, nhưng nhận
`metadata` JSON tùy ý rồi ghi thẳng JSONL. Telemetry cũng ghi `notes` nguyên văn.
Không có secret/source/prompt detector trong hai writer.

- `VERIFIED`: structured JSONL trace/telemetry writer tồn tại.
- `REJECTED`: claim “redacted” nếu hiểu là tool tự phát hiện và loại raw prompt,
  source hoặc secret. Privacy là caller contract, chưa phải enforcement.

Bộ 10 eval kiểm tra năm routing case, hai firewall case, hai command integrity case
và MCP tool listing. Đây là bước tiến quan trọng từ prose sang regression, nhưng chưa
kiểm tra transaction rollback, contamination, client boot, concurrency, permission,
redaction hay multi-session recovery.

### Integrity và ownership contradiction

`current-files-sha256.json` có 588 entry và collector quét gần như toàn bộ `.agents`.
Nó ký 2 file `project/**`, 2 file `skills/project-memory/**` và 361 file `vendor/**`.
Project Memory ở đúng snapshot ghi project là InsureGO, React/Vite/MUI/Tailwind và
insurance CMS dù commit nằm trong LiveTube.

Do đó:

- `VERIFIED`: manifest phát hiện byte thiếu/thừa/đổi trong mixed tree.
- `REJECTED`: claim V8 có độc lập Core/Adapter integrity. Adapter thay đổi hợp lệ làm
  manifest Core lệch vì chưa tách ownership.
- `REJECTED`: claim snapshot V8 portable ngay khi copy. Copy toàn `.agents` mang theo
  Project Adapter/Memory của dự án khác.
- `VERIFIED`: contamination không nằm trong universal Core/routing, nhưng vẫn nằm
  trong deployed Agent OS tree và có thể được boot flow đọc như project context.

### Memory và continuity

Bốn protocol memory của V8 gồm long-term memory, maintenance, context refresh và
taste memory. Chúng yêu cầu fact verified, source thắng memory và summarize → archive
thay vì xóa. Project Memory dùng bảng relational để ghi quyết định.

Điểm mạnh là có nguyên tắc bảo toàn knowledge và chống speculative memory. Điểm yếu
là không có machine schema cho record authority/freshness/conflict, project binding,
active task ledger, handoff receipt, source hash, stale base detection hoặc overlap
control. “Relational SQL Memory” thực tế là Markdown table, không phải relational
engine. Contamination InsureGO chứng minh reset-by-instruction chưa đủ làm isolation
boundary.

## P2 — Chuyển tiếp V9 đã xác minh

### Điều V9 thay đổi ở gốc

Commit `8539a275` thêm một boundary có thể kiểm tra thay vì chỉ nhắc agent tự giữ:

- ownership policy tách release-owned, application-owned và runtime scope;
- base release manifest chỉ ký release-owned paths;
- lifecycle engine chung cho CLI/MCP với `verify-core`, `verify-adapter`,
  `verify-vendors`, `validate-skills` và `doctor`;
- derived state `UNBOUND`, `BOUND`, `DEGRADED`;
- binding/fingerprint schema cấm absolute path, secret-like field và unsafe marker;
- root `AGENTS.md` bridge cho client discovery;
- vendor lock pin commit, license, allowlist và file hash;
- MCP chuyển thành bề mặt read-only cho diagnostics/routing;
- ZIP optional pack, global-like hooks, arbitrary benchmark và telemetry/trace writer
  bị loại khỏi active release.

Đây là thay đổi từ “hãy tôn trọng boundary” sang “derive state và block authority khi
boundary chưa được chứng minh”. Nó trực tiếp giải quyết failure mode nghiêm trọng
nhất của V8: project memory của repository khác có thể tồn tại trong deployment mà
không có identity gate.

### Điều V9 chưa thay đổi ở baseline

Resolver V9 chỉ đổi version string; thuật toán giống V8 byte-for-byte ngoài metadata.
Mười workflow được giữ nguyên. Bốn protocol memory chỉ đổi header version ở hai file.
V9 working baseline cũng bảo toàn nguyên byte Project Memory nhiễm InsureGO vì contract
quy định Core update không được tự sửa application-owned state.

Điều này là hành vi đúng về ownership nhưng phải diễn giải chính xác:

1. `8539a275`: Core V9 pass nhưng adapter chưa bind; doctor trả `UNBOUND`; Project
   Memory vật lý còn đó nhưng không có authority.
2. `d8f8fd36`: AOS-4 bind `livetube-voice-dubber`, tạo fingerprint, sửa project config,
   testing config, tech-debt log và Project Memory bằng evidence LiveTube; doctor trả
   `BOUND`.
3. `2d7910cf`: thêm read-only update planner; chưa có apply.
4. `75095aa0`: ghi nhận canonical source độc lập đã tồn tại; planner vẫn không ghi.

V9 vì vậy là **ownership/lifecycle transition**. Nó chưa phải Context Memory system,
Router V2 hay transactional update hoàn chỉnh; các capability đó thuộc P3–P4.

### Co rút trust surface V8 → V9

| Chỉ số | V8 `2884e059` | V9 `8539a275` | Thay đổi |
| --- | ---: | ---: | ---: |
| File `.agents` | 590 | 123 | −467 (−79.15%) |
| Raw blob bytes | 7,444,155 | 419,081 | −94.37% |
| Skills files | 124 | 11 | −113 (−91.13%) |
| Vendor files | 362 | 13 | −349 (−96.41%) |
| Tool files | 15 | 9 | −6 (−40.00%) |
| Internal capabilities | 9 | 7 | −2 |
| Registered vendor skills | 32 | 8 | −24 (−75.00%) |
| Workflows | 10 | 10 | Không đổi |
| Behavioral evals | 10 | 13 | +3 |
| MCP tools | 6 | 8 | +2 |
| Release manifest entries | mixed 588 | release-only 118 | Đổi semantic ownership |

Git diff giữa hai snapshot có 556 file, 3,041 dòng thêm và 118,140 dòng xóa. Phần
lớn deletion đến từ full vendor packages, Office schemas, specialized React/React
Native/GSAP rules, optional archive và vendor hooks/scripts. Con số nhỏ hơn không tự
chứng minh thông minh hơn; nó chứng minh trust/context/supply-chain surface được thu
nhỏ. Capability loss thực tế phải được W3–W4 đánh giá theo task corpus.

## Những gì được giữ, đổi hoặc loại bỏ

| Khái niệm | P1 → P2 | Phân loại |
| --- | --- | --- |
| Mission “preserve intelligence, reduce orchestration overhead” | Giữ và viết gọn | Preserved |
| Source/user evidence thắng memory | Giữ | Preserved |
| Load task-relevant context, một primary capability | Giữ | Preserved |
| Workflow registry và capability registry tách domain | Giữ | Preserved |
| 10 workflow core | Giữ nguyên inventory | Preserved |
| Constitution First và Architecture Challenge | Giữ, rút gọn, bỏ side effect tự ghi debt | Improved boundary |
| Core/project separation | Từ prose thành ownership policy + binding/lifecycle | Material improvement |
| Manifest integrity | Từ mixed whole-tree sang release-only inventory | Material improvement |
| Vendor portfolio | 32 đăng ký/full packages → 8 byte-pinned skills | Curated reduction |
| Slash command layer | Loại | Removed; không đủ evidence để gọi là regression |
| Optional ZIP/fetch | Loại | Rejected trust surface |
| Trace/telemetry writer | Loại ở active V9 | Safety improvement, observability trade-off |
| Benchmark/Git hook | Loại | Rejected unsafe/weak enforcement |
| Specialized creative/UI capabilities | Giảm | Capability narrowing; cần corpus để chấm impact |
| Memory protocols | Gần như giữ nguyên | Unresolved continuity gap ở P2 |
| Resolver algorithm | Gần như giữ nguyên | Unresolved routing gap ở P2 |

## Claim ledger trọng yếu

| Claim | Kết luận | Bằng chứng/nguyên nhân |
| --- | --- | --- |
| Agent OS cũ có mission và architecture, không chỉ là prompt pack | `VERIFIED` ở P1 | Core mission, architecture, registries và tools tồn tại tại `2884e059` |
| V1–V7.7.6 diễn ra đúng từng version như narrative | `INFERRED` | Không có direct Git snapshot đã tìm thấy |
| V8 có năm lớp | `VERIFIED` | Tree và source cho đủ Core, routing, project, skills/vendor, tooling |
| V8 routing là semantic | `REJECTED` theo nghĩa mạnh | Resolver chỉ substring score |
| V8 load đúng một primary result | `VERIFIED` ở resolver | `select_best` trả một candidate hoặc fallback |
| V8 blast radius hard-block mọi write ngoài plan | `REJECTED` | Preflight không đọc approved plan và không intercept write |
| V8 trace tự redaction secret/source/prompt | `REJECTED` | Arbitrary metadata/notes được ghi, chỉ notes bị truncate |
| V8 integrity bảo vệ release độc lập với adapter | `REJECTED` | Mixed manifest ký cả `project/**` và Project Memory |
| V8 Project Memory bị contamination | `VERIFIED` | Snapshot LiveTube ghi InsureGO/Cargo-related project state |
| V9 giải quyết contamination ngay ở baseline bằng xóa adapter | `REJECTED` | Baseline bảo toàn bytes nhưng `UNBOUND`; AOS-4 mới migration |
| V9 tách ownership và derived state bằng code | `VERIFIED` | Lifecycle, schemas, policy, manifest và eval ở `8539a275` |
| V9 nâng cấp resolver | `REJECTED` ở baseline | Thuật toán giống V8, chỉ registry portfolio đổi |
| V9 nâng cấp long-term Context Memory | `REJECTED` ở baseline | Memory protocols hầu như không đổi; AOS-11 thuộc thời kỳ sau |
| Contract input/output toàn project từng tồn tại | `UNKNOWN` | Chỉ tìm thấy constitution/project-overview/planner gần nghĩa |
| Điểm V8 9.1/10 là acceptance evidence | `REJECTED` | Self-assessment, không có independent maturity corpus |

## Điểm mạnh phải bảo toàn

1. Mission alignment trước build: persona, mission và observable success không được
   trở thành nghi thức hình thức.
2. Source-of-truth và evidence hierarchy: memory/research không thắng Git/runtime.
3. Context economy: skill/capability chỉ nạp JIT, không load full portfolio.
4. Một authority cho mỗi concern: workflow và capability là hai domain khác nhau.
5. Core project-agnostic, Project Adapter chứa fact địa phương.
6. Tool availability không đồng nghĩa permission.
7. Plan cần objective, scope, risk và verification.
8. Architecture challenge phải bao phủ product, UX, architecture, scale, operations,
   cost, compliance và black swan.
9. Knowledge được summarize/archive có provenance, không silent delete.
10. Governance phải tiến hóa thành test/runtime boundary thay vì chỉ tăng prompt.

## Anti-pattern không được quay lại

- Whole-tree manifest trộn release bytes với application memory.
- Copy deployment rồi tin Project Memory trước khi bind identity.
- Full vendor import, opaque archive, meta-router, hook hoặc installer trong active
  runtime chỉ vì upstream nổi tiếng.
- Gọi keyword matching là semantic intelligence.
- Gọi Markdown rule là hard enforcement khi không có interceptor/transaction/test.
- Cho telemetry nhận payload tùy ý rồi gọi là redacted.
- Dùng lines/file hay imports/file làm bằng chứng architecture safety.
- Chạy arbitrary shell command từ task/config không có structured command boundary.
- Dùng commit-message heuristic để tuyên bố ngăn auto-commit.
- Dùng self-score, README hoặc file name làm completion evidence.
- Tạo memory narrative không có project identity, source hash, freshness, conflict và
  task ownership.
- Xóa capability cũ hoặc khôi phục capability cũ chỉ vì số lượng, không có task/eval
  evidence.

## Câu hỏi chuyển giao cho W3 và W4

W3 phải audit kiến trúc hiện tại độc lập, không dùng W2 như bằng chứng current-state:

1. Constitution hiện tại có lưu project input, transformation, output, acceptance,
   non-goal và success evidence đủ rõ hay không?
2. Router hiện tại đã vượt substring matching tới mức nào, và explanation/conflict/
   permission/fallback có được eval bằng adversarial corpus không?
3. Context Memory hiện tại đã sửa đầy đủ contamination, freshness, conflict, task,
   handoff và compaction gap của P2 chưa?
4. Durable Work Governance có buộc plan/challenge/decision/verification/handoff sống
   ngoài chat và có một authority duy nhất không?
5. Transaction engine hiện tại có thay thế an toàn benchmark/Git hook cũ không?
6. Observability hiện tại có privacy schema và usefulness evidence hay chỉ tránh ghi?
7. Capability nào của V8 được client-native plugin thay thế, capability nào thật sự
   mất và capability nào đúng ra phải loại bỏ?

W4 sau đó mới phân loại từng điểm là `preserved`, `improved`, `removed`, `regressed`
hoặc `rejected`, rồi kết luận mission drift. W2 không tự chấm điểm kiến trúc hiện tại
và không đề xuất implementation trước comparison gate.

## Reproduction evidence

Toàn bộ số liệu có thể tái tạo từ hai repository đã pin:

```bash
# Trong LiveTube historical consumer
git ls-tree -r --name-only 2884e059cd5d104f81b54e1c1cc81dfd2c5f6d3a .agents
git ls-tree -r --name-only 8539a275969e10af7199f79b4ee6038aaf30f3e1 .agents
git show 2884e059cd5d104f81b54e1c1cc81dfd2c5f6d3a:.agents/routing/capability-registry.json
git show 2884e059cd5d104f81b54e1c1cc81dfd2c5f6d3a:.agents/_tools/agent_os_resolver.py
git show 2884e059cd5d104f81b54e1c1cc81dfd2c5f6d3a:.agents/_manifest/current-files-sha256.json
git show 8539a275969e10af7199f79b4ee6038aaf30f3e1:.agents/_tools/agent_os_lifecycle.py
git show d8f8fd36bb91477172ec8291db0af266f93ce924:.agents/project/project-binding.json
```

Legacy narrative hiện được bảo toàn dưới
[`legacy/`](../../../../.agents/_manifest/legacy/). Mọi commit, artifact hash, authority
class và known gap dùng trong báo cáo nằm trong
[`source-manifest.json`](../evidence/source-manifest.json).
