# Universal Agent OS release policy

## Ownership

Release manifests contain only paths classified as release-owned by
`.agents/core/contracts/ownership-policy.json`. Application-owned Project Adapter,
Project Memory, project-local skills, and runtime output are never release payloads.
This exclusion includes actual Context Memory stores, active-task ledgers, handoffs,
archives, and generated projections. Core may ship their engine, policy, schemas, and
templates only.

## Provenance

A verified release uses two Git commits:

1. a content commit containing the exact release-owned bytes;
2. a manifest commit whose `source_commit` points to the content commit.

The manifest commit avoids self-referential hashing because the manifest itself is
excluded from its entry inventory.

An approved capability transaction writes an internally consistent
`working-baseline` manifest with a null `source_commit`. This keeps Core verifiable
after the atomic multi-file apply but is not release provenance. It must be replaced
by the verified manifest in step 2 above before a release is claimed.

## Required gates

Before a manifest is built:

1. Git diff and whitespace checks pass.
2. Core, vendor, skill, routing, and behavioral evals pass.
3. The release-owned tree contains no project facts, host paths, secrets, unsafe
   symlinks, unclassified stable files, or ungoverned vendor payloads.
4. Application-owned inventory is preserved during update fixtures.
5. Context Memory fixtures prove wrong-project rejection, stale-source demotion,
   task-scope conflict detection, handoff integrity, and no-delete compaction.
6. Three unrelated consumer fixtures reach lifecycle `BOUND` and Context Memory
   `FRESH` without release-owned project facts.
7. V8 and V9 working-baseline migrations apply and roll back while preserving the
   application-owned inventory byte-for-byte.
8. Portable path and reproducible package gates pass; hosted CI covers Ubuntu,
   macOS, and Windows.
9. Client bridge documentation is generated from its registry, and non-Codex shims
   do not claim auto-discovery without client-specific evidence.

## Hosted CI operating mode

`Agent OS CI` is triggered only through `workflow_dispatch`; ordinary `push` and
`pull_request` events do not consume hosted minutes automatically. The maintainer
must provide the full SHA of the last verified commit as `base_commit`, and the
manual run must pass Ubuntu, macOS, and Windows before a hosted-CI release claim is
made. Local verification does not substitute for that manual hosted run. Changing
back to automatic triggers is a separate owner-approved operating-policy decision.

## Public publication gates

Public publication is a separate state transition after a verified release. The
read-only publication audit must report no automatic blockers, which requires:

1. an explicit project license selected by the owner;
2. a current `SECURITY.md` disclosure policy;
3. complete third-party notices covering governed vendor and research sources;
4. immutable full-commit pins for external workflow actions;
5. valid vendor/research commit, license, allowlist, and hash provenance; and
6. no recognized secret signature in tracked or non-ignored untracked source.

Audit success still does not authorize publication. Repository visibility and host
security settings must be verified on the signed-in host surface, residual client and
security warnings must be reviewed, and the owner must approve publication as a
separate external mutation. The audit does not contact the host and never reports a
matching secret value.

Publishing, pushing, and consumer deployment are separately approved operations.
Private-beta readiness also requires hosted CI and repository visibility evidence;
local Git configuration cannot prove either one.
