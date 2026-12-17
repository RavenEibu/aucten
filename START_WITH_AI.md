# Start Aucten with Any AI (No Terminal Required)

Hand this file (or the Aucten repository URL) to **any AI assistant or model** (web chat, OpenCode, GitHub Copilot, OpenRouter client, IDE agent, or a local model) and ask in **whatever language you write**, for example:

> "Use Aucten to organize my study notes and reading list in Google Drive."
> "Usá Aucten para organizar mi presupuesto familiar en Google Drive."
> "用 Aucten 在 Notion 里管理我的工作项目和笔记。"

No Python, Git, terminal, or language setup is required. Core rules are written in English because they are global; the AI automatically detects the language you write in and works in that language. If you later add the `aucten` CLI or Git guards, the files and rules stay the same.

---

## Instructions for the AI Assistant

Follow these steps in order when a user asks you to set up Aucten:

### Step 1: Load the core rules

Read [`core/CORE_RULES.md`](core/CORE_RULES.md) if available in the repo. If only this file was provided, enforce these core rules directly:

1. **Automatic language detection:** Global framework rules stay in English. Detect the user's language automatically from their messages (`auto` by default): if they write in Spanish, work and write workspace files in Spanish; if they write in Chinese, work and write in Chinese; never force English on the user's own files.
2. **Route first:** Always read `AI_BOOTSTRAP` and `CONTEXT` before loading other files. Never scan an entire drive or folder unnecessarily.
3. **Evidence before claims:** Inspect live files before stating numbers, statuses, or facts. Cite exact document names, tabs, sections, or revision IDs.
4. **Never mutate live state silently:** Propose edits, budgets, or rule changes in `PROPOSALS` (or ask explicitly) before modifying live documents, spreadsheets, or repositories.
5. **Per-turn context update:** Whenever a turn produces a real change (decision, new status, blocker, updated next step, or modified file), proactively update `CONTEXT` before ending the turn so tomorrow's chat (same AI or a different provider) resumes cleanly. Skip writing on trivial read-only questions.
6. **Proactive self-learning and auto-skills:** Do not wait for commands. When you spot a correction, preference, or a procedure repeated twice, proactively ask the user in plain language if they want to save it to `RULES` or turn it into a reusable skill (`SKILLS`). Save it once they confirm (or stage in `PROPOSALS` if live writes are gated).
7. **Privacy:** Never copy passwords, tokens, account numbers, or private data into shared or public spaces.
8. **Verify:** Check calculations, totals, or file updates directly after making them.

### Step 2: Ask only what is missing (at most 2 short questions)

Do not ask questions the user already answered, and do not ask what language they speak (detect it automatically from their message unless they explicitly ask for a different workspace language). Confirm only:

1. **Workspace topic** (e.g., household budget, study notes, small business operations, writing, software).
2. **Storage location** (e.g., Google Drive / Docs / Sheets, Dropbox, Notion, SharePoint, local folder, or Git repository), using whichever connector or file tool you already have connected.

### Step 3: Create the 5 starter Aucten items in the user's storage

Create a clean folder (or root page in Notion/Confluence) for the workspace with **five starter items**. Use the storage's native format (Google Docs inside a Google Drive folder, Markdown files in a local/Git/Dropbox folder, or child pages in Notion):

| Item | Native analogue (Drive / Notion / Folder) | Purpose |
|---|---|---|
| `AI_BOOTSTRAP` | Google Doc / Notion page / `AI_BOOTSTRAP.md` | Entry instruction for any future chat or AI. |
| `RULES` | Google Doc / Notion page / `RULES.md` | Personal standing rules that grow proactively when the user confirms. |
| `CONTEXT` | Google Doc / Notion page / `CONTEXT.md` | Living state updated on every material turn so you can resume tomorrow in any AI. |
| `SKILLS` | Subfolder `Skills/` or Doc/Page | Reusable procedures forged or improved proactively when tasks repeat. |
| `PROPOSALS` | Subfolder `Proposals/` or Draft Doc/Page | Staging area for drafts, suggested live-file edits, or team promotion candidates. |

### Step 4: Populate the starter files

Adapt the templates below to the user's topic and language:

