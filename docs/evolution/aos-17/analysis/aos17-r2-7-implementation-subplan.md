# AOS17-R2.7 — Implementation subplan

Parent: [R2.7 closeout plan](aos17-r2-7-singular-identity-recovery-closeout-plan.md).

Dependency: S0 durable handoff. Nodes execute `I1 → R1`.

## I1 — strict singular bound-ID preflight

**Files**

- Modify: `.agents/_tools/multi_agent_orchestration/contracts.py`
- Create: `.agents/_tools/multi_agent_orchestration/test_r2_7_singular_identity.py`
- Modify: `.agents/_tools/tooling_topology/topology.json`
- Generated: `.agents/_manifest/base-release-manifest.json`

**Interface**

- Consume `IDENTIFIERS`, `validate_record_identifier()` và existing
  `validate_state_mutation_preflight(target, document, kind=None)`.
- Preserve classifier signatures and all reason precedence.
- Produce strict preflight result where a state-owned target with resolved identifier
  `None` returns `ORCHESTRATION_STATE_TARGET_NONCANONICAL`.

**TDD steps**

- [ ] Table-drive graph/lease/attempt/validation singular documents: absent, null,
  wrong-kind-only, bool, int, dict, list, empty, malformed and canonical positive.
- [ ] Assert direct-plural missing/null remains identity mismatch; matching malformed
  remains noncanonical; generic nested JSON and tolerant path classification remain.
- [ ] Prove normal plan, manual hash-consistent `_validate`, raw apply without
  admission and explicit admission reject before fresh runtime/lock/target/artifact.
- [ ] Prove existing runtime snapshot stays byte-identical and public service remains
  fail closed; exercise direct internal commit/certificate preparation where callable.
- [ ] Run the new test before source change and require the missing/null assertions to
  fail while established compatibility assertions remain green.
- [ ] Change only the strict preflight `record_id is None` decision; do not modify
  classifier, state kind, schemas or service full-record validation.
- [ ] Run focused test, identifier/transaction/state-boundary tests and `diff --check`.
- [ ] Rebuild manifest, replay root-cardinality/Capacity, Final Review, commit and
  durable handoff to R1.

## R1 — recovery document-aware identity boundary

**Files**

- Modify: `.agents/_tools/multi_agent_orchestration/recovery.py`
- Create: `.agents/_tools/multi_agent_orchestration/test_r2_7_recovery_identity.py`
- Modify: `.agents/_tools/tooling_topology/topology.json`
- Generated: `.agents/_manifest/base-release-manifest.json`

**Interface**

- Consume tolerant `classify_state_mutation_target()` only to detect exact
  `canonical-singular`; consume strict `validate_state_mutation_preflight()` for
  document identity.
- Produce an internal bytes-aware predicate returning conflict only for canonical
  singular candidate bytes whose required ID is absent/null/noncanonical.
- Preserve `plan_recovery`, `recovery_candidate` and `apply_recovery` public shapes.

**TDD steps**

- [ ] Build table-driven interrupted journals for all four kinds and absent/null ID;
  snapshot target, backup, journal, receipt/certificate/currentness paths.
- [ ] Cover A: malformed after/no prior; B: malformed after/valid backup; C: valid
  after/malformed backup otherwise restored; D: canonical positive recovery.
- [ ] Assert plan returns `RECOVERY_NONCANONICAL_STATE_CONFLICT` for A–C, preserves
  bytes and creates no recovery receipt; direct apply of a preconstructed plan fails
  stale/conflict without mutation.
- [ ] Run focused RED and preserve existing noncanonical-path/generic recovery tests.
- [ ] Add a small decoder/identity helper and call it in `plan_recovery` after hashes
  establish candidate relation but before action plan creation.
- [ ] Validate current bytes when current equals `after` or `before`; validate backup
  when it would be restored. Invalid/non-object/non-JSON canonical singular candidate
  is a noncanonical-state conflict.
- [ ] Run recovery-focused shards, portability recovery and I1 regression.
- [ ] Rebuild manifest, replay root-cardinality/Capacity, Final Review, commit and
  durable handoff to V1.

No step may add full-document validation, recurse storage, mutate historical bytes or
change certificate/currentness semantics.
