# AOS14-W4 — Genesis template, boot projection và migration contract

Trạng thái: **RE-AUDITED IN AOS14-R1 — IMPLEMENTED AND FOCUSED-VERIFIED IN W6**

## Kết luận

W4 chọn ba contract tách biệt nhưng cùng một authority chain:

1. Core phát hành placeholder `.agents/project-template/genesis.json`; placeholder
   dùng project ID `unbound-consumer`, không chứa claim và không bao giờ được copy
   nguyên byte thành authority.
2. Mỗi consumer sở hữu `.agents/project/genesis.json`; chỉ transaction initializer
   mới materialize draft từ binding và evidence hiện tại.
3. Boot projection nằm ở `.agents/project/genesis-projection.json`, cũng thuộc
   application. Nó chỉ là cache nhỏ của active confirmed claims, được khóa bằng
   Genesis revision và source hash; doctor đọc source trước và không tin projection
   độc lập.

Không dùng Project Memory projection để chứa Genesis. Genesis là constitutional
authority; Context Memory là operational memory có lifecycle độc lập. Nếu Context
Memory `STALE` nhưng Genesis còn `confirmed`, agent vẫn được đọc constitution, đồng
thời không dùng operational memory stale để hành động.

## Constitution-first review

- **Primary user:** chủ sở hữu project cần agent mới phục hồi đúng mission mà không
  phải kể lại qua mỗi phiên; secondary user là agent cần boundary machine-readable.
- **Mission outcome:** giảm mission drift và ngăn inference/research tự biến thành
  product truth.
- **Observable success:** fresh session chỉ trình bày claim như truth khi doctor trả
  `confirmed`, revision/source hash của projection khớp source và owner receipt còn
  hợp lệ.
- **Existing capability:** Project Binding giải quyết repository identity; Context
  Memory giải quyết operational continuity. Cả hai được tái sử dụng làm evidence và
  transport, không bị kéo thành constitution.
- **Removal harm:** nếu bỏ W4, schema/doctor W3 không có đường khởi tạo, boot hay
  migration an toàn cho consumer, nên Genesis không thể vận hành end-to-end.
- **Mission-drift guard:** không hỏi owner xác nhận mọi fact kỹ thuật; không nâng
  README, `project-overview.md`, NotebookLM hoặc nút “apply migration” thành owner
  confirmation.

Kết quả: **PROCEED** trong boundary AOS-14 hiện tại.

## Template contract

### Release-owned placeholder

Đường dẫn: `.agents/project-template/genesis.json`.

Placeholder phải:

- đúng Core JSON Schema;
- dùng `project_id=unbound-consumer`, `document_id=genesis-unbound-consumer`;
- có đủ 17 claim-history array nhưng tất cả rỗng;
- có `revision=1`, `extensions={}` và epoch timestamp;
- không chứa consumer name, repository remote, account identifier hoặc sample product
  truth;
- bị doctor phân loại `contaminated` nếu ai đó copy nguyên byte vào một bound project,
  thay vì âm thầm dùng làm draft authority.

Initializer không copy placeholder. Nó dùng placeholder như shape reference rồi tạo
document mới với project ID từ verified binding, timestamp hiện tại và draft claim
từ evidence đã hash.

### Initial draft

Initializer được tự tạo:

- `identity`: authority `binding`, confidence `verified`, chưa có owner confirmation;
- fact repository có deterministic evidence: `git-evidence` + `inferred` hoặc
  `verified` tùy khả năng kiểm chứng;
- assumption/unknown rõ ràng dưới authority `project-decision` chỉ khi chúng là record
  quy trình, không phải product truth;
- các required product slot chưa biết dưới dạng history rỗng, không tạo câu chữ giả.

Không dùng placeholder value như “TBD” để thỏa required claim. Empty history thể hiện
thiếu thật và giữ doctor ở `draft`.

## Confirmed-only boot projection

### Shape

```json
{
  "schema_version": 1,
  "project_id": "example-project",
  "genesis_revision": 3,
  "genesis_state": "confirmed",
  "source_sha256": "64-hex",
  "generated_at": "date-time",
  "claims": {
    "problem": "confirmed active value"
  }
}
```

