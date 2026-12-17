# Skill library and delegation criteria

This file lives in your Wayslate home (`$WAYSLATE_HOME/library.md`) and is yours to edit. Agents read it before delegating and `/improve` proposes changes to it from your lessons.

Everything generic (rules, skills, lessons, tool messages) is written in **English**. Each person gets answers in their own language: `wayslate lang` prints it from `config/humans.toml` (`auto` = the language they write in). Project files follow each project's own language rules.

## 1. Active skills vs. catalog

- **Active** (`skills/`): linked into every provider by `wayslate sync`.
- **Catalog** (`catalog/<source>/<skill>/`): third-party skills kept as-is with their license and pinned commit (`catalog/<source>/SOURCE.md`). Not linked to any provider, so they cost no context.
- **Lifecycle** (`skill-forge`): measure with `wayslate skills usage`; `/improve` proposes `wayslate skills activate <catalog-skill>` when a case needs one and `wayslate skills retire <skill>` for skills unused for 60+ days (moved to `catalog/retired/`, never deleted). Both go through a proposal and `wayslate apply`.

## 2. Strengths per provider (for delegation)

Starting point from 2026 comparisons; replace it with your own evidence (`wayslate route-log summary`).

| Provider | Best for | Avoid for |
|---|---|---|
| Claude Code | Hard multi-file work, design, orchestration, review, fine-grained hooks and permissions, connectors | Cheap bulk reading, long mechanical tasks |
| Codex | Scoped mechanical tasks, sandboxed by default, low token use, data analysis and document templates, images | Ambiguous design decisions |
| agy (Antigravity) | Volume and cheap parallelism (subagents, fast models), exploration, Google stack | When traceability matters |
| Local models (27B and up) | Private data, offline work, cost-free routine passes | Long open-ended design; keep prompts short and situational |

Rule of thumb: orchestrate and decide with the strongest model; send bulk reading and sweeps to the cheapest capable one; send scoped implementation to a sandboxed coder; the final review comes from a different provider than the author.

## 3. Your setup

Record here what is specific to you (accounts, machines, where each agent runs, pinned versions), so agents stop rediscovering it.
