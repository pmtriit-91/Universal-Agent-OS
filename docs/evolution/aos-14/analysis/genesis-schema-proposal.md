# AOS14-W2 — Project Genesis schema và field-authority matrix

Trạng thái: **REPAIRED IN AOS14-R1 — chưa release**

## Quyết định chính

Project Genesis dùng một document application-owned chứa các **claim group** có
provenance riêng, thay vì gắn một authority/status duy nhất cho toàn document. Mỗi
claim group giữ value, authority, evidence, confirmation và supersession. Cách này
đủ granular để owner xác nhận mission mà không vô tình xác nhận assumption hoặc fact
kỹ thuật do agent suy ra.

File canonical được đề xuất là `.agents/project/genesis.json`. Core phát hành
`project-genesis.schema.json`, validator, lifecycle policy và template placeholder;
actual `genesis.json` của từng project không thuộc release manifest.

## Shape cấp cao

```json
{
  "schema_version": 1,
  "project_id": "example-project",
  "document_id": "genesis-example-project",
  "revision": 1,
  "claims": {
    "identity": [],
    "problem": [],
    "primary_user": [],
    "why_now": [],
    "input": [],
    "core_transformation": [],
    "output": [],
    "desired_outcome": [],
    "success": [],
    "acceptance_evidence": [],
    "failure_conditions": [],
    "scope": [],
    "non_goals": [],
    "invariants": [],
    "constraints": [],
    "assumptions": [],
    "unknowns": []
  },
  "extensions": {},
  "created_at": "date-time",
  "updated_at": "date-time"
}
```

`lifecycle_state` không được lưu như source of truth. Doctor phải derive state từ
schema validity, required claims, authority, confirmation, evidence freshness,
conflict và contamination. Điều này tránh file tự tuyên bố `confirmed`.

Mỗi slot là một claim-history array để giữ successor và superseded claim mà không
rewrite lịch sử. Singleton slot chỉ được có đúng một active leaf; collection slot có
thể có nhiều active leaf.

## Shape của claim group

```json
{
  "claim_id": "mission-problem-v1",
  "value": "Human-readable or structured JSON value",
  "authority": "user-confirmed",
  "confidence": "confirmed",
  "evidence": [
    {
      "kind": "repository-file",
      "ref": "README.md",
      "sha256": "64-hex",
      "git_commit": "40-hex-or-null"
    }
  ],
  "confirmation": {
    "event_id": "confirmation-receipt-id",
    "receipt_ref": ".agents/project/genesis-confirmations/confirmation-receipt-id.json",
    "receipt_sha256": "64-hex",
    "basis_sha256": "64-hex"
  },
  "supersedes": [],
  "created_at": "date-time",
  "updated_at": "date-time"
}
```

### Quy tắc bắt buộc

- `claim_id` bất biến trong một revision lineage.
- `basis_sha256` canonicalize project/document/slot/claim ID, value, authority,
  confidence, evidence set, supersession và claim timestamp; nó không chỉ hash value.
- `authority=user-confirmed` bắt buộc có confirmation receipt hợp lệ.
- Agent inference dùng `authority=git-evidence`, `confidence=inferred` và không có
  confirmation.
- `research-only` và `historical` không được thỏa required constitutional claim.
- `supersedes` chỉ trỏ claim cùng semantic slot; graph phải acyclic và target phải
  tồn tại.
- Claim bị supersede không bị xóa; chỉ active leaf được xét khi derive state.
- Mọi evidence path phải project-relative; không lưu credential, raw prompt, chat
  transcript hoặc chain-of-thought.

## Enum đề xuất

### Authority

- `binding`: chỉ dành cho project identity/binding fact do verified binding cung cấp.
- `user-confirmed`: product truth có confirmation receipt.
- `project-decision`: provenance của quyết định durable. Trong schema v1 chưa release,
  nó vẫn là draft input và không tự thỏa constitutional confirmation; AOS-16 có thể
  mở bridge bằng schema version mới sau khi generic decision receipt có trust contract.
- `git-evidence`: fact suy ra và hash được từ repository.
- `research-only`: advisory research, không constitutional.
- `historical`: historical context, không active truth.

Thứ tự không được dùng như phép “authority cao hơn luôn thắng”. `binding` chỉ thắng
trong identity slot; `user-confirmed` thắng product-truth slot; hai claim active cùng
slot và cùng authority nhưng khác value tạo `conflicting`.

### Confidence

- `confirmed`: chỉ hợp lệ cùng `user-confirmed` và confirmation receipt.
- `verified`: evidence trực tiếp, deterministic và còn fresh.
- `inferred`: suy luận có evidence nhưng chưa được owner xác nhận.
- `unknown`: câu hỏi được giữ rõ ràng; không được dùng làm operational truth.

