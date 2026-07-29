# AOS15-W5 — Thiết kế retention và portability

Trạng thái: **RESCUE_ACTIVE — acceptance contract giữ nguyên; implementation snapshot
đang freeze chờ salvage gate**

Original task authority: `aos15-w5-retention-portability` (`cancelled`, source được
giữ để inventory).

Rescue authority:
[`w5-rescue-plan.md`](w5-rescue-plan.md) và
[`../decisions/w5-rescue-strategy.md`](../decisions/w5-rescue-strategy.md).

Base commit: `13fe73d2105e3553f236629a4a39b5099cc891bb`.

## Mục tiêu và ranh giới

W5 bổ sung lifecycle hữu hạn cho dữ liệu continuity sau khi W4 đã có transaction,
backup và rollback:

- retention policy theo class, dependency hold và recovery hold;
- summarize/archive giữ nguyên provenance và original;
- offline export thành bundle thư mục deterministic, tự kiểm chứng trong path
  contract W5 và bind exact Git provenance;
- restore theo plan/apply, backup-before-write, atomic replace, rollback và receipt.

W5 không xây generic repository backup, không nén opaque, không sao chép NotebookLM
corpus, không tạo authority song song và không tự động xóa mission, Genesis, roadmap,
decision, active task, handoff hoặc verification evidence. Clean-clone,
multi-generation và partial-loss release proof vẫn thuộc W6.

Ranh giới implementation generation 1:

- retention chỉ inspect và archive theo exact selection explicit; mọi candidate đều
  có `prune_eligible=false`;
- policy có vocabulary `age|count`, nhưng W5 chưa có threshold, planner hoặc executor
  cho hai mode này và không có prune executor;
- privacy gate chỉ chứng minh không phát hiện chữ ký secret/prompt/reasoning được
  contract hỗ trợ; nó không tuyên bố phát hiện mọi secret hoặc nội dung che giấu;
- export receipt là provenance `external-unverified`, không thay external storage
  durability; receipt giữ inline manifest snapshot có bound để exact Git closure còn
  kiểm chứng được, còn archive receipt mới là `durable-verified`;
- restore thành công ghi `rollback_ready`; `rollback_verified` chỉ xuất hiện khi
  failure path thật sự phục hồi exact byte.

## Constitution First

| Câu hỏi | Kết luận |
| --- | --- |
| Primary user | Owner/maintainer cần chuyển project qua agent, máy hoặc khoảng nghỉ dài mà không kể lại lịch sử |
| Mission outcome | Critical truth và work state được đóng gói, kiểm chứng và phục hồi đúng project mà không cần raw conversation |
| Success quan sát được | Bundle bind exact manifest/hash/path/project; restore sai hoặc partial fail closed và rollback byte-for-byte; retention không xóa critical authority |
| Existing capability | W4 chỉ backup catalog/projection để rollback tại chỗ; Context Memory compaction chỉ archive cold research/history |
| Removal harm | Không có portable recovery contract và operational backup tiếp tục tăng mà không có policy/hold |
| Mission drift | Xảy ra nếu W5 thành generic backup engine, semantic summarizer, event journal hoặc bulk-export pipeline |

Kết luận: **PROCEED_WITH_GATES**. Actual Project Genesis của canonical workspace vẫn
`missing`; W5 chỉ giữ state-aware slot và không suy diễn hoặc xác nhận product truth.

## Kiến trúc được chọn

```text
Canonical sources + Continuity catalog + provider closure
  -> retention/portability inspector (read-only)
  -> reviewed plan bound to HEAD, Binding, contracts and exact source inventory
  -> explicit apply
       -> deterministic archive/export staging
       -> verify manifest and every byte
       -> atomic publish or target backup + atomic restore
       -> post-apply Context Memory/Continuity doctors
       -> durable receipt
  -> rollback and false-receipt cleanup on every partial failure
```

Một release-owned portability service là canonical implementation. CLI là write
adapter duy nhất của W5. MCP W5 chỉ được bổ sung inspect/read surface sau khi
read-only trust-boundary hiện hành được reconcile; W5 không âm thầm mở thêm external
mutation qua MCP.

### Retention policy

Release-owned policy định nghĩa hành vi tối thiểu:

| Class | Hành vi |
| --- | --- |
| `critical-active` | Không archive/prune; source và reference phải tiếp tục active |
| `critical-history` | Chỉ archive explicit khi successor/provenance hợp lệ; original vẫn phục hồi được |
| `evidence` | Archive explicit; dependency/handoff/completion hold ngăn prune |
| `operational` | W5 chỉ xét archive explicit; `age|count` và prune là vocabulary chưa có executor |
| `advisory` | Có thể archive explicit; không được nâng thành authority |

Required hoặc state-aware reference đang active không bao giờ là retention candidate.
Retention planner phải xuất exact candidate, hold reason, before/after hash và không
được suy diễn eligibility từ filename. W5 không di chuyển backup W4 đang được receipt
pin nếu việc di chuyển làm receipt cũ mất khả năng validate; trường hợp đó phải trả
`RETENTION_RECOVERY_HOLD` thay vì ưu tiên tiết kiệm dung lượng.

