# Private beta release checklist

This checklist is evidence-oriented. Checkmarks are not release authority; attach the
corresponding commit, CI run, transaction receipt, or host setting.

- [x] Verified AOS-12.3 manifest points to content commit
  `c9cadc6e395fabc8f0dd215266d1d020f27f74bb`.
- [x] Core, routing, vendor, skills, all behavioral evals, and whitespace pass.
- [x] Ubuntu, macOS, and Windows pass in
  [hosted CI run #9](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686308734)
  on manifest commit `5eb148cba83343c36fbe98d8e7482167f3b43a79`.
- [x] Node, Python, and documentation fixtures report `BOUND` plus `FRESH`.
- [x] V8 and V9 working-baseline migration apply and rollback receipts pass.
- [x] Reproducible package and protected application inventory checks pass.
- [x] Codex fresh-session recovery was witnessed in a new sol-light session and
  reported `PASS` without mutation. The redacted
  [evidence summary](evidence/fresh-codex-recovery-2026-07-19.md) is bound to
  [handoff receipt `handoff-92a32d1a7d35e2fc15eb42bc`](../.agents/project/context/handoffs/handoff-92a32d1a7d35e2fc15eb42bc.json).
  Non-Codex shims remain explicitly labeled client-dependent until separately
  witnessed.
- [x] GitHub repository visibility was observed as `Private` in the signed-in host UI
  on 2026-07-19.
- [x] No consumer project source or memory appears in the release manifest.
- [x] Private-beta `SECURITY.md` and governed third-party notices are present.
- [x] External workflow actions use immutable full commit SHAs and checkout does not
  persist credentials.
- [x] The local publication audit is read-only, redacts matching secret values, and
  separates engineering blockers from host/manual approval gates.
- [x] Aggregate AOS-12.3 local evals pass 27/27, including publication readiness and
  read-only MCP parity.
- [ ] The owner has selected a project license. Current automatic blocker:
  `PROJECT_LICENSE_MISSING`.
- [ ] Host visibility/security settings have been reverified for a public boundary.
- [ ] Public publication has been separately approved by the owner; it remains
  disabled.
