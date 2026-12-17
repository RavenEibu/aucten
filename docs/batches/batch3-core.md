# Batch 3 (core docs, contracts, and templates)

Provenance record for framework core documentation, JSON Schema contracts, optional private-state schema, and starter templates transferred into Wayslate.

- **Source repository:** `ai-context` (read-only)
- **Source commit:** `f410dcb1ea954333cc06bb631c51b1fa5c748974`
- **Branch:** `kit/batch3-core`
- **Scope:** docs, contracts, and templates only (`MANIFEST.toml` untouched; Python tools come in a later pass)

## File mapping

| Target file | Source path in `ai-context` | Source commit | Notes |
|---|---|---|---|
| `core/AI_BOOTSTRAP.template.md` | `AI_BOOTSTRAP.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `init` template with `{{project_name}}`, `{{owner}}`, `{{language}}`, `{{entry_files}}`; preserves routing, authority/evidence precedence, freshness/checkpoint honesty, safe-write, and human-governed learning mechanics |
| `core/DISCOVERY_ROUTING.md` | `DISCOVERY_ROUTING.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized English contract; tightened wording; removed work/domain examples |
| `core/SAFE_WRITE.md` | `SAFE_WRITE.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized English contract; integrated pre-create hygiene and content classification; dropped generation/PR history and personal repo refs |
| `core/CONVENTIONS.md` | `CONVENTIONS.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized English conventions; replaced personal notes repo boundary with optional `modules/private-state/`; provider-neutral learning wording |
| `core/README.md` | *(updated for batch 3)* | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Lists core files and documents `AI_BOOTSTRAP.template.md` placeholders |
| `contracts/work-context.schema.json` | `framework/contracts/work-context.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `$id` to `https://wayslate.invalid/contracts/...`; added English descriptions |
| `contracts/deployment-v2.schema.json` | `framework/contracts/deployment-v2.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `$id`; added English descriptions; added optional `project_language` and optional `users[].language` (BCP 47 tag or `"auto"`, per `docs/i18n.md`); generalized `coordination.user_branch_prefix` from a legacy Spanish constant to a pattern with default `"user/"` |
| `contracts/durable-delta.schema.json` | `framework/contracts/durable-delta.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `$id`; added English descriptions |
| `contracts/environment.schema.json` | `framework/contracts/environment.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `$id` and title (`ExecutionEnvironment`); added English descriptions |
| `contracts/evolution.schema.json` | `framework/contracts/evolution.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generalized `$id`, `channel_id` (pattern with default `wayslate-framework-evolution`), and `source.repository` (owner/repo pattern); added English descriptions |
| `contracts/README.md` | *(updated for batch 3)* | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Lists all 5 contracts and JSON validation command |
| `modules/private-state/seat-context.schema.json` | `framework/contracts/seat-context.schema.json` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Moved to optional adapter module; generalized `$id`; added English descriptions |
| `modules/private-state/README.md` | *(updated for batch 3)* | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Short README documenting optional per-user private-state adapter scope |
| `templates/project-context.md` | `templates/project-context.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generic English project context starter |
| `templates/project-readme.md` | `templates/project-readme.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generic English project agent-profile starter (normalized `PENDING_VALIDATION`) |
| `templates/task-artifacts.md` | `templates/task-artifacts.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generic English artifact index; removed tracker-specific local path |
| `templates/task-context.md` | `templates/task-context.md` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Generic English task resume capsule; replaced tracker name with `Issue tracker` |
| `templates/README.md` | *(updated for batch 3)* | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | Lists starter templates and usage |

## Open questions for integration

1. **Schema `$id` namespace:** All schemas currently use `https://wayslate.invalid/...` (RFC 2606 reserved TLD) to avoid hardcoding a personal or unowned domain. Confirm whether to keep `wayslate.invalid` or adopt another URI namespace.
2. **`deployment-v2.schema.json` `coordination.user_branch_prefix`:** Changed from the legacy Spanish constant to a regex-constrained string with `"default": "user/"` to remove Spanish and allow deployment configuration. Confirm whether `modules/team/` expects a strict `"const": "user/"` or a configurable prefix.
3. **`deployment-v2.schema.json` `users` shape:** Modeled optional per-user language as `users: [{ user_id, language }]` (matching the array style of `repositories` and `work_contexts`) plus optional top-level `project_language`. Confirm alignment with `wayslate lang` in batch 2.
4. **`evolution.schema.json` `gate07_waiver`:** Retained as an optional string field for compatibility with existing evolution payloads; confirm whether to keep, rename, or remove when porting `framework_evolution.py`.
