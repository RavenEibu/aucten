# core

Provider-neutral core policies and templates for an Wayslate repository.

## Files

| File | Role |
|---|---|
| `AI_BOOTSTRAP.template.md` | Starter bootstrap written into a new repository by `init` |
| `DISCOVERY_ROUTING.md` | Deterministic discovery ladder, route selection, and stop conditions |
| `SAFE_WRITE.md` | Mutation mechanics, format rules, and pre-create hygiene after authorization |
| `CONVENTIONS.md` | Project layout, durable-memory rules, status vocabularies, and consistency invariants |

## `AI_BOOTSTRAP.template.md` placeholders

When initializing a repository, replace these placeholders:

- `{{project_name}}` — display name of the repository or workspace
- `{{owner}}` — human or team owning the repository
- `{{language}}` — language of the repository's project files (for example `en`, `es-AR`, or `auto`; generic framework rules remain English)
- `{{entry_files}}` — default startup files loaded after the bootstrap (for example `README.md` and `context.md`, or `CONTEXT.toml`)
