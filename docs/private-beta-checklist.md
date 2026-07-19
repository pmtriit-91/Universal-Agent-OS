# Private beta release checklist

This checklist is evidence-oriented. Checkmarks are not release authority; attach the
corresponding commit, CI run, transaction receipt, or host setting.

- [x] Verified manifest points to the exact AOS-12 content commit.
- [x] Core, routing, vendor, skills, all behavioral evals, and whitespace pass.
- [ ] Ubuntu, macOS, and Windows CI matrix jobs pass on the manifest commit.
- [x] Node, Python, and documentation fixtures report `BOUND` plus `FRESH`.
- [x] V8 and V9 working-baseline migration apply and rollback receipts pass.
- [x] Reproducible package and protected application inventory checks pass.
- [ ] Codex fresh-session recovery is witnessed; non-Codex shims remain explicitly
  labeled client-dependent until separately witnessed.
- [ ] GitHub repository visibility is confirmed `PRIVATE` in host evidence.
- [x] No consumer project source or memory appears in the release manifest.
- [ ] Public publication remains disabled pending a separate security/license review.
