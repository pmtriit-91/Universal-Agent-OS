# Trạng thái source Universal Agent OS

Cập nhật: 2026-08-05

Tài liệu này chỉ giữ trạng thái hiện tại đã verify và next action. Roadmap sở hữu
phase order/purpose/exit gate; phase charter sở hữu boundary/workstream/dependency;
W6 plan sở hữu parent registry; Context Memory sở hữu active task và handoff.

## Trạng thái hiện tại đã verify

- Repository này là canonical, project-agnostic Universal Agent OS source workspace,
  bind với project ID `universal-agent-os`.
- Verified release baseline gần nhất là **AOS-14 — Project Genesis và
  Constitution**: implementation `78175aa88103cbd8bc29ee1e6360562cb0be9da7`,
  content `15858b59c7b9715224aa89e177ac6c3efb93cc9d`, manifest
  `5d9389fe118609bb87b75991ba5cdef758846962`, release ID
  `aos14-v9.1.0-canonical`.
- Actual Genesis của canonical workspace vẫn state-aware `missing`; không có
  product truth hoặc success criterion nào được tự xác nhận từ quyền tiếp tục.
- **AOS-15 W1–W5 VERIFIED; W6 ACTIVE.** W5 Continuity seal ở `e9c386b`;
  catalog topology `complete`, `6/6` required reference available và rollback
  đã verify.
- W6 SP0 control plane và SP1 safety contracts đã handoff. Windows-path collision,
  dependency-order restore và stale-lock recovery đã pass; multi-generation,
  partial-loss và clean-clone vẫn thuộc dependency chain SP2.
- P2a2a generation-2 contract đã handoff. P2a2b chưa được claim lại và đang
  **FROZEN** đến khi BR remediation lane hoàn tất.
- BR0–BR4 đã handoff. Trong BR5, owner inventory BR5a, restore target-analysis
  RS1, RS2 inventory và cả hai child RS2a-I/RS2a-D đã đóng bền vững. CM0 được
  disposition `SATISFIED_BY_PREDECESSOR` qua BR5a; không phải child còn thiếu.
- Checkpoint RS2a-D tại `2e6d54e` giữ Context Memory `FRESH`, lifecycle/Adapter
  `BOUND`, Core `307/307`, documentation/phase-review `6/6` và portable paths
  `12/12`. RS2b0 chưa được claim.

## Next action bắt buộc

1. Nếu Context Memory còn task `aos15-w6-br5-gr0-authority-reconciliation` active,
   chỉ đồng bộ current status, W6 registry và BR plan rồi Final Review, content
   commit, terminal handoff và refresh; không chạm source/test hoặc `_tools`.
2. Nếu NAV0 còn active, chỉ hoàn tất inventory/disposition tại
   [W6 tools topology inventory](../evolution/aos-15/analysis/w6-tools-topology-inventory.md),
   Final Review và terminal handoff; không move/rename `_tools`.
3. Sau NAV0 handoff, exact next là NAV1a direct-name/cardinality primitive. RS2b0
   giữ contract năm path/`380` dòng nhưng vẫn unclaimed đến NAV1a/NAV1b handoff;
   module và focused shard mới phải nested trong domain restore.
4. BR5 graph gốc không đổi. P2a2b chỉ được inventory/claim lại sau cả BR5 handoff
   và NAV-X topology integration handoff.

Khi resume P2a2b phải khóa exact `MIGRATION_REQUIRED`, content-hash matching,
recursive forbidden-payload scan và byte budget. Scope không được lấn sang
transaction, export, restore, retention/archive, canonical catalog hoặc deferred W6
shard. Vượt `7` non-generated path, `380` dòng source/test churn hoặc `10`
focused case phải `STOP_AND_SPLIT`.

## Authority và điều hướng

- [Roadmap](../roadmap.md): phase order, purpose, dependency và exit gate.
- [AOS-15 phase charter](../evolution/aos-15/phase-charter.md): boundary,
  workstream, dependency, risk và non-goal.
- [W6 parent registry/current boot card](../evolution/aos-15/analysis/w6-opening-and-decomposition-plan.md):
  node graph, handed-off/current/blocked state và acceptance.
- [W6 BR plan](../evolution/aos-15/analysis/w6-bloat-containment-plan.md): bloat
  remediation lane, capacity, decomposition và resume contract.
- [Cumulative review](../evolution/aos-15/analysis/cumulative-roadmap-code-review.md):
  review authority của phase.
- [Durable Work Governance Contract](../work-governance-contract.md): authority cho
  plan, challenge, decision, task, verification, review và handoff.
- `.agents/project/context/active-tasks.json`, task-ledger và handoff receipt:
  runtime authority cho task state; current Git/evidence override projection stale.

Projection 831 dòng trước compaction vẫn reachable tại commit
`556537b117b05605ecfc390763c1cd2050faf1b4`, Git blob
`87e9277c677310b5a2aadb1acf5f1d5ec49cc332`, SHA-256
`7924db56c339f89c007d2d2c1f67276469bada2f23ceb79026dbcb28c6d26b5a`.
Không tạo archive Markdown song song và không rewrite receipt/evidence lịch sử.

## Ranh giới vận hành

- Mọi executable child dùng watchdog tối đa `120s`, heartbeat hữu hạn,
  process-tree kill, zero automatic retry và bounded redacted diagnostic.
- GitHub Actions CI dùng `workflow_dispatch` thủ công theo quyết định của owner.
  Agent không tự kích hoạt hosted run và không biến local simulation thành hosted
  Windows/macOS/Linux claim.
- AOS-16 bị chặn đến Cumulative Phase Review Gate hợp lệ và AOS-15 release/handoff
  hoàn chỉnh.
- NotebookLM là cold research/advisory surface, không phải boot, project, runtime
  hoặc completion authority. Nợ `AOS-NLM-DEBT-001` vẫn deferred đến cửa sổ AOS-19
  và field proof AOS-21.
- Application project source, runtime receipt và project-local candidate nằm ngoài
  universal release payload.
- Private beta đã admission. Public publication vẫn tắt; blocker tự động hiện tại là
  `PROJECT_LICENSE_MISSING` cùng mọi public-boundary security/owner approval liên
  quan.

## Stop conditions

Dừng và bàn giao thay vì tiếp tục nếu base drift, scope overlap, present-state claim
chưa được verify, next action bị mất, authority mâu thuẫn, historical blob không còn
reachable, capacity vượt trần hoặc watchdog không kill được descendant. Full quyền
của owner cho phép thực thi trong scope, không cho phép bỏ các stop condition này.
