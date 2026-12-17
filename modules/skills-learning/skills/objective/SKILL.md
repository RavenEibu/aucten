---
name: objective
description: Work toward a verifiable objective without stopping before it holds, the same way in Claude, Codex and agy, with `aucten goal` as the shared check. Use for "/goal", "keep going until…", "don't stop until X passes" or long tasks with a clear done condition.
---

# Objective

An objective is **a condition plus a command that proves it**. The command decides, not the model's impression, so the bar is the same across the three providers.

## 1. Set it

```bash
aucten goal set "<condition in one sentence>" --check "<command that exits 0 only when it holds>" --max <N>
```

- The condition is observable: "`pytest -q tests/auth` passes", "`curl -sf host/health` answers", not "the code is tidy".
- The command checks the real state (tests, `grep` over output, a query), not that "the agent said it finished". Run it once before starting: it must fail.
- `--max` (default 8) is the budget of checks. For small tasks, 3–5.
- If the condition cannot become a command, say so and agree on an observable check with the user before setting it.

The objective applies to the project (git root or current folder). `aucten goal status` shows it; `aucten goal clear` removes it.

## 2. Hook it per provider

- **agy**: nothing else needed. The global `Stop` hook (`~/.gemini/config/hooks.json`) runs `aucten goal stop-hook`: if the check fails, the agent continues with the command output as guidance.
- **Claude Code**: also `/goal <condition> and \`aucten goal check\` exits 0`. Its evaluator reads the conversation: run `aucten goal check` and leave the output visible. The global `Stop` hook also runs `aucten goal stop-hook --format claude`.
- **Codex**: use its native Goal with the same condition if available; its `Stop` hook runs once the human approves it in the TUI. Otherwise run the loop in step 3 by hand.

## 3. Loop

1. Work on the next concrete step.
2. Run `aucten goal check` and read the output.
3. If it fails, the output says what is missing: attack that, do not repeat the same thing. Two attempts in a row with the same error → use the `diagnose` skill.
4. Never declare it done without an `aucten goal check` that exited 0 in this turn.

## 4. Blocked

Stop and say so, instead of burning quota, when:
- `--max` was reached;
- something only the user can give is missing (credentials, a decision, VPN, a machine powered on);
- meeting it would require leaving the requested scope or a high-level change under `plan-change` without the user's OK.

Report: **BLOCKED**, what is missing, what was tried and the last `aucten goal check` output. Then `aucten goal clear` (or keep it if the user will unblock it).

## 5. Close

One line with the condition, the last `aucten goal check` result and the attempt in which it held. Log it with `aucten route-log log` like any task.
