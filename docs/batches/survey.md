# Framework learning survey

Inventory and extraction report across all owner repositories on GitHub, GitLab, and local agent infrastructure. All sources were inspected read-only.

> **Sanitization policy:** Work-domain, employer, customer, personal-hostname, user-specific, and non-English repository or file names are replaced with neutral aliases (`team-proving-ground`, `work-product-repo`, `work-private-seat`, `local-llm-benchmark`, `external-team-private-seat`, `personal-notes-repo`, `owner-profile`, `owner-portfolio`, `emergency-family-guide`, `strategic-leadership-notes`). No domain data, tickets, credentials, or hostnames are included.

## 1. Inventory summary

| Platform / Source | Total surveyed | Active | Archived / Deletion-scheduled | Notes |
|---|---:|---:|---:|---|
| GitHub (owner account) | 37 | 36 | 1 | Includes `wayslate`, context repos, labs, tools, and public apps |
| GitHub (collaborator/org) | 2 | 2 | 0 | `external-team-context` and `external-team-app`; 10 unrelated external/university repos excluded as out-of-scope |
| GitLab (personal + work group) | 5 | 3 | 2 | `team-proving-ground`, `work-product-repo`, `work-private-seat`, plus 2 scheduled-for-deletion legacy mirrors |
| Local-only infrastructure | 1 | 1 | 0 | Canonical `agent-hub` on host storage (newer than its GitHub backup repo) |
| **Total** | **45** | **42** | **3** | 39 GitHub + 5 GitLab + 1 local hub |

## 2. Full repository inventory

### 2.1 Context, governance, and hub repositories

