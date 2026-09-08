# Owner Console UX02 — remediation và bằng chứng cục bộ

Ngày: 2026-09-08. Packet: `TL-OWNER-CONSOLE-UX-02-CONSOLIDATED-REMEDIATION-2026-09-08`.
Concern: current-client post-AOS20; Owner giao Codex thực thi; Team Lead sở hữu delta audit.
Baseline `b2eb6543a93b0b366026126ba7380d73c23169f6`, branch `main`, local/remote
đã đối chiếu trước mutation. Một task: `owner-console-ux02-remediation`.

## Claim và blocker

**PARTIAL REMEDIATION — F01 UNRESOLVED; không claim packet hoàn tất.**
Owner counterexample exact fresh launch URL → AUTH_REQUIRED vẫn có hiệu lực.
Chưa tái hiện failing boundary trong Chrome tại workspace; nguyên nhân F01 **UNKNOWN**.
Không quy lỗi thiếu token, port cũ, hết hạn hay copy/paste cho Owner.
Không thay query-token bootstrap hoặc server auth check khi chưa cô lập lỗi.
Cần môi trường/browser và chuỗi thao tác tái hiện của Owner để tiếp tục F01;
không cần Owner gửi raw token. Current-client readiness chưa được khôi phục.
AOS20 giữ ACCEPTED / CLOSED; AOS21 UNOPENED, chưa được admission/activation.

## F01 — quan sát actual browser

Đã chạy canonical `python3 .agents/_tools/agent_os_cli.py settings serve`, capture
JSON launch URL trong bộ nhớ process controller, mở nguyên URL bằng fresh Chrome tab.
Lần baseline chưa sửa default port dùng ephemeral 55163: đọc được universal-agent-os,
STALE / COHERENCE_UNVERIFIED, không có auth failure. Đây là success sample,
không phủ định field counterexample.

Lần diagnostic tại default 8765 dùng temporary response/network instrumentation chỉ
quan sát, không thay token/storage/header/auth decision. Tại 01:51:07 UTC:

| Boundary | Quan sát |
| --- | --- |
| URL lúc script load | query credential present=true |
| Client extraction | extracted=true |
| Session bootstrap storage | stored_matches=true |
| Request Authorization | bearer_present=true |
| Credential/server correspondence | matches_server=true |
| First bounded Owner reads | orient/settings/support đều HTTP 200 |

Client/server cùng SHA-256 fingerprint
`10478a1e51bbffa3f16333aa9db2d3cf7ce16c7b5605fb54af91341ad669dc92`.
Không lưu raw credential. Diagnostic script và trace chỉ ở ignored runtime;
không nằm trong source/release payload. Failing boundary **chưa xác định**.

Lần cuối không instrumentation, canonical default 8765 / timeout 1800, fresh Chrome
lúc 03:48 UTC: CONNECTED_AUTHENTICATED, universal-agent-os, FRESH /
COHERENCE_UNVERIFIED; query token được bỏ khỏi URL. Domain phase/liveness có thể UNKNOWN
vì không có witness hợp lệ; không suy ra authentication failure từ chúng.
Đây là actual browser launch success, không phải bằng chứng đã sửa Owner F01.

## F02 — tách phiên truy cập và domain observation

Trước sửa, orientation catch biến lỗi auth thành observation rỗng rồi render UNKNOWN.
Sau sửa, CONNECTION/SESSION giữ riêng khỏi project freshness/coherence. AUTH_REQUIRED,
SESSION_EXPIRED, SERVER_UNREACHABLE xóa current observation, hiện canonical reason code
và lời giải thích VI/EN; review/form/confirmation/apply bị khóa. Không giữ green claim
cũ làm current. DOMAIN UNKNOWN/STALE/MIXED/INCOMPLETE tiếp tục mang nghĩa domain.

Actual Chrome: invalid credential và independent tab không credential đều AUTH_REQUIRED;
settings input/review/confirmation/apply/result disabled, không có project UNKNOWN cards.
Phiên server thật dùng explicit 60 giây để test expiry: sau deadline, global refresh
→ SESSION_EXPIRED; VI/EN hướng dẫn restart và mở URL mới, không nói refresh gia hạn.
Dừng server thật rồi refresh → SERVER_UNREACHABLE, cả VI/EN đúng. Timeout mặc định
vẫn 1800 giây. Không sửa security timeout để che lỗi.

## F03 — stable port

