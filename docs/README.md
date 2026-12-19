# Wayslate Documentation

Choose the path that matches how you use Wayslate. Every level builds on the same files and rules.

## 1. Getting Started

| Goal | Read first |
|---|---|
| Start with any AI chat (Google Drive, Notion, Dropbox, local folder; no terminal) | [`START_WITH_AI.md`](../START_WITH_AI.md) and [`examples/personal-gdrive/`](../examples/personal-gdrive/README.md) |
| Install the CLI (`pipx` / `uv tool` / `pip`) and run `wayslate start` | [`docs/cli.md`](cli.md) |
| Browse synthetic reference workspaces (personal, team, creative, CAD) | [`examples/README.md`](../examples/README.md) |

## 2. Core Model & Architecture

| Topic | Document |
|---|---|
| Universal standing baseline rules (`rules/core.md`) | [`core/CORE_RULES.md`](../core/CORE_RULES.md) |
| Per-turn continuity loop, auto-learning, auto-skills, and multi-user surfaces | [`core/PROACTIVE_LOOP.md`](../core/PROACTIVE_LOOP.md) |
| Pluggable storage backends (`wayslate-storage-connector/v1`) and MCP bindings | [`core/STORAGE_CONNECTORS.md`](../core/STORAGE_CONNECTORS.md) |
| Execution modes (`CHAT_ONLY` to `HYBRID`), privacy presets, and 27B local floor | [`core/EXECUTION_TOPOLOGY.md`](../core/EXECUTION_TOPOLOGY.md) |
| Progressive context routing (`CONTEXT.toml`) | [`core/DISCOVERY_ROUTING.md`](../core/DISCOVERY_ROUTING.md) |
| Gen11 adaptive context compiler & rule cards | [`core/CONTEXT_COMPILER.md`](../core/CONTEXT_COMPILER.md) |
| Evidence, freshness, source coherence, privacy projection, safe writes | [`core/README.md`](../core/README.md) |

## 3. Retrieval, Languages & Teams

| Topic | Document |
|---|---|
| Local SQLite FTS5 / BM25 index and cited context packs (`wayslate index`, `wayslate ask`) | [`docs/knowledge.md`](knowledge.md) |
| English canonical rules + per-user automatic language detection (`wayslate lang`) | [`docs/i18n.md`](i18n.md) |
| Cooperative per-user Git branches, hooks, receipts, and human merge gates | [`modules/team/README.md`](../modules/team/README.md) |
| Release rollout updater for registered consumer repositories (`wayslate rollout`) | [`docs/rollout.md`](rollout.md) |

## 4. Reference & Traceability

- **[CLI Reference (`docs/cli.md`)](cli.md):** All 33 commands including `wayslate mcp`, `wayslate doctor --home`, and `wayslate slice`.
- **[Feature Coverage Matrix (`docs/features-matrix.md`)](features-matrix.md):** Full traceability from `F-001` to `F-038`, program issues `#12` to `#46`, and PR #4 adoption surfaces to code and tests.
- **[Brand Identity (`docs/brand/IDENTITY.md`)](brand/IDENTITY.md):** Monochrome marks, Latin motto, and visual guidelines.
- **[Static Docs Wiki (`site/`)](../site/docs.html):** Complete, searchable user manual served via `.github/workflows/pages.yml`.

## 5. Documentation Scope (Repository vs. Website Wiki)

Wayslate maintains a strict, intentional boundary between **canonical repository documentation** and the **website wiki**:

| Surface | Primary Audience | Role &amp; Scope | Rules |
|---|---|---|---|
| **Repository** (`README.md`, `START_WITH_AI.md`, `SKILLS_INDEX.md`, `core/`, `modules/`, `contracts/`, `docs/`, `examples/`, `templates/`) | AI assistants (via local checkout or `raw.githubusercontent.com`), contributors, CI checks | Single source of truth for normative rules, protocols, JSON Schemas, CLI/MCP contracts, runnable synthetic examples, and release history (`CHANGELOG.md`). | Concise, machine-readable, Markdown/JSON-first, verified by `tests/` and `tools/manifest_check.py`. |
| **Website Wiki** (`site/index.html`, `site/docs.html`, `site/enterprise.html`, `site/js/docs-data.js`) | End users, evaluators, teams onboarding to Wayslate | Complete, searchable, VS Code-style user manual explaining every concept, workflow, skill (35 active + 99 catalog), CLI command (33), MCP tool (13), deterministic tool (36 + 10 team), storage connector, contract (23), and example workspace with practical "when and how to use" guides. | Always grounded in repository truth; never invents divergent rules or contradicts `core/` or `contracts/`. |

When adding or changing a feature in Wayslate, update the canonical repository surface first (`core/`, `contracts/`, `docs/cli.md`, `SKILLS_INDEX.md`), then update the corresponding wiki page in `site/js/docs-data.js`.
