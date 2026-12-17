---
name: why
description: Explain why a piece of code, configuration or threshold is the way it is, reconstructing the decision from commit history, PRs and docs. Use for "why is it done like this" or when investigating past decisions.
---

# Why

Answer from the repository's history, not by guessing from the current code.

## Steps

1. **Trace the origin.** Use `git log -S`, `git log -L`, `git blame` and the commit/PR/ADR messages that introduced and changed the fragment.
2. **Find related context.** Read the docs, issues or benchmarks those commits cite.
3. **Separate facts from inferences.**
   - Quote real commits, dates, authors or text from the record.
   - Explicitly mark any interpretation of your own as an **inference**.
   - Say which questions the history leaves open when records are missing.

Adapted from `why` (cursor/plugins, pstack, MIT).
