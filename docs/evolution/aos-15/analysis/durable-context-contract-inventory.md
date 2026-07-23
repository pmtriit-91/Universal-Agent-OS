# AOS15-W1 — Inventory contract Context Continuity

Trạng thái: **ANALYZED — PROCEED_WITH_GATES**

Ngày quan sát: 2026-07-23

Base commit: `1a2c6181398b302df55a5d9dcd4141dea56dc364`

Baseline release: `aos14-v9.1.0-canonical`

## Kết luận

Agent OS đã có các authority domain đúng ranh giới nhưng chưa có một continuity
contract chứng minh tập critical record còn đầy đủ qua nhiều schema generation.
Hướng tối thiểu phù hợp là **versioned critical-set declaration + shared durable
reference envelope + type-specific schema/authority**.

Envelope chỉ index và kiểm reference. Nó không copy Genesis claim, roadmap, phase
dossier, task hoặc handoff thành một nguồn sự thật mới. Không tạo universal event
journal.

## Evidence inventory hiện tại

| Domain | Authority/contract hiện tại | Khả năng đã có | Gap AOS-15 |
| --- | --- | --- | --- |
| Project identity | Binding + adapter fingerprint | Project/repository contamination, digest và BOUND lifecycle | Chưa có critical reference chung qua export/restore |
| Product truth | Genesis schema, confirmation receipt và projection | Derived lifecycle, evidence/receipt binding, migration/confirmation transaction, clean-clone fixture | Genesis chưa là typed critical reference trong continuity set |
| Context index | `context-manifest.schema.json` | Project binding, three-tier source hash, budgets, refreshed commit | `schema_version=1` cố định; không critical-set declaration hoặc generation compatibility |
| Context record | `context-record.schema.json` | Authority, evidence hash, status, supersedes và tier | Chỉ 9 kind; không revision, criticality, dependency graph, retention class hoặc payload schema ref |
| Active task | `active-task-ledger.schema.json` | Owner, scope, base commit, overlap và stale detection | Không dependency/predecessor, continuation/rebase transaction hoặc terminal receipt reference |
| Handoff | `handoff-receipt.schema.json` | Hash-verifiable outcome, risk, next action và evidence | Handoff directory không được manifest index; doctor không validate completeness/dangling task/evidence toàn bộ |
| Compaction | Context Memory transaction | Chỉ compact cold historical/research; original chuyển `archived`, không xóa | Chưa retention clock, archive manifest, restore hoặc cross-record dependency guard |
| Recovery | Context Memory/Genesis fixture | Current-schema fresh recovery, transaction rollback, Genesis clean clone | Chưa multi-generation migration, partial-loss reconstruction hoặc completeness checksum |
| Governance docs | Roadmap, current status, phase dossier, release evidence | Human-reviewable authority và Git history | Chưa có typed durable reference/lifecycle chung; link có thể dangling mà doctor không biết |
| Research | NotebookLM/external artifact | Cold/advisory boundary, filtered provenance | Không thuộc critical set mặc định; unified artifact read vẫn là debt riêng |

## Baseline định lượng

Canonical application state tại base:

- 4 hot records, 2 warm records và 0 cold record;
- 19 task record, tất cả ở trạng thái `handed-off`;
- 20 hash-verifiable handoff file;
- mọi Context Memory store/record/manifest hiện dùng schema v1;
- aggregate release AOS-14 pass 33/33, trong đó Context Memory fixture hiện có 24
  case cho freshness, contamination, transaction, scope, handoff, compaction và
  projection budget.

Các con số này chứng minh current generation hoạt động; chúng không chứng minh
multi-generation hoặc partial-loss recovery.

## Capability đã tái sử dụng được

1. Application-owned preservation boundary và release manifest exclusion.
2. Binding/fingerprint cho project identity.
3. Exact-diff plan, Git HEAD/hash binding, atomic write và rollback.
4. Hot/warm/cold load budget và Project Memory projection.
5. Genesis source-first lifecycle và bounded projection.
6. Evidence hash, owner/task scope và hash-verifiable handoff receipt.
7. No-delete compaction đối với cold historical/research record.
8. Portable-path và cross-project release fixture hiện có.

Không rewrite các nền này. AOS-15 phải thêm contract/migration xung quanh chúng.

## Gap đã xác minh

### Critical-set completeness

Không có artifact machine-readable khai báo record type nào bắt buộc cho project,
generation hiện tại hoặc recovery profile. Doctor có thể trả `FRESH` khi ba tier
Context Memory hợp lệ dù phase/handoff/Genesis reference quan trọng bị thiếu ngoài
manifest.

### Schema evolution

Các schema dùng `const: 1`; engine chỉ chấp nhận exact field set. Không có
compatibility matrix, migrator registry, unknown-field preservation, downgrade
policy hoặc semantic completeness check.

### Durable reference graph

`source_refs` chỉ mang path/hash/commit. `supersedes` của context record chưa được
validate tồn tại, cùng project, không cycle hoặc cùng record type. Roadmap, phase,
decision, task, verification, Genesis và handoff chưa có shared typed reference.