| Repo | Platform | Visibility | Kind | What was read | Learnings extracted |
|---|---|---|---|---|---|
| `wayslate` | GitHub | private | context | `AI_BOOTSTRAP.md`, `README.md`, `MANIFEST.toml`, `docs/transfer-plan.md`, `docs/i18n.md`, `tools/manifest_check.py` | `AI-01`, `AI-03`, `SL-07`, `SL-08`, `PR-02`, `PR-06` |
| `ai-context` | GitHub | private | context | `AI_BOOTSTRAP.md`, `DISCOVERY_ROUTING.md`, `SAFE_WRITE.md`, `CONVENTIONS.md`, `EVOLUTION_CAPTURE.md`, `projects/ai-orchestration/decisions.md` (D001–D036), `framework/*.md` (all active/candidate specs), `projects/ai-orchestration/{durable-learning-and-resume,correction-learning-and-epistemic-reconciliation,ephemeral-workspace-lifecycle,automatic-gates-20261027}.md`, `projects/local-llm-ollama/*`, `tools/` and `clients/genx/` trees | `CR-01..CR-04`, `CR-08..CR-11`, `CR-13`, `AE-01..AE-12`, `SW-01`, `SW-02`, `SW-04..SW-08`, `LG-01`, `LG-07..LG-09`, `TW-01`, `TW-02`, `TW-08`, `TW-09`, `AI-02`, `AI-05`, `LM-06`, `MP-01`, `MP-02`, `MP-04..MP-06`, `PR-01`, `PR-03`, `PR-04`, `PR-06` |
| `ai-framework-control` | GitHub | private | context | `decisions/*` (`ADR-001`, `ADR-004`), `architecture/*`, `extraction/*`, `roadmap/current.md`, `proving-grounds/*`, `features/registry.json`, `features/upstream-evolution-coverage.json`, `state/checkpoints/owner-decisions-20261216.json`, `<27b-floor-notes>` | `CR-06`, `CR-07`, `CR-15`, `LG-01`, `LG-06`, `LG-10`, `TW-01`, `LM-01`, `LM-02`, `MP-01` |
| `team-proving-ground` | GitLab | private | context | Way-of-working files only (`system/policy/{cooperative-gitlab,single-checkout,mr-human-gate,write-authorization,knowledge-promotion,context-growth-and-retention,semantic-compactness,scc,blocker-resolution,claim-calibration,cross-os-tooling}.md`, `system/routing/retrieval.md`, `system/skills/README.md`, objective skill, `system/tools/` list); zero domain data read | `CR-05`, `CR-07`, `CR-13`, `CR-14`, `CR-17`, `AE-01`, `AE-03`, `SW-03`, `LG-03`, `TW-03..TW-07`, `AI-05`, `AI-06`, `PR-07` |
| `personal-context-repo` | GitHub | private | context | `AI_BOOTSTRAP.md`, `system/policy/learning-feedback-loop.md`, `system/policy/authority-and-privacy.md` (mechanics only; no personal data) | `CR-03`, `AE-08`, `LG-02`, `LG-05`, `LG-09`, `PR-01`, `PR-02` |
| `analyst-context` | GitHub | private | context | `system/policy/authority-and-ownership.md`, `system/policy/learning-feedback-loop.md`, repo file tree | `AE-10`, `LG-03`, `LG-04`, `LG-10` |
| `creative-project-context` | GitHub | private | context | `AI_BOOTSTRAP.md`, `AGENTS.md`, `skills/` tree (creative-project authority/routing mechanics only) | Authority separation by artifact layer (`AE-02` corroboration), multi-AI role routing (`MP-01` corroboration) |
| `external-team-context` | GitHub (org) | private | context | `AI_BOOTSTRAP.md`, `AGENTS.md`, `system/` tree | `TW-02`, `TW-06` (origin of cooperative user-branch + receipt + `merge-tree` fleet observer) |
| `workspace-control` | GitHub | private | context | `AI_BOOTSTRAP.md`, `decisions/ADR-001`, file tree | `CR-04..CR-06`, `TW-10` |
| `agent-hub` (live local + GitHub backup) | Local / GitHub | local / private | context | `library.md`, `rules/AGENTS.md`, `rules/CLIENT.md`, all `learning/applied/*.md`, core `skills/*/SKILL.md` (`learn`, `improve`, `skill-forge`, `providers`, `plan-change`, `review-change`, `agent-retro`, `handoff`, `objective`, `benchmark-checklist`), `bin/*` (`hub-lesson`, `hub-apply`, `hub-routing`, `hub-goal`, etc.) | `CR-09`, `CR-12`, `AE-13..AE-15`, `SW-09..SW-12`, `LG-02`, `LG-04`, `LG-05`, `LG-11`, `SL-01..SL-08`, `TW-07`, `TW-10`, `AI-01..AI-08`, `MP-03..MP-06`, `PR-04`, `PR-05` |
| `agent-skills` | GitHub | private | context | `README.md`, skill directory layout (precursor subset of `agent-hub/skills/`) | `SL-02` corroboration (superseded by live `agent-hub` + `docs/transfer-plan.md`) |
| `personal-notes-repo` | GitHub | private | context | Directory listing, `personal-notes/llm-quantization-learnings.md`, `cheatsheets/ai-orchestration-mental-model.md` | `LM-06`, worker contract compression (`AI-05` corroboration) |
| `specula-docs` | GitHub | private | context | `AGENTS.md`, `LEARNINGS.md`, file tree | Isolation rules (`dbus-run-session`, PID-only cleanup), explicit license/code verification, separating historical agent briefs from active rules (`AI-04` corroboration) |
| `external-team-private-seat` | GitHub | private | context | `README.md`, directory tree (mechanics only) | Physical-location boundary for private seat state (`PR-02` corroboration) |
| `work-private-seat` | GitLab | private | context | Inventory/visibility check only; private contents excluded | Confirms optional private-seat boundary (`TW-01`) |
| `emergency-family-guide` | GitHub | private | context | `<sources-and-validation-doc>` (verification-table pattern only) | Separating confirmed facts, evidence, and verification gaps in handoff docs (`AE-10` corroboration) |

### 2.2 Tool, lab, and infrastructure repositories

| Repo | Platform | Visibility | Kind | What was read | Learnings extracted |
|---|---|---|---|---|---|
| `local-agent-council-lab` | GitHub | private | tool | `README.md`, `docs/RESULTS.md`, `docs/OPTIMAL_COUNCIL_ARCHITECTURE.md`, tree | `LM-03..LM-05`, `LM-07`, `LM-08` |
| `local-llm-benchmark` | GitHub | private (archived) | tool | `AI_BOOTSTRAP.md`, `README.md`, tree | `AE-08`, parallel non-overlapping area sharding (`TW-02` / `CR-04` corroboration), `0 tests != PASS` (`AE-12` corroboration) |
| `herdr-team` | GitHub | private | tool | `README.md`, tree | `TW-09` (ACK/HANDOFF/CLOSE deterministic harness, XDG local state outside shared Git) |
| `infra-ansible` | GitHub | private | tool | `docs/` listing, `<gpu-dense-vs-moe-comparison>` | `LM-07`, `SW-09`, `AE-15` (via `agent-hub` applied lessons) |
| `scripts` | GitHub | private | tool | Directory listing | Utility script inventory only; no unique framework learnings |
| `asus-fan-control-driver` | GitHub | public | tool | `CONTRIBUTE.md`, tree | Narrow hardware permission boundaries and `set -euo pipefail` shell hygiene (`SW-09` corroboration) |
| `asus-microphone-mute-light-driver` | GitHub | public | tool | Directory listing | Standard public driver structure; no unique framework learnings |
| `asus-micmute-key-led-driver` | GitHub | public | tool | Directory listing | Superseded predecessor driver; no unique framework learnings |
| `chocolate-cli` | GitHub | public | tool | Directory listing | Standard CLI layout; no unique framework learnings |
| `photo-organizer` | GitHub | private | tool | Directory listing | Single-script personal utility; no unique framework learnings |