`claims` chỉ chứa active leaf đã vượt authority, confirmation, evidence freshness và
conflict gate. Không chứa evidence graph, superseded claim, research note, assumption
blocking, confirmation receipt hoặc raw conversation.

### Boot sequence

```text
Agent OS doctor
  -> Project Binding BOUND
  -> Genesis doctor đọc canonical genesis.json
     -> missing/draft/stale/conflicting/contaminated:
        hiển thị state + reason code + next action, không load claim value như truth
     -> confirmed:
        verify projection project_id + revision + source_sha256
        -> projection khớp: load constitutional summary
        -> projection thiếu/stale: vẫn đọc confirmed source qua doctor,
           đánh dấu projection regeneration required
  -> Context Memory doctor chạy độc lập
```

Projection không được tự khai `confirmed`; `genesis_state` chỉ là receipt của lần
generate. Doctor luôn derive source state trước. Projection mismatch dùng reason code
`GENESIS_PROJECTION_STALE` nhưng không hạ canonical Genesis thành stale nếu source và
evidence vẫn hợp lệ.

Projection JSON tối đa 64 KiB. Nếu projection thiếu/stale, boot chỉ được tạo lại cùng
một bounded view từ confirmed source; không nạp full evidence/history như fallback.
Nếu active values không thể biểu diễn trong budget, source chưa đạt boot-readiness và
phải trả `GENESIS_BOOT_BUDGET_EXCEEDED` thay vì cắt âm thầm.

## Migration contract

### Các family

| Family | Input | Kết quả được phép |
| --- | --- | --- |
| Pre-Genesis | Binding, README, `project-overview.md`, Context Memory | Draft mới; không confirmation |
| Genesis schema cũ | Existing document + schema converter | Revision mới, giữ provenance/supersession |
| Current Genesis | Current schema | No-op hoặc projection regeneration |
| Corrupt/contaminated | Unreadable/wrong-project/cross-project | Block; không overwrite |

### Hai transaction độc lập

Agent OS release migration tiếp tục bảo toàn toàn bộ `project/**`; nó không tạo hoặc
sửa Genesis. Genesis application migration là transaction riêng:

1. `plan-migration` đọc binding, Git HEAD, current Genesis hash/revision và candidate
   evidence; không ghi application state.
2. Plan hiển thị field nào được infer, source/hash, field nào còn thiếu và state dự
   kiến luôn là `draft` trừ no-op/projection regeneration từ source đã confirmed.
3. `apply --confirm` chỉ xác nhận **thực hiện migration plan**, không xác nhận semantic
   của product claim.
4. Apply revalidate HEAD, binding, source hash và revision; stale plan bị từ chối.
5. Write dùng temporary file + atomic replace, tăng revision đúng một, lưu backup và
   hash-verifiable operational receipt dưới `_runtime/genesis/transactions/**`.
   Runtime receipt phục vụ recovery, không phải durable constitutional authority và
   không được gọi là immutable sau clean clone.
6. Post-apply doctor phải trả state dự kiến; nếu sai thì rollback tự động.

Owner confirmation là transaction khác, có visible claim delta và claim-basis hash.
Durable confirmation receipt thuộc
`.agents/project/genesis-confirmations/**`; runtime journal của transaction vẫn thuộc
`_runtime`. Không dùng cùng một nút hoặc cùng một receipt với migration apply.

### Legacy narrative

`project-overview.md`, README, Project Memory và NotebookLM chỉ được nhập như evidence
cho `git-evidence`/`historical` draft. Migration không xóa hoặc rewrite chúng, không
đổi text thành `user-confirmed`, và không suy diễn việc owner cho phép migration là
xác nhận nội dung.

## Reason code bổ sung cho W6

- `GENESIS_TEMPLATE_UNBOUND`: placeholder chưa được materialize cho binding hiện tại.
- `GENESIS_MIGRATION_REQUIRED`: source thiếu hoặc dùng schema cũ có converter.
- `GENESIS_MIGRATION_BLOCKED`: corrupt, contaminated hoặc unsupported input.
- `GENESIS_MIGRATION_PLAN_STALE`: HEAD, binding, revision hoặc evidence đã drift.
- `GENESIS_PROJECTION_MISSING`: confirmed source chưa có projection cache.
- `GENESIS_PROJECTION_STALE`: revision/source hash của projection không khớp.

