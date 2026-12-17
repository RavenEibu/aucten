# Skills and learning module

Human-governed skills and continuous learning for Wayslate. Agents capture verified lessons as cheap candidates, distill them into patches, and never modify active skills directly; a human approves every change.

## Layout

| Path | Contents |
|---|---|
| `skills/<name>/SKILL.md` | Active generic skills synced into every configured provider |
| `catalog/` | Inactive third-party skills (MIT, pinned) that can be activated on demand |

In a user's Wayslate home (`$WAYSLATE_HOME`), the runtime layout adds:
- `skills/` — active skills linked into providers by `wayslate sync`
- `catalog/` — inactive and retired (`catalog/retired/`) skills
- `learning/inbox/` — newly captured lessons waiting for triage
- `learning/applied/` — processed lessons
- `learning/proposals/` — patch files awaiting human approval
- `config/humans.toml` — per-user settings, including preferred language

## Learning lifecycle

1. **Capture (`learn` skill / `wayslate learn`):** When closing a task, fixing a mistake, or receiving a correction, an agent records a reusable, verified, non-trivial lesson into `$WAYSLATE_HOME/learning/inbox/`. Secret-looking values are rejected before writing; capture failures never block the task.
2. **Distill (`/improve` skill):** Run manually by the user. Reads `$WAYSLATE_HOME/learning/inbox/*.md`, groups lessons by topic, checks existing skills and `$WAYSLATE_HOME/library.md`, inspects `wayslate skills usage` and `wayslate route-log summary`, builds minimal git patches in `$WAYSLATE_HOME/learning/proposals/`, and moves processed lessons to `learning/applied/`. Never edits `skills/` or `library.md` directly.
3. **Approve (`wayslate apply`):** The human reviews each proposal and applies accepted patches with `wayslate apply <patch>`. Applying commits the change and runs `wayslate sync` to refresh provider links.

```
agent work ──► learn (wayslate learn) ──► learning/inbox/
                                              │
                                          /improve
                                              │
                                              ▼
               learning/applied/ ◄── learning/proposals/*.patch
                                              │
                                    human: wayslate apply
                                              │
                                              ▼
                                     skills/ + library.md ──► wayslate sync
```

## Skill catalog and lifecycle

Skills earn their place by use:

- **Measure usage:** `wayslate skills usage --days 60` reports approximate skill usage from provider session logs.
- **Activate from catalog:** When a recurring need matches a vendored skill, inspect it with `wayslate skills list --catalog` and propose activation with `wayslate skills activate <source>/<path> [--name <name>]`.
- **Forge new skills (`skill-forge`):** When `/improve` groups 2+ lessons that no existing skill or catalog entry covers—or when the user explains the same procedure twice—create a new skill via a proposal, test it on a real case, and wire it with `wayslate apply` + `wayslate sync`.
- **Retire unused skills:** Active skills with zero usage over 60+ days and no recent lesson referencing them are proposed for retirement with `wayslate skills retire <skill>`, which moves them to `catalog/retired/` (never deletes). Skills marked `disable-model-invocation: true` are invoked manually and require explicit user confirmation before retiring.

## Language policy

- **Generic artifacts are in English:** all skills, lessons, proposals, and module docs are written in English so any person and any model can share them (see [`docs/i18n.md`](../../docs/i18n.md)).
- **Human interaction follows `wayslate lang`:** agents query `wayslate lang` (backed by `$WAYSLATE_HOME/config/humans.toml`) to respond in the human's preferred language (`auto` matches the language the user writes in).

## Active generic skills

| Skill | Invocation | Purpose |
|---|---|---|
| `agent-retro` | auto / manual | Audit agent rules files and skills for bloat, duplication, and lintable rules |
| `benchmark-checklist` | auto / manual | Seven-point checklist for performance measurements and model comparisons |
| `blast-radius` | auto / manual | Find non-grep impact of risky changes and prove key safety facts with code |
| `claim-calibrate` | auto / manual | Keep material claims at or below proven evidence layer, breadth, and contract wording |
| `compact-capsule` | auto / manual | Compact overgrown task/project capsules under L01–L10 laws with 10-question re-entry |
| `create-verification` | manual | Generate and test a local E2E verification skill for a project |
| `diagnose` | auto / manual | Reproducible-failure-first debugging and root-cause isolation |
| `epistemic-reconcile` | auto / manual | Classify human corrections, propagate invalidated premises, replay next step, catch recurrence |
| `grill` | manual | Decision-tree interview in rounds until shared understanding is reached |
| `handoff` | auto / manual | Compact a long thread into a redacted handoff document outside Git |
| `how` | auto / manual | Read-only architectural explanation of a subsystem from real code |
| `improve` | manual (`/improve`) | Distill inbox lessons into reviewable patches in `learning/proposals/` |
| `learn` | auto / manual | Record verified, reusable lessons into `learning/inbox/` via `wayslate learn` |
| `local-model-run` | auto / manual | Run `<=27B` local models with compact P0 prompts, early exit, 1-retry rollback, and state clearing |
| `objective` | auto / manual | Work toward a command-verified done condition via `wayslate goal` |
| `plan-change` | auto / manual | Classify risk, verify facts, dry-run, and review before modifying state |
| `principles` | auto / manual | Compact catalog of engineering principles and when each applies |
| `privacy-gate` | auto / manual | Typed privacy projection, registry union, secret-value scan, path masking, and public-prose check |
| `promotion-review` | auto / manual | Dual-view candidate triage, novelty and breadth checks, and terminal decision receipts |
| `providers` | auto / manual | Provider strengths, model triage table, `wayslate route-log` loop, and delegation |
| `review-change` | auto / manual | Read-only review split into Specification and Standards axes with evidence |
| `skill-forge` | auto / manual | Create, activate, and retire skills driven by lessons and usage |
| `tdd` | auto / manual | Red-green-refactor in vertical slices against public seams |
| `to-spec` | manual | Synthesize a settled discussion into a structured specification |
| `tune-prompt` | manual (`/tune-prompt`) | Sharpen a request with domain terms, raw sources, method, and verification |
| `unblock-handoff` | auto / manual | Active `BLOCKED != STOP` ladder, query-shape vs capability triage, and preflighted execution handoff |
| `unslop` | manual (`/unslop`) | Strip AI prose filler and hedging while keeping facts, code, and tone |
| `why` | auto / manual | Reconstruct why code or config exists from Git history, PRs, and docs |
| `workspace-hygiene` | auto / manual | Classify scratch/dirty state, promote with readback, clean worktrees safely, and sync canonical clones |

Module-scoped skills live in their own module (for example `cooperative-sync` in [`modules/team/skills/cooperative-sync/`](../team/skills/cooperative-sync/SKILL.md)).
