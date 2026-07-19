# NotebookLM Studio reference

Use runtime `studio_status(action="list_types")` as the option authority. The
current MCP exposes these artifact classes:

| Intent | `artifact_type` | Main options |
| --- | --- | --- |
| Podcast or spoken analysis | `audio` | `audio_format`, `audio_length`, `language`, `focus_prompt` |
| Explainer or narrative video | `video` | `video_format`, `visual_style`, `video_style_prompt`, `focus_prompt` |
| Written synthesis | `report` | `report_format`, `custom_prompt`, `language` |
| Presentation | `slide_deck` | `slide_format`, `slide_length`, `focus_prompt` |
| One-page visual | `infographic` | `orientation`, `detail_level`, `infographic_style`, `focus_prompt` |
| Concept map | `mind_map` | `title` |
| Multiple-choice assessment | `quiz` | `question_count`, `difficulty`, `focus_prompt` |
| Study cards | `flashcards` | `difficulty`, `focus_prompt` |
| Structured extraction | `data_table` | required explicit `description` with columns and row unit |

## Prompt contract

Keep ordinary prompts compact. Include:

1. audience and purpose;
2. two or three source-grounded topics;
3. output structure or decision to support;
4. `Use only the selected notebook sources. Mark unsupported or inferred items.`

Use a guided preview for high-stakes deliverables, cinematic video, ambiguous
audiences, or when the user asks to inspect the prompt. Otherwise infer sensible
format options from the requested artifact without an intake questionnaire.

## Lifecycle

1. Obtain explicit generation intent.
2. Call `studio_create(..., confirm=True)` with selected `source_ids` when useful.
3. Poll `studio_status` until `completed`, `failed`, or the bounded wait expires.
4. Use `studio_revise` only for targeted slide changes; it creates a new artifact.
5. Download or export only when the user requests a local or Workspace artifact.

Research basis: `jacob-bd/notebooklm-mcp-cli` 0.8.7 at commit
`74e38de4c9966622d2906bb9b10295a7741dfe94` (MIT). This reference is a concise
Agent OS adaptation; live MCP schemas take precedence over the upstream guide.
