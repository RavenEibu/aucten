# Transfer plan: skills and tools into Wayslate

Status: **plan for the owner's OK**, batch by batch. Date: 2026-12-17.
Rule: every piece enters through `MANIFEST.toml` with its source and commit, in English, generalized (no personal hosts, accounts or work systems), and passes `tools/manifest_check.py`. Only the owner's own work is copied; domain knowledge from work projects stays out.

## Sources and what happens to each

### A. Generic skills (agent-hub, owner's own) → `modules/skills-learning/skills/`

| Skill | Decision | Notes |
|---|---|---|
| learn, improve, skill-forge | **enter** (core of the learning module) | Paths become configurable (`WAYSLATE_HOME` instead of `~/agent-hub`) |
| plan-change, objective, diagnose, review-change, agent-retro, blast-radius, benchmark-checklist, how, why, tdd, unslop, handoff, grill, to-spec, principles, tune-prompt, create-verification | **enter** | Drop lesson ids that point to the personal hub; keep the rules they taught |
| providers | **enter, generalized** | Keep triage and delegation; drop account names and the personal fleet |
| herdr, infra-orchestrator | **excluded** | Personal fleet operations |
| 12 deprecated Spanish aliases | **excluded** | Personal transition only |
| Catalog (`mattpocock/skills`, `cursor/plugins` pstack, MIT) | **reference, not vendored yet** | Decide later whether the kit ships a catalog or only the mechanism; MIT notices must travel with any copy |

### B. Owner's tools (agent-hub `bin/`) → `tools/` under one CLI

| Tool | Becomes | Notes |
|---|---|---|
| hub-lesson | `wayslate learn` | Value-based secret filter included |
| hub-apply | `wayslate apply` | Commits every area it touches |
| hub-sync | `wayslate sync` | Links active skills into each provider; prunes only its own dangling links |
| hub-skills | `wayslate skills list/usage/activate/retire` | Usage reader per provider log format |
| hub-lang + humans.toml | `wayslate lang` + per-user `language` in the deployment contract | See `docs/i18n.md` |
| hub-goal | `wayslate goal` | Stop-hook formats for Claude, Codex and agy |
| hub-routing | `wayslate route-log` | Optional: model-choice audit |
| hub-where, hub-clients, agent-session, agy-profile | **excluded** | Personal fleet and accounts |

### C. Framework surfaces (ai-context, owner's own)

Already listed in `MANIFEST.toml` (14 surfaces). Lane K0 gives each of the 57 Gen10 surfaces a disposition; tools such as `route_context.py`, `context_lint.py`, `framework_evolution.py`, `framework_setup.py`/`workspace_mapper.py` (v1) and `pre_push_check.py` move in that pass.

### D. Team way-of-working (owner's own, built in a work repository) → `modules/team/`

The multi-user way of working was built by the owner inside a work repository; that tooling is the owner's work (owner decision 12, 2026-12-17; every commit of these tools is the owner's). It is **ported and generalized**: branch guard, single checkout, MR helper, receipts, write authorization, goal check, hooks, routing and lint. What was learned about that work domain itself (its systems, tasks, environments, customer data and domain rules) stays out. Each ported file is stripped of domain names and passes `tools/manifest_check.py`; tests come along with their fixtures rewritten as synthetic data.

### E. Project skills → excluded

`personal-notes-repo`, `creative-project`, `desktop-tool-*` and the work-domain skills belong to their projects. At most they inspire synthetic examples in `examples/`.

## Batches

| Batch | Content | Done when |
|---|---|---|
| 1 | A (generic skills, generalized) | skills in `modules/skills-learning/skills/`, manifest entries with source commit, `manifest_check` OK |
| 2 | B (single `wayslate` CLI from the hub tools) | CLI runs its own tests in a fresh checkout; secret filter and prune tests included |
| 3 | C (framework surfaces), following K0 | per-surface disposition recorded; tools pass their tests here |
| 4 | D (team module, ported and generalized) | tools and tests in `modules/team/`; no domain names, data or rules from the work domain |
| 5 | Dogfooding | the owner's agent hub runs on Wayslate instead of its own copies |

The personal hub keeps working throughout: Wayslate copies with provenance; the hub is not changed by these batches.
