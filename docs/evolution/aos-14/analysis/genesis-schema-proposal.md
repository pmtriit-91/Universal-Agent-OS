# AOS14-W2 — Project Genesis schema và field-authority matrix

Trạng thái: **IMPLEMENTED IN W3 — chưa release**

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
rewrite lịch sử. Singleton slot chỉ được có một active leaf tương thích; collection
slot có thể có nhiều active leaf.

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
    "confirmed_by": "owner",
    "confirmed_at": "date-time",
    "basis_sha256": "64-hex"
  },
  "supersedes": [],
  "created_at": "date-time",
  "updated_at": "date-time"
}
```

### Quy tắc bắt buộc

- `claim_id` bất biến trong một revision lineage.
- `value` được canonical JSON serialize trước khi tạo `basis_sha256`.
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
- `project-decision`: quyết định durable đã có authority riêng.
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
| `why_now` | Có | `user-confirmed` hoặc verified evidence được owner chấp nhận | Có | Evidence hash/time policy |
| `input` | Có | `user-confirmed` | Có | Confirmation basis |
| `core_transformation` | Có | `user-confirmed` | Có | Confirmation basis |
| `output` | Có | `user-confirmed` | Có | Confirmation basis |
| `desired_outcome` | Có | `user-confirmed` | Có | Confirmation basis |
| `success` | Có | `user-confirmed` | Có | Metric definition/version |
| `acceptance_evidence` | Có | `project-decision` hoặc `user-confirmed` | Có | Referenced contract/hash |
| `failure_conditions` | Có | `user-confirmed` | Có | Confirmation basis |
| `scope` | Có | `user-confirmed` / active project decision | Có | Decision/confirmation basis |
| `non_goals` | Có | `user-confirmed` | Có | Confirmation basis |
| `invariants` | Có | `user-confirmed` | Có | Confirmation basis |
| `constraints` | Có | Mixed theo từng claim: owner, binding hoặc verified Git | Có | Source-specific |
| `assumptions` | Có, có thể rỗng | Không dùng để thỏa confirmed truth | Có | Explicit review date/evidence |
| `unknowns` | Có, có thể rỗng | Không dùng để thỏa confirmed truth | Có | Resolution/supersession |

`assumptions` và `unknowns` phải có mặt để sự không chắc chắn không bị mất, nhưng
không chặn `confirmed` nếu danh sách rỗng hoặc từng item được đánh dấu non-blocking.
Unknown có `impact=constitutional` luôn giữ document ở `draft`.

## Required core versus extension

`claims` dùng `additionalProperties: false`. `extensions` cho phép namespace dạng
reverse-DNS hoặc slug đã đăng ký, ví dụ `com.example.regulatory`, với:

- `schema_ref` versioned;
- `owner` là `application`;
- `required_for_confirmation` mặc định `false`;
- không được override required core, authority enum hoặc lifecycle semantics.

Core validator chỉ xác minh envelope của extension. Domain validator riêng chịu trách
nhiệm nội dung; extension invalid được báo nhưng chỉ chặn `confirmed` khi owner đã
explicitly chọn `required_for_confirmation=true`.

## Confirmation model

Confirmation là mutation hai pha và tạo receipt riêng, không phải boolean do agent
ghi trực tiếp.

1. Plan chứa project ID, Git HEAD, Genesis revision, target claim IDs, canonical
   value hash, evidence hash và expiry.
2. Owner xác nhận plan nhìn thấy được.
3. Apply revalidate stale base/evidence, ghi atomic revision mới và receipt.
4. Receipt chứa `confirmed_by=owner`, timestamp, before/after hash và claim IDs; không
   chứa raw conversation.

Confirmation theo delta: claim không đổi value/evidence basis không cần hỏi lại. Khi
claim đổi, confirmation cũ vẫn còn lịch sử nhưng không hợp lệ cho value mới.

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
3. Schema/graph invalid hoặc active same-rank incompatible claims: `conflicting`.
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
- Absolute path, home path và external account identifier không thuộc portable
  Genesis.
- Confirmation receipt định danh role `owner`, không cần lưu email/account ID.
- Package purity scan phải kiểm `.agents/project/genesis.json` và mọi fixture actual
  data không xuất hiện trong release manifest.

## Adversarial review

Thiết kế này xử lý các failure chính của W1:

- Partial confirmation: authority theo claim group, không theo document.
- Agent self-confirmation: `confirmed` được derive từ receipt, không phải field tự
  khai báo.
- Semantic drift: content hash chỉ phát hiện byte drift; product-truth source thay
  đổi cần explicit semantic review rule ở W3.
- Concurrent fork: revision và stale-plan guard.
- Supersession corruption: acyclic, same-slot, same-project validation.
- Consumer leak: application-owned path + manifest/package scan.

Remaining design risk: claim-group granularity có thể vẫn quá thô cho structured
`constraints` và `success`. W3 fixture nên thử nested metric/constraint; chỉ tách tới
item-level nếu conflict hoặc confirmation UX chứng minh cần thiết.

## Quyết định chuyển W3

W3 được phép hiện thực hóa schema/validator proposal dựa trên các invariant sau:

1. State luôn derived.
2. Confirmation là receipt-backed owner event.
3. Git/research inference không tự thành confirmed truth.
4. Actual Genesis luôn application-owned.
5. Supersession giữ lịch sử và chống stale/concurrent mutation.
6. Projection chỉ nâng confirmed active claims vào boot authority.

## W3 implementation receipt

- Core contract: `.agents/core/contracts/project-genesis.schema.json`.
- Read-only validator: `.agents/_tools/agent_os_genesis.py`.
- CLI surface: `python3 .agents/_tools/agent_os_cli.py genesis doctor`.
- Lifecycle state không được lưu trong document; doctor derive theo precedence đã
  review.
- JSON syntax hoặc schema envelope lỗi trả `draft` cùng
  `GENESIS_DOCUMENT_INVALID`; nó không giả vờ là một semantic conflict.
- Focused acceptance fixture `.agents/_tools/test-project-genesis.py` pass 7/7.
- W3 không tạo `.agents/project/genesis.json`, template, projection hoặc migration;
  các phần đó vẫn thuộc W4-W6.
