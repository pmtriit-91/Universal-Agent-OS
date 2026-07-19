# Capability routing guide — V9.0.0

The JSON registries are authoritative; this file is explanatory only.

1. Resolve one workflow from `workflow-registry.json`.
2. Resolve at most one primary capability from `capability-registry.json`.
3. Load the named files only after the capability is relevant to user intent.
4. Treat vendor skills as task procedures, never as boot or policy authorities.
5. Escalate mode when scope or risk grows; do not broaden context pre-emptively.

FAST allows at most 6 planned files, STANDARD 16, and DEEP 50. These are scope
guards, not permission to edit files the user did not place in scope.