Policy generation 1 khóa safety budget ở 2.048 entry, 8 MiB mỗi file, 64 MiB tổng
payload và 1 MiB manifest. Đây là read/transport bound chống payload bất thường,
không phải TTL hay quota nghiệp vụ. W5 không tự đặt age/count threshold phổ quát;
mode `age` hoặc `count` chỉ được dùng khi một generation sau bind threshold đã được
review rõ. Runtime W5 chỉ tính candidate cho mode `explicit`, không lập hoặc apply
prune plan.

### Summarize/archive

Context Memory compaction tiếp tục là semantic owner duy nhất cho cold
`research|historical`: summary có `supersedes`, originals chuyển `archived`, không
record nào bị xóa. W5 trước hết harden plan/apply boundary của engine này.

Continuity archive summary chỉ là projection deterministic gồm ID, class, count,
byte length, hash, predecessor/successor và hold. Nó không tóm tắt nội dung source,
không thay source authority và không chứa prompt hoặc reasoning.

Archive dùng thư mục deterministic với strict manifest. `storage_path` được derive từ
archive ID và entry ID; manifest, storage path hoặc hash bị rehash cục bộ vẫn phải bị
validator tái derive và reject.

### Offline export

Export bundle là directory, không phải zip/tar opaque. Manifest bind:

- bundle ID/version, project ID, Binding hash và Adapter fingerprint;
- exact Git `HEAD`, Core manifest, registry/profile/catalog generation và hash;
- từng entry: canonical path, bundle storage path, owner, restore mode, presence,
  byte length, SHA-256, privacy và retention class;
- aggregate inventory hash, bounds, `raw_conversation_stored=false`,
  `source_deleted=false`, `commit_created=false`, `push_performed=false`.

Source set là provider-driven transitive closure được dựng lại từ exact Git commit
reachable, không chỉ direct catalog paths và không tin closure tự khai trong bundle.
Direct source dùng literal path lookup; handoff/recovery directory dùng scoped-prefix
Git enumeration với hard output/entry bound, không capture toàn repository tree.
Filesystem traversal cũng đếm mọi visited file, directory và ignored entry thay vì
chỉ đếm payload hợp lệ.
Context Memory closure gồm manifest-declared hot/warm/cold stores, task ledger,
handoff directory references cần thiết và Project Memory projection. Core-owned
entry được export để verify compatibility nhưng có `restore_mode=verify-only`;
restore không overwrite release-owned Core.

Export bị chặn khi Context Memory không `FRESH`, Continuity topology không
`complete`, future generation unsupported, required transitive source thiếu, source
là symlink/path không portable, bundle vượt budget hoặc privacy scanner phát hiện
secret/forbidden structured payload. `sensitive-reference` không được xuất plaintext.
Destination parent phải tồn tại và là directory không symlink từ lúc plan đến ngay
trước atomic publish. Receipt export chỉ lưu logical
`external-directory/<bundle-id>` với `artifact_state=external-unverified`; validator
giữ thêm bounded inline manifest để tái kiểm chứng exact Git closure nhưng không dùng
receipt này để tuyên bố external artifact còn durable. Failure sau publish chỉ được
gọi rolled back khi false receipt và artifact đều đã được xác minh là không còn;
cleanup một phần trả `PORTABILITY_APPLY_ROLLBACK_INCOMPLETE` cùng trạng thái từng
thành phần.

Các flag `secret_stored=false`, `prompt_stored=false` và
`chain_of_thought_stored=false` là exporter attestation sau scanner chữ ký/structured
field được hỗ trợ. Chúng không phải chứng minh mật mã rằng arbitrary plaintext,
steganography hoặc secret format chưa biết không tồn tại.

### Restore

Inspect bundle là read-only và validate strict field set, derived bundle ID, aggregate
hash, exact file inventory, portable forward-slash path, no absolute/drive/UNC/
traversal/symlink escape và không có extra payload.

Restore yêu cầu target đã có verified Binding cùng project ID/hash. Wrong project,
Binding/fingerprint mismatch hoặc verify-only Core mismatch trả contamination/
compatibility reason code trước write. Plan bind exact target `HEAD`, before/after
bytes và bundle hash.

Apply dùng shared portability lock, backup mọi target mutable, stage và atomic replace
theo thứ tự canonical path deterministic. Context Memory và Continuity doctors phải
pass sau restore. Dependency-topology ordering là gate W6, không được khai là đã có
trong W5.
Injected failure ở bất kỳ write hoặc sau receipt phải rollback byte-for-byte, xóa
false receipt và ghi failed plan; recovery không đầy đủ dùng reason code riêng.
Backup nằm trong application-owned
`.agents/project/context/continuity-restore-backups/**`, giữ lại sau success và phải
được receipt validator mở lại exact index/payload/file set qua backup root không
symlink. Validator còn bind project ID và sáu contract hash của receipt vào exact blob
tại reachable `base_commit`, thay vì chỉ tin receipt/index tự rehash. Receipt success
dùng `rollback_ready=true`; failure result chỉ dùng `rollback_verified=true` sau khi
exact byte và false-receipt cleanup đều được xác minh.

