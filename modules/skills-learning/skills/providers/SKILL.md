---
name: providers
description: Map of the three agents (Claude Code, Codex, agy/Antigravity), their own skills and strengths, to decide who should take a task. Use when delegating, splitting work between agents, orchestrating multiple agents, or for "who should do this".
---

# Providers and delegation

Every agent shares the generic Wayslate skills (`$WAYSLATE_HOME/skills/`: agent-retro, benchmark-checklist, blast-radius, claim-calibrate, compact-capsule, create-verification, diagnose, epistemic-reconcile, grill, handoff, how, improve, learn, local-model-run, objective, plan-change, principles, privacy-gate, promotion-review, providers, review-change, skill-forge, tdd, to-spec, tune-prompt, unblock-handoff, unslop, why, workspace-hygiene; plus module skills such as `cooperative-sync` when enabled). Strengths and the skill catalog: `$WAYSLATE_HOME/library.md`.

## Who is good at what

- **Claude Code**: orchestration, design, hard multi-file work, final review, connectors (GitLab, Drive, Slack, Notion, Linear, Atlassian, Datadog, PagerDuty), browser/desktop. Own skills: engineering:* (architecture, code-review, debug, deploy-checklist, documentation, incident-response, standup, system-design, tech-debt, testing-strategy), code-review, simplify, security-review, docs, docx, pdf, pptx, xlsx, google-workspace, dataviz, deep-research, claude-api, loop, schedule, computer-use, chrome-browser.
- **Codex**: mechanical, scoped implementation, sandboxed by default, low token use, separate quota, data analysis and reports, images. Own skills: imagegen, openai-docs, review-agent, skill-installer; plugins data-analytics (build-dashboard, build-report, kpi-reporting, metric-diagnostics, visualize-data, report-to-pdf...), openai-templates (artifact-template-*), google-drive, pages, sites.
- **agy**: sweeping and bulk reading, cheap parallelism (subagents/swarm), exploration, Google stack; also offers Claude and GPT-OSS models. Own skills: native_swarm, swarm_monitor, swarm_pane, swarm_narrator, automation, run-workflow, generative_ui, mcp-app-development, permissioned-github, antigravity_guide.

## Rules of thumb

1. A 1–2 file change or a design decision: do it in the current session.
2. Large reading/search where only the conclusion matters: agy.
3. Scoped implementation with clear acceptance criteria, or data/reports: Codex.
4. Independent tasks: launch several in parallel and merge the results.
5. Final review of another agent's output: Claude (`review-change`).
6. Always ask for a short report (conclusion, files touched, what it verified).
7. Verify every reviewer finding before fixing: independent read-only reviews catch real bugs in most passes and also produce occasional false positives.

## Triage: is this the right model?

When starting a non-trivial task (more than one question or a small edit), before executing, write one line:

`Triage: <type> · risk <low|high> · current <provider:model:level> → <ok | down to X | up to X | split>`

| Type | Default | Go up to (only if…) |
|---|---|---|
| `mechanical` (grep, renames, formatting, log summaries) | agy Hydrogen or Codex Sol | never |
| `explore` (file:line map, multi-repo) | agy Hydrogen | Neon: 10+ scattered files, long logs |
| `multimodal-web` (screenshots, PDF, external docs) | agy Hydrogen | Neon: high volume or cross synthesis |
| `impl-scoped` (clear acceptance criteria, scripts, data) | Codex Sol | Astra: cross dependencies |
| `debug` | Codex Sol | Astra: intermittent or unknown cause; Opus after 2 failed attempts |
| `impl-broad` (several files, implicit criteria) | Claude Sonnet | Opus: open design |
| `design-risk` (architecture, permissions, storage/filesystems, credentials, infra) | Claude Opus | — |
| `review` | the provider that did NOT write it | Opus or Astra if the change is risky |

High risk = touches permissions, data, production, other machines, or the acceptance criteria are unclear.

What to do per verdict:

- **ok**: execute.
- **down to X**: if the mechanical part can be separated and delegation is available in your environment, delegate it without asking, with a closed brief; otherwise mention it in one line and continue.
- **up to X**: do not escalate on your own (it spends the scarcest quota). Say it in one line and ask; meanwhile, read-only.
- **split**: multi-stage task → explore (agy) → criteria (Claude) → implement (Codex or Claude) → cross review. One writer per checkout.

When closing the task, log the result (seconds, never blocks):

```bash
wayslate route-log log --model claude:opus-5.5:med --type design-risk --risk high \
  --first-try yes --verdict ok [--escalation "from sonnet after 2 failures"] [--note "..."]
```

Verdict: `ok`, `oversized` (a smaller model would have done) or `undersized` (it slipped, rework or rescue). Judge it on evidence (attempts, rework), not impressions. `wayslate route-log summary` shows hit rates per type and model; `/improve` uses it to tune this table.

The strengths are provisional (2026 blog posts, no own measurements). If the user's experience contradicts them, experience wins: update `$WAYSLATE_HOME/library.md` and this skill.

## Launching and delegating agents

Launch and coordinate other agents through whatever orchestration your environment provides (native subagents, an IDE/workspace orchestrator, or isolated terminal sessions). Keep one writer per checkout or worktree, run exploratory and review tasks in read-only or sandboxed modes where available, and never approve trust prompts, hooks, or elevated permissions on the user's behalf—if a delegated agent blocks waiting for human approval, report it and stop.

- Before delegating or after a problem: `grep -ril "task: <type>" "$WAYSLATE_HOME/learning"` and the `learn` skill.
- Write briefs to other agents in English; ask them to report to the human in the human's language (`wayslate lang`).
