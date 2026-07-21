# Phản biện Target Constitution AOS-13

- Workstream: `AOS13-W6`
- Framework: Constitution First + Architecture Challenge Framework
- Đối tượng review: [Target Constitution](target-constitution-proposal.md)
- Trạng thái: `REVIEWED — ACCEPTED_WITH_GATES`
- Ghi chú authority: đây là challenge record, không thay thế roadmap hoặc constitution

## 1. Constitution First review

| Câu hỏi | Kết luận | Evidence/mitigation |
| --- | --- | --- |
| Primary user là ai? | Chủ sở hữu/maintainer làm việc qua nhiều dự án, phiên, agent và khoảng nghỉ dài | [Roadmap North Star](../../../roadmap.md#tiêu-chí-north-star) |
| Mission outcome là gì? | Khôi phục đúng critical project truth và tiếp tục an toàn mà không phụ thuộc chat hoặc trí nhớ con người | Roadmap + [W4 mission-drift assessment](architecture-comparison-matrix.md#5-mission-drift-assessment) |
| Success có quan sát được không? | Có, nếu critical set hữu hạn, versioned và recovery fixture/field run kiểm đủ từng record | Constitution §3 và AOS-14/15 exit gate |
| Có kéo sản phẩm lệch khỏi primary purpose không? | Có nguy cơ nếu tối ưu tooling, feature hoặc autonomy thay vì continuity/outcome | Giữ phase gate, maturity evidence và AOS-22 deferred |
| Bỏ proposal có gây hại không? | Có: ambiguity “100% recovery” và “100% automation” sẽ tiếp tục cho phép các phase hiểu khác nhau | W4 đã xác định đây là tension/blocker cho claim |
| Capability hiện có đã giải quyết đủ chưa? | Chưa. Context Memory đạt fixture nhưng thiếu Genesis completeness, decision runtime, task graph và learning evidence | [W3 current assessment](current-architecture-assessment.md) |

Kết luận Constitution First: proposal có primary user, measurable value và không có
mission conflict chưa xử lý. Có thể dùng làm gate thiết kế cho AOS-14.

## 2. Architecture challenge

| Vector | Finding | Mức | Resolution hoặc owner phase |
| --- | --- | --- | --- |
| Product | “Gần 10” có thể dẫn tới feature bloat và self-score | Material risk | Score chỉ tăng bằng evidence; AOS-21 là maturity gate, AOS-22 giữ deferred |
| Product | “100% recovery” vô hạn là bất khả thi | Blocker đã giải quyết | Định nghĩa 100% của versioned critical set, không phải mọi conversation/detail |
| UX | Authority/receipt/schema có thể quá khó hiểu với owner | Material risk | Vietnamese-first owner surface, generated projection và AOS-20 usability evidence |
| UX | Quá nhiều approval phá mục tiêu tự động hóa | Material risk | Risk-tiered envelope: tự động read/work trong scope; approval tập trung vào sensitive/irreversible boundary |
| Architecture | Constitution, roadmap, memory và UI dễ thành bốn authority | Blocker đã giải quyết | One-authority rule; Project Genesis là product truth, roadmap là phase order, memory là indexed state, UI là projection |
| Architecture | Ba transaction domain có thể drift semantics | Material risk | AOS-15 durable reference + AOS-19 compatibility/fault review; không tạo universal journal vội |
| Architecture | Agent tự sửa constitution để hợp thức hóa plan | Blocker đã giải quyết | Constitution change luôn approval-bound, có challenge và roadmap update trước implementation |
| Scale | Critical set, record graph và task graph có thể tăng vô hạn | Follow-up | JIT load, budget, archive/no-delete semantics và load suite AOS-19 |
| Operations | Safe observability hiện thiếu breadth | Material risk | AOS-18 typed/redacted outcome event; cấm phục hồi V8 arbitrary trace writer |
| Operations | Active task trở thành stale sau checkpoint | Material risk | AOS-15 phải có rebase/continuation lifecycle; hiện tại handoff trước commit |
| Cost | Schema/tool/document count có thể làm maintenance vượt lợi ích | Material risk | Chỉ thêm contract khi có consumer/eval; generate projection, không tạo catalog song song |
| Compliance | Raw prompt, secret hoặc private reasoning lọt vào telemetry/memory | Blocker đã giải quyết ở policy | Cấm raw conversation/chain-of-thought; redaction + retention + field audit trước learning |
| Compliance | External connector/upstream script trở thành authority hoặc code execution | Blocker đã giải quyết ở policy | Connector optional/cold; pinned static input; executable quarantine; explicit approval |
| Black swan | Compromised client bỏ qua bridge | Material risk | Chỉ claim support cho client có witnessed evidence; server-side integrity không được suy diễn từ bridge |
| Black swan | Partial multi-generation migration làm mất mission nhưng vẫn báo FRESH | Material risk | AOS-15 semantic migration + completeness checksum + partial-loss/corruption fixture |
| Black swan | Agent fleet đồng thuận với một assumption sai | Material risk | Independent validator, source authority, adversarial challenge và uncertainty escalation ở AOS-16/17 |

## 3. Ba nghịch lý phải được giữ rõ

### 3.1 Tự chủ nhưng không chiếm quyền sở hữu

Agent cần quyền chọn phương pháp tốt hơn đề xuất ban đầu của người dùng. Tuy nhiên,
mission và risk ceiling là dữ liệu do chủ sở hữu kiểm soát. Resolution: tự chủ tối đa
ở **means**, challenge mạnh ở **ends**, nhưng thay đổi **ends** cần quyết định hiển thị
và approval.

### 3.2 Nhớ đủ nhưng không lưu mọi thứ

Lưu mọi chat làm tăng contamination, privacy risk và retrieval noise. Resolution:
schema hóa critical truth, giữ provenance/reference, compact theo summarize → archive
và kiểm completeness; không dùng raw transcript làm memory database.

### 3.3 Học từ lịch sử nhưng không tự khuếch đại lỗi

Agent không quan sát outcome thì không thể cải thiện; tự sửa policy từ telemetry thô
lại nguy hiểm. Resolution: typed/redacted observation → failure diagnosis → proposal
→ shadow eval → approval/transaction, không có silent self-modification.

## 4. Alternative đã cân nhắc

| Alternative | Phán quyết | Lý do |
| --- | --- | --- |
| Rewrite toàn bộ foundation hiện tại | `REJECTED` | W3/W4 xác minh ownership, integrity, transaction, isolation và recovery là nền tốt |
| Tiếp tục thêm runtime ngay, không constitution | `REJECTED` | Không có definition hữu hạn cho recovery/autonomy; tăng implementation imbalance |
| Chỉ giữ docs/instruction, không engine/schema | `REJECTED` | Legacy cho thấy instruction không đủ cưỡng chế contamination, freshness và concurrency |
| Trao agent quyền vô hạn để đạt automation | `REJECTED` | Không phân biệt means/ends, reversible/irreversible và local/external state |
| Bắt approval ở mọi micro-step | `REJECTED` | Không đạt outcome giảm điều phối thủ công; tạo approval fatigue |
| Risk-tiered autonomy + durable evidence | `ACCEPTED` | Giữ owner sovereignty và cho phép automation trong boundary kiểm thử được |

## 5. Gate bắt buộc trước mỗi phase

1. Không phase nào được claim runtime complete bằng design doc hoặc Studio artifact.
2. Mỗi phase phải chỉ ra điều khoản constitution được cải thiện và metric tương ứng.
3. Nếu phát hiện mission conflict, safety blocker hoặc dependency sai, dừng và review
   roadmap; ý tưởng khác đi backlog/phase sau.
4. Không khôi phục legacy implementation chỉ vì nó từng tồn tại.
5. Không mở assembly skill diện rộng trước field capability-gap evidence AOS-21/22.
6. Không tăng autonomy trước Genesis, critical-set continuity và decision risk model.

## 6. Remaining risk được chấp nhận

- `UNKNOWN`: critical record tối ưu cho mọi loại project; AOS-14 phải bắt đầu bằng
  schema nhỏ và ba fixture khác domain.
- `UNKNOWN`: mức automation nào tạo ít approval fatigue nhất; AOS-16/AOS-20/AOS-21
  phải đo bằng decision và usability evidence.
- `UNKNOWN`: long-horizon recovery thực tế qua nhiều năm; chỉ có thể mô phỏng trước,
  sau đó cần migration/field evidence tích lũy.
- `UNKNOWN`: client ngoài Codex có tuân thủ bridge; không claim cho tới witnessed test.

Các unknown này không block thiết kế AOS-14 vì đã có owner, scope và phase chịu trách
nhiệm; chúng block mọi claim “gần 10” trước AOS-21.

## 7. Phán quyết

Target Constitution được chấp nhận với risk envelope và dependency gates đã nêu.
Không có blocker còn mở đối với việc **thiết kế** AOS-14. Runtime AOS-14 vẫn phải có
phase charter, schema design, adversarial fixture và transaction plan riêng trước khi
implementation.
