# AOS-16 W1 — Inventory domain, authority và storage

Trạng thái: **ACCEPTED — inventory-only**

Task: `aos16-w1-p1-t1-inventory`

Base: `9fd1103017a9f8d8ce628effe220494c060d114a`

## Kết luận

AOS-16 cần một domain `governed_reasoning` mới, nhưng domain này chỉ tạo và kiểm
chứng phương án, challenge, disposition và durable receipt. Nó không được trở thành
constitution, permission service, task database, workflow router hoặc completion
oracle thứ hai.

Ranh giới triển khai đã đủ evidence để freeze. Không có blocker product-truth mới:
confirmed Genesis revision 2 đã xác nhận outcome, safety floor, scope và authority
order; user đã cấp quyền thực thi AOS-16, nhưng authority đó không thay hard locks
hoặc tự tạo approval cho external/irreversible operation.

## Inventory authority hiện hữu

| Concern | Authority hiện hành | Hệ quả cho AOS-16 |
| --- | --- | --- |
| Identity và constitution | Project Binding; confirmed Genesis source/projection/receipt | Service phải bind exact project, Genesis revision/source hash và fail closed khi authority không available |
| Permission và risk | Current user intent; repository/host safety rules; capability descriptors/policy; transaction-specific approval | Không có một file duy nhất được phép tự xưng là toàn bộ permission authority; reasoning policy chỉ compose/restrict, không relax upstream rule |
| Roadmap/current/task | `docs/roadmap.md`; `docs/context/current-status.md`; task ledger/handoff | Receipt không đổi phase state, không claim task và không chứng minh completion |
| Runtime evidence | Git blob/HEAD, applicable test/runtime artifact và immutable receipt | Evidence reference phải project-relative, bounded, typed và hash-verifiable |
| Routing | capability registry và workflow registry riêng concern | Chỉ thêm một capability/workflow projection; không tạo meta-router |
| Transaction | Genesis, Context Memory, capability và continuity đều dùng plan-before-apply, stale guard, lock, backup, atomic replace, receipt | Tái dùng primitive/semantics; không gọi chéo transaction service để mượn authority |
| Release ownership | ownership policy loại toàn bộ `project/**` và `_runtime/**`; Core chỉ ship engine/schema/template | Actual reasoning policy/receipt/index/projection là application-owned và được bảo toàn qua update |

## Inventory kỹ thuật

- Direct `.agents/_tools` có `40` file; ceiling hiện hành là `40`. Không thêm facade
  direct-root mới trong AOS-16. Package mới nằm hoàn toàn tại
  `.agents/_tools/governed_reasoning/` và được import từ hai facade hiện hữu.
- CLI facade hiện `486` dòng, MCP facade `591` dòng; thay đổi adapter phải nhỏ và
  không chứa business logic. Nếu facade vượt ratchet hoặc concern không còn mỏng,
  task phải `STOP_AND_SPLIT`.
- JSON Schema hiện dùng draft 2020-12, `additionalProperties: false`, bounded
  cardinality/text/path và SHA-256. AOS-16 giữ cùng convention.
- Shared kernel lock đã có primitive cross-platform; các domain transaction hiện có
  plan ID/content hash, expiry, exact diff, HEAD/source guards, backup và atomic
  replace. AOS-16 phải giữ parity, đồng thời test interruption/corruption riêng.
- Privacy precedent đã cấm raw conversation, raw prompt/evidence và chain-of-thought.
  Reasoning receipt chỉ nhận structured claim/rationale/reason code; marker scan là
  defense-in-depth, không thay schema allowlist.
- `.agents/_runtime/**` đã ignored; `.agents/project/**` là trackable application
  state. Vì vậy durable receipt không được đặt ở runtime.

## Vocabulary và finite cardinality

Public vocabulary được freeze cho W1–W5:

