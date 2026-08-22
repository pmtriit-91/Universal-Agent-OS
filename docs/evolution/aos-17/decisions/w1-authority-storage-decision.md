# AOS-17 Decision — Authority và storage boundary

Trạng thái: **ACCEPTED FOR W1 IMPLEMENTATION**

Ngày: 2026-08-22

Decision ID: `AOS17-W1-D1`

## Context

AOS-17 cần durable graph/lease/attempt/validation state nhưng Context Memory đã là
canonical task ledger, governed reasoning đã sở hữu reasoning receipt, còn
continuity có catalog transaction riêng. Một store mới nếu chứa lại task truth sẽ
tạo split-brain; nhét toàn bộ orchestration vào task ledger sẽ làm ledger chịu state
machine và write frequency không thuộc contract hiện tại.

## Decision

Chọn **separate application-owned orchestration state referencing the task ledger**.

- Context Memory task ledger/handoff là authority duy nhất cho task existence,
  exact scope, current owner/status và durable completion handoff.
- `.agents/project/orchestration/**` là canonical application state chỉ cho
  orchestration concern. Graph node bind task ID cùng ledger/source hash guard;
  lease/attempt/validation không tự trở thành task truth.
- Release-owned Core chứa versioned schema và host-neutral service. Actual project
  orchestration bytes không vào release manifest/package; update/package,
  domain rollback/recovery và clean-clone proof phải bảo toàn chúng. Continuity
  bundle export/restore chỉ được mở bằng integration task riêng nếu declared
  critical set yêu cầu, không được ngầm kéo vào transaction task.
- `.agents/_runtime/orchestration/**` chỉ giữ plan/lock/backup/journal tạm thời.
- Transaction implementation reuse `agent_os_transaction_lock.py`, safe-path và
  atomic-write conventions. Nó không subclass/reuse governed-reasoning immutable
  receipt transaction hoặc continuity catalog transaction vì guards, target set và
  recovery semantics khác nhau.
- Chưa trích generic transaction framework. Chỉ cân nhắc refactor sau khi ít nhất
  hai domain có cùng stable interface được tests chứng minh; refactor đó cần claim
  riêng, không nằm ngầm trong AOS-17.
- Không current host adapter. W5 chỉ ghi `NOT_ACTIVATED` nếu registry/runtime vẫn
  không có stable witnessed spawn/cancel contract; chat tool availability không là
  repository product evidence.

## Alternatives

### A — Mở rộng Context Memory ledger thành orchestration store

Rejected. Ưu điểm là một persistence surface, nhưng lease heartbeat/attempt churn,
dependency graph và validation lifecycle sẽ làm thay đổi authority, budget và
recovery contract của Context Memory. Đây cũng khiến task truth phụ thuộc scheduler
concern và tăng blast radius.

### B — Separate application state tham chiếu ledger

Selected. Tách ownership theo concern, giữ update/package preservation sẵn có cho
`project/**`, cho phép transaction/recovery riêng và phát hiện stale bằng hash guard.
Chi phí là phải chứng minh cross-store consistency; vì vậy service phải fail closed
và không được tự mutate ledger.

### C — Release-owned orchestration/task database

Rejected. Consumer task/lease/attempt là project data, không phải universal release
payload. Phương án này vi phạm project isolation, cross-project portability và
application-owned preservation invariant.

### D — Reuse trực tiếp một transaction engine hiện hữu

Rejected cho domain state machine. Governed reasoning chỉ tạo immutable receipt;
continuity engine bind catalog/critical-set/migration generation. Chỉ shared safety
primitives và verified conventions được reuse. Copy/paste không kiểm soát cũng bị
cấm bởi topology owner và focused shard.

## Enforced consequences

1. Schema graph không được chứa authoritative task title/status/owner history.
2. Authority module phải verify task exists/current, Context Memory `FRESH`, Genesis
   confirmed, binding match và snapshot hash trước mọi state transition.
3. Orchestration result là recommendation/disposition cho đến khi Context Memory
   transition riêng được apply.
4. Graph/lease/attempt writes dùng plan → explicit confirm → apply → verify → receipt
   và có rollback/recovery; stale HEAD/state/hash guard block.
5. Routing/CLI/MCP chỉ được thêm sau canonical service; adapter không gọi domain
   modules trực tiếp.
6. Direct `_tools` cardinality giữ `40`; package mới nằm trong
   `_tools/multi_agent_orchestration/` và phải có topology/index owner.
7. Validator relation luôn có correlation basis; unknown không map thành independent.

## Revisit triggers

- Context Memory cung cấp một versioned orchestration extension contract mà không
  làm thay đổi task authority;
- shared transaction interfaces giữa nhiều domain được source/tests chứng minh;
- một client registry version khai báo và fresh-session test chứng minh stable
  spawn/cancel/heartbeat protocol;
- non-Git hoặc hosted product scope được owner xác nhận trong future Genesis/roadmap
  authority.

Không trigger nào tự đổi decision hoặc mở feature/task.
