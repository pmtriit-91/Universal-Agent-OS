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
