# AI Bootstrap: Household Budget and Operations

Owner: Jordan Rivera
Storage: Google Drive (`Wayslate/Household-Budget/`, non-Git)
Language: auto (respond in the human's language; keep standing rules clear and concise)

## Load first

1. Read `RULES.md` (standing owner-approved rules).
2. Read `CONTEXT.md` (active goals, constraints, and next steps).
3. Load a specific folder under `Tasks/<task-slug>/current.md` only when the request matches that task.
4. Read `SKILLS.md` only when a matching recurring workflow is triggered.
5. Inspect `PROPOSALS.md` only when reviewing or proposing durable rule or skill changes.

## Storage governance

- Mode: `PROPOSE_ONLY` for canonical rules and finalized ledgers (`storage-connector.json`).
- After every material turn, update `CONTEXT.md` (or the active `Tasks/<task-slug>/current.md`) so the next session in any AI provider starts seamlessly.
- Never store bank passwords, card numbers, or OAuth tokens in any Markdown or JSON file.
- Save draft worksheets or checklists under `Tasks/<task-slug>/candidates/` until Jordan approves promoting them.
