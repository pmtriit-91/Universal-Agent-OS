# UX04 — Project Mission Control

Packet `TL-OWNER-CONSOLE-UX04-PROJECT-MISSION-CONTROL-FULL-GOAL-2026-09-08`.
Base local/remote main: `9c5eaa6785258cc94e1e73addf7f735df44f395e`, worktree sạch.
Task duy nhất `owner-console-ux04-project-mission-control`; lifecycle BOUND, claim FRESH.
Owner explicitly authorizes substantial consolidated task, thay default decomposition
cho packet này. Envelope hữu hạn: 12 non-generated paths, ≤2400 source/test growth lines,
≤340 docs growth lines, ≤20 cases/shard, 120s/command, heartbeat10s, kill process tree,
zero retry. Checkpoints U1/U2 contract → implementation/falsification → final handoff.
Root tooling không tăng. Không tạo task khác hoặc mở phase.

## U1 — source authority inventory

| Thông tin | Authority | Disposition |
| --- | --- | --- |
| Mission | Confirmed Project Genesis desired_outcome; roadmap mission là constitutional narrative | SUPPORTED FROM CANONICAL SOURCE; chỉ field allowlist, không raw claims dump |
| Roadmap order/purpose/exit | docs/roadmap.md phase heading và labelled purpose/work/exit | SUPPORTED; heading grammar hữu hạn, không scan mọi docs |
| Current phase/status | current-status current section + roadmap stage status; charter terminal statement | DERIVABLE CONSERVATIVELY; conflict/duplicate/absent status → AMBIGUOUS |
| Phase plan/workstreams | labelled Work/Plan của roadmap, charter Execution graph; linked finite plan nếu grammar được hỗ trợ | SUPPORTED/UNAVAILABLE; plan intention không là completion |
| Acceptance | same-phase linked final decision | SUPPORTED; acceptance khác release |
| Active tasks | validated Context task ledger | SUPPORTED bounded metadata; live process UNKNOWN |
| Task title | chỉ title ngắn đã qua allowlisted text filter | SUPPORTED/UNSAFE TO DISPLAY; không scope/evidence body |
| Task→phase | explicit parent metadata nếu existing schema cho phép | UNAVAILABLE hiện tại; không keyword similarity |
| Recent milestone | explicitly accepted roadmap stages/current-status leading initiative | DERIVABLE; không commit feed |
| Next/gates | current-status leading current block và explicit next action | SUPPORTED/AMBIGUOUS; không dùng historical plan 'next' |
| Owner decision | explicit canonical Owner decision disposition | SUPPORTED khi explicit, UNKNOWN nếu không có; zero tasks không có nghĩa NO |
| Risks/blockers/deferrals | labelled same-phase sections | SUPPORTED text bounded; không promote limitation thành blocker |
| Evidence maturity | explicit acceptance decision boolean claims | SUPPORTED; thiếu → UNKNOWN, không infer hosted/release từ local |
| Freshness | current read window/source changes + Context observation | SUPPORTED; không project health |
| ETA/priority/effort/liveness | không có canonical proof | UNAVAILABLE; không tự tạo |

Reviewer source inventory là correlated assistance, không independent product acceptance.
AOS20 không có execution-plan.md; charter sở hữu graph hữu hạn. AOS18 plan có ACTIVE
lịch sử: không dùng làm current phase status. AOS21 status đến từ current-status,
không từ việc chưa có status ở roadmap. UX02 accepted, UX03 accepted foundation theo
packet; historical F01 cause UNKNOWN, current Owner field retest PASS.

## U2 — bounded projection contract

Một shared read-only service; root từ project-bound Context service, route Owner có auth.
Overview chỉ đọc source allowlist: binding/genesis, roadmap/current-status, task ledger
và Context. Phase detail chỉ theo link nội bộ từ đúng roadmap stage; không client-supplied
filesystem path. Có giới hạn bytes/files/time/stages/items/string/response; symlink,
traversal, source change và cross-project từ chối. No persistent cache/model/store.

Source narrative là excerpt ngắn từ field/section đã khai báo, loại code/link/secret/
private identifiers; không arbitrary Markdown rendering. Phần không thể humanize an toàn
được bỏ và ghi unavailable. UI copy VI/EN; narrative source được ghi rõ là ngôn ngữ gốc,
không tự bịa translation/semantic inference. Không lấy raw prompts hay private reasoning.
Engineering API giữ provenance/codes; Owner world chỉ bounded meaning/labels/claims.
Stage order có từ roadmap; current position cần explicit state hoặc latest accepted
stage; next label chỉ thứ tự kế tiếp, không activation authorization. Plan item matching
chỉ exact ID trong cùng phase khi decision explicit completion list; không prose similarity.

