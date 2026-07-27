# AOS15-W4 — Thiết kế migration và recovery transaction

Trạng thái: **IMPLEMENTED — Final Review `PASS_AFTER_REMEDIATION`, chờ checkpoint**

Task authority: `aos15-w4-continuity-transactions`
Base: `4870f74619aa9a0db016957a29e730ae96621367`

## Mục tiêu và ranh giới

W4 biến continuity từ bề mặt chẩn đoán chỉ-đọc của W3 thành transaction có thể
review, rollback và phục hồi. Các operation trong scope:

- materialize catalog v1 từ Project Binding và source canonical hiện có;
- refresh exact registry/profile/source reference mà không sửa source;
- migrate generation cũ đã đăng ký sang generation hiện hành;
- tạo backup byte-for-byte trước mutation;
- rollback một transaction từ backup đã bind;
- repair bằng refresh an toàn hoặc restore backup rõ ràng;
- continuation/rebase active task qua Context Memory transaction công khai.

Không thuộc W4:

- retention, summarize/archive, offline export/restore của W5;
- clean-clone và multi-generation release gate của W6;
- task scheduling, lease hoặc multi-agent orchestration của AOS-17;
- tạo hay xác nhận Genesis thay chủ sở hữu;
- tự commit, push hoặc poll hosted CI.

## Constitution First

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Owner/maintainer và agent mới cần tiếp tục dự án qua checkpoint, schema generation và lỗi ghi một phần |
| Mission outcome | Critical context có thể đổi generation hoặc phục hồi mà không cần chat cũ và không tạo authority cạnh tranh |
| Observable success | Plan stale bị reject; partial write rollback byte-for-byte; migration không mất critical set/provenance; active task có continuation transaction công khai |
| Mission drift | Writer biến thành scheduler, archive engine, export pipeline hoặc mutable memory database |
| Harm nếu bỏ | W3 chỉ báo lỗi; task handoff vẫn phải patch ledger thủ công; catalog corrupt/stale không có đường phục hồi có chứng cứ |
| Capability hiện có | Context Memory đã có plan/apply/lock/rollback pattern; Continuity Doctor đã có schema, provider và graph validation; chưa có continuity writer hoặc task continuation |

Kết luận: **PROCEED**. Reuse transaction pattern hiện có, giữ canonical authority ở
source gốc và không kéo W5/AOS-17 vào W4.

## Kiến trúc được chọn

```text
Continuity Doctor (read-only authority derivation)
    ↑ post-apply verification
Continuity Transaction Service
    ├── plan-initialize
    ├── plan-refresh
    ├── plan-migrate
    ├── plan-repair
    ├── plan-rollback
    └── apply --confirm

Context Memory Service
    └── plan-continue-task -> existing apply --confirm
```

CLI và MCP chỉ là adapter; chúng không reimplement transaction logic. MCP write
operation bắt buộc explicit `confirm=true`. Runtime plan/lock/receipt thực thi nằm
trong `_runtime/**`; backup, applied transaction receipt, catalog và projection thực
tế là application-owned dưới `project/context/**`.

## Layout application-owned

```text
.agents/project/context/
├── continuity.json
├── continuity-projection.json
├── continuity-backups/
│   └── <backup-id>/
│       ├── index.json
│       ├── catalog.bin
│       └── projection.bin          # chỉ có nếu projection trước đó tồn tại
└── continuity-transactions/
    └── <transaction-id>.json
```

Backup giữ exact bytes; `.bin` không được parse hoặc normalize khi rollback. Index
bind project, Git HEAD, path, presence, byte length và SHA-256. Writer không backup
hay thay đổi canonical source mà catalog tham chiếu.

## Transaction invariant

Mỗi plan bind:

1. exact Git `HEAD`;
2. project ID và binding hash;
3. Core manifest, record registry, recovery profile và migration registry hash;
4. before hash của mọi target;
5. source inventory hash;
6. operation, expiry và exact diff;
7. `commit_created=false`, `push_performed=false`.

Apply phải:

1. yêu cầu explicit confirmation và pending plan chưa hết hạn;
2. giữ exclusive lock;
3. reject khi HEAD, binding, Core contract, target hoặc source inventory drift;
4. tạo và verify backup trước mutation;
5. ghi atomic từng target;
6. chạy Continuity Doctor trên result;
7. rollback exact bytes nếu write, doctor, projection hoặc receipt fail;
8. ghi durable receipt chỉ sau verification;
9. không xóa source, không xác nhận owner truth và không lưu raw conversation.

## Migration generation