### 2.3 Application, web, and theme repositories

| Repo | Platform | Visibility | Kind | What was read | Learnings extracted |
|---|---|---|---|---|---|
| `work-product-repo` | GitLab | private | app | Top-level `README.md` directory map only (read-only product boundary) | Confirms read-only separation between context repos and operational product source (`AE-01`) |
| `specula` | GitHub | private | app | Directory listing | Companion code repo to `specula-docs` (`CR-04` separation of docs vs code) |
| `markdown-editor` | GitHub | private | app | Top-level layout, `HANDOFF.md` (lines 1–80) | Capturing explicit design invariants and UI/parity status in a single `HANDOFF.md` (`CR-09` corroboration) |
| `creative-project-web` | GitHub | private | app | `AGENTS.md`, tree | Cross-provider specialist routing via `delegate_task` (`MP-01` / `MP-04` corroboration) |
| `external-team-app` | GitHub (org) | public | app | `CONTRIBUTING.md`, GitHub metadata, tree | `candidate -> shadow -> validated -> promoted` learning governance in public app README/contributing (`LG-01` corroboration) |
| `gnome-scale-duel` | GitHub | public | app | `CONTEXT.md`, tree | `MP-06` (explicitly documenting sandboxed vs live-session verification gaps in `CONTEXT.md` for local handoff) |
| `sony-inzone-buds-linux` | GitHub | public | app | `CONTRIBUTING.md`, tree | `PR-06` (masking user/host/home paths in `doctor --report`; sharing `.githooks` with CI scripts) |
| `eva-noctis` | GitHub | public | app | `CONTRIBUTING.md`, tree | `CR-16` (single-source palette generation with `--check` and mechanical enforcement of README claims) |
| `tabpad` | GitHub | public | app | Directory listing | Standard public app; headless visual asset checks captured in `agent-hub` |
| `choco-editor` | GitHub | public | app | Top-level tree and `README.md` via `gh api` | Zero-install web tool; no unique framework learnings |
| `pixels-wallpaper-generator` | GitHub | public | app | Directory listing | Deterministic generator; no unique framework learnings |
| `owner-profile` | GitHub | public | app | Directory listing | Public profile README; checked for public-claim consistency (`AE-13`) |
| `owner-portfolio` | GitHub | public | app | `README.md`, tree | Public showcase; `unslop` and silent omission lesson captured in `agent-hub` (`AI-07`) |

### 2.4 Archive and non-framework repositories

| Repo | Platform | Visibility | Kind | What was read | Learnings extracted |
|---|---|---|---|---|---|
| `fonts` | GitHub | private | archive | Directory listing | Font asset storage only; none |
| `strategic-leadership-notes` | GitHub | private | archive | Directory listing | Course materials only; none |
| `university-coursework-archive` | GitHub | private | archive | Directory listing | University coursework only; none |
| `work-private-seat-archived` | GitLab | private | archive | GitLab metadata only (scheduled for deletion) | None |
| `work-context-legacy-archived` | GitLab | private | archive | GitLab metadata only (scheduled for deletion) | None |

*(Note: 10 additional older collaborator/university repositories visible via GitHub user membership outside the owner namespace were verified as non-framework historical/external projects and excluded from extraction.)*

## 3. Missing candidates for `MANIFEST.toml`

`MANIFEST.toml` currently lists 14 surfaces. Based on `ai-context` Gen10/candidates, `team-proving-ground`, `agent-hub`, and `local-agent-council-lab`, the following surfaces are missing and need explicit `disposition` entries (not edited in this survey):