- artifact kind: `request`, `plan`, `challenge`, `decision`, `policy`;
- epistemic status: `verified`, `inferred`, `owner-input-required`, `unknown`;
- disposition: `proceed`, `escalate`, `block`;
- risk reversibility: `reversible`, `partially-reversible`, `irreversible`,
  `unknown`;
- critic relation: `independent`, `partially-correlated`, `correlated`, `unknown`;
- evidence kind: `git-blob`, `file`, `test`, `runtime`, `receipt`, `owner-intent`,
  `policy`.

Mọi collection có explicit maximum. Một request tối đa `8` objectives, `16`
constraints, `16` options và `32` evidence references. Plan tối đa `32` finite
steps. Challenge tối đa `32` findings/counterexamples. Decision tối đa `16` ranked
options. Text field tối đa `4 KiB`; artifact tối đa `128 KiB`. Những bound này là
resource/safety envelope của implementation, không phải product maturity metric.

## Storage và write boundary được freeze

Release-owned:

- năm schema tại `.agents/core/contracts/governed-*.schema.json` đã khai báo trong
  decomposition;
- engine/test/topology tại `.agents/_tools/governed_reasoning/**`;
- default scaffold tại `.agents/project-template/reasoning/**`;
- CLI/MCP/routing/workflow/eval projections trong exact task tương ứng.

Application-owned:

- `.agents/project/reasoning/policy.json` — project policy overlay; chỉ được siết
  rule, không cấp permission;
- `.agents/project/reasoning/index.json` — derived inventory, không phải truth;
- `.agents/project/reasoning/receipts/{plan,challenge,decision}-<24hex>.json` —
  immutable structured receipts;
- `.agents/project/reasoning/projection.json` — bounded current view, derived từ
  validated receipts và không chứa raw/private reasoning.

Runtime-only:

- `.agents/_runtime/governed-reasoning/plans/<24hex>.json`;
- `.agents/_runtime/governed-reasoning/transactions/<24hex>/{backup-index.json,backup/**,receipt.json}`;
- `.agents/_runtime/governed-reasoning/apply.lock`.

Transaction không được ghi ngoài đúng project/runtime paths trên. Release/update
fixtures phải chứng minh actual `project/reasoning/**` được bảo toàn byte-for-byte
và không xuất hiện trong universal release manifest.

## Competing designs đã challenge

| Phương án | Verdict | Lý do |
| --- | --- | --- |
| Một generic JSON blob cho mọi artifact | Rejected | Làm yếu required field, privacy allowlist và cross-artifact binding |
| Một schema duy nhất dùng `oneOf` cho ba receipt | Rejected | Tạo schema lớn/coupled, khó xác định receipt-specific invariant và diff review |
| Năm schema riêng: request, plan, challenge, decision, policy | Accepted | Boundary rõ, test độc lập, vẫn dùng chung `$defs` convention ở code validator; không biến schema thành runtime authority |
| Lưu actual receipt trong Core hoặc `_runtime` | Rejected | Vi phạm ownership hoặc mất durability |
| Dùng Context Memory làm reasoning database | Rejected | Trộn operational continuity với decision receipt và tạo completion authority vòng |
| Policy AOS-16 thay toàn bộ permission system | Rejected | Repository chứng minh permission là composite; overlay chỉ có thể restrict |

## Risk còn lại và successor gate

- Composite permission semantics phải được code hóa fail-closed trong W1-P1-T3;
  missing matching intent/approval không được suy từ score.
- Five-schema task phải giữ data ≤ `48 KiB`, test/source ≤ `360` dòng, ≤ `6`
  non-generated paths và ≤ `20` focused case; vượt là split schema primitives khỏi
  receipt schemas trước mutation tiếp theo.
- Shared-authority task giữ ≤ `420` source/test dòng, ≤ `5` non-generated paths và
  ≤ `18` focused case.
- Không schema/runtime mutation nào hợp lệ trước durable handoff của inventory này.
