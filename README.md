# Universal Agent OS

This repository is the canonical source workspace for a portable, repository-local
coordination system for coding agents.

## Repository layers

- `.agents/**` contains the distributable Agent OS tree.
- `.agents/project/**` and `.agents/skills/project-memory/**` bind this source
  workspace and are excluded from release manifests.
- `docs/**` contains source-maintainer context, roadmap, and release policy.
- `tests/**` and `fixtures/**` contain disposable validation environments.

The release is project-agnostic. Project facts and project memory are owned by each
consumer repository and must survive Core updates unchanged.

## Verify the workspace

```bash
python3 .agents/_tools/agent_os_lifecycle.py doctor
python3 .agents/_tools/agent_os_context_memory.py doctor
python3 .agents/_tools/agent_os_lifecycle.py verify-core
python3 .agents/_tools/run-agent-os-evals.py
```

See [the roadmap](docs/roadmap.md) and [release policy](docs/release-policy.md).
The [AOS-11 Context Memory contract](docs/aos11-context-memory-contract.md) defines
freshness, contamination, tiering, coordination, and application ownership.
The [AOS-12 release contract](docs/aos12-cross-project-release.md) defines portable
paths, client shims, migration transactions, unrelated fixtures, and private-beta
evidence.

Public publication is intentionally disabled. The read-only publication audit checks
the project license decision, [security policy](SECURITY.md),
[third-party notices](.agents/THIRD_PARTY_NOTICES.md), immutable workflow pins,
governed provenance, tracked secret signatures, and remaining host/manual gates:

```bash
python3 .agents/_tools/agent_os_cli.py publication audit
```

The audit does not contact the network, modify repository state, or authorize a
release. The current private beta remains blocked from public publication until the
owner explicitly selects a project license and separately approves publication.

The local source history remains canonical engineering evidence. `main` tracks the
designated `origin` at `https://github.com/pmtriit-91/Universal-Agent-OS.git`.
Repository visibility is a host-side setting and must be checked in GitHub settings;
the configured remote alone does not prove that the repository is private.
