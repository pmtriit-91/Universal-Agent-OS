# AOS17-R2.4 — Lease convergence subplan

Parent: [R2.4 closeout plan](aos17-r2-4-root-b-closeout-plan.md).

Dependency: B1 durable handoff. Subplan có đúng một semantic node `L1`.

## L1 — monotonic older-retirement cleanup

Outcome: recovery của old committed lease retirement hoàn tất exact residual cleanup
khi current valid generation head đã tiến xa hơn, không rollback/reuse generation.

Forecast scope: `retirement.py`, one focused older-generation recovery driver,
generated manifest. Budget: ≤420 source/test lines, ≤3 non-generated paths, ≤18
cases, hard timeout `120s`, heartbeat tối đa `15s`, attempt một, retry `0`.

Acceptance:

- reproduce chain gen1 partial retirement → head1 → gen2 issue → gen2 terminal/head2
  → gen1 recovery;
- validate exact gen1 HISTORY, retirement, anchor/head evidence và exact-or-absent
  old LIVE/admissions;
- preserve head2 bytes/authority unchanged;
- remove only gen1 residual LIVE/admissions;
- reject incompatible pending/tampered/cross-project state;
- no head rollback, generation reuse hoặc unbounded scan;
- success reason `DURABLE_LEASE_OLDER_RETIREMENT_FINALIZED` hoặc equally precise
  existing-domain disposition.

Blocking later issue/reclaim may be defense-in-depth only; it cannot replace
monotonic cleanup. Node kết thúc bằng Capacity replay, full-diff Final Review, content
commit, durable handoff và Context refresh.
