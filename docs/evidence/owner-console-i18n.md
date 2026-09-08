# Owner Console — VI/EN sau AOS20 acceptance

Owner: Codex; requested authority: `TL-OWNER-CONSOLE-I18N-01-POST-AOS20-FOLLOWUP-2026-09-07`.
Baseline local/remote `a4df10dbc9292f0b577e66fcb537cb49f9ed7329`, clean main.
Lifecycle: post-acceptance presentation follow-up; consumer: Team Lead delta audit.
Không reopen AOS20; AOS21 UNOPENED. [AOS20 acceptance](../evolution/aos-20/decisions/team-lead-final-acceptance.md)
giữ nguyên accepted bytes và claim ceilings; đây là current-client predicate mới.

## Decision và effect boundary

Dùng catalog dependency-free trong existing app.js và compact VI/EN control; static
HTML mặc định tiếng Việt, English qua toggle hiển thị. `sessionStorage` chỉ giữ
`agent-os-language` theo browser page session/tab; refresh giữ lựa chọn, independent
new tab/session mặc định VI. Browser clone/restore có thể kế thừa page-session state;
đóng/mở cả ứng dụng không được dùng làm oracle nếu browser restore session cũ.
Storage bị chặn: current-page toggle vẫn hoạt động, không hứa persistence.

Chỉ retranslate các text node do frontend sở hữu, không rerender controls hoặc fetch
lại state. Input/review/checkbox/Apply giữ nguyên khi đổi ngôn ngữ; input edit/refresh/
failure vẫn invalidate review như trước. Không ghi project/skill-config, Context,
policy hoặc task state để lưu language; governed task artifacts chỉ thuộc execution
workflow, không localization authority. Không CDN/translation API/network/analytics.

Các nhãn, navigation, notices, confirmation, empty state, table/review/outcome/help
có VI/EN. Canonical project/domain/plan/transaction/hash/reason/authority/source/operation/
support/enum giữ exact text. Glossary giải thích UNKNOWN/STALE/MIXED/UNSUPPORTED;
translation không đổi tone hoặc mutation semantics. Canonical values được render bằng
textContent riêng, kể cả khi value trùng key dịch như “Settings”.

## Verification checkpoint

Node VM behavioral tests15/15, existing static client16/16 PASS. Test-first observation:
14/15 chưa đạt khi localization entrypoints chưa tồn tại; sau implementation15/15.
VM dùng DOM/storage doubles, không giả làm actual browser evidence. Tests kiểm VI/EN,
session reset/reload, blocked storage, unchanged approval/input/canonical values,
existing invalidation và zero API requests khi toggle. Existing transaction/API handlers
không đổi; không runtime/recovery/router/MCP/CLI hoặc accepted dossier mutation.

Actual-browser smoke và package/manifest verification đã hoàn tất bên dưới; terminal
closeout cập nhật current-status/Context. Không replay full AOS20/AOS19 suites.

## Actual-browser smoke — 2026-09-08

Correlated actual Chrome localhost trên disposable Git fixtures; không actual-user,
hosted hoặc cross-platform claim. Existing browser connection được reuse. Các quan sát:

| Predicate | Evidence / outcome |
| --- | --- |
| Fresh page VI | HTML lang=vi, title “Bảng điều khiển Agent OS”, VI pressed; navigation/labels/help tiếng Việt |
| VI→EN→VI | Visible headings/navigation/settings/support/explanation/review/outcome/confirmation đổi ngôn ngữ; canonical codes và hashes giữ nguyên |
| Same-session reload | Chọn EN rồi navigate lại cùng URL trong cùng tab vẫn EN |
| Independent new page session | Tạo tab độc lập tới cùng origin khi tab cũ EN: VI mặc định |
| Toggle no mutation | Trước/sau toggle: fixture project/runtime hashes bằng nhau; chỉ ba startup GET, không thêm API request |
| Pending review | Toggle giữ plan/version/effect/input, unchecked confirmation và disabled Apply |
| Confirmed review | Check confirmation rồi toggle giữ checked/enabled; toggle không tự cấp approval |
| Input invalidation | Sửa 10485761→10485762 làm mất review/confirmation cũ, Apply disabled |
| Exact apply after toggle | Review mới + explicit check + toggle + explicit Apply gửi đúng review/confirm, một receipt, actual settings file hash khớp effect |
| Recovery review | Project/domain/plan/targets/hashes/outcome giữ exact qua VI/EN; unchecked Apply disabled; checked state giữ khi toggle; refresh xóa approval |
| Failure/UNKNOWN | Session hết hạn hiển thị localized notice trong cả hai ngôn ngữ với exact SESSION_EXPIRED; UNKNOWN giữ nguyên; actual STALE/COHERENCE_UNVERIFIED/support codes không bị làm xanh |
| Safe rendering | Screenshot tiếng Việt được inspect; textContent/DOM-only rendering, canonical values không thành HTML; static/security predicates PASS |

