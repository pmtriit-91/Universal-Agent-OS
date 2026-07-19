# AOS-12 cross-project and cross-client release contract

Reviewed: 2026-07-19

## Scope

AOS-12 proves that the release is portable without turning consumer projects into
release authority. The canonical package contains only manifest-owned Agent OS bytes
and the canonical root bridge. Project Adapter, actual Context Memory, project-local
skills, runtime receipts, and application source remain consumer-owned.

## Acceptance surfaces

- Three unrelated disposable repositories: a Node monorepo, a Python service, and a
  documentation site. Each must reach lifecycle `BOUND` and Context Memory `FRESH`.
- Codex remains the reference client through `AGENTS.md`. Claude Code, Gemini CLI,
  and Antigravity entries are thin repository-local redirects generated from one
  registry; their presence does not claim client auto-discovery without evidence.
- V8 legacy and V9 working-baseline migrations use expiring plans, source/HEAD/hash
  guards, protected inventory digests, backups, post-apply verification, and explicit
  rollback. Dirty targets and custom root bridges are blocked.
- Portable path validation rejects POSIX traversal, Windows drive paths, UNC paths,
  mixed-separator manifest entries, home-relative paths, and NUL on every host OS.
- The release-local `.gitattributes` normalizes owned text to LF while classifying
  governed vendor snapshots as non-text, so Git checkout cannot rewrite pinned vendor
  bytes on Windows.
- Behavioral command cases use bounded, case-specific timeouts and report a timeout as
  a structured failed result instead of aborting the aggregate eval runner.
- Two packages generated from the same manifest and selected client set have the
  same byte-tree digest.
- CI runs the same dependency-free suite on Ubuntu, macOS, and Windows.

## Authority and documentation

`project-template/client-bridges.json` is the client-support authority. Its generated
README is a view, not a second catalog. `evals/cross-project-fixtures.json` defines
the three consumer profiles. Runtime migration receipts prove a particular apply;
Markdown does not.

## Private beta boundary

Completion of local fixtures does not publish a public release and does not prove
GitHub visibility. Private-beta readiness additionally requires a clean verified
two-commit release, green hosted CI on all matrix jobs, repository visibility checked
at the host, and a consumer rollback rehearsal. Public release remains a separate
security and licensing decision.
