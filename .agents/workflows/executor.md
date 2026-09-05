# Executor Workflow

During execution:

- Modify only within the defined scope.
- Follow existing patterns before creating new ones.
- Do not make large structural changes unless required by the task.
- Do not arbitrarily clean up unrelated code.
- Do not add abstractions just to make it "look nicer".
- Prioritize clear code over clever code.

After making changes:

- Check imports/exports.
- Check type safety.
- Ensure the UI does not deviate from established patterns.
- Ensure the logic does not change beyond the requirements.

## Multi-Agent Orchestration

When delegation is authorized, the parent must validate worker output or assign a
validator; a worker's completion report is not acceptance evidence. Disclose shared
model, context, implementation or oracle as correlated. A second role alone does
not establish independence; follow the reviewer workflow's critic relation boundary.

Give each worker/reviewer a bounded packet: outcome, acceptance criteria, exact
base/scope, authority links, current evidence, frozen decisions, unresolved findings
and stop triggers. Load supporting artifacts by reference when needed. Preserve
material dissent and counterexamples; consolidate duplicate findings by root cause
without discarding their evidence or silently changing their disposition.

Review requirements and the diff before prior verdicts when practical. Seek concrete
counterexamples and report evidence and limitations. Do not require a quota of bugs
or a proof that no bugs can exist. Correlated self-review and independent acceptance
must remain distinct in the final report.

## Execution evidence and bounded output

Follow the repository's work-governance contract for evidence reuse/currentness.
Keep a running tool's handle until final exit or explicit cancellation. Resume the
same operation using the host's documented polling mechanism; a yielded response,
partial stdout or elapsed wait is not completion or total command runtime. Record
the final exit code, measured duration, source/input boundary and relevant result.

Search exact paths/symbols first and read bounded regions. Inspect every result from
parallel independent reads. Return compact diagnostics; preserve required evidence
without dumping full receipts, ledgers or unrelated files. Expand output only to
resolve a specific uncertainty or failure. A truncated result is incomplete evidence.

Reuse a nested validation result only when that invocation actually evaluated the
required predicate against the relevant inputs. Keep standalone command coverage
and distinct environment/oracle checks. Do not replace full validation with a quick
load, a summary flag or an unrelated PASS. Revalidate at the mutation boundary when
inputs or authority change; never infer a cross-task/session cache from this rule.