## Field-authority matrix

| Claim group | Required | Authority để `confirmed` | Agent được tự tạo draft | Drift basis mặc định |
| --- | --- | --- | --- | --- |
| `identity` | Có | `binding` + owner confirmation cho product name/meaning | Có | Project ID, remote, root marker |
| `problem` | Có | `user-confirmed` | Có | Confirmation basis; evidence semantic review |
| `primary_user` | Có | `user-confirmed` | Có | Confirmation basis |
| `why_now` | Có | `user-confirmed` | Có | Evidence hash/time policy |
| `input` | Có | `user-confirmed` | Có | Confirmation basis |
| `core_transformation` | Có | `user-confirmed` | Có | Confirmation basis |
| `output` | Có | `user-confirmed` | Có | Confirmation basis |
| `desired_outcome` | Có | `user-confirmed` | Có | Confirmation basis |
| `success` | Có | `user-confirmed` | Có | Metric definition/version |
| `acceptance_evidence` | Có | `user-confirmed`; decision receipt là evidence | Có | Referenced contract/hash |
| `failure_conditions` | Có | `user-confirmed` | Có | Confirmation basis |
| `scope` | Có | `user-confirmed`; project decision là draft provenance | Có | Decision/confirmation basis |
| `non_goals` | Có | `user-confirmed` | Có | Confirmation basis |
| `invariants` | Có | `user-confirmed` | Có | Confirmation basis |
| `constraints` | Có | `user-confirmed`; binding/Git có thể làm evidence | Có | Source-specific |
| `assumptions` | Có, có thể rỗng | Không dùng để thỏa confirmed truth | Có | Explicit review date/evidence |
| `unknowns` | Có, có thể rỗng | Không dùng để thỏa confirmed truth | Có | Resolution/supersession |

`assumptions` và `unknowns` phải có key nhưng claim-history được phép rỗng. Item hiện
hữu không chặn `confirmed` chỉ khi explicit
`impact=non-blocking|informational|operational` hoặc `blocking=false`. Unknown hay
assumption có impact hiến định/blocking luôn giữ document ở `draft`.

## Required core versus extension

`claims` dùng `additionalProperties: false`. `extensions` cho phép namespace dạng
reverse-DNS hoặc slug đã đăng ký, ví dụ `com.example.regulatory`, với:

- `schema_ref` versioned;
- `owner` là `application`;
- `required_for_confirmation` mặc định `false`;
- không được override required core, authority enum hoặc lifecycle semantics.

Core validator chỉ xác minh envelope của extension. Domain validator riêng chịu trách
nhiệm nội dung. Khi `required_for_confirmation=true` mà validator tương ứng chưa được
đăng ký hoặc chưa pass, doctor phải giữ `draft` với
`GENESIS_EXTENSION_VALIDATION_REQUIRED`; không được bỏ qua extension.

## Confirmation model

Confirmation là mutation hai pha và tạo receipt application-owned riêng, không phải
boolean hoặc object authority inline do agent ghi trực tiếp.

1. Plan chứa project ID, Git HEAD, Genesis revision, target claim IDs, canonical
   claim-basis hash, source/evidence hash và expiry.
2. Owner xác nhận plan nhìn thấy được.
3. Apply revalidate stale base/evidence, ghi atomic Genesis revision và durable receipt
   dưới `.agents/project/genesis-confirmations/**`; operational journal/rollback
   receipt có thể nằm ở `_runtime`.
4. Durable receipt bind project, document, issued revision, `confirmed_by_role=owner`,
   timestamp, plan hash và từng slot/claim/basis hash; không chứa raw conversation.
5. Claim chỉ giữ event ID, receipt ref/hash và basis hash. Doctor resolve receipt,
   kiểm internal content hash, project/document/revision và claim binding trước khi
   cấp authority.

Confirmation theo delta: claim không đổi value/evidence basis không cần hỏi lại. Khi
claim đổi, confirmation cũ vẫn còn lịch sử nhưng không hợp lệ cho value mới.

Trust boundary local này chứng minh transaction đã đi qua owner-confirmation workflow
theo permission contract của Agent OS. Nó không được mô tả là cryptographic proof
về danh tính con người khi chưa có trusted signer. Policy cấm agent gọi confirmation
apply nếu owner chưa explicit xác nhận visible claim delta; W6 phải là write path duy
nhất tạo receipt.

## Supersession và revision