## Architecture Challenge

| Vector | Finding | Mức | Resolution/gate |
| --- | --- | --- | --- |
| Product | Portability phình thành generic backup engine | Blocker resolved | Chỉ exact critical/provider closure và application restore contract |
| UX | Retention/archive/export/restore dễ bị dùng nhầm | Material | Operation explicit, inspect/plan trước apply, exact diff và next-action reason |
| Architecture | Summary trở thành authority cạnh tranh | Blocker resolved | Summary là projection; original + provenance/supersession luôn được giữ |
| Architecture | Direct catalog path bỏ sót Context Memory transitive source | Blocker | Provider-driven closure; missing dependency block export |
| Architecture | Context Memory plan bị sửa rồi rehash có thể vượt intent | Blocker | Strict plan schema, derived ID/operation/path/metadata, canonical semantic transition, manifest re-derivation và projection doctor/repair trước compaction |
| Scale | Archive/backup graph tăng không giới hạn | Material | Budget, JIT index, deterministic candidate và recovery hold |
| Operations | Partial restore để lại mixed state hoặc false receipt | Blocker | Backup, stage, atomic write, post-doctor, rollback và receipt cleanup |
| Operations | Hai domain lock gây race | Blocker | Shared portability lock và fixed lock ordering khi chạm Context/Continuity |
| Cost | Giữ original làm giảm hiệu quả dung lượng | Material | Safety thắng; W5 không prune, generation sau chỉ được mở prune khi archive/receipt vẫn validate |
| Compliance | Bundle lộ secret hoặc raw reasoning theo signature đã khai báo | Blocker | Exact source closure, privacy class, bounded structured/signature scan, plaintext-sensitive reject; không claim detector tổng quát |
| Black swan | Bundle đúng self-hash nhưng sai project/path/storage redirect | Blocker | Re-derive ID/path/inventory; Binding/fingerprint và per-file hash gate |
| Portability | CRLF/binary/path khác nhau giữa OS | Material | Byte-preserving IO, forward-slash manifest, Windows/UNC/drive rejection fixtures |

Không còn blocker đối với **thiết kế**. Mỗi blocker implementation ở bảng trên là
acceptance gate bắt buộc; chưa có runtime claim chỉ từ tài liệu này.

## Acceptance gate W5

1. Context Memory reject plan compaction bị sửa operation/path/payload rồi rehash;
   creator reject duplicate/collision, validator chứng minh exact no-delete
   transition và canonical manifest; projection không thuộc compact delta, doctor
   phát hiện drift và refresh chỉ sửa bằng plan `repair-projection` một file.
2. Retention matrix chứng minh `critical-active`, required/state-aware active,
   dependency/evidence/recovery hold không thể bị archive hoặc prune.
3. Archive manifest và summary strict, deterministic, bounded; original critical
   source không bị xóa; receipt `durable-verified` phải mở lại đúng canonical
   artifact, exact file set, payload và Git provenance.
4. Export deterministic và byte-preserving cho JSON, Markdown, CRLF và binary; mọi
   path pass W5 relative-path contract, exact Git provider closure đầy đủ và privacy
   gate pass; receipt external chỉ là `external-unverified`. Windows reserved name,
   case-fold và Unicode-normalization collision không được tính pass ở đây.
5. C23 executable: bundle đúng hash nhưng sai project/Binding bị reject trước write.
6. Tampered manifest/file, extra entry, storage redirect, traversal, absolute,
   Windows drive/UNC, symlink, supported secret signature và forbidden structured
   payload đều fail closed; Git/tree/directory traversal phải bị bound kể cả empty
   directory và non-JSON entry.
7. Restore stale plan, target drift, Core mismatch và unsupported generation bị
   reject; receipt success mở lại durable backup dưới application scope bằng
   `rollback_ready`, khóa backup-root symlink và bind contract về exact Git;
   injected partial apply/post-receipt/publish cleanup failure rollback byte-for-byte
   hoặc trả reason code incomplete riêng, không overclaim cleanup.
8. CLI dùng canonical service; W5 không mở thêm MCP mutation khi trust contract chưa
   được reconcile.
9. Focused suite báo executable/non-executable rõ; W6 clean-clone,
   multi-generation và partial-loss không được khai pass sớm.
10. Final Review Gate trả `PASS` hoặc `PASS_AFTER_REMEDIATION` trước checkpoint.

## Gate chuyển tiếp W6

Các mục dưới đây không bị coi là W5 đã hoàn tất và phải do task
`aos15-w6-release-proof` sở hữu trước release:

1. portable-path contract chặn Windows reserved name/invalid character, trailing
   dot-space, case-fold collision và Unicode-normalization collision;
2. restore dùng dependency/topology order thay vì canonical lexical order;
3. lock có stale-owner detection/recovery an toàn sau crash;
4. clean-clone, multi-generation và partial-loss recovery chạy trên release package
   thực, không chỉ fixture cùng working tree.

W6 chỉ được claim khi owner và acceptance gate này được ghi vào task authority; W5
không được nâng các mục trên thành claim đã pass.
