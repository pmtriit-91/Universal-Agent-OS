# AOS20 A0 — Authority, consumers và Owner journeys

Owner Codex; lifecycle: inventory A0 phục vụ C0/F0, không implementation evidence.
Base opening checkpoint `181325b1334bd027975c00bf16b4e645f1fd5a5e`;
source/runtime giữ byte baseline `89d3cc2dfbe5ae543fc8a4ee182566086c43afa3`.
Authority: [charter](../phase-charter.md); packet V2. Không mở AOS21.

## Domain owners — REPO FACT

Paths dưới `.agents/` trừ khi ghi khác. Source là authority cho bảng này;
projection/cache chỉ là derived read, không task/policy/permission authority.

| Concern | Authority và service | Existing consumers / limitation |
| --- | --- | --- |
| Project identity | project/project-binding.json; lifecycle/Genesis validation | Modules thường pin root theo script; server injectable services không đồng nhất với global read root, cần F0 cross-project |
| Mission/Genesis | project/genesis.json, confirmations/projection; agent_os_genesis.py, GenesisService | CLI doctor/migration/confirmation/projection/recover; overview nested doctor có Genesis, chưa dedicated UI mission journey; MCP không standalone Genesis operations |
| Context/current work | project/context/{hot,warm,cold,context-manifest,active-tasks}.json, ledger/index/segments/handoffs; ContextMemoryService | UI memory/tasks/handoffs/proposals/claim/compact; CLI thêm continue; MCP reads/continue-plan; native Context CLI có recover/submit-record chưa unified UI/CLI/MCP parity |
| Current phase | Project-declared authority (repo này: docs/context/current-status.md và roadmap); verified current-phase Context projection | Không hardcode Universal-Agent-OS phase schema/path vào reusable Core; absent source => UNKNOWN |
| Agent coordination | project/orchestration canonical records/admissions; OrchestrationService | CLI/MCP authority/ready-set/plan/apply/recovery; UI chưa domain-specific graph view. Lease/attempt/task là durable state, không process liveness |
| Reasoning | project/reasoning/{policy.json,receipts}; GovernedReasoningService | CLI/MCP normalization/persistence/recovery, canonical source hash/reason/gates/rejections; UI routing simulator không historical reasoning explanation |
| Settings | project/skill-config.json; TransactionService + validate_project_settings | UI/CLI plan/apply; MCP effective read. Exact diff/head/expiry/target/protected checks; own lockfile/exception rollback, không inherit Context crash guarantee |
| Capabilities | routing capability authority + project overrides; CapabilityLifecycleService | UI/CLI integration/state/rollback/recover; MCP read snapshots. Existing policies phải giữ nguyên |
| Recovery | Domain-specific Context/capability/Genesis/orchestration/reasoning engines | Không generic engine; Context finalize/rollback tùy receipt, capability recover dùng current journal; review/effect binding còn cần F0 |
| Read composition | agent_os_domain.py + HTTP/CLI/MCP adapters | memory_snapshot gọi doctor/load/handoffs tuần tự; overview đọc nhiều source, frontend Promise.all; chưa joint-state witness |

## Setting consumer/effect inventory — REPO FACT

Snapshot whole settings gồm schema_version/project_id/default_mode/automation/connectors/
budgets/capability_overrides. Không gọi một field effective chỉ vì được merge/serialize.

| Field | Actual consumer/effect | Category / ownership / mutation |
| --- | --- | --- |
| schema_version | validate_project_settings schema=1 | Contract identity, không preference |
| project_id | binding + immutable identity validation | Project authority; không UI-editable identity |
| capability_overrides | agent_os_capabilities.project_overrides → route_capability; automatic/manual-only/disabled, vẫn kiểm active lifecycle | Behavior preference/project policy, Owner, settings transaction; không permission grant/risk-level override |
| budgets.max_snapshot_bytes | capability_lifecycle.shared.budget → candidate_validation assembly bytes check | Project resource policy, Owner, settings transaction; bounded capacity, không approval authority |
| budgets.plan_expiry_seconds | TransactionService.plan_settings tính expires_at trong 60..3600 | Settings transaction lifetime policy, Owner; không mọi domain expiry hoặc bypass stale hash |
| automation.activation_requires_approval | HARD_LOCKS + settings validator enforce true | Hard safety trong settings domain; không mutable preference |
| automation.background_daemon/auto_commit/auto_push | HARD_LOCKS enforce false | Không settings-based authority escalation; explicit Owner instructions giữ authority riêng |
| default_mode, automation.discovery, budgets.max_candidates_per_scan | Source search thấy validation/presentation; chưa thấy execution consumer ngoài đó | Consumer/effect chưa established; không quảng bá runtime effectiveness hoặc thêm semantics cho đủ UI |
| connectors github/notebooklm/mcp-skill-index | Settings validator/presentation optional/disabled; connector availability có nguồn riêng | Không chứng minh actual connector permission/health từ field; cần F0 trước activation control |
| Layout/filter/language | Chưa có user preference contract ngoài frontend session/navigation | Presentation-only nếu bổ sung; không ghi project policy hoặc execution effect |

