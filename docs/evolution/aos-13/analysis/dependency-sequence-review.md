# Review dependency AOS-14 → AOS-22

- Workstream: `AOS13-W6`
- Trạng thái: `REVIEWED`
- Authority về thứ tự phase: [`docs/roadmap.md`](../../../roadmap.md)
- Constitution boundary: [Target Constitution](target-constitution-proposal.md)
- Challenge record: [Target Constitution Challenge](target-constitution-challenge.md)

## 1. Kết luận ngắn

Thứ tự major phase hiện tại được giữ nguyên. Không có evidence để đảo phase hoặc
rewrite foundation. Dependency cốt lõi là:

```text
AOS-14 Genesis
    ↓
AOS-15 Critical continuity + durable work
    ↓
AOS-16 Governed decision intelligence
    ↓
AOS-17 Multi-agent orchestration
    ↓
AOS-18 Safe observation + learning
    ↓
AOS-19 Scale/resilience/portability
    ↓
AOS-20 Owner Control Center + personalization
    ↓
AOS-21 Real-world maturity proof
    ↓
AOS-22 Evidence-driven skill assembly
```

Đây là dependency của **authority và acceptance**, không có nghĩa mọi dòng code phải
chờ tuần tự tuyệt đối. Research/fixture preparation cho phase sau có thể làm read-only
hoặc trong scope phase hiện tại, nhưng không được claim capability phase sau active.

## 2. Review từng cạnh dependency

| Dependency | Vì sao bắt buộc | Failure nếu đảo thứ tự | Verdict |
| --- | --- | --- | --- |
| AOS-14 → AOS-15 | Memory cần biết fact nào là critical và mission nào đang confirmed | “100% recovery” không có mẫu số; memory có thể bảo toàn dữ liệu không quan trọng nhưng bỏ mất outcome | `KEEP` |
| AOS-15 → AOS-16 | Decision/plan/challenge cần durable record, authority và supersession | Agent có thể suy luận tốt trong phiên nhưng quyết định biến mất hoặc bị phiên sau hiểu sai | `KEEP` |
| AOS-16 → AOS-17 | Orchestrator cần goal hierarchy, confidence, stop/escalation và decision policy | Tự chia subagent nhưng không biết tối ưu mục tiêu nào hoặc khi nào dừng | `KEEP` |
| AOS-17 → AOS-18 | Learning cần task/outcome/validator event có cấu trúc | Telemetry không gắn được quyết định với outcome; dễ học từ proxy sai | `KEEP` |
| AOS-18 → AOS-19 | Load/fault work cần safe observability để chẩn đoán bottleneck và recovery | Có benchmark nhưng không biết failure thuộc routing, memory, task hay connector | `KEEP` |
| AOS-19 → AOS-20 | UI mutation/personalization cần domain semantics và concurrency đủ ổn định | UI trở thành authority riêng hoặc đóng cứng schema chưa ổn định | `KEEP`; read-only UX research có thể chuẩn bị sớm |
| AOS-20 → AOS-21 | Maturity proof cần owner hiểu và vận hành recovery/automation | Chỉ có engineering evidence, không có usability/cognitive-load evidence | `KEEP` |
| AOS-21 → AOS-22 | Skill assembly cần capability gap và usage outcome thực | Quay lại vendor bloat, popularity-driven integration và capability mồ côi | `KEEP` |

## 3. Deliverable và gate tối thiểu

### AOS-14 — Project Genesis và Constitution

- Core: schema, validator, lifecycle, template, projection và doctor reason code.
- Application: actual Genesis record cho fixture/consumer.
- Gate: `missing|draft|confirmed|stale|conflicting|contaminated` phân biệt được;
  project facts không lọt release.
- Không làm: decision engine, task graph hoặc UI redesign.

### AOS-15 — Context Continuity dài hạn

- Versioned critical-set completeness contract.
- Durable reference cho phase/plan/challenge/decision/task/verification/handoff.
- Schema migration, export/restore, repair, dangling-reference và partial-loss fixture.
- Task continuation/rebase lifecycle để checkpoint không làm active task stale giả.
- Không làm: agent tự phán quyết risk rộng hoặc fleet scheduling.

### AOS-16 — Suy luận tự chủ có quản trị

- Goal hierarchy, option set, evidence/confidence, challenge, decision receipt.
- Risk classifier, stop/retry/escalation và owner/agent authority split.
- Receipt lưu reviewable rationale, không lưu private chain-of-thought.
- Không làm: tự publish, tự đổi constitution hoặc spawn fleet mặc định.

