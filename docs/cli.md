# Aucten CLI

Aucten runs on Python 3.11 or later and uses the standard library only (zero third-party runtime dependencies). Git is optional for local or cloud-drive workflows and required for applying patches, skill proposals, or PR-reviewed team mode.

## Installation

```sh
# Recommended: isolated one-command install (bundles core rules, contracts, templates, skills, and replay fixtures)
pipx install .          # or: uv tool install .

# Editable install for developing on Aucten itself
pip install -e .

# Or run directly from a checkout without installing
./tools/bin/aucten --help
```

With `tools/` on `PYTHONPATH`, the equivalent entry point is `python3 -m aucten`. Use `aucten <command> --help` for full option details.

## Command overview (26 commands)

| Group | Commands |
|---|---|
| **Everyday (4)** | `start`, `ask`, `learn`, `check` |
| **Setup & rules** | `init-home`, `init`, `onboard`, `preflight`, `sync`, `lang` |
| **Skills & learning** | `skills`, `review`, `apply`, `route-log`, `goal`, `index` |
| **Routing, slicing & diagnostics** | `route`, `slice`, `doctor`, `discover` |
| **Governance & safety** | `privacy-check`, `plan`, `handoff-check`, `thread`, `clean`, `replay` |

## Start in one command (`aucten start`)

New users only need one command:

```sh
aucten start ~/my-project
```

`aucten start [REPO]` asks four plain-language questions (name, preferred language, project name, solo or team) and runs `init-home`, `sync`, `init`, `deployment.json` creation, knowledge-root registration, `index build`, and `check` in one pass. Pass `--yes` (and optional `--name`, `--owner`, `--language`, `--mode solo|team`, `--no-sync`) for non-interactive use.

## Initialize and configure a home

Set `AUCTEN_HOME` to the directory that holds your context. The default is `~/.aucten`.

```sh
export AUCTEN_HOME="$HOME/context"
aucten init-home
git -C "$AUCTEN_HOME" init
git -C "$AUCTEN_HOME" add config .gitignore
git -C "$AUCTEN_HOME" commit -m "Initialize Aucten home"
```

`init-home` creates `rules/`, `skills/`, `catalog/`, `learning/inbox/`, `learning/applied/`, `learning/proposals/`, `learning/decisions/`, and the starter configuration below, and seeds `rules/core.md`, `rules/user.md`, `rules/AGENTS.md`, skills, the catalog, and `library.md` from the kit (pass `--no-seed` to skip seeding). It preserves existing files so your `rules/user.md` and custom skills are never overwritten. The starter `.gitignore` excludes local locks, goal state, and the derived index under `.aucten-state/`. Add that entry to your ignore rules if you already have a `.gitignore`.

## Attach Aucten to a project repository

