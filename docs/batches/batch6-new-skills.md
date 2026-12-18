# Batch 6: New skills provenance and verification

Provenance, generalization record, and proof walkthroughs for the nine skill candidates identified in [survey.md](survey.md#4-skill-candidates). All source repositories were inspected read-only; no domain data from `team-proving-ground` was carried over. `MANIFEST.toml` is not edited in this batch and is updated at integration time.

- **Branch:** `kit/batch6-new-skills`
- **Date:** 2026-12-17
- **Skills created:** 8 generic skills in `modules/skills-learning/skills/` + 1 team module skill in `modules/team/skills/cooperative-sync/`

## 1. Source repository HEADs

Neutral aliases follow [survey.md](survey.md).

| Source alias | HEAD commit | Commit timestamp |
|---|---|---|
| `ai-context` | `f410dcb1ea954333cc06bb631c51b1fa5c748974` | `2026-12-16 01:45:43 -0300` |
| `ai-framework-control` | `52f278b62ec49a763038f0087813f51f25f8018a` | `2026-12-16 22:25:05 -0300` |
| `team-proving-ground` | `b4627081af17e333cf4e4ee5679d333ac46ac8d9` | `2026-12-16 13:02:50 -0300` |
| `analyst-context` | `e462ff5f98bbb5758c45362cc40424ff4122254e` | `2026-11-20 12:27:50 -0300` |
| `personal-notes-repo` | `dc1d9a9f29ef9fe3a0976de8537f3136d61f29b5` | `2026-12-16 22:13:44 -0300` |
| `external-team-context` | `e28e10cbe4fb0da669693f3d12110d7e1d89bf47` | `2026-11-15 14:14:56 -0300` |
| `agent-hub` | `beef09e5368a8f23b987c6fafc5e25e5fcf1fffd` | `2026-12-16 22:48:29 -0300` |
| `local-agent-council-lab` | `3c8d3e290b19be235189cbd76507f508a5ed79dc` | `2026-11-04 16:10:26 -0300` |
| `sony-inzone-buds-linux` | `f4c661a8e546e3a5680c8240ff34a5822bd1312b` | `2026-12-16 20:57:09 -0300` |

## 2. Forged skills and provenance

| Skill | Target path | Lines | Related-skill pointer | Evidence sources (`alias:path`) |
|---|---|---:|---|---|
| `epistemic-reconcile` | `modules/skills-learning/skills/epistemic-reconcile/SKILL.md` | 38 | `learn/SKILL.md` | `ai-context:projects/ai-orchestration/correction-learning-and-epistemic-reconciliation.md` |
| `claim-calibrate` | `modules/skills-learning/skills/claim-calibrate/SKILL.md` | 41 | — | `team-proving-ground:system/policy/claim-calibration.md`, `ai-context:framework/evidence-layer-claims.md` |
| `unblock-handoff` | `modules/skills-learning/skills/unblock-handoff/SKILL.md` | 38 | — | `team-proving-ground:system/policy/blocker-resolution.md`, `ai-framework-control:features/active-blocker-protocol/FEATURE.md` |
| `promotion-review` | `modules/skills-learning/skills/promotion-review/SKILL.md` | 33 | — | `team-proving-ground:system/policy/knowledge-promotion.md`, `analyst-context:system/policy/learning-feedback-loop.md`, `personal-notes-repo:system/policy/learning-feedback-loop.md` |
| `compact-capsule` | `modules/skills-learning/skills/compact-capsule/SKILL.md` | 33 | — | `team-proving-ground:system/policy/semantic-compactness.md`, `team-proving-ground:system/policy/scc.md` |
| `cooperative-sync` | `modules/team/skills/cooperative-sync/SKILL.md` | 37 | — | `external-team-context:AGENTS.md`, `team-proving-ground:system/policy/cooperative-gitlab.md`, `team-proving-ground:system/policy/single-checkout.md`, `team-proving-ground:system/policy/mr-human-gate.md` |
| `workspace-hygiene` | `modules/skills-learning/skills/workspace-hygiene/SKILL.md` | 35 | `plan-change/SKILL.md` | `ai-context:projects/ai-orchestration/ephemeral-workspace-lifecycle.md`, `agent-hub:learning/applied/<sync-canonical-clones-lesson>` |
| `local-model-run` | `modules/skills-learning/skills/local-model-run/SKILL.md` | 33 | — | `local-agent-council-lab:docs/OPTIMAL_COUNCIL_ARCHITECTURE.md`, `ai-framework-control:docs/<27b-floor-notes>` |
| `privacy-gate` | `modules/skills-learning/skills/privacy-gate/SKILL.md` | 35 | `review-change/SKILL.md` | `ai-context:framework/provenance-preserving-privacy.md`, `agent-hub:bin/hub-lesson`, `agent-hub:learning/applied/<lesson-secret-filter-lesson>`, `agent-hub:learning/applied/<public-prose-unslop-lesson>`, `sony-inzone-buds-linux:CONTRIBUTING.md` |

All nine skills were checked against `skill-forge`: unique kebab-case names (no built-in command clash), explicit trigger descriptions, imperative checkable steps, known traps, `Do not` guardrails, `< 60` lines (33–41 lines), Wayslate CLI / `$WAYSLATE_HOME` references, and zero personal or work-specific names.

## 3. Proof walkthroughs

Each skill was walked through once against a concrete synthetic or live repository case before closing the batch.

1. **`epistemic-reconcile`** (synthetic correction case):
   - *Input:* An agent proposed editing three services (`auth`, `billing`, `search`) after assuming `search` owned token validation; the user replied "Actually `auth` owns token validation, and leave `billing` out of this change."
   - *Check:* Step 1 extracts two propositions (`auth` owns validation; exclude `billing`). Step 2 classifies the first as `NEW_FACT` (not `MODEL_REGRESSION`) and the second as `SCOPE_REFINEMENT`. Step 3 propagates into the active diagnosis and pending file list (drops `search` diagnosis and `billing` edits). Step 4 replays the next action and halts execution because `SCOPE_REFINEMENT != EXECUTION_APPROVAL`. Step 6 keeps the case local (no-op for `wayslate learn`).
2. **`claim-calibrate`** (synthetic design-summary audit):
   - *Input:* A draft summary claimed "The rate-limit fix is live in production and prevents retry storms across all API endpoints" backed only by a merged PR on `main` touching `/v1/login` and one unit test.
   - *Check:* Step 2 maps evidence to `SOURCE_OR_ARTIFACT_PRESENT` with breadth `flow`. Step 3 flags "is live in production" as `OVERSTATED` (`SOURCE != ACTIVE_RUNTIME`), "prevents retry storms" as `OVERSTATED` (source mechanism supports a `test hypothesis`, not `RUNTIME_EFFECT_CONFIRMED`), and "all API endpoints" as `OVERGENERALIZED`. Step 4 rewrites the sentence to: "Branch `main` implements rate limiting on `/v1/login` with unit-test coverage; deployment and runtime effect remain unverified."
3. **`unblock-handoff`** (synthetic query-timeout + remote-access blocker):
   - *Input:* A session investigating a failed job `job-8841` timed out scanning 30 days of logs over an authenticated API, and lacked SSH access to a staging host needed to read the worker config.
   - *Check:* Step 1 writes a concrete blocker packet. Step 3 separates the log timeout as `QUERY_SHAPE_TOO_BROAD` (preserves auth readiness, narrows query to `job-8841` instead of bumping timeout) and the staging host check as `EXECUTION_ENVIRONMENT_REQUIRED` (not `HUMAN_EVIDENCE_REQUIRED`). Step 4 assembles manifest + payload (`check_worker.sh`) + copy-ready runner prompt and verifies exact filename match in preflight before emitting `HANDOFF_READY`.
4. **`promotion-review`** (synthetic inbox triage):
   - *Input:* Two inbox items: (a) a one-off typo fix from a single PR (`LOW`), and (b) a repeated shell-quoting trap (`HIGH`, `AI_DETECTED`, deterministic SHA ID) contradicting an outdated note in an existing skill.
   - *Check:* Step 2 drops (a) as `TASK_SPECIFIC` and retains (b). Step 3 classifies (b) as `CONTRADICTS_EXISTING` (always surfaced) and prefers `UPDATE_EXISTING` over a new file. Step 4 checks `claim-calibrate` (`SUPPORTED`, breadth matches evidence) and routes to `$WAYSLATE_HOME` via `/improve` + `wayslate apply`. Step 5 presents a decision prompt without auto-promoting; acceptance and apply remain separate steps.
5. **`compact-capsule`** (synthetic 18 KB task capsule):
   - *Input:* A bloated `current.md` containing three pasted build logs, repeated intros, two contradictory status lines, and a truncated tail missing the authorization boundary.
   - *Check:* Step 1 confirms the original commit SHA is reachable in destination Git history. Step 2–3 replaces pasted logs with `evidence/` pointers, keeps one current status with superseded history linked, preserves full 40-char source SHA, and restores the explicit write-authorization boundary and one executable next action. Step 5 runs all 10 re-entry questions (marking inapplicable ones `NOT_APPLICABLE`) and Step 6 labels the result `STRUCTURALLY_VERIFIED / SEMANTIC_REENTRY_PENDING` until an independent reader checks it.
6. **`cooperative-sync`** (live read-only git check on this repo + synthetic merge gate):
   - *Input:* Tested read-only merge simulation on this repository (`git --version` -> `2.43.0`; `git merge-tree --write-tree HEAD origin/kit/0.10.0` -> clean tree `698ff35ad0722ca32a0410cd4bb5ed8592892a54`, exit `0`, zero worktree mutation) and walked through a synthetic MR where `main` advanced between challenge (`T1`) and merge (`T2`).
   - *Check:* Step 3 confirms non-mutating conflict simulation works on local Git without altering checkout or index. Step 5 blocks merge when `current_target_main (T2) != challenge_target_base (T1)`, requiring re-approval, and verifies the post-merge parentage check (`T + H`) plus the `CLIENT_FAIL_CLOSED_SERVER_ACL_UNVERIFIED` caveat.
7. **`workspace-hygiene`** (live worktree inventory + synthetic scratch closure):
   - *Input:* Ran `git worktree list` and `git status --short` in this checkout; walked through closing a task with a scratch folder holding both an exported benchmark CSV (sole copy) and temporary build artifacts, plus a canonical clone lagging 3 commits behind `origin`.
   - *Check:* Step 2 classifies the CSV as `PROMOTE_THEN_DELETE` and build artifacts as `DELETE_NOW`. Step 3 promotes the CSV and verifies readback before deleting only the exact owned path. Step 4 requires clean state and reachable refs before `git worktree remove` (no `--force`). Step 5 fast-forwards the canonical clone via `git fetch && git merge --ff-only`.
8. **`local-model-run`** (synthetic 27B coding task cascade):
   - *Input:* Implementing a Base64URL verifier with an existing pytest suite on a local quantized `<=27B` model with 16 GB VRAM.
   - *Check:* Step 1 budgets weights + KV cache + runtime buffers within 16 GB GPU VRAM and caps input to compact P0 core + spec (`< 12k` tokens). Step 2 runs single developer model in `bwrap --unshare-all` (holdout suite unmounted); on cycle-0 `binascii` padding failure, Step 4 checkpoints best score, permits 1 traceback repair with cleared reasoning state (Step 5), and escalates to an Architect/Arbiter pass on cycle-1 persistence instead of a destructive 2nd blind retry. Step 6 logs outcome via `wayslate route-log log`.
9. **`privacy-gate`** (live CLI + repository check + synthetic provenance check):
   - *Input:* Ran `python3 tools/manifest_check.py` on this tree (`OK: 14 surfaces, 57 gen10 dispositions, 0 problems`) and tested `./tools/bin/wayslate learn` in a disposable `/tmp` `$WAYSLATE_HOME` with (a) a bare keyword (`"Discussing token rotation policy without values."`) and (b) a secret-like assignment (`api_key = sk-...`). Also walked through typed projection of a record containing a commit SHA plus a private hostname.
   - *Check:* Bare keyword was accepted; secret-like value failed closed with exit `3` (`REJECTED: possible secret value on input lines 1`) without echoing the value or writing a file. Typed projection preserved the commit SHA untouched while aliasing the hostname and stripping defensive NDA disclaimers via `unslop`.

## 4. Index and pointer updates

- Updated the active generic skills table in [modules/skills-learning/README.md](../../modules/skills-learning/README.md) (+8 generic skills and a one-line pointer to `modules/team/skills/cooperative-sync/`).
- Updated the shared skills list in the first paragraph of [modules/skills-learning/skills/providers/SKILL.md](../../modules/skills-learning/skills/providers/SKILL.md).
- Added one-line pointers in [learn/SKILL.md](../../modules/skills-learning/skills/learn/SKILL.md) (`-> epistemic-reconcile`), [plan-change/SKILL.md](../../modules/skills-learning/skills/plan-change/SKILL.md) (`-> workspace-hygiene`), and [review-change/SKILL.md](../../modules/skills-learning/skills/review-change/SKILL.md) (`-> privacy-gate`).