Settings smoke plan `a72de9ad1f81bfa675e9a154`, transaction
`3aede9aef63e847290f3b0f1`; effect SHA256
`9f0d68cc1a635cb7aec9caafd5dba9078bd79f36cfa96c071212196e3fe4ccfe`;
receipt SHA256 `4c76b44229555d4cfaf73295c4ef49d100b845c75ee28fb23277d73938a91fd3`.
Network body chỉ `review` và `confirm=true`, không locale; effect chỉ sau explicit Apply.
Hai review POST và một apply POST là các thao tác chủ động của smoke, không do toggle.

Recovery plan `a092d3a7fb051bcf8b954a28`, review SHA256
`600887bf96f7ba2b545be090260ba901d87f805cf525c3877719598d7768695b`.
Không recovery apply. Project/Context/journal/receipt hashes giữ nguyên. Full runtime
hash comparison ban đầu báo khác `_runtime/context-memory/apply.lock`: existing review
service acquire/release lock cập nhật file này; không được claim toàn runtime byte-identical
qua thao tác review. Toggle-only settings comparison giữ cả runtime bytes và request count.

MIXED exact token/tone preservation được kiểm qua VM/static source; không tái chạy
concurrent source-race browser fixture vì translation không đổi observation logic.
Initial old fixture đã SESSION_EXPIRED sau continuation delay, được dừng rồi dùng fresh
fixture cho live effects. Một lần setup harness import sai handler, đã sửa trước smoke;
không counted là product failure hoặc successful evidence. Package command path sai
không chạy test; corrected canonical release-packaging driver mới là evidence bên dưới.

## Final Review và targeted validation

- Node behavioral15/15; existing static client16/16; HTTP security14/14 PASS.
- Documentation governance6/6 PASS. Package1/1 PASS, 1.416s; deterministic manifest-only
  package excludes project/runtime. Không release/publication claim.
- Lifecycle working manifest `owner-console-i18n-working`, 628 entries; verify-core PASS,
  missing/extra/changed rỗng; vendor9/skills12 PASS. Không sửa manifest thủ công.
- Capacity source/test growth182, root direct files40→40, no exception; exact scope review.
- AOS18/AOS19/AOS20 accepted dossiers, service/API/runtime/CLI/MCP/routing semantics
  unchanged. Historical AOS20 browser evidence không bị rewrite.

Implementation source fingerprints tại browser/verification checkpoint:

- `.agents/control-center/app.js`: `4656751ca920b9e1e741b6a09e456a44d31da6aa5c26754b6841af0f534af042`
- `.agents/control-center/index.html`: `75749842562c84595b041d236f6cd17f85bcfb314af4529c60afa152afc518ff`
- `.agents/control-center/styles.css`: `1123728ff9be80f624565189d1603939303f2605f68d33dce406e3f52e0615af`
- `.agents/_tools/control_center/test_owner_i18n.js`: `9b94eb7cfca5601d1d06dec3554507a82f4fa6f510cb943b2d0bec5795b6f7b0`

## Terminal follow-up closeout

Implementation/evidence commit `534c274a`; governed handoff `fb302381`.
Task `owner-console-i18n-closeout` record completed follow-up tại
[current-status](../context/current-status.md), giữ phase action AOS21 pre-activation
admission / architecture audit; AOS20 accepted/closed, AOS21 UNOPENED.
Accepted AOS18/AOS19/AOS20 decisions/evidence và backend runtime bytes unchanged.
Final task/Context và normal fast-forward origin/main phải được verify tại terminal
report; không có locale preference trong generated Context ngoài summary công việc.

Changed semantic source paths: `.agents/control-center/app.js`, `index.html`,
`styles.css`, `README.md`; focused test `.agents/_tools/control_center/test_owner_i18n.js`.
Working manifest qua lifecycle; documentation chỉ report này/current-status; generated
Context/task/handoff paths theo owning transaction inventory. Không sửa existing static
client test để che failure; 16 predicates cũ vẫn PASS trên source mới.

## Phán quyết Team Lead bổ sung — 2026-09-08

Theo `TL-OWNER-CONSOLE-I18N-01-DELTA-ACCEPTANCE-2026-09-08`,
OWNER-CONSOLE-I18N-01 được **ACCEPTED / DELTA PASS**. Phán quyết sau này không
viết lại execution evidence ở trên. Counterexample bootstrap hiện tại thuộc
[UX02](owner-console-ux02.md), không mở lại historical AOS20 acceptance;
AOS21 vẫn UNOPENED.
