# Bootstrap — V9.1.0

Use the smallest safe boot sequence.

1. Invoke the read-only lifecycle doctor.
2. Read `runtime-kernel.md`.
3. Apply `UNBOUND`, `BOUND`, or `DEGRADED` permissions before project context.
4. If `BOUND`, inspect Project Genesis source and projection health. Load
   constitutional claims only from a `confirmed` source with a matching bounded
   projection; otherwise expose state and reason codes without claim values.
5. If a project context manifest exists, run the read-only Context Memory doctor.
   Load hot context only when it is `FRESH`; its lifecycle is independent of Genesis.
6. Resolve one internal workflow if a workflow is needed.
7. Resolve one primary capability if specialized guidance is needed.
8. Inspect current source and direct dependencies.
9. Execute only work authorized by the user.
10. Validate in proportion to risk and report evidence.

Do not scan all workflows or vendor skills. Do not load Project Memory before a
valid `BOUND` state and a `FRESH` Context Memory diagnosis. Never use a missing,
draft, stale, conflicting, contaminated, or projection-mismatched Genesis as
constitutional truth. Read-only forensic
inspection is allowed when explicitly authorized, but stale, conflicting, or
contaminated project context remains untrusted.

If the lifecycle engine or root bridge is unavailable, report the discovery
failure and stay in safe read-only mode.