Core migration registry đăng ký migration hữu hạn. W4 hỗ trợ
`continuity-catalog-draft-v0-to-v1` cho draft generation trước catalog v1:

- source phải có exact v0 field set đã đăng ký;
- `references` và toàn bộ source provenance được giữ nguyên;
- target thêm `catalog_revision=1`;
- unknown top-level field làm plan fail với
  `CONTINUITY_MIGRATION_UNKNOWN_FIELDS_UNSUPPORTED`;
- critical-set identity trước/sau phải bằng nhau;
- target phải qua Doctor trước khi plan được chấp nhận.

Unknown future generation không được downgrade. JSON parse thành công không phải bằng
chứng semantic preservation.

## Repair boundary

- `UNCONFIGURED`: dùng `plan-initialize`.
- v1 hợp lệ nhưng registry/profile/source metadata stale: `plan-repair` tạo exact
  refresh diff.
- corrupt, partial hoặc unsupported catalog: chỉ repair từ explicit valid backup cùng
  project; không tự suy diễn lại custom/application reference.
- wrong-project hoặc symlink/path contamination: fail closed; không overwrite.
- rollback chỉ restore backup của applied transaction có receipt/hash hợp lệ.

## Continuation/rebase active task

`plan-continue-task` thuộc Context Memory vì task ledger là authority của Context
Memory, không thuộc Continuity Catalog. Transaction:

- yêu cầu task còn `active`/`blocked` và owner khớp;
- base cũ phải là ancestor của current HEAD;
- cập nhật `base_commit` tới exact current HEAD và `updated_at`;
- có thể append bounded committed evidence;
- tái sinh manifest và Project Memory projection bằng engine hiện hữu;
- không đổi scope, owner hay status.

Continuation không commit. Agent dùng nó ngay trước handoff/recovery plan; handoff
vẫn phải kiểm exact current HEAD.

## Architecture Challenge

| Vector | Finding | Mức | Resolution |
| --- | --- | --- | --- |
| Product | Writer có thể phình thành universal state database | Blocker resolved | Chỉ catalog/reference metadata và transaction receipt; payload ở source canonical |
| UX | Nhiều operation dễ gây nhầm initialize/repair/rollback | Material | State-to-next-action reason code; operation explicit, exact diff và confirmation |
| Architecture | Continuity writer có thể tranh quyền task ledger | Blocker resolved | Task continuation nằm trong Context Memory engine |
| Architecture | Migration có thể drop unknown/provenance | Blocker | Exact known-generation field set, critical-set equality, backup và fail closed |
| Scale | Catalog/backup có thể tăng không giới hạn | Material | Catalog/projection budget W3; W4 không implement retention, W5 sở hữu pruning policy |
| Operations | Partial write/crash để lại mixed state | Blocker | Backup trước write, atomic replace, lock và rollback verification |
| Operations | Plan apply sau HEAD/source drift | Blocker | Bind HEAD, source inventory và target before hash |
| Cost | Backup mỗi mutation tăng storage | Follow-up W5 | Không xóa trong W4; W5 định nghĩa retention an toàn |
| Compliance | Backup có thể giữ identifier nhạy cảm | Material | Application-owned, no raw conversation/secret payload, bounded paths và receipt redaction |
| Black swan | Backup đúng hash nhưng sai project | Blocker | Project/binding hash gate trước restore/rollback |
| Black swan | Unsupported future generation bị downgrade | Blocker | Preserve bytes và trả `CONTINUITY_GENERATION_UNSUPPORTED` |
| Portability | Lock/atomic replace/path khác nhau giữa OS | Material | Dependency-free file lock, same-directory atomic replace, portable relative path fixture |

Không còn blocker trước implementation. Material risk được giữ trong acceptance gate
và W5 follow-up, không mở rộng W4.

## Acceptance gate W4

- C20: unknown field/provenance không bị drop; migration fail trước write.
- C21: injected partial migration rollback catalog/projection byte-for-byte.
- C22: stale HEAD/source/target plan bị reject.
- Initialize tạo catalog application-owned nhưng không tạo Genesis truth.
- Refresh/repair không sửa canonical source.
- Rollback reject wrong project/tampered backup và restore exact bytes khi hợp lệ.
- Task continuation loại bỏ nhu cầu patch `base_commit` thủ công.
- Focused fixtures tách executable/non-executable; C23 export/restore thuộc W5 và C26
  clean clone thuộc W6 không được khai pass ở W4.
- Final Review Gate phải trả `PASS` hoặc `PASS_AFTER_REMEDIATION` trước checkpoint.
