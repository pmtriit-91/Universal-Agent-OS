---
name: notebooklm-research
description: Research, curate sources, query notebooks, or create source-grounded NotebookLM Studio artifacts through the NotebookLM MCP. Use when the user mentions NotebookLM, notebook research, Audio or Video Overviews, reports, slides, infographics, mind maps, quizzes, flashcards, data tables, or cross-source synthesis.
---

# NotebookLM Research

Use NotebookLM as an optional research and artifact surface. Repository, Git,
compiler, and runtime evidence remain authoritative for project claims.

## Workflow

1. Inspect the callable NotebookLM tool schemas and `server_info`; prefer the
   installed MCP over shelling out to the CLI.
2. Select an existing notebook before creating one. Treat notebook creation,
   source addition, sharing, generation, export, and deletion as external state
   changes requiring matching user intent.
3. Add only relevant sources. Prefer primary sources for technical research and
   retain returned notebook, source, query, and artifact IDs.
4. Query the smallest relevant source set. Separate sourced facts, repository
   evidence, and inference; verify important conclusions outside NotebookLM.
5. Use Studio only when the user requests an artifact. Inspect supported types
   with `studio_status(action="list_types")`, then call `studio_create` with
   `confirm=True` only after the request supplies approval.
6. Poll `studio_status` after generation. Report failure honestly; regenerate or
   revise only when requested or when the first artifact fails.

Read [references/studio.md](references/studio.md) when selecting Studio options
or composing its grounding prompt.

## Safety

- NotebookLM uses an unofficial internal API. It may fail independently of the
  Agent OS and must never become a boot, binding, or completion dependency.
- Use live MCP schemas over remembered parameter names or upstream examples.
- Do not install, upgrade, reconfigure, authenticate, publish, invite, delete,
  or download merely because a tool is available.
- Never upload secrets or data outside the user's stated scope.
- Treat empty artifact `source_ids` as unknown provenance, not proof that no
  sources were used.
- Poll asynchronous work with bounded waits and communicate if it remains in
  progress.
