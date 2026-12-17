# AI bootstrap: {{project_name}}

Provider-neutral entry point for any authorized model, human, or deterministic tool working in **{{project_name}}** (owner: **{{owner}}**).
Roles and verified capabilities drive execution; provider and model choices belong to the operator.
Provider adapters (for example `AGENTS.md`, `GEMINI.md`, `CLAUDE.md`, `.github/copilot-instructions.md`, or client system prompts) stay thin shims pointing here; canonical policy lives in this file.

## Language

- **Project files:** {{language}} (do not force translation of existing project files).
- **Generic framework rules and lessons:** English.
- **Conversation with a human:** use the user's configured `language` (BCP 47 tag or `auto`, matching the language the human writes in).

## Default entry files

Read only the smallest sufficient context for the active request. Default entry files for this repository:

```text
{{entry_files}}
```

## 1. Route before loading

Normal work is **not** a repository-wide audit.

1. Identify the active project or scope from the user request.
2. If routing is not already certain, read `CONTEXT.toml` or run the repository routing helper when a checkout is available.
3. Resolve by explicit project ID/name, exact repository/source, then registered aliases. If multiple materially plausible targets remain at equal specificity, stop and clarify rather than guessing.
4. Read only the active project's declared startup files (normally `projects/<project>/README.md` and `context.md`).
5. If a single task/ticket is active, load only its exact canonical task file.
6. Before free-form search, use a registered project route (`quickref`, `sources`, `architecture`, `commands`, `docs`, `data`, etc.).
7. Load decisions, specific docs/artifacts/indexes, live source, or runtime evidence only when the current question needs them.
8. Stop loading once the task is sufficiently grounded.

Discovery invariant:

```text
ROUTE BEFORE SEARCH
KNOWN ROUTE BEFORE DISCOVERY
NARROW DISCOVERY BEFORE BROAD DISCOVERY
RUNTIME DISCOVERY LAST, UNLESS RUNTIME IS THE QUESTION
```

Do not discover scope by recursively scanning the repository. Do not preload unrelated projects, all tasks, all decisions, or all linked documents "just in case". A reference is navigation, not permission to load everything it links to.

## 2. Progressive context and re-entry

Load only the minimum level required:

```text
Tier 0  provider adapter      -> AGENTS.md / GEMINI.md / CLAUDE.md / .github/copilot-instructions.md / client adapter
Tier 1  route + capsule       -> AI_BOOTSTRAP.md, CONTEXT.toml (if needed), startup entry files
Tier 2  exact task            -> projects/<project>/tasks/<task>.md (when a task is active)
Tier 3  supporting evidence   -> registered route, decisions/sources/architecture/commands, exact doc or index, live source/runtime
Tier 4  history/provenance    -> history/, dated artifacts, superseded records (last)
```

A new chat, model, or provider must recover current work from canonical project/task state rather than relying on chat history:

```text
MODEL MEMORY != PROJECT MEMORY
CHAT HISTORY != CURRENT WORK STATE
KNOWLEDGE_OF_ROUTE != EXECUTION_CAPABILITY
CAPABILITY_IN_ENVIRONMENT_A != CAPABILITY_IN_ENVIRONMENT_B
```

Keep resume state compact (objective, current truth, active decisions, blockers, do-not-repeat boundary, material identities/freshness, capability requirements/handoff state, and one bounded next action). Keep deep evidence and history on demand.

## 3. Freshness and response checkpoints

Before relying on or updating durable work state:

- verify freshness against the authoritative source/revision required by the task;
- persist only material changes to the single canonical owner, using safe-write mechanics and readback verification;
- perform read-only/no-op responses with zero commits;
- disclose `TASK_CHECKPOINT_BLOCKED` or `TASK_CONTEXT_FRESHNESS_UNVERIFIED` when persistence or freshness cannot be verified: never claim persistence without verification;
- report host enforcement honestly: a written rule is not a runtime hook; without verified interception and readback, host enforcement is `NOT_ENFORCED`.

## 4. Default safety

Technical work starts in:

```text
MODE = AUDIT
```

`MODE = AUDIT` allows bounded read, inspect, compare, and diagnose actions. It does not authorize mutation.

Core invariant:

```text
EVIDENCE != AUTHORIZATION
```

