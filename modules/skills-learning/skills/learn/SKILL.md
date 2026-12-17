---
name: learn
description: Record reusable lessons from daily work so every agent (Claude, Codex, agy) improves. Use when closing a task, after fixing your own mistake, when the user corrects the agent, or when you find something non-obvious about a tool, provider or workflow. Also check past lessons before delegating or splitting work.
---

# Learn

Your Wayslate home lives in `$WAYSLATE_HOME`. This skill is the cheap capture channel: writing a lesson takes seconds. Distilling lessons into skill changes is done by the user with `/improve`.

## When to record

Record only if all three hold:

1. **Reusable**: it would help another task or another agent, not just this case.
2. **Verified**: there is evidence (command and output, file:line, a reproduced error), not a hunch.
3. **Not trivial**: it is not already in a skill or in `$WAYSLATE_HOME/library.md`.

Typical triggers: your own mistake and its cause; the user corrected the approach; a command, flag or path that did not behave as expected; which provider did better (or worse) at a kind of task; a skill that was missing or fired wrongly. For human corrections that invalidate active premises or plans, run `epistemic-reconcile` before calling `wayslate learn`.

## When NOT to record

- Interesting ≠ learning. Discard what is anecdotal to this case.
- Repeating an existing observation is a no-op (`wayslate learn` detects exact duplicates; for the rest, search first with `grep -ril <word> "$WAYSLATE_HOME/learning"`).
- A command that failed once is not a lesson: you need the cause.
- Never include credentials, tokens, passwords or private data. `wayslate learn` rejects text that looks like a secret value; if it rejects yours, follow the line it prints and rephrase instead of retrying the same text.
- What you learned **about the human as a person** (preferences, how they want to be assisted, their own rules) is not a generic lesson: it belongs in their private context repository (if they have one). Domain-specific work matters belong in the project's own repository.

## How

Write the lesson in English, whatever language you use with the human.

```bash
wayslate learn <short-slug> --provider <claude|codex|agy> --task <type> <<'EOF'
**What happened:** one line.
**Cause or finding:** one line.
**Next time:** one actionable line.
**Evidence:** command and output, or file:line.
EOF
```

It prints the file path and commits on its own. Then tell the user in one line, in their language (for example `Lesson recorded: <slug>`). If the command fails (`$WAYSLATE_HOME` missing, exit 3 for a secret-looking value), say so in one line and carry on: learning never blocks the work.

## When delegating

Before splitting work, read `$WAYSLATE_HOME/library.md` (strengths per provider) and search lessons of the same task type: `grep -ril "task: <type>" "$WAYSLATE_HOME/learning"`. Adjust who gets the work based on what was learned.