### 3.1 From `ai-context` (Gen10 published surfaces & active candidates)
1. `evidence-claim-gate`: `framework/evidence-layer-claims.md`, `tools/evidence_claim_gate.py` (Gen10 published; layer `core`/`tools`).
2. `source-coherence`: `framework/source-coherence.md`, `tools/source_coherence.py` (Gen10 published; layer `core`/`tools`).
3. `work-context-freshness`: `framework/work-context-freshness.md`, `tools/work_context_freshness.py` (Gen10 published; layer `core`/`tools`).
4. `authority-workspace`: `framework/authority-first-workspace.md`, `tools/authority_workspace.py` (Gen10 published; layer `core`/`tools`).
5. `response-checkpoint`: `framework/response-checkpoint.md`, `tools/response_checkpoint.py` (Gen10 published; layer `core`/`tools`).
6. `predisplay-boundary`: `framework/genx10-predisplay.md`, `tools/predisplay_controller.py`, `tools/agent_process.py` (Gen10 published; layer `tools`/`clients`).
7. `phase-context-budget`: `tools/phase_context_plan.py`, `tools/context_budget_probe.py`, `tools/synthetic_answer_citation_gate.py` (Gen10 published; layer `tools`).
8. `capability-action`: `framework/multi-environment-seats.md`, `tools/capability_action.py` (Gen10 published; layer `tools`/`module`).
9. `branch-lifecycle`: `projects/ai-orchestration/branch-lifecycle.md` (Gen10 published; layer `module` under `modules/team/` or `core`).
10. `seat-state-wal`: `framework/multi-seat-seat-context.md`, `tools/seat_state.py` (Gen10 published; candidate `modules/private-state/` alongside `seat-context`).
11. `genx10-facade`: `framework/generation-10-candidate.md`, `tools/genx10_facade.py` (Gen10 published; layer `tools`/`clients`).
12. `gen10-tests`: `tests/test_gen9_features.py`, `tests/test_genx10_facade.py`, `tests/test_genx10_predisplay.py`, `tests/test_genx10_predisplay_process.py`, `tests/test_gx_offline_recovery_and_corruption.py` (Gen10 published test suites).
13. `benchmark-integrity`: `framework/benchmark-evaluation-integrity.md` (candidate contract).
14. `provenance-privacy`: `framework/provenance-preserving-privacy.md` (candidate contract).
15. `ephemeral-workspace`: `projects/ai-orchestration/ephemeral-workspace-lifecycle.md` (candidate contract).
16. `correction-reconciliation`: `projects/ai-orchestration/correction-learning-and-epistemic-reconciliation.md` (candidate contract for `modules/skills-learning/`).
17. `persistent-execution`: `framework/persistent-execution-continuity.md` (candidate contract).
18. `context-epoch`: `framework/context-epoch-candidate.md`, `tools/context_epoch.py` (candidate tool/contract).
19. `provider-topology`: `framework/user-configurable-provider-agnostic-topology.md` (candidate ADR-004 topology spec).
20. `pre-push-hooks`: `tools/hooks/pre-push`, `tools/PRE_PUSH.md` (missing alongside `routing-lint`).
21. `audit-tooling`: `AUDIT.md`, `TASK_AUDIT.md`, `tools/audit.py`, `tools/audit_incremental.py`, `tools/audit_validate.py`, `tools/task_audit_check.py` (needs explicit disposition: `dev-tool` vs `excluded`).

### 3.2 From `team-proving-ground` (neutral reimplementation under `modules/team/`)
Currently grouped under a single `team-model` entry; individual tool surfaces to track explicitly:
- Branch & checkout guards: `cooperative_branch_guard.py`, `install_cooperative_hooks.py`, `single_checkout.py`, `cooperative_mr.py`, `mr_human_gate.py`.
- Peer observation & receipts: `team_fleet.py`, `team_receipt.py`.
- Authorization & claim calibration: `write_authorization_check.py`, `claim_calibration_check.py`, `runtime_claim_gate.py`, `execution_handoff_check.py`.
- Compact context & promotion workflow: `scc_context.py`, `scc_sort.py`, `context_slice.py`, `context_fidelity_check.py`, `task_exit_check.py`, `promotion_review.py`, `goal_check.py`.
- Cross-OS owner-private filesystem baseline: `platform_compat.py`, `private_fs.py`, `windows_private.py`.

### 3.3 From `agent-hub`, `personal-notes-repo`, `workspace-control`, and `local-agent-council-lab`
- `hub-cli-and-rules`: `hub-lesson`, `hub-apply`, `hub-sync`, `hub-skills`, `hub-lang`, `hub-goal`, `hub-routing`, `rules/AGENTS.md` (planned in `docs/transfer-plan.md`, absent from `MANIFEST.toml`).
- `upstream-lock-unified`: unified `upstream.lock.json` schema (currently 3 incompatible formats across `analyst-context`, `personal-notes-repo`, `creative-project-context`).
- `learning-candidate-unified`: unified `learning-candidate.schema.json` + `learning-feedback-loop.md` (currently diverged between `analyst-context` and `personal-notes-repo`).
- `cross-project-registry`: optional `workspace-control` pattern (`registry/projects.toml` + `refresh_dashboard.py`).
- `local-model-cascade`: gate-driven early-exit runner, 1-retry anti-regression checkpoint rollback, and inter-cycle context clearing from `local-agent-council-lab` (feeds `profile-27b`).

