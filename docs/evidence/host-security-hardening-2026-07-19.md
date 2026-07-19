# GitHub host security hardening evidence

Date: 2026-07-19

This record captures a signed-in, host-side review of the private canonical
repository. It is operational evidence, not release authority and not approval to
make the repository public.

## Verified host state

- Repository visibility remained `Private` throughout the review.
- [Hosted CI run #10](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686455959)
  passed Ubuntu, macOS, and Windows on commit
  `04d5f1b0a513c517483e0258d80fb2cb5a0b2eaf`.
- After the selected-actions allowlist and full-SHA host rule were saved,
  [hosted CI run #11](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686877044)
  passed Ubuntu, macOS, and Windows on commit
  `140b42d8c0bd24882f344bdea0361cdef7b7f035`. This verifies that the hardened
  policy still permits the governed workflow.
- Dependency graph, Dependabot alerts, and Dependabot malware alerts are enabled.
- GitHub Actions is restricted to actions owned by `pmtriit-91` plus the explicit
  `actions/checkout@*` and `actions/setup-python@*` allowlist.
- GitHub enforces full-length commit SHA pins for allowed actions. Repository
  workflows already pin both allowlisted actions to full commits.
- Workflows from fork pull requests are disabled.
- The default workflow token is read-only, and Actions cannot create or approve pull
  requests.
- Actions from this private repository are not exposed to other repositories.
- The repository security policy and Dependabot alerts are enabled.

## Deliberate limits

- Code scanning was not enabled because the signed-in host UI reports that GitHub
  Advanced Security for this private repository is available only to organizations.
- Dependabot security-update pull requests, grouped updates, version updates, and
  automatic dependency submission remain disabled. These are background/write
  automation and are not part of the fixed Agent OS defaults.
- The review did not change visibility, select a project license, create a release,
  or authorize public publication.

## Optional client acceptance attempts

- A disposable documentation-site consumer reached lifecycle `BOUND` and Context
  Memory `FRESH` before client testing.
- Claude Code acceptance was attempted but the external account returned
  `Credit balance is too low`; no Claude PASS is claimed.
- Gemini CLI acceptance was attempted in plan mode but could not complete its OAuth
  flow in the non-interactive process; no Gemini PASS is claimed.
- No independent Antigravity CLI was available. Its bridge remains
  evidence-required.

These account and client-availability limits do not alter the verified Codex
acceptance. Non-Codex bridges remain client-dependent until a separately witnessed
read-only recovery succeeds.
