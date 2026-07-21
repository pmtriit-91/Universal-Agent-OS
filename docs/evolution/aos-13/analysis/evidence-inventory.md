# Inventory bằng chứng và phân chia thời kỳ AOS-13

- Workstream: `AOS13-W1`
- Trạng thái claim: `VERIFIED` cho inventory; chưa phải kết luận kiến trúc của W2–W4
- Base commit: `dd8e7e800341b4528ec73a3041155a91fc9a9a12`
- Machine-readable authority: [`source-manifest.json`](../evidence/source-manifest.json)

## Mục đích

Khóa tập bằng chứng dùng để dựng lại Agent OS, chỉ rõ nguồn nào chứng minh byte Git,
nguồn nào chỉ là hồi cứu hoặc tư vấn, và chia lịch sử thành các thời kỳ có thể kiểm
tra. Tài liệu này không chấm điểm kiến trúc, không phục hồi capability cũ và không
dùng tên file để tuyên bố implementation.

## Phương pháp

1. Xác minh repository identity và remote của canonical source cùng LiveTube consumer.
2. Đọc Git history theo thứ tự thời gian và pin milestone bằng full commit SHA.
3. Đối chiếu hash của năm legacy artifact giữa V9 consumer snapshot và canonical
   import; cả năm cặp byte đều trùng nhau.
4. Phân loại từng claim theo `VERIFIED`, `INFERRED`, `UNKNOWN` hoặc `REJECTED`, đồng
   thời ghi authority class và giới hạn sử dụng của nguồn.
5. Ghi nguồn local bên ngoài bằng hash nhưng không nhập chúng thành authority khi
   chưa có quyết định redaction/ingestion.
6. Chưa dùng NotebookLM; W5 chỉ bắt đầu sau khi source set đã được kiểm chứng.

## Ranh giới repository

| Repository | Vai trò | Bằng chứng | Giới hạn authority |
| --- | --- | --- | --- |
| `pmtriit-91/Universal-Agent-OS` | Canonical source | Git từ `95d81bf` đến `dd8e7e8`; Core, manifest, test và governance hiện tại | Thắng mọi consumer copy về current Agent OS |
| `pmtriit-91/LiveTube-Voice-Dubber_v2` | Historical consumer | Checkpoint V8 `2884e05`; chuyển tiếp V9 `8539a27`–`75095aa` | Chứng minh deployed bytes và migration cũ; không phải master hiện tại |
| Owner-local reports | Advisory/historical | Bốn file được pin SHA-256 trong source manifest | Không portable, không chứng minh runtime, không được dùng làm boot authority |
| NotebookLM | Cold research | Chưa dùng trong W1 | Không có quyền xác định Git, current state hoặc completion |

## Sáu thời kỳ đã khóa

| ID | Thời kỳ | Trạng thái bằng chứng | Kết luận được phép ở W1 |
| --- | --- | --- | --- |
| P0 | V1–V7.7.6 trước snapshot Git đã tìm thấy | `INFERRED` | Có narrative hồi cứu về Prompt, Capability, Behavior, Quality và Thinking Era; chưa có commit trực tiếp để chứng minh byte/runtime |
| P1 | V7.8.0–V8.0.7 triển khai lẫn trong LiveTube | `VERIFIED` | Commit `2884e05` chứa trực tiếp Core, routing, tools, memory, project config, vendor và eval của snapshot V8 |
| P2 | V9 tách ownership trong consumer | `VERIFIED` | `8539a27` lập V9 baseline; `d8f8fd3` bind LiveTube; `2d7910c` thêm update planner; `75095aa` ghi canonical-source checkpoint |
| P3 | Tách repository canonical | `VERIFIED` | `95d81bf` import baseline, `fa24567` chỉ định canonical source và `64a2c60` khóa provenance manifest |
| P4 | AOS-6–AOS-12.3 runtime buildout | `VERIFIED` | Có chuỗi content/manifest commit cho update transaction, Router V2, Research Lab, Control Center, capability lifecycle, Context Memory, cross-project release và private-beta hardening |
| P5 | AOS-13 re-baseline | `VERIFIED` | `5b5fcb3` lưu durable-work governance; `dd8e7e8` khóa bề mặt quản trị Vietnamese-first |

