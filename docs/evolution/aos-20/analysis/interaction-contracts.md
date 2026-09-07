# AOS20 C0 — Contracts cho hiểu đúng và điều khiển đúng

Owner Codex; task `aos20-c0-contracts`; trạng thái **BOUND CONTRACT, NOT IMPLEMENTED**.
Authority: [charter](../phase-charter.md), [A0 inventory](authority-consumer-inventory.md).
Đây là finite acceptance contract cho F0/R0/V0, không replacement domain authority.
Baseline runtime `89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`; inherited AOS18/AOS19 giữ nguyên.

## C01 — Derived read envelope và coherence

Một bounded read gồm schema_version, project identity/root binding, observed interval,
source/version references, domain views, composite verdict, limitations và next action.
Mỗi domain tách status/currentness, authoritative/advisory, known/UNKNOWN, supported/
unsupported. Missing/malformed/unsafe source không được normalize thành healthy empty.

Composite verdict không cùng trục với domain freshness: COHERENCE_UNVERIFIED mặc định
khi live reads không có joint-state witness; observed incompatible bindings => MIXED;
required missing domain => INCOMPLETE. Giữ safe per-domain values, không global green.
COHERENT chỉ khi có actual common-state witness cho đúng declared scope (ví dụ immutable
Git tree với validated references hoặc owning-service guarded snapshot). Không gán
COHERENT cho nhiều FRESH, timestamp gần, HEAD bằng nhau hoặc hash trước/sau mà chưa
loại trừ transient/ABA. Không cần claim atomic live snapshot để J1 useful.

R0 ưu tiên bounded per-domain observations, dependency validation và explicit lack-of-
joint-proof; không snapshot DB/global lock. Quan sát source đổi trong read phải hạ
freshness/authority phù hợp, không vẫn show current tổng hợp. Source refs phải đủ để
review scope/version; HEAD không thay source hash hoặc project identity.

Read có mutation_authority=false; result/button/token không cấp task/scope/permission.
Apply luôn revalidate owning authority sau currentness barrier. Server pin một project
root cho toàn bộ newly supported read/write; không global-read/injected-write mismatch.

## C02 — Owner-legible contract và minimization

J1/J2 không raw JSON-only. Thông tin bắt buộc: project/domain; authoritative/advisory;
current/stale/unavailable; known/UNKNOWN; supported/unsupported; consequence và next safe
action. Missing action phải nói rõ vì sao; không chế generic retry/recover cho mọi lỗi.

Response whitelist theo operation; byte-bound trước parse cho file/input, item limits
trước scan, output budget trước gửi client. Không truncate critical effect rồi cho approve.
Default local envelope: request <=64KiB cho new control operations; response <=64KiB;
<=20 displayed entries/page, bounded read <=1MiB/file (Context recovery engine vẫn giữ
existing16MiB plan limit và không trả raw plan). Derived projection không serialize all
historical tasks/receipts. Browser view chỉ tải panel cần, không full diagnostic corpus.
Các bound này cụ thể, falsifiable; chỉnh chỉ theo measurements với invalidated reruns.

Không trả remotes/raw diagnostics/stack/private fields, before/after_base64, raw prompt/
conversation/private reasoning. Safe tokens/enums/numbers/validated IDs và filtered
operation consequences thay arbitrary free text. Nếu project/effect label chứa sensitive
hoặc invalid content, redact + disclose hoặc operation unsupported. Không secure-review
claim nếu meaningful consequence bị che; no arbitrary raw-HTML renderer.

## C03 — Review-to-effect (XR-01)

Review là derived value, không authority store: schema_version, project binding,
transaction_domain, operation, plan_id, plan_version/source digest, reviewed effect,
source preconditions và integrity digest. Project binding gồm canonical project ID và
binding/source identity; không chỉ name hoặc HEAD. Scope target/field và before→after
consequence phải được Owner thấy dưới dạng meaningful bounded values.

Effect digest bind full service-relevant semantics, không chỉ string tóm tắt. Whitelist
supported J3 fields từ actual consumers; unsupported/hidden change trong cùng plan =>
review unavailable. Client giữ nguyên reviewed tuple khi confirm; adapter chọn domain
explicit từ validated operation, không file-presence/fallback. Owning service rederive/
compare review dưới existing mutation lock trước effect; check confirmation, plan status,
expiry, current HEAD/target/project/policy/code inputs. Đổi material tuple => fail closed
REVIEW_STALE/MISMATCH và new review, không silently apply newest version.

Digest không chứng minh human comprehension hay hostile local caller đã đọc UI; explicit
confirmation giữ existing authority contract. Unknown/extra fields và unsupported domain
reject; capability/Context/settings IDs trùng không thay dispatch semantics. Lost response
không auto replay: đọc receipt/result đã bind hoặc UNKNOWN; duplicate không second effect.
Receipt projection giữ transaction/plan/project/domain/version/effect provenance tối thiểu;
không thêm durable receipt database song song owning transaction receipts.

## C04 — Recovery-control fidelity

Supported J4 đầu tiên: Context recovery qua existing owning service. Trước confirm,
review exact journal transaction_id + plan_id/version + target-state digests + expected
outcome (rolled-back hoặc finalized) + meaningful operation/affected scope. Absent receipt,
receipt tồn tại và partial write là state materially khác. Recompute dưới cùng engine lock;
đổi reviewed outcome/state/identity => reject trước mutation. Engine tiếp tục xác thực
journal/plan/receipt/before-after bytes và quyết định rollback/finalize; guard không đổi
algorithm hoặc weakened validation. Không lockfile deletion/manual file restore UI.