### Handoff/task continuity

Handoff file được liệt kê bằng directory scan và receipt hash, không nằm trong
completeness index của doctor. Active task chỉ cho phép handoff khi `base_commit`
trùng HEAD nhưng không có public continuation/rebase transaction; W6 phải dùng repair
tối thiểu rồi refresh.

### Retention và restore

Budget không phải retention policy. Hiện chưa có retention class, archive catalog,
offline bundle manifest, restore plan, partial restore, corruption quarantine hoặc
rebuild-from-authority contract.

## Constitution First review

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Owner/maintainer cần agent mới tiếp tục sau nhiều phiên, máy và khoảng nghỉ |
| Mission outcome | Phục hồi đúng critical truth/work state mà không phụ thuộc chat |
| Success quan sát được | Complete critical set, semantic-preserving migration, fail-closed corruption và clean recovery |
| Mission drift | Có nếu lưu mọi chat, xây event journal hoặc biến memory thành authority cạnh tranh |
| Harm nếu loại bỏ | Mất phase/decision/handoff có thể không bị phát hiện dù Context Memory vẫn báo `FRESH` |
| Existing capability đủ chưa | Chưa; v1 giải quyết current-state freshness/transaction nhưng không long-horizon generation/recovery |

Phán quyết: **PROCEED_WITH_GATES**.

## Architecture challenge

| Vector | Finding | Mức | Resolution / owner |
| --- | --- | --- | --- |
| Product | “Lưu mọi thứ” tạo feature bloat và retrieval noise | Blocker | Critical set hữu hạn/versioned; raw chat ngoài scope |
| UX | Owner không thể hiểu graph/schema migration chi tiết | Material risk | Vietnamese recovery summary + reason/next action; AOS-20 chỉ projection |
| Architecture | Copy mọi authority vào Context Memory tạo nguồn sự thật cạnh tranh | Blocker | Reference envelope + type-specific canonical authority |
| Architecture | Một schema chung cho mọi record phá semantic riêng của Genesis/task/handoff | Blocker | Shared envelope nhỏ, payload/schema registry theo type |
| Architecture | Unknown field bị drop khi migrate vẫn có thể báo thành công | Blocker | Lossless canonicalization hoặc fail closed; before/after semantic receipt |
| Scale | Reference graph và archive tăng không giới hạn | Material risk | JIT index, budgets, retention class và load suite; không boot full graph |
| Operations | Active task stale sau checkpoint không có rebase lifecycle | Material risk | W4 continuation/rebase plan có exact diff và stale guards |
| Operations | Handoff bị mất nhưng tier store vẫn hợp lệ | Blocker | Critical completeness/index và dangling-reference doctor |
| Cost | Matrix nhiều generation × OS × consumer tăng test time | Material risk | Bounded fixture generations; full matrix ở release gate |
| Compliance | Export có thể mang secret, raw prompt hoặc machine path | Blocker | Redaction/secret/path gate; portable manifest; raw conversation hard false |
| Compliance | Archive retention có thể xóa bằng chứng cần giữ | Blocker | No-delete critical class; explicit reviewed retention action |
| Black swan | Partial migration mất mission nhưng checksum mới vẫn hợp lệ | Blocker | Semantic completeness checksum, source receipt và fault injection |
| Black swan | Restore bundle đúng hash nhưng sai project | Blocker | Binding/fingerprint/project ID và remote evidence fail closed |
| Black swan | Hai agent migrate cùng graph | Material risk | Domain lock, HEAD/source hash và stale-plan rejection; orchestration vẫn AOS-17 |

## Alternative

| Alternative | Phán quyết | Lý do |
| --- | --- | --- |
| Chỉ mở rộng `context-record` để chứa mọi payload | Rejected | Trộn authority và làm schema thành monolith |
| Copy roadmap/Genesis/handoff vào memory store | Rejected | Tạo duplicate authority và drift |
| Event-source toàn bộ operation | Rejected | Complexity, privacy và replay risk vượt nhu cầu continuity |
| Chỉ dựa Git history | Rejected | Git không tự định nghĩa critical set, authority hoặc semantic completeness |
| Reference envelope + type registry + critical set | Accepted with gates | Giữ authority hiện tại, cho phép graph validation và migration hữu hạn |

## Requirement khóa cho W2

W2 phải thiết kế tối thiểu:

1. critical-set declaration project-bound, versioned và có recovery profile;
2. stable record type registry cùng owner/schema/lifecycle/load policy;
3. durable reference envelope có project, type, ID, revision, authority ref,
   content ref/hash, dependency, supersession, criticality và retention class;
4. completeness/graph semantics cho missing, dangling, cycle, conflict và
   wrong-project;
5. compatibility matrix cho v1 hiện tại, forward unknown field và unsupported
   generation;
6. migration receipt chứng minh semantic preservation và rollback;
7. boot projection budget không load full graph;
8. hard privacy boundary giữ raw conversation và chain-of-thought ngoài record.

W2 chưa được phép sửa runtime trước khi các requirement này có schema proposal,
alternative và adversarial acceptance matrix.