## Provenance legacy đã xác minh

Năm artifact legacy tại commit canonical import `95d81bf` có SHA-256 giống hệt các
path tương ứng trong LiveTube V9 snapshot `8539a27`:

| Artifact | SHA-256 | Cách dùng |
| --- | --- | --- |
| `evolution-history-through-v8.md` | `69232567…2056` | Narrative version, invariants và anti-pattern; claim runtime cần kiểm chứng riêng |
| `history-through-v8.md` | `74da2a4a…7126` | Index thời kỳ ngắn |
| `v8-architecture-report.md` | `5c986689…fce8` | Inventory thiết kế V8; điểm số 9.x chỉ là self-assessment lịch sử |
| `lessons-through-v8.md` | `25cfb755…713b` | Candidate lesson để W2/W4 đối chiếu |
| `changelog-through-v8.md` | `18749ee7…31f1` | Claim index V7.7.6–V8.0.7 |

Điều này chứng minh canonical repository bảo toàn đúng năm tài liệu hồi cứu của V9
snapshot. Nó không tự chứng minh các phiên bản V1–V7 từng chạy đúng như narrative.

## Nguồn chuyển tiếp V9

Các báo cáo AOS-2 đến AOS-5 nằm trong Git LiveTube, được pin bằng commit và hash trong
source manifest:

- AOS-2 lưu constitutional contract, project binding, integrity boundary và lifecycle
  design. Đây là design authority lịch sử, không phải bằng chứng tự đủ của runtime.
- AOS-3 ghi việc tinh gọn vendor/skill và quyết định chỉ lấy nguyên lý phù hợp từ
  Superpowers; claim implementation phải đối chiếu snapshot source `8539a27`.
- AOS-4 ghi binding/contamination remediation tại `d8f8fd3`.
- AOS-5 ghi read-only update planner và khám phá canonical source tại `75095aa`.

Những record này giải thích cầu nối từ V8 hỗn hợp sang repository canonical nhưng
không có quyền ghi đè source hiện tại.

## Nguồn local và contamination

Bốn file ngoài repository được ghi locator logic và SHA-256, không ghi absolute path
vào contract portable:

- `codex-audit.md`: advisory audit cho hiệu chỉnh AOS-0/AOS-1.
- báo cáo Context OS V1: proposal ban đầu.
- báo cáo tích hợp V2: được chủ sở hữu ưu tiên hơn V1 khi hai báo cáo xung đột về
  hướng áp dụng cho LiveTube.
- `boi-canh-du-an.md`: forensic report của LiveTube, chỉ dùng cho consumer evidence.

Chúng đang ở trạng thái `not-ingested`. Một clean clone chưa thể đọc chúng, nên W2
không được dựa vào chúng như nguồn duy nhất. Nếu cần đưa vào NotebookLM ở W5, phải có
quyết định ingest bản đã redaction hoặc source connector có provenance tương đương.

## Unknown và giới hạn đã ghi nhận

- `UNKNOWN`: chưa tìm thấy commit trực tiếp cho V1–V7.7.6; ngày, byte và behavior của
  các release đó chưa tái lập độc lập được.
- `UNKNOWN`: điểm trưởng thành 8.6–9.2 trong báo cáo V8 chưa có acceptance corpus độc
  lập, vì vậy không dùng làm baseline so sánh định lượng.
- `VERIFIED`: canonical Git hiện có 40 commit tại checkpoint Việt hóa, nhưng không có
  release tag; full SHA và manifest được dùng thay tag.
- `VERIFIED`: source manifest W1 không chứa claim nào lấy từ NotebookLM.
- `VERIFIED`: LiveTube project fact không được nhập vào universal Core; bản consumer
  chỉ là forensic boundary.

## Gate chuyển sang W2

W1 hoàn thành khi source manifest parse được, mọi milestone dùng full commit SHA,
artifact critical có hash, mỗi thời kỳ có authority/limit và Context Memory trỏ tới
next action mới. W2 sẽ dựng lại kiến trúc cũ từ P0–P2, phân loại từng claim và không
coi narrative hoặc maturity score lịch sử là fact chưa kiểm chứng.
