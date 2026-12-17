# Batch 4 team workflow provenance

The team proving-ground repository was read at HEAD
`b4627081af17e333cf4e4ee5679d333ac46ac8d9`. All source paths below refer to
blobs at that commit. This port follows the topology and review authority in
`framework/cooperative-work-v2.md`. Owner decision 12 covers the generic
workflow mechanics. Domain-specific names, environments, data, and rules
were excluded.

| Source at pinned HEAD | Target | Generalization and removals |
|---|---|---|
| `system/tools/cooperative_branch_guard.py` | `modules/team/tools/cooperative_branch_guard.py`, `forge.py`, `team_common.py` | Replaced fixed repository identifiers, branch names, and a single provider's CLI with trusted TOML and provider REST adapters. Preserved live user and repository binding, one-ref pushes and foreign-branch denial. Added fast-forward validation. |
| `system/tools/single_checkout.py` | `modules/team/tools/single_checkout.py` | Ported the read-only checkout guard. Omitted automatic cleanup, backup paths, and cleanup-specific tooling. |
| `system/tools/cooperative_mr.py` | `modules/team/tools/cooperative_mr.py`, `forge.py` | Replaced the provider-specific command with same-repository draft creation for both providers. Added base/head snapshots and read-only verification of the reviewer's provider comment. |
| `system/tools/team_receipt.py` | `modules/team/tools/team_receipt.py` | Replaced the dependent fleet utility, numeric task identifiers and migration-specific verification labels with a single checksummed activity record per authenticated contributor. |
| `system/tools/write_authorization_check.py` | `modules/team/tools/write_authorization_check.py` | Ported batch allow/deny and explicit human scope. Removed legacy seat roles, runtime and external mutation classes, domain-specific path rules and the separate machine-local audit log. |
| `system/tools/goal_check.py` | `modules/team/tools/goal_check.py` | Kept goal state and bounded attempts. Replaced shell execution, domain denylists, external state paths, and provider stop-hook formats with direct local file predicates. |
| `system/tools/install_cooperative_hooks.py` | `modules/team/tools/install_cooperative_hooks.py` | Kept committed, persistent hooks and refusal to overwrite existing hooks. Replaced fixed hook paths and domain wrappers with generated entry points backed by the committed tool snapshot. |
| `system/tools/pre_push_check.py` | `modules/team/tools/pre_push_check.py` | Ported task and receipt advisories for the committed push. Omitted domain validators and all checks unrelated to cooperative work. |
| `system/tests/test_cooperative_branch_guard.py` | `modules/team/tests/test_team.py` | Swapped project IDs, login fixtures, and remote literals for synthetic API responses and Git refs. |
| `system/tests/test_single_checkout.py` | `modules/team/tests/test_team.py` | Kept primary, linked, and stale-checkout coverage in temporary folders. Removed cleanup and bundle fixtures. |
| `system/tests/test_cooperative_mr_and_hooks.py` | `modules/team/tests/test_team.py` | Replaced CLI-specific mocks and prewritten hooks with REST response fixtures and installed Git hooks. |
| `system/tests/test_team_receipt.py` | `modules/team/tests/test_team.py` | Replaced legacy state and numeric task fixtures with generic task references and committed receipt advisories. |
| `system/tests/test_write_authorization_check.py` | `modules/team/tests/test_team.py` | Replaced external-system, legacy seat, and audit-log cases with literal path policy and exact-intent cases. |
| `system/tests/test_goal_check.py` | `modules/team/tests/test_team.py` | Replaced shell and stop-hook fixtures with command rejection, local predicates, attempt limits, and output-retention checks. |

`modules/team/config.example.toml` supplies synthetic configuration.
`modules/team/README.md` documents local installation, authority boundaries,
and the team workflow.
