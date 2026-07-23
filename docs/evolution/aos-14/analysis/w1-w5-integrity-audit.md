# AOS14-R1 — Audit integrity W1–W5

Trạng thái: **REMEDIATED AND VERIFIED**

## Phạm vi và phương pháp

Audit này kiểm tra lại AOS14-W1 đến AOS14-W5 từ Git, source, schema, focused fixture
và probe đối kháng độc lập. Nó không dùng trạng thái `Verified` cũ, handoff cũ hoặc
Project Memory projection làm bằng chứng runtime.

Đối tượng:

- W1 commit `4f326e7285c36905f83377a144eb6296e7498bb9`;
- W2 commit `8abd501fabf5e6f06b7015eb38c41cfec2e3865a`;
- W3 commit `c98c73c95b1237c276508ee5d7f10c922cc4b1b8`;
- W4 commit `83d2322c0d4e4c7bcb72dcef7972fe33e3f37e9f`;
- W5 working tree chưa commit tại thời điểm mở audit.

Audit áp dụng Constitution First và Architecture Challenge cho product, UX,
architecture, scale, operations, cost, compliance và black-swan failure.

## Constitution First

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Owner/maintainer cần agent mới phục hồi đúng mission và boundary qua nhiều project, phiên và agent |
| Mission outcome | Constitutional truth chỉ được dùng khi đúng project, đủ nội dung, còn fresh và có owner-authorized confirmation |
| Observable success | Probe giả mạo, drift, empty truth, conflict, contamination và cross-domain fixture phải fail closed deterministic |
| Mission-drift risk | Receipt/schema phức tạp có thể biến Genesis thành bureaucracy hoặc tạo authority giả nếu chỉ kiểm shape |
| Harm nếu bỏ Genesis | Recovery tiếp tục không có mẫu số hữu hạn cho mission, outcome, scope và invariant |
| Existing capability | Binding và Context Memory cung cấp nền nhận diện/continuity nhưng không thay Genesis completeness hoặc confirmation |

Phán quyết: tiếp tục AOS-14, nhưng phải giữ schema nhỏ theo nghĩa boot budget và
required semantics, không theo số field; transaction/receipt không được tự tuyên bố
chứng minh danh tính con người bằng cryptography khi hệ thống chưa có signer tin cậy.

## Verdict trước remediation

| Workstream | Verdict | Bằng chứng |
| --- | --- | --- |
| W1 | `ACCEPTED_WITH_CORRECTIONS` | Inventory và ownership boundary đúng; thiếu explicit trust root, domain diversity gate và budget |
| W2 | `REQUIRES_REPAIR` | Normative text nói receipt hai pha nhưng schema shape chỉ chứa inline `confirmed_by=owner`; basis chưa khóa evidence |
| W3 | `FAILED_INTEGRITY_GATE` | Doctor có thể trả `confirmed` cho confirmation/evidence giả, empty truth, impossible timestamp và fabricated project decision |
| W4 | `ACCEPTED_WITH_GATES` | Separation template/projection/migration đúng; `_runtime` bị mô tả sai là nơi giữ immutable receipt và durable confirmation ledger chưa khóa |
| W5 | `FAILED_ASSURANCE_GATE` | 18/18 executable fixture cũ pass nhưng bỏ sót attack path; 6 case migration/projection chỉ được kiểm metadata |

## Finding

| ID | Mức | Finding trước remediation | Probe |
| --- | --- | --- | --- |
| R1-F01 | Blocker | Inline object có `confirmed_by=owner` được tin như owner event, không resolve receipt | Fabricated confirmation vẫn `confirmed` |
| R1-F02 | Blocker | `basis_sha256` chỉ hash `value`, không bind project/document/slot/claim/evidence/authority | Đổi evidence hợp lệ vẫn `confirmed` |
| R1-F03 | Blocker | Required product truth rỗng vẫn thỏa lifecycle | 11 product slot `""` vẫn `confirmed` |
| R1-F04 | Blocker | Bare `project-decision` đủ thỏa decision slot dù evidence receipt không tồn tại | Decision evidence giả vẫn `confirmed` |
| R1-F05 | Material | Manual validator lệch JSON Schema | `supersedes: [1]` thành graph conflict thay vì invalid document |
| R1-F06 | Material | `required_for_confirmation=true` bị doctor bỏ qua | Extension chưa có validator vẫn `confirmed` |
| R1-F07 | Material | W2 cho phép `assumptions`/`unknowns` rỗng nhưng W3 coi là missing | Empty uncertainty history thành `draft` |
| R1-F08 | Material | Portable path, date-time và secret-ref validation thiếu | Windows drive, impossible date và secret ref có thể pass |
| R1-F09 | Material | Singleton cho phép nhiều active claim giống nhau | Duplicate compatible leaf vẫn `confirmed` |
| R1-F10 | Material | W5 gọi non-executable specification là `contract_ready` | Chỉ kiểm có kind/reason/acceptance, không chạy behavior |

