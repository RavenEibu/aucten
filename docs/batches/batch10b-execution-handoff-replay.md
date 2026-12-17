# Batch 10B · Execution, Handoff Preflight, Private-State Adapters & Replay Harness

Implements the Batch 10B deliverables on branch `kit/batch10b-execution-handoff-replay` using Python 3.11+ standard library only.

## Deliverables

1. **Active Blocker Protocol & Handoff Preflight (`F-036`)**
   - Contracts: `contracts/blocker-packet.schema.json`, `contracts/execution-handoff.schema.json`
   - Verifier & CLI: `tools/handoff_preflight.py`, `tools/wayslate/handoff.py` (`register(commands)` for `wayslate handoff-check`)
   - Enforces all 4 required handoff parts (manifest, payload files, copy-ready runner prompt, expected return contract), verbatim filename match between manifest and disk entries, shared-safe logical environment IDs, and failure-class separation (`QUERY_SHAPE_TOO_BROAD`, `EXECUTION_ENVIRONMENT_REQUIRED`, `HUMAN_EVIDENCE_REQUIRED`, `SAFETY_STOP` with permission denial finality).
   - Tests: `tests/framework/test_handoff_preflight.py`

2. **Execution Plan & Policy without mandatory SeatContext (`#12`)**
   - Contract: `contracts/execution-policy.schema.json`
   - Planner & CLI: `tools/execution_plan.py`, `tools/wayslate/plan.py` (`register(commands)` for `wayslate plan`)
   - Composes invariants, topology, user policy, environment capabilities, and task requirements without requiring `SeatContext`, selecting the lowest sufficient execution layer and emitting a deterministic worker provenance record (`worker_id`, `execution_backend`, `provider`, `cost_class`, `input_contract_hash`, `output_hash`). Blocks silent expensive fallbacks, misattributed native subagents, and fan-out overflows.
   - Tests: `tests/framework/test_execution_plan.py`

3. **Output Token Profiles & Delta-First Compaction Verifier (`#23`)**
   - Verifier: `tools/output_profile.py`
   - Defines machine-checked profiles for `re-entry`, `task-delta`, `diagnosis`, `adr`, `evidence`, and `audit`, verifying byte/line budget bounds, exact ID/SHA retention, reversible references, zero silent truncation, and delta-first ordering.
   - Tests: `tests/framework/test_output_profile.py`

4. **Optional Private-State Adapters (`F-021`, `F-022`)**
   - Clearly marked optional adapters (not required for default `INDIVIDUAL_WORK` or `GIT_REVIEWED_TEAM` mode):
     - `modules/private-state/reconcile.py`: optimistic multi-writer reconciliation (`STALE_BASE` detection -> re-read -> disjoint semantic delta reconcile -> explicit conflict surface, never silent overwrite).
     - `modules/private-state/acl_gateway.py`: provider-neutral `IdentityGateway` interface and `ReferenceACLGateway` enforcing principal-to-seat binding, effective ACL at access time, cross-user private-read isolation, and revocation/freshness checks.
   - Tests: `modules/private-state/tests/test_optional_adapters.py`

5. **Replay & Regression Harness (`F-029`)**
   - Contract: `contracts/replay-case.schema.json`
   - Runner & CLI: `tools/replay_harness.py`, `tools/wayslate/replay.py` (`register(commands)` for `wayslate replay [DIR] [--json]`)
   - Sanitized canonical fixture bank: `tests/replay_fixtures/01_*.json` through `08_*.json` covering authority separation, freshness, evidence-layer claim gate, privacy boundary/compaction, blocker handoff, execution policy fallback, optimistic reconciliation conflict, and ACL cross-user isolation.
   - Tests: `tests/framework/test_replay_harness.py`

## Verification

- `python3 tools/manifest_check.py`: `OK: 15 surfaces, 57 gen10 dispositions, 0 problems`
- `python3 -m unittest tests.framework.test_handoff_preflight`: 8 passed
- `python3 -m unittest tests.framework.test_execution_plan`: 6 passed
- `python3 -m unittest tests.framework.test_output_profile`: 7 passed
- `python3 -m unittest tests.framework.test_replay_harness`: 4 passed (8/8 replay fixtures)
- `python3 -m unittest modules/private-state/tests/test_optional_adapters.py`: 7 passed