## U3–U4 — kết quả triển khai

Owner navigation: Tổng quan / Bản đồ dự án / Công việc / Quyết định / Điều khiển.
Tổng quan trả lời project/mission/vị trí/việc hiện tại/Owner decision/next; now-next-later-
done không phụ thuộc việc ledger có task hay không. Data quality là phần riêng, không
chuyển STALE thành dự án thất bại hoặc UNKNOWN thành Good.

Bản đồ mặc định tối đa năm giai đoạn quanh vị trí hiện tại; mở toàn bộ tối đa50.
Chọn giai đoạn đọc purpose/outcomes/plan/dependencies/gates/evidence/exit. Chọn plan item
có breadcrumb, trạng thái và thông tin còn thiếu; không tự suy owner, ETA hay parent.
Completed plan items chỉ từ exact IDs của accepted scope cùng giai đoạn; toàn phase
accepted không tự hoàn thành mọi task. Planned không phải bằng chứng chưa/đang chạy.

Work có đang làm/đang chờ/tiếp theo/vừa hoàn tất; task trạng thái khác được trình bày
riêng, không nhét vào active. Durable task vẫn ghi rõ live process chưa xác minh.
Decisions ưu tiên YES/NO/UNKNOWN từ explicit disposition; absence và xung đột giữ UNKNOWN.
Owner/Team Lead cùng xuất hiện ở next action được trình bày là hai bên cùng giữ bước.
Guided mode sáu bước là local read-only presentation, không chatbot hoặc narrative store.

Settings có input MiB/phút và current→proposed effect; giá trị thực vẫn integer bytes/
seconds, review-to-effect/service revalidation không đổi. Recovery NONE_OBSERVED không
có confirmation/Apply vô nghĩa. Mã/hash/ref và support matrix chuyển sang Engineering
Diagnostics, không accordion lớn trong Owner flow. Existing controls chỉ gọi endpoint cũ;
apply thành công đọc lại Mission Control. Notice no-op là INFO trong Settings; navigation
ẩn notice, async error đến muộn không đi theo sang phần khác.

## U5 — falsification và regression

Correlated source/UI reviewer và projection-test agent hỗ trợ cùng task; không phải
independent acceptance. Counterexamples tìm được và sửa:

- roadmap accepted + successor unopened: đọc trạng thái khai báo đầu tiên của chính stage;
- current charter mâu thuẫn roadmap: state ambiguous, không khẳng định position/later;
- malformed/foreign/tampered Genesis: mission unavailable; không dùng claim thiếu receipt;
- task metadata đổi giữa validation và read: project identity và exact ledger hash phải khớp;
- NOT ACCEPTED / Not completed / chưa hoàn tất: không tạo milestone completed;
- explicit Owner NO và YES mâu thuẫn: UNKNOWN, không dùng dòng đầu để khẳng định NO;
- graph item cuối kéo theo prose vận hành: cắt ở ranh giới câu;
- accepted evidence flag true/false mâu thuẫn: không promote evidence level;
- session failure/global refresh: xóa dữ liệu cũ, phân biệt unavailable/loading;
- đơn vị phút khi đổi EN: label đổi, input/value không bị mất;
- local async failure sau navigation: chỉ diagnostics, không notice ở tab khác.

Targeted proof (local, 2026-09-08):

| Predicate | Kết quả |
| --- | --- |
| Projection over real unrelated Git fixtures | 20/20 PASS, 8.200s |
| Actual production JS + finite DOM double | 16/16 PASS, 0.113s |
| Existing local auth/Host/Origin/session/control floor | 14/14 PASS, 0.582s |
| New project endpoint/static asset auth/CSP/no-store/invalid selector | 4/4 PASS, 0.203s |
| Manifest-only release package | 1/1 PASS, 1.546s sau final source/manifest rebuild |
| Docs/governance | 6/6 PASS, 0.158s |
| Lifecycle/manifest | BOUND / PASS; generated manifest owns file inventory |
| Read-only byte witness | 1325 project/docs files unchanged across Chrome Owner reads |

Hai failure của harness đã sửa, không che giấu: new friendly-unit fixture thiếu review
response; invalid-selector HTTP expectation là200 thay vì đúng422. UI placeholder test
ban đầu mong container rỗng được sửa để kiểm tra loading/unavailable và không giữ mission cũ.
Không replay full AOS20 historical runtime suites; old UX03 static placement assertions
đã bị UI contract mới làm mất hiệu lực, được thay bởi UX04 tests và actual Chrome.
Watchdog cho targeted drivers:120s, heartbeat10s, process-group kill, automatic retry0.

