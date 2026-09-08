# Agent OS Owner Console

The console is a dependency-free, repository-local client for four AOS20 journeys:
orient, explain, reviewed settings and reviewed Context recovery. Start it with:

```bash
python3 .agents/_tools/agent_os_cli.py settings serve
```

The server binds exactly `127.0.0.1:8765`, issues an expiring session
token and removes that token from browser history. It has no CDN, cloud backend, package
install or background daemon.

Open the complete launch URL printed by the running process. The stable port does
not make credentials stable: each restart rotates the token; a bare bookmark cannot
establish access. The default session lasts 1800 seconds. After `SESSION_EXPIRED`,
restart the server and open its new launch URL; page refresh cannot renew it.
An occupied port fails with `LOCAL_PORT_UNAVAILABLE` without silently changing ports.
Use `--port <number>` to select another port, or `--port 0` for an ephemeral test port.

The global Refresh control rereads orientation, settings, support and a visible
explanation through bounded GET requests. It invalidates settings/recovery reviews
and confirmations before reading; create a new review before Apply. It creates no
review, approval or project/Context effect. `AUTH_REQUIRED`, `SESSION_EXPIRED` and
`SERVER_UNREACHABLE` describe connection/session access, not domain `UNKNOWN`.
Failed access clears current observations and disables review/mutation controls.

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

The current Owner navigation is Overview, Work, Decisions, Settings and Recovery.
System information is secondary. Human summaries are derived on demand, with exact
codes/source references under collapsed Technical details. They carry no authority.
Unverified coherence, stale/mixed/unknown observations and unknown liveness never
produce an unqualified Good status. Active work is explicitly recorded state, not
proof of a running process. The bounded API hides task free text, titles and update
times; Work states this limitation instead of reading a larger task/history store.

Settings first show MiB/minutes and consequences. Advanced controls retain exact
bytes/seconds and the existing service-side ranges; unit display never rounds or
changes a reviewed payload. No recovery checkbox or Apply appears without a bounded
recovery candidate. Decisions describes current observations in four human sections;
canonical temporality/reasons remain available, without claiming historical causality.
Refresh reports ordinary successful reads separately from actual review invalidation.

## UX04 — Project Mission Control

Owner navigation: Overview, Project Map, Work, Decisions, Controls (Settings and
Recovery). Engineering diagnostics is a separate secondary destination. The guided
six-step tour, map window/full journey, stage and plan-item drilldown are read-only.
Vietnamese is default; English translates interface copy. Source-authored names and
narratives retain their original language, explicitly labelled; unsupported detail
is unavailable, not synthesized.

`GET /api/owner/project[?stage=<opaque selector>]` uses the existing authenticated,
project-bound service. Mission comes from a confirmed Genesis claim with a matching
receipt. Roadmap and current-status must be declared binding entrypoints. Stage
links select same-phase charter/decision/finite plan; no caller filesystem path is
accepted. The finite Markdown grammar supports labelled fields/lists and explicit
execution graphs; this is not an arbitrary document or history browser.

Bounds: 50 stages, 12 narrative items/section, 360 characters/narrative, 20 current
tasks, 192 KiB/document, existing ReadWindow budgets and 64 KiB response ceiling.
Task narratives require owning validation plus the same ledger hash and identity.
Unsafe text is omitted. Source change, ambiguity and absent fields preserve unknown;
recorded work never proves liveness. Data quality never becomes project health.
A local acceptance flag never implies release or field maturity.

No project model, cache, task store, telemetry or approval system is added. Settings
human units convert to existing exact integer bytes/seconds; reviewed effect and
service-side revalidation remain authoritative. Local notices disappear on navigation.
Tests: `control_center/test_mission_control.py` (Python) and
`control_center/test_mission_ui.js` (Node), under `.agents/_tools/`.