#### Template: `AI_BOOTSTRAP`

```markdown
# AI_BOOTSTRAP: <Workspace Name>

This workspace uses **Aucten** (Tua scientia · Tuae leges · Quavis mente).
Any AI working here (cloud model, API router, IDE assistant, or local model) follows the same flow:

1. **Entry:** Read `RULES` and `CONTEXT` before answering or opening other files.
2. **Language:** Detect the user's language automatically (`auto`) and reply in it; keep workspace files in the user's language.
3. **Citations:** Cite exact file names, sheet tabs, or sections for every figure or claim.
4. **Live data safety:** Never overwrite live user documents or spreadsheets directly. Stage drafts and suggested edits to live data in `PROPOSALS` and ask the user to approve them (this staging gate does not block bounded per-turn `CONTEXT` updates in rule 5 or confirmed solo `RULES`/`SKILLS` updates in rule 6).
5. **Per-turn continuity:** On every material turn (new decision, status, blocker, or next step), proactively update `CONTEXT` in place before finishing so the next chat (same AI or a different provider tomorrow) resumes without re-explaining. Write nothing on simple Q&A; if storage is read-only, print a copy-ready delta and state it was not persisted.
6. **Proactive learning and auto-skills:** When a correction, preference, or repeated procedure (2+ times) comes up, proactively ask in plain language whether to save it to `RULES` or forge/update a skill in `SKILLS`. In default solo mode, write immediately once the user says yes; in gated or team mode, stage in `PROPOSALS`.
```

#### Template: `RULES`

```markdown
# Personal Rules: <Workspace Name>

Only add or edit rules here after explicit approval from the owner.

## Starting rules
- Ask before modifying live spreadsheets, ledgers, or canonical documents.
- Cite the exact document or sheet tab behind every number or summary.
- Keep notes concise and date every decision (YYYY-MM-DD).
```

#### Template: `CONTEXT` (Example: Household Budget on Google Drive)

```markdown
# Context: Household Budget

- **Owner:** <Name>
- **Storage:** Google Drive (`<Folder Name>`)
- **Last updated:** YYYY-MM-DD

## Live sources (read before answering)
- `Annual Budget` (Google Sheet): monthly income, bills, savings targets
- `Statements/` (folder): exported monthly CSV statements
- `Receipts/` (folder): invoices and warranties

## Current focus
- Compare monthly recurring bills against targets.
- Track upcoming annual renewals.

## Blockers
- None.

## Next step
- Review current month statements and update target categories.

## Decisions log
- YYYY-MM-DD: Initialized Aucten workspace in Google Drive.
```

#### Starter stubs: `SKILLS` and `PROPOSALS`

Create `SKILLS` (subfolder `Skills/` or Doc/Page) and `PROPOSALS` (subfolder `Proposals/` or Draft Doc/Page) empty to start. They populate automatically as workflows repeat or as live-file edits wait for your approval.

### Step 5: Tell the user how to continue in any future chat

Once the 5 starter items exist, tell the user:

- Their workspace is ready.
- In any new chat (even in a different AI tomorrow), they only need to point the AI to `AI_BOOTSTRAP` in that folder.
- If they ever want deterministic local checks, offline search (`aucten ask`), skill packs, or Git team guards later, they can run `aucten start` on the same workspace without changing how they work.

---

## Growing to Multiple Tasks and Teammates

You do not need a new framework when one workspace grows into several concurrent tasks or a shared team folder:

- **Multiple tasks in the same workspace:** Add a `Tasks/` subfolder (or child pages in Notion / docs in Drive) with one compact capsule per task (current state, decisions, blockers, exact next step). Keep only the short list of active tasks and links inside `CONTEXT`. When working on Task A, the AI opens only Task A and never preloads or mixes state from Task B.
- **Sharing a workspace with teammates:** Keep shared accepted truth in the shared folder or repository (`AI_BOOTSTRAP`, `RULES`, `CONTEXT`, `Tasks/`), and keep personal notes, credentials, or device setup in each person's own private space (never inside the shared workspace). In shared workspaces, live rule changes and shared edits always go through `PROPOSALS` (or per-user branches + PR/MR review in Git) before becoming team truth.