## Quyết định remediation

1. Confirmation pointer trong claim chỉ tham chiếu receipt bền vững dưới
   `.agents/project/genesis-confirmations/<event_id>.json`.
2. Receipt là application-owned, hash-verifiable, bind project, document, revision,
   claim slot/ID và claim basis; nó không lưu raw conversation.
3. Claim basis bind value, authority, confidence, evidence set, supersession và claim
   timestamp. Evidence reorder không tạo drift; evidence substitution tạo drift.
4. Trong schema v1 chưa release, `project-decision` là provenance cho draft, không đủ
   nâng constitutional truth thành `confirmed`. Truth ngoài identity phải có
   `user-confirmed`; identity phải có verified binding evidence và confirmation.
5. Receipt chứng minh một owner-authorized Agent OS transaction theo permission
   contract, không phải cryptographic proof về human identity. W6 phải là write path
   duy nhất được policy cho phép tạo receipt.
6. `assumptions` và `unknowns` được phép có history rỗng. Item hiện hữu chỉ không
   block khi explicit non-blocking/informational/operational.
7. Required extension chưa có domain validator luôn giữ state `draft`.
8. Validator dùng strict JSON, real UTC datetime, portable path, size/item budget,
   symlink containment, evidence hash và singleton leaf rule.
9. W5 phân biệt executable result với non-executable specification; không cộng hai
   loại thành cùng một runtime-pass claim.
10. Release-selection fixture kiểm cả actual Genesis lẫn confirmation ledger bị loại;
    full archive/package test vẫn thuộc W6 sau manifest rebuild.

## Implementation evidence

- Contract: `.agents/core/contracts/project-genesis.schema.json`.
- Receipt contract:
  `.agents/core/contracts/project-genesis-confirmation-receipt.schema.json`.
- Doctor: `.agents/_tools/agent_os_genesis.py`.
- Focused fixture: `.agents/_tools/test-project-genesis.py`.
- Adversarial corpus/harness:
  `.agents/evals/project-genesis-adversarial.json` và
  `.agents/_tools/test-project-genesis-adversarial.py`.

Focused result sau remediation: 9/9 PASS. Adversarial result: 46/46 executable PASS;
6/6 migration/projection specification được giữ rõ là
**non-executable**.

## Verification result

| Gate | Kết quả |
| --- | --- |
| Focused Genesis lifecycle | 9/9 PASS |
| Adversarial authority/lifecycle/release selection | 46/46 executable PASS |
| Migration/projection contract | 6/6 specification hợp lệ, explicit non-executable |
| Canonical aggregate | 24/32; 8 failure cùng phụ thuộc baseline manifest AOS-13.2 |
| Temporary predicted-release manifest | 205 release entry; full aggregate 32/32 PASS |
| Package/update/migration/cross-project trên predicted release | PASS trong aggregate 32/32 |
| Canonical manifest | Không sửa; rebuild/release vẫn thuộc W6 |

Temporary predicted-release verification dùng snapshot của exact working tree, tạo
content commit và manifest commit disposable, sau đó chạy full aggregate. Nó là
runtime evidence cho regression, không phải canonical release receipt và không được
dùng để claim AOS-14 đã release.

## Gate chuyển W6

- Sáu migration/projection specification phải trở thành executable.
- W6 phải implement template, confirmation/migration transaction và bounded
  projection, rồi rebuild canonical manifest bằng checkpoint hai commit.
- Fresh-session recovery phải chứng minh local receipt trust boundary và không tạo
  actual confirmed Genesis cho canonical workspace nếu owner chưa xác nhận content.