Các code này không thay thế W3 lifecycle reason code và không cấp authority.

## Architecture challenge

| Vector | Finding | Class | Resolution / owner |
| --- | --- | --- | --- |
| Product | Form lớn có thể tạo confirmation fatigue | Material risk | Confirmation theo delta; W6 fixture nested success/constraint |
| UX | “Apply migration” dễ bị hiểu là “confirm mission” | Blocker | Tách transaction, label và receipt; không share action |
| Architecture | Inline receipt hoặc bare `project-decision` cho phép agent tự nâng authority | Blocker | Durable receipt ledger + evidence-bound claim basis; schema v1 chỉ user-confirmed truth |
| Architecture | Đưa Genesis vào Project Memory tạo coupling lifecycle sai | Blocker | Dedicated application-owned projection; doctor source-first |
| Scale | Full evidence graph hoặc oversized claim làm boot context phình | Material risk | Projection chỉ active confirmed values + revision/hash, tối đa 64 KiB |
| Operations | Projection hoặc apply dở dang sau crash | Blocker | Atomic replace, backup, post-apply doctor và rollback |
| Cost | Thêm một doctor/transaction path cần maintenance | Follow-up | Dependency-free, reuse binding/hash/path/transaction primitives |
| Compliance | Narrative có thể chứa secret/account ID | Blocker | Secret/path filter trước plan; raw text không auto-import |
| Black swan | Wrong-project placeholder hoặc consumer data vào package | Blocker | Unbound contamination fail-closed + W5 package-purity fixtures |
| Black swan | Context Memory stale nhưng Genesis confirmed | Material risk | Hai doctor độc lập; constitution readable, operations fail closed |

Kết quả challenge sau AOS14-R1: **ACCEPTED_WITH_GATES**. Trust-root blocker được khóa
ở contract/validator; W6 đã hiện thực write transaction và các mitigation vận hành.
Full release checkpoint vẫn là gate cuối.

## Implementation boundary chuyển W5

W5 được phép tạo adversarial fixture cho template/projection/migration nhưng chưa
được tạo actual confirmed Genesis trong canonical workspace. Fixture phải gồm
confirmation/evidence forgery, required-value semantics, schema/runtime parity,
symlink/portable path, required extension, release selection và ba domain Node,
Python, documentation. W6 mới tích hợp runtime, template, CLI transaction, projection
generation, release manifest và fresh-session recovery sau khi fixture pass.

## Realization W6

- Placeholder release-owned đúng schema nằm tại
  `.agents/project-template/genesis.json`; initializer chỉ dùng shape và materialize
  identity từ verified Binding/fingerprint.
- `agent_os_genesis_transactions.py` tách migration, owner semantic confirmation và
  projection plan/apply. Mỗi plan khóa HEAD, Binding/fingerprint, source revision/hash,
  evidence, expiry và exact diff.
- Mỗi apply ghi backup-index và receipt `applying` trước atomic replace, chạy source
  doctor sau write, rollback khi state sai và hỗ trợ explicit interrupted recovery.
- Migration receipt ghi semantic confirmation là false. Confirmation tạo durable
  application-owned receipt bind project/document/revision/claim/value/authority/
  evidence/supersession; runtime receipt không thay thế receipt hiến định.
- Lifecycle doctor trả source và projection health độc lập với Context Memory.
  Non-confirmed projection chỉ chứa state/reason; confirmed projection phải khớp
  revision/source hash và nằm trong 64 KiB.
- Focused W6 pass 7/7 và adversarial corpus pass 52/52 executable, gồm sáu contract
  migration/projection trước đây chỉ là specification. Fixture clean clone phục hồi
  confirmed Genesis không cần chat; canonical workspace vẫn không có actual Genesis.

Corrective evidence:
[`w1-w5-integrity-audit.md`](w1-w5-integrity-audit.md).
