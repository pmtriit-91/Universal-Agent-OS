# AOS-12.3 private-beta hardening audit

Date: 2026-07-19

## Scope

This checkpoint hardens the admitted private beta and prepares evidence for a later
public-release decision. It does not select a project license, change repository
visibility, publish a release, install dependencies, or modify a consumer project.

## Repository evidence

- Governed vendor bytes are pinned to full commits, allowlisted, hash-verified, and
  licensed in `.agents/vendor/vendor-lock.json`.
- Adapted research sources are pinned to full commits with recorded licenses and
  integration modes in the same lock.
- `.agents/THIRD_PARTY_NOTICES.md` preserves the relevant MIT notices for
  `addy-agent-skills-curated`, `notebooklm-mcp-cli`, and `obra-superpowers` while
  stating that it does not license Universal Agent OS itself.
- `SECURITY.md` defines private reporting, supported-version, security-boundary, and
  publication-boundary policy.
- `.github/workflows/agent-os-ci.yml` pins external actions to full commit SHAs,
  disables persisted checkout credentials, and bounds jobs with a timeout.

## Automated audit

Run either equivalent local interface:

```bash
python3 .agents/_tools/agent_os_publication.py audit
python3 .agents/_tools/agent_os_cli.py publication audit
```

The audit is deterministic and read-only. It does not contact GitHub or another
network service. It checks the project license, disclosure policy, third-party
notices, workflow pins, governed provenance, tracked and non-ignored untracked secret
signatures, and non-Codex client evidence. Secret findings contain only a path and
rule identifier.

## Verified checkpoint

- Content commit: `c9cadc6e395fabc8f0dd215266d1d020f27f74bb`.
- Generated manifest commit: `5eb148cba83343c36fbe98d8e7482167f3b43a79`.
- Release ID: `aos12.3-v9.1.0-canonical`; Core integrity 195/195.
- Local aggregate evals: 27/27.
- [Hosted CI run #9](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686308734):
  success on all three Ubuntu, macOS, and Windows jobs for the manifest commit.
- [Hosted CI run #10](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686455959):
  success on all three jobs for final checkpoint commit
  `04d5f1b0a513c517483e0258d80fb2cb5a0b2eaf`.
- [Hosted CI run #11](https://github.com/pmtriit-91/Universal-Agent-OS/actions/runs/29686877044):
  success on all three jobs after the selected-actions allowlist and full-SHA host
  rule were active, on commit `140b42d8c0bd24882f344bdea0361cdef7b7f035`.
- The private GitHub host was reviewed and hardened. Actions now use a selected
  allowlist with full-SHA enforcement, fork workflows are disabled, workflow tokens
  are read-only, and Dependency graph plus Dependabot alerting are enabled. See the
  [redacted host evidence](evidence/host-security-hardening-2026-07-19.md).
- Claude Code and Gemini CLI read-only acceptance were attempted against a clean
  disposable consumer, but external credit and OAuth prerequisites blocked
  completion. No non-Codex PASS is claimed.

## Current result

- Automatic blocker: `PROJECT_LICENSE_MISSING`.
- Warning: `NON_CODEX_CLIENT_EVIDENCE_INCOMPLETE`; Codex is witnessed while optional
  client shims remain client-dependent until separately tested.
- Private host visibility/security review is complete. Public release still requires
  a project-license decision, any public-boundary security review, and explicit owner
  publication approval.
- `publication_ready` remains `false` by design.

Selecting MIT, Apache-2.0, another license, or no public license is a legal/product
choice reserved to the repository owner. Agent OS must not infer that choice from
third-party MIT dependencies or private-beta admission.
