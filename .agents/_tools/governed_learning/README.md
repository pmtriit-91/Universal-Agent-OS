# Governed learning (optional, read-only)

Run `python3 -B .agents/_tools/governed_learning/router_eval.py` from the repository.
Exit 0 means the evaluator completed; inspect `oracle_result` and `mismatches` for
routing findings. Exit 2 means unavailable/invalid evidence, never task failure.

The bundled versioned synthetic corpus is pinned to its oracle registry basis.
Labels follow explicit workflow intent and prohibitions, not resolver predictions.
The executor authored labels and tests: this is correlated review, not independent
human acceptance. A corpus mismatch fraction is not field recurrence/prevalence.

No prompt collection, network, state store, automatic task, policy mutation or
background work. No ordinary runtime imports this module. Results go to stdout;
publication/persistence must use existing governed evidence paths and authority.
Missing, corrupt or changed inputs invalidate analysis only. Updating oracle inputs
requires deliberate corpus review and version/pin update, not relabeling to pass.

Plan diagnosis: `python3 -B .agents/_tools/governed_learning/plan_diagnosis.py
--subject .agents/project/reasoning/receipts/plan-<24hex>.json --sha256 <file-sha256>`.
Use a single line. The explicit subject must match committed HEAD bytes and project ID.
It reports structural dependency/evidence gaps, not plan utility or acceptance.
No free-form action, title or exception is emitted. `--root` selects a repository.

Memory diagnosis uses `memory_diagnosis.py --subject .agents/project/context/hot.json
--sha256 <file-sha256>` (single line). Warm/cold are also allowed within 64 records,
128 references and 128 KiB. It compares committed active source references with hashes;
missing/unsupported evidence remains unknown. It cannot infer loading, usefulness or
semantic accuracy from storage/freshness. Archived references are not current demands.

`python3 -B .agents/_tools/governed_learning/recurrence.py` recomputes the frozen
corpus and groups comparable observations. Missing denominator stays UNKNOWN.
Its bounded corpus fraction is not a field rate. Repeated audit-intent mismatches
support a synthetic pattern and a hypothesis, not a real-world causal conclusion.

Proposal API: with `.agents/_tools` on `PYTHONPATH`, call
`governed_learning.proposal.propose(request, policy, current_intent_sha256=...)`.
Request/policy use existing governed-reasoning contracts. Include the bundled corpus
as a `git-blob` evidence reference with its real hash and containing commit.
The service returns a governed plan candidate; use existing challenge/decision and
persistence commands separately. It never calls plan_receipt/apply_receipt. Correlated
critics cannot clear a challenge; existing escalation and approval gates remain intact.

Isolation verification: `test_fault_inputs.py` and `test_isolation.py --case` with
`boot`, `task`, `authority`, `recovery`, `release-rollback`, or `topology`. Run shards
with an external process-tree watchdog (120s, <=15s heartbeat, zero automatic retry).
The import guard is inherited by child fixtures; it does not waive Core integrity.

Reproducible regression: use the existing `run-agent-os-evals.py` with
`--include-case-id aos18-learning-router` (or plan, memory, recurrence, proposal, faults).
Each shard runs <=20 tests and returns JSON; the existing runner provides timeout,
heartbeat and process-tree termination. No all-tests implicit replay is necessary.
