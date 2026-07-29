# AOS15-D-W6-BOUNDED-001 — Chiến lược thực thi W6 có giới hạn

Trạng thái: **ACCEPTED**

Ngày quyết định: 2026-07-29  
Owner: `codex-maintainer`  
Áp dụng từ base: `e9c386b96d63d7f2fd0edb87379d79d0fbc911de`

## Vấn đề

W5 đã chứng minh một task lớn có thể vẫn tạo nhiều code và test nhưng mất khả năng
review/commit an toàn. Snapshot rescue ghi nhận engine 6.418 dòng với 92 method và
test 2.411 dòng có `main()` 2.120 dòng, chưa có selector/progress. Nhiều phiên agent
tiếp tục trên cùng khối đó làm verification drift, bỏ sót untracked source và tiêu
tốn quota trước khi tạo được checkpoint coherent.

W6 có sáu gate độc lập. Nếu claim cả sáu dưới một task `release-proof`, failure mode
của W5 sẽ lặp lại dù code ban đầu nhỏ.

## Constitution First

- **Primary user:** owner/maintainer cần tiếp tục dự án qua nhiều phiên mà không phải
  dựng lại trạng thái từ chat.
- **Mission outcome:** hoàn tất sáu portability/recovery gate của AOS-15 bằng những
  checkpoint nhỏ, có thể review và recovery độc lập.
- **Observable success:** không task W6 nào vượt Capacity Gate; mỗi gate có exact
  scope, watchdog verification, Final Review, commit và handoff riêng.
- **Existing capability:** W5 rescue đã chứng minh shard + timeout + extraction tuần
  tự giữ exact parity `83/83`.
- **Removal harm:** bỏ chiến lược bounded sẽ tái tạo mega-task, verification không
  bind current source và terminal có thể bị treo bởi descendant process.
- **Boundary:** không mở AOS-16/AOS-17, không tạo actual Genesis và không biến W6
  thành hệ backup hoặc task orchestrator tổng quát.

Kết luận: **PROCEED_WITH_GATES**.

## Các phương án

| Phương án | Kết quả |
| --- | --- |
| Một task thực hiện cả sáu gate và release | `REJECTED`: nhiều behavior domain, không có checkpoint độc lập |
| Sáu gate nhưng mỗi task tự gộp design, code, full-suite và closeout | `REJECTED`: vẫn có thể vượt runtime/scope budget và lặp W5 |
| Parent index + sub-plan theo dependency + task claim bounded | `ACCEPTED`: tách control plane, safety, recovery proof và release |
| Refactor toàn bộ W5 trước W6 | `DEFERRED`: W5 đã seal; refactor không gắn gate W6 là scope expansion |

## Challenge đa chiều

| Vector | Finding | Guard đã chọn |
| --- | --- | --- |
| Product | W6 dễ biến thành “mọi thứ về backup” | Chỉ sáu gate đã có trong phase charter |
| UX/maintainer | Nhiều file lớn làm agent mất next action | Một task active cho scope chồng lấn; parent plan chỉ là index |
| Architecture | Path, restore order, lock và release proof có failure boundary khác nhau | Tách thành các sub-plan theo dependency |
| Scale | Mega-driver làm pass/fail khó định vị | Case registry và shard độc lập, không driver vượt Capacity Gate |
| Operations | Child process có thể giữ pipe và treo terminal | Hard timeout ≤120 giây/child, heartbeat ≤15 giây, process-group kill, zero retry |
| Cost | Full suite lặp lại ở mọi chỉnh sửa đốt quota | Focused test ở task nhỏ; integration chỉ tại checkpoint riêng |
| Compliance/privacy | Recovery fixture có thể kéo raw chat hoặc secret | Dùng synthetic fixture; giữ privacy/no-raw-conversation invariant |
| Black swan | Source phình ngoài dự báo hoặc base drift giữa phiên | Stop-and-split; inventory/hash; continue/rebase qua durable transaction |

Không còn blocker cho việc mở **planning/control-plane W6**. W6 implementation vẫn
bị chặn cho đến khi enforcement projection của Capacity Gate và bounded harness
baseline được checkpoint.

## Quyết định

1. `w6-opening-and-decomposition-plan.md` là parent index, không phải một mega-task.
2. W6 được chia thành bốn sub-plan: control plane, safety contracts, recovery proofs
   và release/closeout.
3. Mỗi executable node phải có task claim riêng và pass Capacity Gate trước mutation.
4. Nếu node vượt ngưỡng, node đó tiếp tục bị tách; agent không được nâng ceiling để
   vừa khối code hiện có.
5. P0a hiện tại chỉ thay đổi governance/plan/status. P0b enforcement và P0c harness
   là hai task riêng; không có production behavior trong P0a.
6. Hosted/cross-platform proof chỉ được claim khi có authority thực hiện external
   run; local result không được mô tả thành Windows-hosted evidence.

## Rollback và supersession

Decision này chỉ thay đổi cách thực thi, không đổi sáu W6 gate hay public runtime
contract. Có thể supersede bằng decision mới nếu threshold tạo false blocker, nhưng
decision thay thế phải có measurement, challenge và owner. Không được âm thầm bỏ
Capacity Gate trong một implementation task.

## Evidence

- `docs/evolution/aos-15/analysis/w5-rescue-inventory.md`
- `docs/evolution/aos-15/analysis/w5-rescue-plan.md`
- `docs/evolution/aos-15/analysis/w5-r5b-closeout-review.md`
- `.agents/project/context/continuity-transactions/continuity-tx-9f8da7710427d9eb42e65569.json`
- `docs/work-governance-contract.md`