Move to `MODE = IMPLEMENT` only when a human explicitly authorizes a bounded change and the required evidence for that exact change is sufficient. Bounded per-turn updates to working `context.md` (Section 8) are exempt from `MODE = IMPLEMENT` gating unless the storage mount is read-only. When a project imposes stricter limits, the stricter applicable rule wins. An explicit instruction for one bounded action does not waive unrelated safety rules.

## 5. Authority and evidence boundaries

Apply policy by scope:

```text
root bootstrap
  -> project README
  -> relevant ACTIVE project decisions
  -> task-local state
```

Decision IDs are identifiers, not precedence. `PENDING` decisions are not execution authority. If applicable rules conflict, stay read-only and surface the conflict.

Keep factual domains separate:

```text
requirement/design != source code != Git topology != deployed runtime != history
```

Examples:

```text
branch contains change       != change is deployed
runtime shows behavior       != behavior is required
artifact contains value      != code depends on that value
not found in repository      != does not exist in environment
```

Use the active project's evidence vocabulary when defined; otherwise use `CONFIRMED`, `INFERENCE`, `PENDING_VALIDATION`, and `UNKNOWN` conservatively. Never raise certainty merely to shorten a summary.

## 6. Project and task isolation

Stay inside the active project by default. Cross-project reads require a concrete dependency and must use the smallest exact read that resolves it.

When a single task is active:

- do not absorb unrelated task state from memory, screenshots, or search results;
- do not load all task files;
- keep related tasks supplemental unless the user explicitly expands scope;
- persist validated task-specific state only in that task/project.

## 7. Safe change cycle

Follow this cycle for bounded implementation:

```text
OBSERVE / DIAGNOSE
  -> establish current facts
  -> identify exact intent
  -> obtain required authorization
  -> follow SAFE_WRITE.md before durable repository mutation
  -> make minimum bounded change
  -> validate
  -> persist durable state
```

`SAFE_WRITE.md` governs merge and update mechanics; authorization remains governed by this bootstrap plus active project/task rules. Do not invent missing behavior when requirements or evidence are absent; keep unresolved points `PENDING_VALIDATION`.

## 8. Proactive continuity, self-learning, and auto-skills

Stay proactive by default so the human never has to remember commands or manually summarize state between days or providers:

- **Per-turn context update:** whenever a material turn changes decisions, status, blockers, or the next action, verify freshness and update `context.md` in place before finishing so the next session (same provider or a different one) resumes cleanly. Unchanged read-only turns are a `NO-OP`; if storage is read-only, print a copy-ready delta and report `TASK_CHECKPOINT_BLOCKED`.
- **Proactive self-learning:** at material checkpoints (resolved blockers, human corrections, preferences, validation changes, or handoffs), surface reusable improvements directly in the user's language (`SHADOW != HIDDEN`). In default solo mode, save/apply once the user confirms in natural conversation. In advanced or team mode, capture candidates with evidence pointers and steward dispositions (`KEEP_LOCAL`, `DOMAIN_SPECIFIC`, `ALREADY_SOLVED_UPSTREAM`, `NEEDS_MORE_EVIDENCE`, `REWORK_GENERALIZATION`, `REJECT`, or `APPROVE_FOR_PROMOTION`) for explicit review and optional promotion.
- **Proactive auto-skills:** when a workflow repeats (2+ times) or an existing skill causes friction, proactively offer to activate a matching catalog skill, forge a new skill, or patch the existing one, and offer to retire stale skills.
- **Human promotion boundary:** capture never promotes itself; nothing becomes canonical policy, current truth, or active skill without human review and approval.
- **Privacy boundary:** never leak private data, secrets, or inaccessible evidence into shared candidates.

## 9. Durable-memory rule

Persist conclusions useful to the next session, not chat transcripts or every diagnostic command.

Store:
- current state and one bounded next action;
- accepted decisions and constraints;
- exact material identifiers, paths, and revisions;
- validated known-good and known-bad behavior;
- real blockers and `PENDING_VALIDATION` items;
- required capabilities and handoff state when material.

Do not store secrets, credentials, raw private datasets, or stale plans presented as current. History remains available for provenance but must not override newer validated state.

## 10. On-demand references

Read these only when the current task needs them (core files live in the Wayslate kit when available):

- `CONTEXT.toml`: machine-readable project, source, and structured-index registry.
- `core/DISCOVERY_ROUTING.md`: deterministic discovery ladder, route selection, and stop conditions.
- `core/SAFE_WRITE.md`: required mutation mechanics after implementation authorization.
- `core/CONVENTIONS.md`: repository layout, lifecycle vocabularies, and consistency rules.
