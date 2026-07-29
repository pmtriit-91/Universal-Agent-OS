# AOS15-D-W5-RESCUE-001 — Chiến lược cứu hộ W5

Trạng thái: **ACCEPTED**

Ngày quyết định: `2026-07-28`

Owner: `project-owner`

Execution owner: `codex-maintainer`

Phase: `AOS-15`

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`

Liên kết plan:
[`../analysis/w5-rescue-plan.md`](../analysis/w5-rescue-plan.md).

## Vấn đề

W5 đang tồn tại như một snapshot chưa checkpoint gồm 32 path, trong đó 14 path chưa
được Git track. Phần chưa track chiếm phần lớn implementation và bao gồm engine
portability 6.418 dòng cùng test script 2.411 dòng. Final Review và verification
artifact mô tả một snapshot cũ, trong khi source hiện tại đã drift khỏi manifest tại
ba file Core. Lifecycle vì vậy là `DEGRADED`, independent review vẫn `PENDING`, và
hai task W5 cũ cùng còn `active`.

Tiếp tục sửa trực tiếp trên snapshot này làm tăng xác suất lặp:

```text
review finding
  -> source change
  -> manifest/evidence stale
  -> rerun suite dài
  -> review lại toàn bộ monolith
  -> finding mới
```

## Constitution First

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Maintainer cần tiếp tục Universal Agent OS qua nhiều phiên/agent mà không phải dựng lại lịch sử |
| Mission outcome | Khôi phục W5 thành các workstep hữu hạn, review được và có bằng chứng hiện hành |
| Success quan sát được | Một task active tại một thời điểm; toàn bộ file tracked/untracked được inventory; test chạy theo shard có progress/timeout; implementation tách theo concern; Final Review dùng source đã freeze |
| Mission drift | Rescue biến thành W6, redesign public contract hoặc generic refactor không gắn acceptance W5 |
| Harm nếu không làm | Tiếp tục mất quota, tăng diff không kiểm soát, bằng chứng stale và nguy cơ mất snapshot chưa track |
| Capability hiện có | Governance contract, task ledger, reviewer workflow và W5 acceptance contract đủ dùng; không cần tạo router hay authority mới |

Kết luận: **PROCEED_WITH_RESCUE_GATES**.

## Phương án đã xem xét

### A — Tiếp tục sửa monolith hiện tại

Kết quả: **REJECTED**.

Phương án này giữ nguyên bề mặt review 6.418 dòng, test không shard và vòng đời
manifest/evidence đang drift. Nó không giải quyết nguyên nhân điều phối.

### B — Reset toàn bộ về W4 và viết lại W5

Kết quả: **DEFERRED AS FALLBACK**.

Chưa có bằng chứng snapshot hiện tại không thể cứu. Reset sớm có thể mất implementation
và remediation hợp lệ. Chỉ được chọn tại salvage gate khi inventory chứng minh source
không review được, contract không nhất quán hoặc characterization không thể dựng.

### C — Refactor ngay thành ba module

Kết quả: **REJECTED AS FIRST STEP**.

Refactor trước characterization tạo thêm import/diff/test drift và làm mất khả năng
phân biệt lỗi có sẵn với lỗi do tách module.

### D — Salvage-first theo chuỗi task hữu hạn

Kết quả: **ACCEPTED**.

Thứ tự bắt buộc là freeze → inventory → salvage decision → test observability →
behavior-preserving extraction → integration remediation → closeout. Chỉ một task
được claim tại một thời điểm.

## Architecture Challenge

| Vector | Finding | Mức | Resolution |
| --- | --- | --- | --- |
| Product | Rescue có thể kéo thêm W6 hoặc feature mới | Blocker | Giữ nguyên W5 acceptance; cấm Windows collision, dependency ordering, stale-lock recovery và release proof |
| UX | Quá nhiều task ID làm agent mới khó chọn việc | Material | Durable plan là index duy nhất; ledger chỉ có một task active |
| Architecture | Tách file có thể tạo nhiều canonical service | Blocker | Giữ `agent_os_continuity_portability.py` làm public facade; module nội bộ không tự tạo CLI/MCP contract |
| Architecture | Refactor che lấp behavioral regression | Blocker | Characterization shard phải pass trước extraction; mỗi extraction là behavior-preserving |
| Scale | Mega-test tiếp tục tiêu thụ thời gian và quota | Material | Case registry, shard, progress và hard timeout trước production refactor |
| Operations | Untracked source có thể bị bỏ sót hoặc mất | Blocker | Inventory path/hash/ownership đầy đủ trước mọi source mutation; cấm reset/clean/delete |
| Operations | Manifest/evidence liên tục stale | Blocker | Chỉ rebuild sau source freeze cuối; evidence cũ được gắn nhãn historical snapshot |
| Cost | Nhiều agent cùng audit lại toàn tree | Material | Một execution owner; không delegation cho đến salvage gate |
| Compliance | Snapshot có thể chứa secret/raw prompt ngoài scanner | Material | R1 thực hiện bounded privacy scan và ghi limitation; không đưa raw output vào docs |
| Black swan | Snapshot không thể salvage | Blocker có fallback | Gate cho phép `SALVAGE_SELECTIVE` hoặc `RESTART_FROM_W4`, không destructive trước owner-visible decision |

Không còn blocker đối với việc **mở rescue control và inventory read-only**. Mọi
production mutation vẫn bị chặn cho đến khi R1 trả salvage verdict.

## Quyết định điều phối

1. Hai task W5 cũ được chuyển `cancelled`, không phải `complete` hay `handed-off`.
   Source của chúng được giữ nguyên để inventory; không file nào bị xóa.
2. `aos15-w5-r0-rescue-control` ghi và đồng bộ governance repair này.
3. Sau R0 chỉ `aos15-w5-r1-snapshot-inventory` được `active`.
4. Task tương lai chỉ được thêm vào ledger sau khi predecessor `complete` hoặc
   `handed-off`; trạng thái `planned` chỉ tồn tại trong rescue plan vì ledger schema
   không hỗ trợ trạng thái đó.
5. Không rebuild release manifest, sửa verification evidence, commit, push hoặc mở
   W6 trong R0/R1.
6. Project Memory không được dùng làm authority khi lifecycle còn `DEGRADED`.

## Điều kiện đảo quyết định

Chuyển từ salvage-first sang restart chỉ khi R1 ghi một trong các bằng chứng:

- source hiện tại không parse hoặc không thể inventory đầy đủ;
- public behavior không thể characterize bằng fixture hữu hạn;
- implementation mâu thuẫn W5 acceptance ở mức sửa chọn lọc rủi ro hơn viết lại;
- privacy/provenance contamination không thể cô lập;
- snapshot không thể bảo toàn độc lập khỏi untracked working state.

Quyết định đảo phải được ghi thành addendum hoặc decision mới và không được thực hiện
bằng Git cleanup âm thầm.
