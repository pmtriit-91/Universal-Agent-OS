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
as historical outcomes. Every JSON response is limited to 64 KiB.

Settings expose only fields with verified consumers. Creating a review shows the exact
project, transaction domain, plan version and effects. Apply remains disabled until the
Owner checks the review statement; the server then rederives the review while holding the
owning transaction lock. Historical result lookup never replays a lost operation.

Context recovery is offered only when the bounded observation finds a validated pending
journal. The review names exact targets, hashes, expected outcome and consequence. Apply
requires a separate review checkbox and the unchanged review tuple. CLI supports equivalent
reviewed operations. MCP is explicitly read-only for J3/J4.

This local client does not prove hosted, cross-platform, multi-host or field behavior.

The visible VI / EN control defaults to Vietnamese in each new browser page session.
English is optional. Selection survives reloads in that same tab via `sessionStorage`;
a new independent tab/session defaults to Vietnamese (browser-cloned/restored sessions
may inherit their session storage). If storage is unavailable, switching still works
for the current page. Language changes only localized text and accessibility labels;
it does not reload observations, alter approval state, create reviews or call an API.
Canonical IDs, codes, enums, paths and hashes remain exact in both languages. This
presentation preference is never saved in project settings, Context or project policy.
