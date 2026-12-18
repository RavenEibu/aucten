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

- **[CLI Reference (`docs/cli.md`)](cli.md):** All 26 commands including `wayslate doctor --home` and `wayslate slice`.
- **[Feature Coverage Matrix (`docs/features-matrix.md`)](features-matrix.md):** Full traceability from `F-001` to `F-038`, program issues `#12` to `#46`, and PR #4 adoption surfaces to code and tests.
- **[Brand Identity (`docs/brand/IDENTITY.md`)](brand/IDENTITY.md):** Monochrome marks, Latin motto, and visual guidelines.
- **[Static Docs Site (`site/`)](../site/index.html):** Searchable Ghostty-style documentation served via `.github/workflows/pages.yml`.