## 4. Skill candidates

Beyond the generic skills already in `agent-hub/skills/` and planned in `docs/transfer-plan.md`, the survey identified nine reusable workflows that should become skills (or explicit extensions to existing skills) in `modules/skills-learning/` or `modules/team/`:

| Candidate skill | Proposed home | Purpose | Supporting evidence (`repo:path`) |
|---|---|---|---|
| `epistemic-reconcile` | `modules/skills-learning/` (or extend `learn`) | Classify human corrections (`NEW_FACT`, `SUPERSESSION`, `SCOPE_REFINEMENT`, `COUNTEREVIDENCE`, `MODEL_REGRESSION`), propagate invalidated premises across plans/claims, replay next action, and detect recurrence. | `ai-context:projects/ai-orchestration/correction-learning-and-epistemic-reconciliation.md` |
| `claim-calibrate` | `modules/skills-learning/` | Audit drafts, technical reports, and knowledge candidates so `CLAIM_STRENGTH <= EVIDENCE_STRENGTH`, guarding against semantic narrowing and scope inflation. | `team-proving-ground:system/policy/claim-calibration.md`, `ai-context:framework/evidence-layer-claims.md` |
| `unblock-handoff` | `modules/skills-learning/` | Execute the `BLOCKED != STOP` resolution ladder, separate query-shape timeouts from capability gaps, and build + preflight an executable handoff with a copy-ready runner prompt. | `team-proving-ground:system/policy/blocker-resolution.md`, `ai-framework-control:features/active-blocker-protocol/FEATURE.md` |
| `promotion-review` | `modules/skills-learning/` | Run dual-view (proposer vs maintainer/steward) triage over candidate inboxes, check novelty against `framework-evolution` / domain indexes, and emit terminal decision receipts. | `team-proving-ground:system/policy/knowledge-promotion.md`, `analyst-context:system/policy/learning-feedback-loop.md`, `personal-notes-repo:system/policy/learning-feedback-loop.md` |
| `compact-capsule` | `modules/skills-learning/` | Compact overgrown task/project state under `L01–L10` semantic compactness laws, split oversized files by headings (`scc_sort`/`context_slice`), and pass the 10-question re-entry challenge. | `team-proving-ground:system/policy/semantic-compactness.md`, `team-proving-ground:system/policy/scc.md` |
| `cooperative-sync` | `modules/team/` | Run read-only peer drift checks (`fleet_status`/`team_fleet`), verify single-checkout/user-branch guards, and prepare exact-head PR/MRs with `mr_human_gate` validation. | `external-team-context:AGENTS.md`, `team-proving-ground:system/policy/cooperative-gitlab.md`, `team-proving-ground:system/policy/single-checkout.md` |
| `workspace-hygiene` | `modules/skills-learning/` (or extend `plan-change`) | Classify dirty checkouts and temporary scratch (`RETAIN_ACTIVE`, `PROMOTE_THEN_DELETE`, `DELETE_NOW`, `UNKNOWN`), promote durable results with readback, clean worktrees safely, and sync canonical clones. | `ai-context:projects/ai-orchestration/ephemeral-workspace-lifecycle.md`, `agent-hub:learning/applied/<sync-canonical-clones-lesson>` |
| `local-model-run` | `modules/skills-learning/` (for `profile-27b`) | Execute coding/reasoning tasks on small local models (<=27B) using compact P0 prompts, deterministic early exit, 1-retry anti-regression rollback, and inter-cycle context clearing. | `local-agent-council-lab:docs/OPTIMAL_COUNCIL_ARCHITECTURE.md`, `ai-framework-control:docs/<27b-floor-notes>` |
| `privacy-gate` | `modules/skills-learning/` (or extend `review-change`) | Run pre-persistence typed privacy projection, multi-source protected-registry union checks, diagnostic path masking, and `unslop` public-prose checks before commit/publish. | `ai-context:framework/provenance-preserving-privacy.md`, `agent-hub:bin/hub-lesson`, `sony-inzone-buds-linux:CONTRIBUTING.md` |
