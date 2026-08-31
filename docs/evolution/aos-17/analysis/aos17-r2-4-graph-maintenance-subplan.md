# AOS17-R2.4 — Graph maintenance subplan

Parent: [R2.4 closeout plan](aos17-r2-4-root-b-closeout-plan.md).

Dependency: S0 durable handoff. Nodes execute sequentially: `I1 → G1A → G1B → B1 → R1`.

## I1 — plural identity invariant

Outcome: plural filename identity equals document identity for graph, lease, attempt
and validation; canonical singular replacement remains legal.

Forecast scope: `transactions.py`, one focused identity driver, generated manifest.
Budget: ≤220 source/test lines, ≤3 non-generated paths, ≤12 cases, `120s`.

Acceptance: public graph mismatch rejects before target/certificate/runtime residue;
persisted plural inventory/exact membership fails closed for four kinds; `graph.json`
supersession regression passes. Preferred reason:
`ORCHESTRATION_TARGET_IDENTITY_MISMATCH`.

## G1A — bootstrap durable precommit

Outcome: bootstrap implements
`NO_PRECOMMIT → DURABLE_PRECOMMIT → closure progress → CLOSURE_DURABLY_ADMITTED → TERMINAL_HISTORY → PRECOMMIT_CLEARED`.

Forecast scope: `graph_repair.py`, optional bounded helper under the existing package,
one focused precommit driver, generated manifest. Budget: ≤500 source/test lines,
≤5 non-generated paths, ≤20 cases, focused shards `120s` each. Mechanical split is
mandatory before crossing a ceiling.

Acceptance: one fixed application-owned precommit path; exact old record/admission,
candidate and plan guards; runtime deletion at every stage; same/changed authority;
safe pre-terminal restore/abort or deterministic finish; no terminal HISTORY before
durable admitted closure; unresolved precommit blocks competing maintenance/create
mutation without granting currentness. Legacy ambiguous HISTORY is zero-write
`GRAPH_MAINTENANCE_LEGACY_HISTORY_AMBIGUOUS`.

## G1B — repair terminal-HISTORY recovery

Outcome: repair validates exact admitted canonical closure under lock before terminal
HISTORY; afterward cleanup is irreversible, plan-independent and tolerant of later
canonical/provenance drift without re-election.

Forecast scope: `graph_repair.py`, one focused repair recovery driver, generated
manifest. Budget: ≤300 source/test lines, ≤3 non-generated paths, ≤14 cases, `120s`.

Acceptance: crash after HISTORY plus runtime loss and later canonical change removes
only exact old LIVE/admissions; terminal history and new canonical remain unchanged;
tamper/cross-project mismatch fails closed.

## B1 — exact-bound count-neutral bootstrap

Outcome: no-canonical maintenance bootstrap is eligible at plural count `>=256` and
never persists live count 257 at the exact boundary.

Forecast scope: `graph_repair.py`, exact-bound driver, generated manifest. Budget:
≤260 source/test lines, ≤3 non-generated paths, ≤12 cases, `120s`.

Acceptance: 255 uses ordinary create; 256 follows `256 → precommit → 255 → admitted
canonical → 256 → terminal history`; 257/258 bootstrap without worsening count then
repair strictly decreases. No new CLI/MCP surface unless current adapter contract
already requires it.

## R1 — durable replay truth

Outcome: `live_count_delta` reports mutation performed by this invocation.

Forecast scope: `graph_repair.py`, replay/crash driver, generated manifest. Budget:
≤220 source/test lines, ≤3 non-generated paths, ≤12 cases, `120s`.

Acceptance: terminal history + LIVE present returns `-1`; LIVE absent with remaining
admissions returns no new decrement; fully terminal returns
`GRAPH_REPAIR_ALREADY_APPLIED`, `disposition=unchanged`, delta `0` or absent and zero
durable write; runtime deletion does not change semantics.

Mỗi node kết thúc bằng Capacity replay, full-diff Final Review, content commit,
durable handoff và Context refresh trước successor.
