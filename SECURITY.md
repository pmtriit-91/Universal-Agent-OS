# Security policy

Universal Agent OS is currently operated as a private beta. It coordinates coding
agents and may invoke filesystem, shell, Git, network, or external-service
capabilities only when the active policy and user authority allow them.

## Supported versions

Security fixes are applied to the current private `main` branch and its latest
verified release checkpoint. Historical manifests and legacy migration fixtures are
for compatibility evidence and do not receive independent security support.

## Reporting a vulnerability

Do not disclose a suspected vulnerability in a public issue, discussion, source
comment, skill prompt, or research notebook.

1. Use GitHub private vulnerability reporting for
   `pmtriit-91/Universal-Agent-OS` when that host feature is available.
2. If it is unavailable, contact the repository owner through the existing private
   collaboration channel before sharing exploit details.
3. Include the affected commit, reproducible steps, impact, and whether secrets,
   consumer project data, or an external system may have been reached.
4. Do not include live credentials, private consumer source, raw conversations, or
   chain-of-thought in the report.

The maintainer will acknowledge the report privately, reproduce it in an isolated
fixture, determine the affected release boundary, and coordinate remediation before
any disclosure.

## Security boundaries

- Project Adapter, actual Context Memory, project-local skills, handoffs, and runtime
  receipts are application-owned and must not enter the universal release payload.
- Vendor bytes require a compatible license, full commit pin, allowlisted paths, and
  exact hashes. Research never executes upstream scripts.
- The Control Center binds only to `127.0.0.1`, requires an expiring session token,
  validates Host and Origin, and cannot bypass Core hard policy.
- NotebookLM, GitHub discovery, popularity, and model memory are advisory inputs, not
  boot, integrity, or completion authority.
- Commit, push, deployment, publication, credential use, and other external
  mutations remain separately authorized operations.

## Public-release boundary

This policy does not authorize publication. Public release remains blocked until a
project license is explicitly chosen, third-party notices and immutable workflow
pins pass the publication audit, host security settings are reviewed, and the owner
separately approves publication.