Override `manual-only` yêu cầu explicit capability name theo current router; `disabled`
loại khỏi routing candidates; `automatic` không bypass lifecycle. Không adopt arbitrary
suspended/risk-level reviewer examples hoặc sửa ROUTER-SEM-01.

## Finite candidate supported-operation matrix — DESIGN INTENT, chưa PASS

A0 chọn J1–J4 ở đủ domain-relevant state; C0 bind schema cụ thể. Supported matrix
là declared surface coverage, không quyền caller tự cấp. Không expose general file editor.

| Operation / journey | UI target | CLI target | MCP target | Owning service / effect |
| --- | --- | --- | --- | --- |
| Bounded orientation J1 | supported | supported | supported | Same derived projection: identity, Genesis health, Context current phase/tasks, pending recovery, durable status + UNKNOWN liveness |
| Explain outcome/reason J2 | supported | supported | supported | Allowlisted current result hoặc validated historical artifact; temporality explicit, không resolver replay-as-history |
| Settings review/apply J3 | supported finite effective fields | supported same review contract | unsupported mutation; bounded read supported | Existing TransactionService; typed project/domain/plan/version/effect binding |
| Context recovery review/confirm J4 | supported | supported | unsupported mutation; state read supported | Existing ContextMemoryService recovery; exact reviewed journal/plan/target/effect binding dưới owning lock |
| General capability/Genesis/reasoning/orchestration mutation | Legacy service paths vẫn giữ contracts | Existing explicit commands | Existing declared operations | Không tự broaden newly supported Owner control; unreviewable UI mutation phải reject/unsupported thay generic fallback |
| Actual process monitoring / hosted UI / field proof | unsupported | unsupported | unsupported | Không daemon/DB/remote scope; UNKNOWN nếu không actual host witness |

Target unsupported không được che mandatory journey: J3 và J4 phải actual safe effects
trên ít nhất UI và CLI; J1/J2 phải useful bounded domain information, không toàn UNKNOWN
hoặc chỉ raw JSON để lấy PASS. Unsupported legacy UI controls phải giải thích domain,
reason và đường service được hỗ trợ, không silently delete owner work.

## Sensitive fields và reuse decisions

HTTP overview hiện trả remotes nguyên dòng; diagnostics JSON, plan.before/desired/diff,
Context changes before/after_base64, raw memory summaries, research content và arbitrary
reason/error strings có thể chứa private data. HTTP transactions scan full memory
plan/receipt inventory; token vào URL rồi sessionStorage. Đây là privacy/growth surface
cần F0; chưa exploit conclusion. Projection cần allowlist, bounded read/output và
explicit insufficient-review rejection. Không bulk copy private data vào evidence.

Reuse local HTTP token/Host/Origin/session/CSP/no-store, existing static frontend,
transaction semantics/receipt, current source evidence và domain validation. Không
new frontend/store/scheduler/recovery engine. Global read root vs injected transaction
root, cross-domain file-presence apply, raw display, individually fresh composite và
recovery target drift là counterexamples ưu tiên; engine reuse không tự bảo đảm XR-01.

## Review và next

Final Review A0: **PASS**, correlated source/consumer/matrix review; inventory là
source fact + labeled candidate design, không runtime coverage achieved. Source queries
xác nhận assembly budget consumer và settings expiry; không infer field effectiveness
hay actual liveness. No known A0 blocker/material. Scope hai docs, <=200 lines growth,
source/test/data0; relative links/diff/capacity kiểm trước checkpoint.
Next C0: finite falsifiable schemas/guards/budgets; F0 cases giữ failure evidence.
