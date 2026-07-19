# Universal Agent OS source status

Updated: 2026-07-19

## Current phase

AOS-10 is implemented and verified locally as a working baseline. One approved plan
can atomically assemble an eligible candidate into routing, descriptor, decision,
vendor provenance when applicable, shadow eval, lifecycle receipt, skill files, and
a working-baseline manifest. Update comparison keeps the old pin active until apply;
state changes, project overrides, redacted usage review, compensating rollback, and
interrupted-transaction recovery are implemented. CLI and Control Center share this
transaction service; MCP remains read-only.

The canonical workspace is bound to `universal-agent-os`. The designated `origin`
exists at `pmtriit-91/Universal-Agent-OS`, and local `main` tracks `origin/main`.
Private visibility is not derivable from Git remote configuration and remains a
host-side setting to verify separately.

The AOS-10 release follows the required two-commit checkpoint. Its generated
`verified-release` manifest points to content commit
`9b5559829f50d5b1eb9c298d14fc6f068d1f6fea`; the manifest commit contains no change
to those release-owned source bytes.

## Boundaries

- Application project source is outside this repository and outside current scope.
- The AOS-10 gate is complete, so AOS-11 Context Memory may now begin.
- Research connectors remain optional and cannot prove release completion.
- Operational candidate state and connector receipts are runtime-owned. Release JSON
  stores active routing/provenance/lifecycle authority, not transient discovery state.
- `project-local` candidates remain application-owned and cannot enter a universal
  release transaction.

## Next gate

Start AOS-11 with a contract and contamination audit, then implement release-owned
memory schemas/engine/templates while keeping every project's actual memory and task
ledger application-owned.
