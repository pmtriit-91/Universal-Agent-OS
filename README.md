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
python3 .agents/_tools/agent_os_lifecycle.py verify-core
python3 .agents/_tools/run-agent-os-evals.py
```

See [the roadmap](docs/roadmap.md) and [release policy](docs/release-policy.md).

The local source history is canonical for current engineering evidence. A private
GitHub remote is planned but must not be inferred until the host repository exists
and its remote provenance has been verified.