`aucten init REPO --name NAME --owner OWNER [--language TAG] [--entry FILE ...]` writes `AI_BOOTSTRAP.md`, thin provider adapters (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`), `CONTEXT.toml`, `context.md`, and starter `templates/` into a project repository without overwriting existing files.

```sh
aucten init /path/to/my-project --name "My Project" --owner "Sam" --language auto
```

Set each user's language in `config/humans.toml`. Use a BCP 47 tag or `auto`, which means to reply in the user's language.

```toml
[default]
language = "auto"

[humans.sam]
name = "Sam"
language = "es-AR"
```

`aucten lang [--human LOGIN] [--json]` resolves the explicit login, then `AUCTEN_HUMAN`, then `AGENT_HUMAN`, then the OS login. It uses the user's language, the configured default, or `auto`, in that order. JSON includes the login, display name, and language.

In `config/providers.toml`, set `skills_dir` and `session_log_dirs` per provider. Paths support `~` and environment variables. Relative paths are based on the Aucten home. Add custom provider tables or set `enabled = false` to disable a provider.

| Provider | Default skill directory | Default session logs |
|---|---|---|
| `claude` | `~/.claude/skills` | `~/.claude/projects` |
| `codex` | `${CODEX_HOME}/skills` or `~/.codex/skills` | `${CODEX_HOME}/sessions` or `~/.codex/sessions` |
| `gemini` | `~/.gemini/antigravity-cli/skills` | None |

```toml
[providers.codex]
skills_dir = "~/agents/codex/skills"
session_log_dirs = ["~/agents/codex/sessions"]

[providers.gemini]
enabled = false
```

## Capture and apply changes

- `aucten learn SLUG [--provider PROVIDER] [--task TYPE]` reads a Markdown lesson from standard input. An identical body in the inbox or applied lessons makes the command a no-op. Suspected secret values produce exit status 3 and input line numbers. A lesson stays in the inbox when its Git commit fails.
- `aucten apply PATCH` accepts a path or a filename under `learning/proposals/`. It checks the patch against the home worktree and index, commits the full patch, and refreshes provider links. It moves proposals from the home into `learning/applied/` in the same commit. Start with a clean index and clean tracked files. A sync warning means the commit succeeded and links still need attention.
- `aucten sync [--only PROVIDER] [--dry-run]` links active directories that contain `SKILL.md`. It creates provider directories when needed and prunes only dangling links whose resolved targets are direct children of this home's `skills/`. Existing destinations that conflict with active skills are reported and preserved.

```sh
aucten learn document-checks --provider codex --task impl-scoped < lesson.md
aucten apply review-notes.patch
aucten sync --only codex --dry-run
```

## Manage skills

- `aucten skills list [--catalog]` lists active skills and optionally the catalog.
- `aucten skills usage [--days N]` counts invocation markers, slash commands, and references to `SKILL.md` in recent Claude and Codex JSONL sessions. It selects files by modification time, so it can count older entries from recently updated logs. The counts are approximate.
- `aucten skills activate CATALOG_PATH [--name NAME]` proposes copying a catalog skill to `skills/`. Reactivating from `catalog/retired/` proposes a move.
- `aucten skills retire NAME` proposes moving an active skill to `catalog/retired/`.

Activation and retirement write a patch to `learning/proposals/`. Review it and pass the printed filename to `aucten apply` to change the skill directories.

```sh
aucten skills list --catalog
aucten skills activate mattpocock/engineering/code-review --name review-checklist
aucten skills usage --days 30
```

## Verify a project goal

`aucten goal set CONDITION --check COMMAND [--max N] [--timeout SECONDS]` registers a check in the current Git worktree or current directory. The check runs through the platform's shell from that project directory. The defaults are eight hook attempts and a 300-second timeout.

`aucten goal check` runs the check and records its output and result. It returns 0 on success, 1 when the check fails, and 2 if there is no goal. Use `aucten goal status` to see the condition and last result and `aucten goal clear` to remove the goal.

```sh
aucten goal set "The CLI test suite passes" --check "python3 -m unittest discover -s tests"
aucten goal check
aucten goal status
```

Configure the provider's stop hook to run `aucten goal stop-hook --format agy|claude|codex`, selecting one format. It reads a JSON event with an optional `cwd`. A failed check emits a reason with `"decision":"continue"` for agy or `"decision":"block"` for Claude and Codex. Malformed events, unexpected errors, canceled sessions, satisfied goals, and exhausted goals return `{}` so the session can stop.

## Audit model routing

`aucten route-log log` appends a JSON record to `learning/routing.jsonl`. `--model` uses `provider:model:level`. The choices for `--type` are `mechanical`, `explore`, `multimodal-web`, `impl-scoped`, `debug`, `impl-broad`, `design-risk`, and `review`. Use `low` or `high` for `--risk`, `yes` or `no` for `--first-try`, and `ok`, `oversized`, or `undersized` for `--verdict`. Optional `--escalation` and `--note` record context.

```sh
aucten route-log log --model codex:example:medium --type impl-scoped --risk low --first-try yes --verdict ok
aucten route-log summary --days 14
```

## Retrieve repository evidence

Run `aucten index build` after configuring source roots. Use `aucten ask "question"` to assemble a cited context pack and `aucten ask --check answer.txt` to validate the answer. [Configuration, shared exports and budgets](knowledge.md)

## Deterministic slicing for long capsules (`aucten slice`)

Read-only Markdown outline and exact literal extractor built for bounded-context and `27B` local models. It ignores YAML frontmatter and fenced code blocks, emits verified line bounds and SHA-256 digests, never summarizes, and fails closed (exit `3`) with a sub-outline instead of silently truncating when `--max-bytes` is exceeded.

```sh
# 1. Inspect headings, line ranges, and byte sizes first
aucten slice START_WITH_AI.md --outline

# 2. Extract exact literal sections by title, slug, 'Parent > Child' path, or #index
aucten slice context.md --section GOAL --section NEXT
aucten slice START_WITH_AI.md --section "#3" --max-bytes 2000

# 3. Extract an exact 1-based line range or stop before child subheadings (--shallow)
aucten slice context.md --lines 1:35
aucten slice docs/cli.md --section "Installation" --shallow --json
```

## Full-environment diagnostics (`aucten doctor`)

Read-only semantic diagnostics covering repository health, `$AUCTEN_HOME`, BYO-Storage connector manifests, and multi-user `.git/aucten-team.toml` state. Vendored third-party inactive skill catalogs (`catalog/`, `modules/skills-learning/catalog/`) are excluded from broken-link noise.

```sh
# Check current project (links, duplicates, budgets, connectors, team state, UTF-8/LF)
aucten doctor .

# Check project AND $AUCTEN_HOME (rules/core.md, rules/user.md, humans.toml, provider symlinks)
aucten doctor . --home
aucten doctor . --home-dir ~/custom-aucten --json
```

## Diagnostics, governance, onboarding, and lifecycle

- `aucten onboard`: resumable multi-stage project onboarding emitting `deployment-v2` and deterministic `L0-L4` blueprints (F-015, #15).
- `aucten preflight`: topology-aware new-user readiness check for `INDIVIDUAL_WORK` and `GIT_REVIEWED_TEAM` (#13).
- `aucten route [--root DIR] (--query TEXT | --project ID | --check)`: deterministic `CONTEXT.toml` project and task routing (F-024).
- `aucten slice FILE [--outline | --section QUERY ... | --lines START:END] [--shallow] [--max-bytes N] [--json]`: deterministic, read-only Markdown capsule outline and literal section extractor with verified line ranges and SHA-256 digests (refuses silent truncation when `--max-bytes` is exceeded).
- `aucten check [REPO] [--json]`: unified read-only check running manifest, routing, lint, and semantic doctor gates.
- `aucten doctor [REPO] [--home] [--home-dir PATH] [--json]`: read-only semantic context doctor checking dangling links (excluding vendored third-party catalogs), duplicate IDs, stale indexes, capsule budgets, upstream lock, BYO-Storage connector manifests and inline secrets, multi-user `.git/aucten-team.toml` hooks/branches/worktrees, `$AUCTEN_HOME` health (`--home`), and cross-platform UTF-8/LF hygiene (F-017, F-037).
- `aucten discover --root PATH [--max-depth N] [--max-files N]`: approved-root bounded discovery emitting enrollment candidates only (F-027).
- `aucten privacy-check ...`: provenance-preserving privacy projection keeping commits/hashes intact while aliasing locators and redacting secrets (#18).
- `aucten plan --policy FILE --env FILE --task FILE`: lowest-sufficient execution plan and worker provenance without mandatory `SeatContext` (#12).
- `aucten handoff-check MANIFEST`: four-part active blocker handoff preflight (F-036).
- `aucten review (list|nominate|decide|history)`: steward review triage and decision receipts for learning candidates (F-016).
- `aucten thread (start|pause|resume|fork|join|block|supersede|list)`: project-bound task thread lifecycle (F-028).
- `aucten clean (--plan|--apply)`: explicit exact-file ephemeral workspace cleanup with promote-readback verification (F-033).
- `aucten replay [DIR] [--json]`: behavioral replay harness over canonical sanitized fixtures (F-029).
