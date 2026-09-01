# AOS17-R2.5 — Mutation boundary subplan

Parent: [R2.5 closeout plan](aos17-r2-5-canonical-target-closeout-plan.md).

Dependency: S0 durable handoff. Nodes execute `C1 → T1 → S1 → B1`.

## C1 — exact mutation-target contract

Outcome: một shared deterministic helper phân biệt canonical singular, canonical
direct plural, noncanonical state-shaped target và generic non-state target.

Planned enforcement authority: `contracts.py`; tolerant `state_record_kind()` giữ
semantic hiện hành. Contract tests phủ 8 positive canonical forms, ID/stem equality,
nested/deep/shadow/singular-under-plural negatives và generic nested compatibility.

Forecast: `contracts.py`, một focused contract driver, topology registration và
generated manifest; tối đa `360` source/test line, `16` case, `4` declared path.

## T1 — transaction plan/apply enforcement

Outcome: generic transaction `plan`, `_validate` và apply-time revalidation dùng
shared exact helper cho state-shaped targets trước runtime directory, journal, lock,
target hoặc certificate write. Manually constructed otherwise-valid plan phải reject
zero-write. Generic non-state nested JSON contract không đổi.

Internal `_prepare_certificate` và `_commit_record` dùng same invariant như defense
in depth. Forecast: `transactions.py`, focused transaction driver, topology và
generated manifest; tối đa `420` source/test line, `18` case, `4` declared path.

## S1 — service, recovery và certificate alignment

Outcome: public service reject sớm cùng reason code; certificate validation không thể
accept target/kind/record-ID binding noncanonical; pre-fix recovery preserve bytes và
trả explicit bounded conflict, không finalize/create certificate/elect currentness.

Planned call sites: service authority/plan/apply/internal apply/recovery admission,
certificate build/validate/retirement validation và recovery semantic validator.
Nếu direct internal path không gọi helper, task phải chứng minh target construction
closed và thêm focused invariant test.

Forecast: `contracts.py`, `service.py`, `recovery.py`, một focused service/recovery
driver, topology và generated manifest; tối đa `480` source/test line, `20` case,
`6` declared path. Nếu forecast không đủ, `STOP_AND_SPLIT` trước production mutation.

## B1 — exact-256 unexpected-child conflict

Outcome: detector không còn collapse unexpected direct child thành bootstrap-not-
required. Structured result phân biệt singular present, below capacity, exact/over
capacity without singular và noncanonical direct-child conflict.

Required behavior: clean 255 not required; clean 256 bootstrap required; historical
257+ route vẫn valid; unexpected child trả `GRAPH_NONCANONICAL_STATE_CONFLICT`,
preserve bytes và không tạo `graph.json`; không recursive traversal.

Forecast: `graph_repair.py`, focused detector driver, topology và generated manifest;
tối đa `360` source/test line, `16` case, `4` declared path.

Mỗi node chạy TDD RED, hard timeout `120s`, heartbeat ≤`15s`, process-tree kill,
attempt một, automatic retry `0`, Final Review và durable handoff độc lập.
