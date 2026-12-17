# Batch 1: Generic skills provenance

Provenance record for porting the owner's generic skills into `modules/skills-learning/skills/` (Transfer plan, section A). `MANIFEST.toml` is updated separately at integration time.

- **Source repository:** `agent-hub` (owner's hub)
- **Source commit:** `1846f32f96b5894fac8c3586e2c047bfd1719f32`
- **Target directory:** `modules/skills-learning/skills/`
- **Date:** 2026-12-17

## Ported skills (21)

| Skill | Source path (`agent-hub`) | Target path | Upstream credit | Generalization summary |
|---|---|---|---|---|
| `agent-retro` | `skills/agent-retro/SKILL.md` | `modules/skills-learning/skills/agent-retro/SKILL.md` | `retro`, `writing-for-agents` (mattpocock/skills, MIT); `correct` (cursor/plugins, pstack, MIT) | Replaced `hub-lang` with `wayslate lang` |
| `benchmark-checklist` | `skills/benchmark-checklist/SKILL.md` | `modules/skills-learning/skills/benchmark-checklist/SKILL.md` | `benchmark-checklist` (cursor/plugins, pstack, MIT) | Already generic |
| `blast-radius` | `skills/blast-radius/SKILL.md` | `modules/skills-learning/skills/blast-radius/SKILL.md` | `blast-radius` (cursor/plugins, pstack, MIT) | Already generic |
| `create-verification` | `skills/create-verification/SKILL.md` | `modules/skills-learning/skills/create-verification/SKILL.md` | `create-verification-skill` (cursor/plugins, pstack, MIT) | Already generic |
| `diagnose` | `skills/diagnose/SKILL.md` | `modules/skills-learning/skills/diagnose/SKILL.md` | `diagnosing-bugs` (mattpocock/skills, MIT); `principle-attack-the-premise`, `principle-fix-root-causes` (cursor/plugins, pstack, MIT) | Dropped personal lesson ID and `infra-orchestrator` reference; kept general rules |
| `grill` | `skills/grill/SKILL.md` | `modules/skills-learning/skills/grill/SKILL.md` | `grilling` / `grill-me` (mattpocock/skills, MIT) | Replaced `hub-lang` with `wayslate lang` |
| `handoff` | `skills/handoff/SKILL.md` | `modules/skills-learning/skills/handoff/SKILL.md` | `handoff` (mattpocock/skills, MIT) | Removed work-specific handoff reference; replaced personal handoff path with `$WAYSLATE_HOME/handoffs/`; replaced `hub-lang` with `wayslate lang` |
| `how` | `skills/how/SKILL.md` | `modules/skills-learning/skills/how/SKILL.md` | `how` (cursor/plugins, pstack, MIT) | Already generic |
| `improve` | `skills/improve/SKILL.md` | `modules/skills-learning/skills/improve/SKILL.md` | — (owner's own) | Replaced `~/agent-hub` with `$WAYSLATE_HOME`; mapped hub commands to `wayslate` CLI; dropped hub user and lesson IDs while keeping patch-safety rules |
| `learn` | `skills/learn/SKILL.md` | `modules/skills-learning/skills/learn/SKILL.md` | — (owner's own) | Replaced `~/agent-hub` with `$WAYSLATE_HOME` and `hub-lesson` with `wayslate learn`; removed personal host, person name, personal repo, and lesson ID |
| `objective` | `skills/objective/SKILL.md` | `modules/skills-learning/skills/objective/SKILL.md` | — (owner's own) | Mapped `hub-goal` to `wayslate goal` and `hub-routing` to `wayslate route-log` |
| `plan-change` | `skills/plan-change/SKILL.md` | `modules/skills-learning/skills/plan-change/SKILL.md` | — (owner's own) | Dropped all personal lesson IDs, hub owner example, and `hc` command reference; generalized storage/filesystem wording; kept all operational rules |
| `principles` | `skills/principles/SKILL.md` | `modules/skills-learning/skills/principles/SKILL.md` | `principle-*` (cursor/plugins, pstack, MIT) | Already generic |
| `providers` | `skills/providers/SKILL.md` | `modules/skills-learning/skills/providers/SKILL.md` | — (owner's own) | Kept strengths, rules of thumb, triage table, and `wayslate route-log` loop; updated shared skill list; dropped accounts, profiles, `hc`/herdr launch details, and personal fleet; added generic orchestration paragraph |
| `review-change` | `skills/review-change/SKILL.md` | `modules/skills-learning/skills/review-change/SKILL.md` | `code-review` (mattpocock/skills, MIT); `interrogate` (cursor/plugins, pstack, MIT) | Already generic |
| `skill-forge` | `skills/skill-forge/SKILL.md` | `modules/skills-learning/skills/skill-forge/SKILL.md` | — (owner's own) | Replaced `~/agent-hub` with `$WAYSLATE_HOME`; mapped `hub-skills`, `hub-apply`, `hub-sync`, `hub-lang` to `wayslate` CLI |
| `tdd` | `skills/tdd/SKILL.md` | `modules/skills-learning/skills/tdd/SKILL.md` | `tdd` (mattpocock/skills, MIT); `tdd`, `test-behavior-not-implementation` (cursor/plugins, pstack, MIT) | Already generic |
| `to-spec` | `skills/to-spec/SKILL.md` | `modules/skills-learning/skills/to-spec/SKILL.md` | `to-spec` (mattpocock/skills, MIT) | Already generic |
| `tune-prompt` | `skills/tune-prompt/SKILL.md` | `modules/skills-learning/skills/tune-prompt/SKILL.md` | `sharpen`, `reframe` (cursor/plugins, pstack, MIT) | Already generic |
| `unslop` | `skills/unslop/SKILL.md` | `modules/skills-learning/skills/unslop/SKILL.md` | `unslop` (cursor/plugins, pstack, MIT) | Dropped personal lesson ID; kept rule |
| `why` | `skills/why/SKILL.md` | `modules/skills-learning/skills/why/SKILL.md` | `why` (cursor/plugins, pstack, MIT) | Already generic |

## Excluded from `agent-hub/skills/`

- `herdr`, `infra-orchestrator` — personal fleet operations.
- 12 deprecated Spanish aliases (`afinar-prompt`, `aprender`, `como`, `crear-verificacion`, `diagnosticar`, `mejorar`, `objetivo`, `planificar`, `porque`, `proveedores`, `retro-agentes`, `revisar-cambio`) — personal transition only.
