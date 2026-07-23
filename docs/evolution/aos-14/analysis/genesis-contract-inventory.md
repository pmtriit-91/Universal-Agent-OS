# AOS14-W1 — Inventory contract và phase boundary của Project Genesis

Trạng thái: **RE-AUDITED IN AOS14-R1 — design evidence, chưa phải runtime evidence**

## Kết luận

Repository hiện có đủ nền để thiết kế AOS-14 theo hướng mở rộng có kiểm soát, nhưng
chưa có Project Genesis contract. Không có schema, validator, lifecycle state, doctor
reason code, application instance hoặc adversarial fixture nào chứng minh Genesis.
`project-overview.md` chỉ là template narrative sáu heading; Context Memory có
identity/current-state/guardrail nhưng không biểu diễn completeness, confirmation
hay supersession của constitution.

Vì vậy hướng đúng là thêm một application-owned Genesis instance được Core
validation và projection, không đổi Project Binding thành constitution và không nhét
Genesis vào một context summary duy nhất.

## Inventory

| Bề mặt hiện có | Có thể tái sử dụng | Khoảng trống AOS-14 |
| --- | --- | --- |
| `project-binding.schema.json` | Project ID, root marker, remote association, verification metadata | Không có product problem, user, outcome, success, non-goal hoặc field authority |
| `context-record.schema.json` | Evidence hash, authority enum, status, supersedes, tier | Summary 4.000 ký tự; authority/status ở cấp record; không có Genesis completeness hoặc confirmation lifecycle |
| `context-manifest.schema.json` | Application ownership, source hash, boot/JIT policy, projection và budget | Chỉ index hot/warm/cold store; chưa index Genesis instance riêng |
| Context Memory engine | Transaction plan/apply, freshness, wrong-project rejection, authority conflict, rollback | State chỉ `UNCONFIGURED/FRESH/STALE/DEGRADED`; không ánh xạ sáu Genesis state |
| `project-overview.md` | Gợi ý purpose, users, module, constraint | Narrative placeholder, không schema, evidence, authority, lifecycle hay supersession |
| Project Memory projection | Boot projection nhỏ, chỉ được load khi BOUND/FRESH | Derived summary, không phải canonical constitution và không được tự xác nhận |
| Release ownership policy | Core/application/runtime boundary và package purity đã có | Chưa liệt kê Genesis schema/template/instance trong ownership contract |

## Các contract không được nhập nhằng

```text
Project Binding  -> Tôi đang ở đúng repository nào?
Project Genesis  -> Dự án tồn tại để tạo ra kết quả gì, cho ai, trong ranh giới nào?
Context Memory   -> Trạng thái, quyết định và evidence hiện hành nào cần phục hồi?
Project Memory   -> Projection nhỏ, derived từ các authority trên để agent boot nhanh.
```

- Binding là prerequisite nhận diện, không chứng minh mission.
- Genesis là constitutional authority của project, không phải nơi chứa tiến độ.
- Context Memory lưu continuity và evidence; không được âm thầm nâng inference thành
  owner-confirmed Genesis.
- Projection có thể tóm tắt confirmed Genesis nhưng phải giữ source reference/state
  và bị vô hiệu khi lifecycle không cho phép.

## Required core và extension boundary đề xuất cho W2

Required core phải hữu hạn và có boot budget để mọi project có thể hoàn thành. Mười
bảy semantic slot dưới đây là completeness checklist, không phải bằng chứng rằng UX
đã “nhỏ”; W5 phải kiểm ít nhất ba domain và W6 phải giữ projection trong budget:

1. `identity`, `problem`, `primary_user`, `why_now`;
2. `input`, `core_transformation`, `output`, `desired_outcome`;
3. `success`, `acceptance_evidence`, `failure_conditions`;
4. `scope`, `non_goals`, `invariants`, `constraints`;
5. `assumptions`, `unknowns`;
6. metadata cho authority, evidence, confirmation và supersession.

Extension chỉ được thêm dưới namespace có version; extension không được đổi nghĩa
required core, không được hạ authority requirement và không được làm validator Core
phụ thuộc domain riêng.

## Lifecycle semantics cần khóa ở W2/W3

