# WorkContext Freshness and Authoritative-Dependency Gate

## Purpose

A durable `WorkContext` can be accurate when written and become stale later because an external authority or trusted state changed. This gate establishes a fail-closed, deterministic control-plane boundary before declared material actions.

```text
MATERIAL_CHANGE_OBSERVED
  -> INVALIDATE_DEPENDENT_WORK_CONTEXT
  -> RECONCILE_DURABLE_STATE
  -> VERIFY_RECONCILIATION_CLOSURE
  -> ONLY_THEN_MATERIAL_ACTION
```

For mutable authorities:

```text
MATERIAL_ACTION
+ DECLARED_MUTABLE_AUTHORITY_DEPENDENCY
  -> OBTAIN_AUTHORIZED_CURRENT_OBSERVATION
  -> COMPARE_DETERMINISTICALLY
  -> RECONCILE_OR_BLOCK
```

A previously valid observation is provenance, not permanent current truth.

## Additive Adoption

`freshness_policy` in `contracts/work-context.schema.json` is additive and optional. Existing `WorkContext` v1 documents without `freshness_policy` remain schema-valid, but return `NO_DECLARED_FRESHNESS_POLICY` rather than claiming freshness enforcement.

## Policy Shape

A `freshness_policy` declares three bounded sets:

- `required_actions`: stable action identifiers protected by the gate.
- `dependencies`: exact-match mutable authority/state dependencies (`dependency_id`, `authority`, `dependency_kind`, `logical_ref`, `expected_revision_or_state`, `comparison = "EXACT"`, `material_actions[]`).
- `reconciliation_targets`: durable state surfaces (`target_id`, `material_actions[]`) that must be reconciled before a protected action proceeds after a material transition.

Comparison in the generic mechanical gate is strictly exact (`EXACT`). Semantic interpretation may follow drift detection, but a model must not decide whether two exact revisions are equal.

## Observation Binding

Every caller-supplied observation must bind to the declared dependency identity (`dependency_id`, `authority`, `logical_ref`, `observed_revision_or_state`, `available`):

```text
RIGHT_VALUE + WRONG_AUTHORITY = FRESHNESS_UNVERIFIED
RIGHT_VALUE + WRONG_LOGICAL_REF = FRESHNESS_UNVERIFIED
MISSING_OBSERVATION = FRESHNESS_UNVERIFIED
UNAVAILABLE_OBSERVATION = FRESHNESS_UNVERIFIED
```

## Material Transition Reconciliation

When `material_change_observed = true`, any required action is blocked until reconciliation evidence confirms both `checkpoint_updated = true` and completion of all declared `reconciliation_targets` bound to that action.

## Classifications

`tools/work_context_freshness.py` returns one of:

- `FRESH` — all declared material observations match and required reconciliation is complete.
- `FRESHNESS_NOT_REQUIRED` — policy exists, but the requested action is not in `required_actions`.
- `NO_DECLARED_FRESHNESS_POLICY` — legacy-compatible context without a declared policy.
- `FRESHNESS_UNVERIFIED` — a required observation is missing, unavailable, or identity-mismatched.
- `STALE_EXTERNAL_AUTHORITY` — an exact current observation differs from `expected_revision_or_state`.
- `RECONCILIATION_REQUIRED` — a material change is known, but no reconciliation receipt was supplied.
- `RECONCILIATION_BLOCKED` — durable checkpoint or required reconciliation targets are incomplete.
- `POLICY_INVALID` — a required action lacks bindings or the policy is mechanically inconsistent.

All non-fresh required-action states fail closed.

## Temporary Work References vs. Canonical Authority

```text
WORK_REF != CANONICAL_AUTHORITY_REF
TEMPORARY_WORK_REF_DISAPPEARS
  -> REBIND CURRENT AUTHORITY TO CANONICAL REF / REVISION
  -> PRESERVE OLD WORK REF ONLY AS GENEALOGY WHEN USEFUL
```

## Authority and Side-Effect Boundary

The freshness gate is a pure, no-network precondition evaluator:

```text
FRESHNESS_GATE_PASS != WRITE_AUTHORIZATION
FRESHNESS_GATE_PASS != DEPLOY_AUTHORIZATION
FRESHNESS_GATE_PASS != HUMAN_ACCEPTANCE
FRESHNESS_GATE_PASS != PROVIDER_IDENTITY_PROOF
```

No global background polling is required; bounded authorized rechecks occur at material action boundaries. Consumers claiming adoption must route material actions through the gate and keep a deterministic test that fails if the frontdoor is bypassed.
