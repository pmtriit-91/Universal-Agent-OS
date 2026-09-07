# AOS20 R0 — Correction cho Owner journey

Owner: Codex; quan hệ review: correlated. Finding phát hiện khi đối chiếu C0 với
[browser observation](../evidence/browser-journey.json), không đổi frozen roots.

- J1 trước chỉ có state card, thiếu phase label/task/next action. Client bổ sung
  các field bounded, phân biệt durable task state với liveness UNKNOWN.
- Read lỗi trước giữ view cũ. Orientation giờ hiển thị UNKNOWN/limited và xóa
  approval cũ; input đổi/refresh/apply lỗi cũng vô hiệu hóa review. Generation
  guard bỏ response review đến muộn sau khi intent đã đổi.
- Matrix trước quảng bá Explain CLI/MCP khi chưa có entrypoint. Hai adapter
  mới gọi cùng shared explanation; dirty Git được giải thích là gate blocked,
  không quảng bá review available chỉ vì settings source đọc được.
- Settings read kiểm schema/project/range/hard safety và active consumer trước
  khi hiển thị override. Byte hash là hash file thật; nguồn thay trong read bị
  từ chối, không claim joint coherence. Giới hạn tổng entries 20.
- Apply result được chiếu về receipt/effect metadata hoặc recovery outcome;
  raw acknowledged Context receipt không đi tới client. HTTP output trở về
  C0 bound 64 KiB. Owning service tiếp tục kiểm tuple/currentness/confirmation.

Verification: `test_journey_correction.py` kiểm effect bytes, no-effect khi reject,
privacy, dirty gate và Explain parity; HTTP/security/owner surface regressions
kiểm lại vì adapter predicates bị invalidated. Actual J3/J4 browser effect và
degraded UI vẫn là gate cần hoàn tất trước V0.

Final Review: PASS cho correction scope. Journey correction12/12, HTTP18/18,
security14/14, owner surfaces14/14 và static client16/16 đều PASS; manifest
working-baseline627 khớp exact source. Không claim phase exit hay field usability.

Matched browser correction: [client effects](../evidence/client-effects.json) ghi
7/7 observations PASS trên source correction. J3 apply thật khớp effect hash và một
receipt; input edit vô hiệu hóa approval. J4 review subject/target/consequence rồi
rollback qua service, oracle xác nhận before-image và giữ prior acknowledgement.
Nguồn invalid sau refresh làm view UNKNOWN/INCOMPLETE, không giữ green cũ. Final Review
client-effect workstep PASS; V0 cumulative gate vẫn riêng, chưa phase acceptance.
