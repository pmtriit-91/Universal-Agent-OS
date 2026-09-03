# AOS17-R2.6 — Implementation subplan

Parent: [R2.6 closeout plan](aos17-r2-6-canonical-identifier-closeout-plan.md).

Dependency: S0 durable handoff. Nodes execute `C1 → T1 → S1`.

## C1 — shared schema-derived identifier contract

Outcome: một shared kind-aware helper trong `contracts.py` kiểm canonical record ID
theo identifier property của canonical `orchestration-<kind>.schema.json`. Helper
phải phủ graph/lease/attempt/validation, không duplicate regex và không đổi tolerant
`state_record_kind()`.

Contract tests table-driven phủ valid ID của bốn kind cùng missing/wrong prefix,
short/long, nonhex, uppercase, matching malformed stem/document, malformed bound ID
trên singular và canonical filename/document mismatch. Focused case ceiling `20`;
forecast tối đa `360` source/test line và `5` writable path gồm generated manifest.

## T1 — transaction pre-runtime enforcement

Outcome: normal `plan`, `_validate`, manually constructed/hash-consistent plan,
apply có admission và apply không admission cùng reject malformed state identifier
trước runtime root/lock hoặc durable mutation. `_prepare_certificate` và
`_commit_record` giữ defense-in-depth qua same shared strict contract.

Focused tests phải kiểm fresh runtime absent sau rejection, existing legitimate
runtime snapshot unchanged, no target/certificate/receipt/currentness và generic
nested non-state JSON compatibility. Forecast tối đa `420` source/test line, `20`
case và `5` writable path gồm topology/generated manifest. Nếu scope/case vượt trần,
`STOP_AND_SPLIT` trước production mutation.

## S1 — recovery, certificate/retirement và graph detector alignment

Outcome: recovery dùng same strict identifier-aware contract tại canonical-target
decision, preserve malformed historical bytes và fail closed. Certificate/retirement
tiếp tục validate canonical target/record binding mà không redesign. Graph repair
detector tái dùng shared graph-ID authority, vẫn direct-only, không document read,
không recurse và không đổi 255/256/257+ semantics.

Focused tests phủ historical malformed recovery, malformed direct graph child
explicit conflict, clean exact-256 count-neutral, same-ID certificate lineage và F05
old-composition regression. Forecast tối đa `480` source/test line, `20` case và `7`
writable path gồm topology/generated manifest. Nếu shared integration làm rộng B1
behavior hoặc vượt Capacity, `STOP_AND_SPLIT`/`STOP_AND_REPORT` theo causal scope.

Mỗi node: canonical claim → Capacity admission → TDD RED → implementation → focused
verification → Final Review → content checkpoint → durable handoff → Context refresh.
Hard timeout `120s`, heartbeat ≤`15s`, attempt một, automatic retry `0`, hosted
dispatch `0`, push `0`.