Profiling ba derive-on-demand reads của repo thật:0.0717–0.0851s/read,8 nguồn provenance,
6344 serialized bytes trong sample trước closeout prose. Đây là sample local, không SLA
hoặc kết luận scale/distributed. Không cache/persistent state được tạo.

## U6 — actual Chrome Owner journeys

Chrome trên macOS, isolated loopback servers port ngẫu nhiên; không thay server Owner8765.
Production source cho repo thật + unrelated fixture30 stages; DOM tests còn kiểm tra50.
Không biến đây thành Owner field acceptance hoặc hosted/cross-platform verification.

| Journey | Bằng chứng quan sát |
| --- | --- |
| A Overview | mission, accepted latest phase, UX04 initiative, Owner UNKNOWN và Team Lead/Owner next tách biệt |
| B Map | five focused stages; completed → unopened → deferred; fixture full30 không mega-tree mặc định |
| C Phase | purpose, outcomes hoặc missing, bounded graph/plan, evidence local và exit/missing |
| D Drilldown | chọn plan item, breadcrumb và focus heading; không tự điền owner/ETA |
| E Work | repo task active có câu chưa xác minh live process |
| F Empty tasks | fixture không task vẫn có plan, recent Discovery/Design và next study decision |
| G Decisions | repo UNKNOWN; fixture YES và Owner gate; thiếu hậu quả riêng nói rõ missing |
| H Controls | MiB/phút; đổi VI/EN còn input; no-op không POST; no-recovery không Apply |
| I Data quality | nhiều nguồn không cùng snapshot tách khỏi project completion |
| J Notices | no-op ở Settings; chuyển Recovery không còn notice; async-leak regression trong UI16 |
| K Long map | fixture30, focus5/full30; generic names Discovery/Design/Build/Beta/Launch |
| L VI/EN | primary navigation, decisions, units, guided interface chuyển ngôn ngữ |
| M Narrow | Chrome fixture iframe390×844 dùng production HTML/CSS/JS; stage xếp dọc, nav wrap |
| N Owner/engineering | Owner pages không lộ canonical enums/hash/ref; diagnostics vẫn giữ mã |
| O Read-only | 1325-file byte comparison unchanged; map/tour/refresh dùng GET/local rendering |

Keyboard thực: Tab từ Overview focus Project Map; Enter mở map. Plan/tour heading nhận
focus sau tương tác. Screenshot desktop và narrow được kiểm tra trực tiếp. Narrow là
isolated layout harness: riêng frame fixture cho phép embedding; production CSP và
X-Frame-Options không đổi, security14/HTTP4 kiểm tra production policy. Không claim đã
kiểm tra native mobile device hoặc mọi screen reader. Sáu bước guide đã đi đủ1/6→6/6.

## U7 — cumulative product review / exit candidate

SELF + CORRELATED REVIEW: PASS_AFTER_REMEDIATION trong finite UX04 envelope; đây là
review kỹ thuật/product candidate của executor, không Team Lead/Owner acceptance.
Final correlated pass xác minh bốn predicates: negated completion, explicit accepted/closed,
conflicting Owner disposition và consistent explicit disposition; không còn material finding
trong pass hữu hạn đó. Capacity final:932 source/test growth lines, ≤340 docs budget,
root tooling40 unchanged, ADMITTED; exact final generated inventory do transaction ghi.
Không thêm authority store/root, sửa routing/resolver/Core behavior, mở AOS21 hoặc
rewrite AOS20 frozen roots/D0/historical evidence. UX02 và UX03 acceptance theo packet
được đồng bộ current-status; historical F01 failure VALID và cause UNKNOWN giữ nguyên.

Giới hạn cố ý: finite Markdown grammar, source-native narrative language, thiếu item-level
owner/gate/ETA khi source không khai báo, không task→phase inference, không all-history
feed/drag-drop/Gantt/health score/telemetry/NotebookLM implementation. Missing risk data
không có nghĩa zero risk. Hướng dẫn và labels VI/EN không phải bản dịch đầy đủ tài liệu dự án.

Exit candidate: `OWNER_CONSOLE_UX04_COMPLETE_PENDING_TEAM_LEAD_OWNER_PRODUCT_AUDIT`.
AOS20 ACCEPTED/CLOSED; AOS21 UNOPENED. Next: Team Lead + Owner product audit UX04.
Task/Context closeout dùng normal refresh/continue/upsert/handoff transactions; generated
record không được sửa tay. Commit/push fast-forward origin/main theo Owner authorization.