### AOS-17 — Điều phối đa agent

- Durable task DAG, scope lease, dependency, base commit, budget và timeout.
- Agent/subagent selection theo capability; validator độc lập và evidence merge.
- Retry/cancel/crash recovery; overlap conflict trước mutation.
- Không làm: học policy từ raw agent transcript.

### AOS-18 — Tự đánh giá và học có kiểm soát

- Typed/redacted outcome event, retention và opt-in visibility.
- Failure taxonomy, repeated-error detection, routing/decision/task quality review.
- Improvement proposal + shadow eval; không silent self-modification.
- Khôi phục observability breadth R-01 bằng replacement an toàn, không phục hồi V8
  arbitrary writer.

### AOS-19 — Scale, resilience và portability

- Performance budget định lượng cho record/task/agent/repository size và latency.
- Load/fault/corruption/connector-outage/schema-generation suite.
- Multi-OS, offline Core và degraded unsupported-client behavior.
- Không đổi semantics chỉ để benchmark đẹp.

### AOS-20 — Control Center và cá nhân hóa

- Project Genesis/mission health, task/agent graph, decision explanation, memory và
  recovery trên shared domain service.
- Owner automation/risk/preference setting không vượt constitution/Core safety.
- Browser UX/accessibility/session/concurrency acceptance, không chỉ HTTP fixture.

### AOS-21 — Chứng minh độ trưởng thành thực tế

- Ít nhất ba project thực khác domain, clean-clone/long-horizon/multi-agent run.
- Owner usability, supported-client evidence và fault replay.
- Score theo evidence: tổng ≥ 9.2; critical dimension threshold theo roadmap.
- Nếu gate không pass, quay về phase owner của gap; không sửa score bằng narrative.

### AOS-22 — Skill Intelligence và Assembly

- Discovery/integration chỉ từ capability-gap và outcome evidence.
- Supply-chain gate hiện hành vẫn giữ; portfolio nhỏ, explainable và có usage review.
- Creative/UI R-02 chỉ được đánh giá bằng field corpus, không tự phục hồi theo legacy.

## 4. Dependency có thể chuẩn bị song song nhưng không claim sớm

| Chuẩn bị | Được phép khi nào | Boundary |
| --- | --- | --- |
| AOS-19 workload design | Từ AOS-15 | Chỉ fixture spec/budget; không claim scale PASS |
| AOS-20 UX research/wireframe | Từ AOS-14 | Không tạo authority hoặc write path song song |
| AOS-21 field-candidate inventory | Bất kỳ lúc nào | Không sửa consumer ngoài explicit scope; không self-score |
| AOS-22 candidate observation | Khi gap phát sinh | Research-only; không activation/assembly diện rộng |

## 5. Readiness gate chuyển AOS-13 → AOS-14

| Gate | Evidence | Trạng thái |
| --- | --- | --- |
| Legacy/current claim có uncertainty rõ | W2/W3 claim ledger | `PASS` |
| Preserved/improved/removed/regressed/deferred/rejected đã phân biệt | W4 comparison matrix | `PASS` |
| Mission drift đã phán quyết | W4: không mission reversal, có implementation imbalance | `PASS` |
| Independent synthesis đã reconcile | W5 report + source/artifact manifest | `PASS` |
| Target user, I/T/O/outcome, invariant và non-goal đã khóa | Target Constitution §1–§6 | `PASS` |
| Autonomy/approval/hard-safety boundary rõ | Target Constitution §5 + challenge §3 | `PASS` |
| Dependency và phase owner đã review | Tài liệu này | `PASS` |
| AOS-14 runtime đã hoàn thành | Chưa bắt đầu | `NOT_APPLICABLE` cho exit AOS-13 |

## 6. Quyết định W6

1. AOS-13 đủ điều kiện đóng sau verification và handoff.
2. AOS-14 là major phase kế tiếp; bắt đầu bằng investigation/design, không nhảy thẳng
   vào implementation.
3. Roadmap order AOS-14 → AOS-22 giữ nguyên.
4. Mọi ý tưởng mới phải map vào phase owner hoặc chứng minh blocker hiến định/safety/
   dependency trước khi ngắt phase.
5. Public publication, LiveTube runtime và broad skill assembly tiếp tục ngoài scope.