Alternative unique deterministic effect chỉ được dùng nếu proof bind đúng current target,
không suy từ confirm=True. Generic capability recover-current-journal qua UI không đủ
review fidelity; unsupported trên surface mới cho tới khi có corresponding binding proof.
AOS19 correctness không tự inherit sang settings/capability/Genesis engines khác. Không
redesign engine để ép UI symmetry; UNKNOWN external effect tiếp tục cấm blind replay.

## C05 — Explanation temporality / durable status

J2 current result trình bày outcome, registered reason codes, authority/version references,
gates, scope/consequence/next action và uncertainty. Không passthrough arbitrary error text.
Historical explanation phải validate durable receipt schema/hash/project/source lineage
và ghi as-of version; missing source => historical evidence incomplete, không simulation-as-
causality. Chỉ show rejected alternatives đã tồn tại, relevant, validated và privacy-safe.
Current routing simulation gắn nhãn CURRENT_SIMULATION; không lấy input replay làm past why.

J1 agent state derive từ validated task/lease/attempt/handoff; durable_status/observed_at
khác process_liveness. Không actual host handle => process_liveness=UNKNOWN, kể cả lease
active hoặc heartbeat vừa có. Không background poll daemon/heartbeat store/surveillance.
Phase là verified project-owned projection; thiếu project-declared source thì UNKNOWN,
không parse hardcoded Universal-Agent-OS roadmap để thành universal phase engine.

## C06 — Personalization/support semantics

A0 consumer mapping là input: capability overrides (behavior/project policy), assembly
snapshot bytes (resource policy), settings plan expiry (transaction policy). Approved
fields thay qua TransactionService; unknown consumer fields giữ visible limitation nhưng
không hiệu lực quảng bá, không tự bật consumer để đuổi feature count. Hard safety fields
readonly/locked; settings không cấp commit/push/permission. Presentation-only preference
không mutate policy; session navigation có thể ephemeral không durable preference store.

New operation matrix: UI/CLI/MCP J1/J2 reads; UI/CLI J3 reviewed settings và J4 reviewed
Context recovery; MCP các mutations này UNSUPPORTED rõ ràng. Existing CLI/MCP domain
operations giữ own declared contract; không claim new reviewed-control parity cho legacy
commands thiếu review binding. All newly supported adapters dùng cùng canonical service
contract, cùng effect/reasons/project/domain/confirmation/receipt/stale/degraded semantics.
Khác feature coverage không là failure nếu explicit; không bỏ mandatory J1–J4 để lấy PASS.

## C07 — Falsification và evidence oracles

Finite classes (mỗi driver <=20):
1. individually FRESH nhưng dependency versions incompatible => no coherent green;
2. stale/read-only view không authorize mutation;
3. cross-project substitution => zero effect;
4. ambiguous same plan ID across domains => zero wrong-domain effect;
5. plan/version/effect/identity swap sau review => reject trước write;
6. duplicate/lost response => no duplicate effect, receipt hoặc UNKNOWN;
7. recovery target/outcome đổi trước confirm => reject/review again;
8. current simulation khác historical explanation; missing history => UNKNOWN;
9. active task/lease không => process alive;
10. synthetic secrets trong diagnostics/plan/labels không xuất hiện trong projection;
11. truncated/insufficient effect review => no approval;
12. unsupported/degraded clients giữ reason/effect semantics;
13. setting consumer absent => không advertised runtime effect;
14. UI/CLI/MCP supported operations semantic parity với canonical effect independent oracle.

F0 có thể record source/HTTP controlled reproduction, nêu seam/stub và claim ceiling.
Fake service dispatch không chứng minh production exploit; sanitizer self-tests không
chứng minh browser rendering. V0 cần actual HTTP/service effects + browser evidence cho
client journey claims. Mỗi test phải kiểm oracle khác với chỉ result.ok; hash/effectinventory,
zero forbidden write, DOM meaning, redaction bytes, currentness và receipt bindings.

Performance: declared local read/journey operation <=10s khi source healthy ở real repo
hoặc bounded fixtures; compound/service task workflows không được suy bound này cho
mọi historical traversal. Command supervisor120s, heartbeat10s, kill-tree, zero retry;
startup/control path nào vượt target thì finding, không timeout-as-PASS. Source mutation
invalidates targeted consumers/adapters/package manifest only; docs checks reuse nếu
predicate source unchanged. Actual-user understanding/field AOS21 không acceptance local.

## C08 — Finite R0 checkpoint index và review

F0 trước implementation. Sau findings, tách bounded ownership checkpoints: derived read/
privacy; settings reviewed binding; recovery reviewed binding; HTTP integration; CLI/MCP
projection/support; frontend owner journeys; V0 matched review/handoff. Đây là index,
mỗi concern phải có exact claim/admission/source budget riêng, không claim cả index.
Reviewer relation correlated; một reviewer đọc binding/recovery source độc lập task
có thể thêm counterexample nhưng không tự independent proof vì chung model/context.

Final Review C0: **PASS**, contract review đối chiếu frozen roots/XR-01/J1–J4 và A0.
No implementation claim; no third root/second store/field evidence escalation. Unknown
coherence không excuse useless J1; redaction không excuse hidden approval. F0/R0 owned
Codex, Team Lead final acceptance. Links/scope/capacity kiểm trước checkpoint.
