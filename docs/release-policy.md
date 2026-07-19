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

Publishing, pushing, and consumer deployment are separately approved operations.
Private-beta readiness also requires hosted CI and repository visibility evidence;
local Git configuration cannot prove either one.