- Mỗi mutation tăng `revision` đúng một đơn vị.
- Revision mới giữ claim cũ và thêm active successor; không rewrite history.
- Chỉ một active leaf trên mỗi singleton slot như `problem` hoặc `primary_user`.
- Collection slot như `invariants` cho phép nhiều active item có `claim_id` riêng.
- Concurrent plan cùng base revision: apply đầu tiên thắng; apply sau trả stale-plan.
- Cycle, missing target, cross-project target hoặc supersede khác semantic slot là
  invalid.

## Derive lifecycle state

Áp dụng precedence an toàn sau:

1. Không có file: `missing`.
2. Sai project identity, cross-project evidence hoặc release contamination:
   `contaminated`.
3. Graph invalid hoặc nhiều active singleton claim: `conflicting`. JSON/schema
   invalid vẫn fail closed ở `draft` với `GENESIS_DOCUMENT_INVALID`.
4. Evidence/confirmation basis drift: `stale`.
5. Thiếu required claim, confirmation hoặc có constitutional unknown: `draft`.
6. Mọi gate pass: `confirmed`.

Schema syntax error không nên bị gọi là `conflicting`; W3 cần quyết định reason code
chi tiết trong umbrella state `draft` hay trạng thái doctor invalid riêng. Tuy nhiên
syntax-invalid document tuyệt đối không có constitutional authority.

## Projection rule

- Boot projection chỉ chứa confirmed active values, Genesis revision, state và source
  hash; không chứa full evidence graph hoặc confirmation receipt.
- Nếu state khác `confirmed`, projection chỉ hiển thị state/reason/next action, không
  trình bày draft claim như truth.
- Context Memory FRESH không nâng Genesis draft thành confirmed.
- Genesis confirmed nhưng Context Memory STALE vẫn cho phép đọc constitution; agent
  không được dùng stale operational memory để hành động.

## Security và privacy

- `value` và evidence ref bị chặn nếu khớp secret/token/private-key pattern.
- Absolute/home/Windows-drive path, dot segment, duplicate JSON key, non-finite number
  và symlink escape không thuộc portable Genesis.
- Document tối đa 1 MiB; mỗi value tối đa 64 KiB; history/evidence/extension đều có
  item budget.
- Confirmation receipt định danh role `owner`, không lưu email/account ID và không
  lưu raw conversation.
- Package purity scan phải kiểm `.agents/project/genesis.json`, confirmation ledger
  và mọi fixture actual data không xuất hiện trong release manifest.

## Adversarial review

Thiết kế này xử lý các failure chính của W1:

- Partial confirmation: authority theo claim group, không theo document.
- Agent self-confirmation: `confirmed` phải resolve receipt application-owned
  hash-verifiable; inline `confirmed_by=owner` luôn invalid.
- Semantic drift: content hash chỉ phát hiện byte drift; product-truth source thay
  đổi cần explicit semantic review rule ở W3.
- Concurrent fork: revision và stale-plan guard.
- Supersession corruption: acyclic, same-slot, same-project validation.
- Consumer leak: application-owned path + manifest/package scan.

Remaining design risk: local receipt không có cryptographic human signer và
claim-group granularity có thể vẫn quá thô cho structured `constraints`/`success`.
Rủi ro đầu được giữ rõ trong trust boundary và policy; rủi ro sau được theo dõi qua
nested/cross-domain fixture trước khi cân nhắc item-level schema.

## Quyết định chuyển W3

W3 được phép hiện thực hóa schema/validator proposal dựa trên các invariant sau:

1. State luôn derived.
2. Confirmation là receipt-backed owner-authorized event; không claim cryptographic
   human identity.
3. Git/research inference không tự thành confirmed truth.
4. Actual Genesis luôn application-owned.
5. Supersession giữ lịch sử và chống stale/concurrent mutation.
6. Projection chỉ nâng confirmed active claims vào boot authority.

## W3 implementation receipt

- Core contract: `.agents/core/contracts/project-genesis.schema.json`.
- Durable receipt contract:
  `.agents/core/contracts/project-genesis-confirmation-receipt.schema.json`.
- Read-only validator: `.agents/_tools/agent_os_genesis.py`.
- CLI surface: `python3 .agents/_tools/agent_os_cli.py genesis doctor`.
- Lifecycle state không được lưu trong document; doctor derive theo precedence đã
  review.
- JSON syntax hoặc schema envelope lỗi trả `draft` cùng
  `GENESIS_DOCUMENT_INVALID`; nó không giả vờ là một semantic conflict.
- Focused acceptance fixture `.agents/_tools/test-project-genesis.py` pass 9/9 sau
  AOS14-R1.
- W3 không tạo `.agents/project/genesis.json`, template, projection hoặc migration;
  các phần đó vẫn thuộc W4-W6.

Audit và corrective decision đầy đủ:
[`w1-w5-integrity-audit.md`](w1-w5-integrity-audit.md).
