# Agent OS Owner Console

The console is a dependency-free, repository-local client for four AOS20 journeys:
orient, explain, reviewed settings and reviewed Context recovery. Start it with:

```bash
python3 .agents/_tools/agent_os_cli.py settings serve
```

The server binds exactly `127.0.0.1`, chooses a free port, issues an expiring session
token and removes that token from browser history. It has no CDN, cloud backend, package
install or background daemon.

Every visible state claim includes freshness/coherence limits and bounded source metadata.
Free-form Context text, broad task/handoff history, raw plans/receipts, diagnostics, remotes
and research URLs are not rendered. Explanations are current observations, never presented
as historical outcomes. Every JSON response is limited to 256 KiB.

Settings expose only fields with verified consumers. Creating a review shows the exact
project, transaction domain, plan version and effects. Apply remains disabled until the
Owner checks the review statement; the server then rederives the review while holding the
owning transaction lock. Historical result lookup never replays a lost operation.

Context recovery is offered only when the bounded observation finds a validated pending
journal. The review names exact targets, hashes, expected outcome and consequence. Apply
requires a separate review checkbox and the unchanged review tuple. CLI supports equivalent
reviewed operations. MCP is explicitly read-only for J3/J4.

This local client does not prove hosted, cross-platform, multi-host or field behavior.