| State | Điều kiện tối thiểu |
| --- | --- |
| `missing` | Không có instance ở application-owned path |
| `draft` | Có schema-valid instance nhưng thiếu confirmation hoặc required truth |
| `confirmed` | Required truth được owner xác nhận, evidence/reference hợp lệ, không conflict hoặc contamination |
| `stale` | Evidence hoặc confirmation basis đã drift theo rule đã version hóa |
| `conflicting` | Hai claim active không thể đồng thời đúng và authority rule không giải quyết deterministic |
| `contaminated` | Project ID/remote/source thuộc project khác hoặc actual consumer data xuất hiện sai ownership boundary |

Không ép sáu state này thành alias một-một với Context Memory. Ví dụ Context Memory
có thể `FRESH` trong khi Genesis còn `draft`; khi đó memory được đọc nhưng Genesis
không có constitutional authority.

## Constitution First record cho canonical source workspace

Repository evidence cho phép suy ra chắc chắn:

- identity: canonical, project-agnostic Universal Agent OS source workspace;
- primary user: owner/maintainer điều phối agent qua nhiều project và phiên;
- desired outcome: agent mới tiếp tục đúng công việc mà owner không phải kể lại toàn
  bộ lịch sử;
- invariant: actual consumer project facts không thuộc universal release payload.

Các fact trên vẫn chỉ là input cho một Genesis **draft** của chính workspace cho tới
khi có flow confirmation được thiết kế và owner xác nhận theo contract. Việc owner
cho phép “tiếp tục lộ trình” là work authorization, không phải confirmation ngầm cho
mọi field hiến định.

## Architecture challenge

### Failure pressure

- Một summary cấp record bị xác nhận toàn bộ dù chỉ một field được owner xác nhận.
- README mới làm evidence hash drift và vô hiệu toàn bộ mission dù semantic không đổi.
- Hai agent đồng thời tạo superseding Genesis và tạo fork authority.
- Consumer template vô tình ship actual Genesis của fixture.
- Agent thấy missing Genesis rồi tự điền và tự confirm để tránh bị chặn.
- Migration từ project-overview gán narrative cũ thành owner truth.

### Gate bắt buộc

- Field hoặc claim group phải giữ authority/evidence/confirmation đủ granular để
  không tạo confirmation giả.
- Confirmation là explicit owner event có receipt; inference chỉ được ở `draft`.
- Receipt local chứng minh owner-authorized transaction theo permission contract,
  không phải cryptographic human identity. Trust root và durable receipt ledger phải
  được thiết kế trước khi doctor được phép trả `confirmed`.
- Supersession transaction phải chống stale base, cycle, dangling ref và concurrent
  writer.
- Package purity phải kiểm actual bytes/path, không chỉ tin owner label.
- Migration chỉ tạo draft có provenance, không tạo confirmed instance.
- Doctor phải trả reason code ổn định cho từng state và chỉ projection confirmed
  content vào boot context.

## Quyết định W1

1. Không sửa runtime trong W1.
2. Tạo schema mới ở Core trong W2/W3; không mở rộng tùy tiện
   `project-binding.schema.json` hoặc `context-record.schema.json`.
3. Actual Genesis instance thuộc application; template placeholder thuộc release.
4. Genesis doctor độc lập nhưng phối hợp với lifecycle BOUND và Context Memory FRESH.
5. NotebookLM không cần cho W1 vì direct repository contracts là authority đầy đủ;
   research bên ngoài chỉ dùng khi W2 gặp unknown thật sự về schema hoặc UX.

## Addendum AOS14-R1

Re-audit xác nhận inventory, contract separation và ownership decision của W1 vẫn
đúng. Ba gap đã được bổ sung làm gate:

1. confirmation phải resolve durable application-owned receipt và bind evidence;
2. required core phải có semantic non-empty/budget rule, không chỉ đủ key;
3. cross-domain fixture phải dùng Node monorepo, Python service và documentation
   site trước khi claim schema portable.

Chi tiết finding và corrective decision nằm tại
[`w1-w5-integrity-audit.md`](w1-w5-integrity-audit.md).

## Evidence đã kiểm tra

- `docs/evolution/aos-13/analysis/target-constitution-proposal.md`
- `docs/evolution/aos-13/analysis/target-constitution-challenge.md`
- `docs/evolution/aos-13/analysis/dependency-sequence-review.md`
- `docs/evolution/aos-13/analysis/architecture-comparison-matrix.md`
- `docs/aos11-context-memory-contract.md`
- `docs/work-governance-contract.md`
- `.agents/core/contracts/context-record.schema.json`
- `.agents/core/contracts/context-manifest.schema.json`
- `.agents/core/contracts/project-binding.schema.json`
- `.agents/project/project-binding.json`
- `.agents/project-template/project-overview.md`