CLI và server default từ 0 → 8765, exact bind 127.0.0.1 giữ nguyên.
Port bận → exit 2, LOCAL_PORT_UNAVAILABLE và next action bounded, không fallback.
Actual launch/restart giữ 8765 sau khi process cũ thoát; credential mới khác credential cũ.
`--port 0` vẫn ephemeral; explicit port giữ đúng số được chọn. Có focused process
regression tests cho cả năm predicates; không kill process lạ nếu port đã bị chiếm.

## F04 — global refresh

Header có ↻ Làm mới / ↻ Refresh. Refresh đọc orientation (project/freshness/coherence/
phase/recovery), settings, support; explanation đang hiển thị được đọc lại theo topic.
Review/confirmation bị invalidated và Apply disabled đồng bộ trước các GET.
Observation generation ngăn response/JSON body cũ ghi đè refresh mới; auth failure
cùng generation chặn late success khỏi dựng lại current dashboard.

Actual Chrome trên disposable settings fixture: tạo review 900 → 901, tick confirmation
thấy Apply enabled, bấm global refresh: checkbox bỏ chọn, review mất hiệu lực,
Apply disabled, setting đọc lại 900. Trace chỉ ba GET orient/settings/support HTTP 200;
SHA-256 inventory của toàn project trước/sau giống nhau.
Disposable recovery fixture: tạo/tick recovery review, refresh bỏ xác nhận và khóa Apply;
chỉ ba GET, project bytes không đổi. Settings 422 trong interrupted fixture được hiển thị
là domain SETTINGS_OBSERVATION_UNAVAILABLE; orient/support 200, phiên vẫn authenticated.
Không thực hiện settings effect hoặc recovery. Explanation visible được kiểm tra trên
actual Chrome; focused test xác nhận GET thứ tư theo topic, không POST.

## F05 và giới hạn bảo mật

Current-status bỏ pending i18n audit, ghi ACCEPTED / DELTA PASS theo
`TL-OWNER-CONSOLE-I18N-01-DELTA-ACCEPTANCE-2026-09-08`.
[Evidence i18n](owner-console-i18n.md) chỉ thêm later-adjudication note, không rewrite lịch sử.
VI mặc định, EN toggle/same-tab persistence và canonical IDs/codes giữ nguyên.
Không thay Host/Origin/bearer check, CSP/no-store, bounded body/response,
review-to-effect authority, router/resolver, AOS18 D0 hay phase roots.
Không thêm persistent secret store, analytics, cloud hoặc remote trust.

## Validation và review

- Session/refresh sequencing + canonical launcher: 13 PASS, 0.787 giây.
- Existing client static: 16 PASS, 0.024 giây; security: 14 PASS, 0.527 giây.
- Existing i18n behavior: 15 PASS; fixture chỉ bổ sung DOM methods cho refresh.
- Release package: 1 PASS, 1.518 giây; working manifest 629 entries, verify-core PASS.
- Lifecycle doctor BOUND. Context/checkpoint state được kiểm lại qua owning transaction.
- Docs/governance: 6 PASS, 0.145 giây; không replay full AOS20 197 hay AOS19.

Test supervisor: deadline 120 giây, heartbeat 10 giây, zero automatic retries;
launcher child cleanup có deadline và kill sau timeout. Initial harness setup lỗi
URLSearchParams/cross-realm assertion đã sửa trong test fixture; không nới product assertion.
Các targeted regression checks giữ PASS. Không có benchmark/field improvement claim.
Final source diff review giới hạn đúng session UX, port, refresh, i18n status, tests,
manifest và generated task/context records. F01 không được đổi thành resolved.

## Checkpoint tiếp tục

Checkpoint giữ task active để tiếp tục đúng F01; không tạo task thứ hai và không
handoff outcome hoàn tất. Next action: cô lập failing boundary với môi trường tái hiện
của Owner, thực hiện auth remediation dựa trên bằng chứng, kiểm chứng delta, rồi
Team Lead independent audit. Chưa có hosted/cross-platform/release/field-readiness claim.

Fingerprint source tại checkpoint (SHA-256):

- `.agents/control-center/app.js`: `11abec7a02601b6e2d72f0353f3440c183ac57ec69bdafbac24a3654ac259dbd`.
- `.agents/_tools/agent_os_control_center.py`: `fc68d26c5185d0a2eb77b7fef2c358cb0167fd6945edaaab0f90bad59e3185bb`.
- `.agents/_tools/control_center/test_owner_session.py`: `b153e575f08557c1d362b4f87f22f38981aeb2c12f131d72b671418bf1760ff0`.
