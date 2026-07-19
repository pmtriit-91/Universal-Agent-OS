# Bootstrap — V9.1.0

Use the smallest safe boot sequence.

1. Invoke the read-only lifecycle doctor.
2. Read `runtime-kernel.md`.
3. Apply `UNBOUND`, `BOUND`, or `DEGRADED` permissions before project context.
4. If `BOUND` and a project context manifest exists, run the read-only Context
   Memory doctor. Load hot context only when it is `FRESH`.
5. Resolve one internal workflow if a workflow is needed.
6. Resolve one primary capability if specialized guidance is needed.
7. Inspect current source and direct dependencies.
8. Execute only work authorized by the user.
9. Validate in proportion to risk and report evidence.

Do not scan all workflows or vendor skills. Do not load Project Memory before a
valid `BOUND` state and a `FRESH` Context Memory diagnosis. Read-only forensic
inspection is allowed when explicitly authorized, but stale, conflicting, or
contaminated project context remains untrusted.

If the lifecycle engine or root bridge is unavailable, report the discovery
failure and stay in safe read-only mode.
