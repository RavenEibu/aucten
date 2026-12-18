# Changelog

## 0.13.0

- Route external-owner topics and surface matching specialist roles from `CONTEXT.toml`.
- Add `wayslate where` for optional host probes and `wayslate fleet` for read-only Git inventory and registry coverage.
- Add `wayslate team-status` for local branch drift and committed contributor receipts with monotonic epochs and two learning scopes.
- Validate declared storage boundaries and write private seat transitions to an append-only WAL, with continued support for existing event logs.
- Partition evidence into bounded, verified JSON chunks and check declared structured-index row counts.

## Unreleased (0.11.0 / Final Gen candidate)

- **Core rules & user-evolved rules:** Added `core/CORE_RULES.md` universal baseline seeded to `$WAYSLATE_HOME/rules/core.md` alongside user-grown `$WAYSLATE_HOME/rules/user.md` and `rules/AGENTS.md` via `wayslate init-home`.
- **Gen11 Adaptive Context Compiler (#46) & Context Epoch (#33):** Ported `tools/context_compiler.py` (with P1 Rule Cards, strict/assisted fidelity, and non-advancing `RULES_ONLY` recovery), `tools/context_epoch.py`, and optional `uint64` `epoch` in `contracts/work-context.schema.json`.
- **Core docs, contracts & cross-platform baseline (F-025, F-037):** Completed all 15+ core documents (`FRAMEWORK.md`, `EVOLUTION.md`, `EVIDENCE.md`, `SOURCE_COHERENCE.md`, `FRESHNESS.md`, `AUTHORITY.md`, `RESPONSE_CHECKPOINT.md`, `CONTEXT_COMPILER.md`, `PRIVACY_PROJECTION.md`, `BENCHMARK_INTEGRITY.md`, `TOOLING_BASELINE.md`), `docs/history/`, `.gitattributes`, `tools/evidence_contracts.py`, and `tools/peer_drift.py`.
- **Unified `wayslate` CLI (24 stdlib-only subcommands):** `init-home`, `init`, `onboard`, `preflight`, `route`, `check`, `doctor`, `discover`, `privacy-check`, `plan`, `handoff-check`, `thread`, `clean`, `replay`, `learn`, `review`, `apply`, `sync`, `skills`, `lang`, `goal`, `route-log`, `index`, `ask`.
- **Diagnostics & governance (F-017, F-027, #17, #18):** Added `context_lint.py`, read-only `context_doctor.py`, `bounded_discovery.py`, `privacy_project.py`, and `eval_integrity.py` with `benchmark-evaluation.schema.json`.
- **Onboarding, learning, threads, cleanup, handoff, execution plan & replay (F-015, F-016, F-021, F-022, F-028, F-029, F-033, F-036, #12, #13, #15, #23):** Added resumable `onboarding.py`, unified `upstream-lock.schema.json`, steward review decision receipts, task thread lifecycle, ephemeral workspace cleanup, 4-part blocker handoff preflight, SeatContext-free execution planner, output token profiles, optional private-state reconciliation & ACL gateway adapters, and 8-case behavioral replay harness.
- **Skills & knowledge (F-038):** 29 active generic skills + `cooperative-sync`, 99-skill MIT catalog, 102 distilled learnings (`docs/learnings.md`), and rebuildable SQLite FTS5 / BM25 knowledge retrieval (`modules/knowledge/`).
- **Team module & examples:** Ported and generalized cooperative team tooling (`modules/team/`), synthetic examples (`individual/`, `creative/`, `team/`, `architecture/`), and full traceability matrix (`docs/features-matrix.md`).
- 2026-12-17: Initial repository skeleton and 0.10.0 milestone (`kit/0.10.0`).
