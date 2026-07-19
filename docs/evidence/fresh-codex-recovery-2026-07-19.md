# Fresh Codex recovery evidence

Date: 2026-07-19

## Test conditions

- Client: Codex.
- Reasoning mode: sol-light.
- Session: new chat opened against the canonical `Universal-Agent-OS`
  repository without prior conversation context.
- Procedure: begin at the root `AGENTS.md`, follow the repository boot
  contract, run only read-only diagnostics, and make no workspace changes.
- Witness: the user returned the complete acceptance output to the maintainer
  session. This document preserves only the verified result summary, not the
  conversation transcript or model reasoning.

## Verified outcome

The fresh session reported `PASS` and independently recovered:

- project ID `universal-agent-os` and the canonical
  `pmtriit-91/Universal-Agent-OS` remote;
- lifecycle state `BOUND` for Agent OS 9.1.0;
- release ID `aos12.2-v9.1.0-canonical`;
- Core integrity `192/192`, with vendor and all 12 skill validations passing;
- Context Memory state `FRESH`, with three sources, no active task, no stale
  evidence, conflict, contamination, or raw conversation storage;
- AOS-12.2 content commit
  `c7fde6647e8adfd16f79cc04a27b4fb367440eda` and manifest commit
  `25ae1334cddf40bf05226af6e05eebe2e7b1cd13`;
- current HEAD `8799f1e5f5d1d0314c4d3bae8de72f43cb326c50`, synchronized with
  local `main` and `origin/main`; and
- a clean working tree and index after the test.

The fresh session did not modify files, create a receipt, stage, commit, push,
install packages, or invoke a write-capable lifecycle operation.

## Acceptance decision

This evidence satisfies the Codex fresh-session recovery gate for private-beta
admission. Non-Codex client shims remain client-dependent until witnessed
separately. Public publication remains disabled pending its separate security
and license review.
