---
name: how
description: Explain how a subsystem or flow works by reading the real implementation (architecture, data flow, boundaries and the recommended home for new changes). Use for "how does X work" or "where should Y live".
---

# How it works

Build a clear, actionable mental model of a subsystem by reading the code directly (without editing files).

## What to cover

1. **Entry and path.** Where execution or data enters, which steps it goes through and what state it mutates or persists, citing real `file:line`.
2. **Boundaries and contracts.** Key types or schemas, which component owns each invariant and which external dependencies it touches.
3. **Placement decisions** (if the user asks where to put something): point to the module/layer that already concentrates that responsibility and which couplings to avoid.
4. **A short diagram** (Mermaid or text flow) only if it clarifies jumps between several modules or processes.

Explicitly mark any part that was not inspected or is inferred.

Adapted from `how` (cursor/plugins, pstack, MIT).
