# Evidence-Layer Claim Contract

## Purpose

Prevent weaker evidence layers from being silently promoted into stronger operational claims.

The failure class this contract blocks is:

```text
source / artifact / administrative report
  -> controller infers deployed state
  -> controller infers active runtime
  -> controller infers observed runtime effect
```

without distinct, verified evidence for each transition.

## Permanent Invariants

```text
REQUIREMENT != SOURCE
SOURCE != DEPLOYMENT
ADMINISTRATIVE_DEPLOYMENT_CLAIM != VERIFIED_DEPLOYMENT
VERIFIED_DEPLOYMENT != ACTIVE_RUNTIME
ACTIVE_RUNTIME != OBSERVED_RUNTIME_EFFECT

REPORTED_TARGET_DEPLOYMENT != DEPLOYED_IN_TARGET
DEPLOYED_IN_TARGET != ACTIVE_IN_TARGET_RUNTIME
SOURCE_OR_ARTIFACT_PRESENT != ACTIVE_RUNTIME

EVIDENCE_LAYER_PROMOTION_WITHOUT_PROOF = BLOCK
```

An administrative ticket, change record, source tree, package, Git history, or stakeholder statement may prove that a deployment was requested or reported. It does not prove exact deployed identity, active runtime process/configuration state, or observed runtime effect.

## Typed Claim Levels

```text
SOURCE_OR_ARTIFACT_PRESENT
DEPLOYMENT_REPORTED
DEPLOYED_IN_TARGET
ACTIVE_IN_TARGET_RUNTIME
RUNTIME_EFFECT_CONFIRMED
```

Evidence layers remain independent:

```text
source_or_artifact
administrative_deployment_claim
deployment_identity
active_runtime
runtime_effect
```

The reference mechanism is `tools/evidence_claim_gate.py`.

## Mechanical Ceiling

```text
SOURCE_OR_ARTIFACT_PRESENT
  requires source_or_artifact = VERIFIED

DEPLOYMENT_REPORTED
  requires administrative_deployment_claim = REPORTED | VERIFIED

DEPLOYED_IN_TARGET
  requires deployment_identity = VERIFIED

ACTIVE_IN_TARGET_RUNTIME
  requires deployment_identity = VERIFIED
       + active_runtime = VERIFIED

RUNTIME_EFFECT_CONFIRMED
  requires deployment_identity = VERIFIED
       + active_runtime = VERIFIED
       + runtime_effect = VERIFIED
```

A stronger requested claim with insufficient evidence fails closed:

```text
status = BLOCK
reason = EVIDENCE_LAYER_PROMOTION_WITHOUT_PROOF
missing_evidence = [...]
safe_projection = bounded weaker wording
```

The controller must either weaken the claim to the supported ceiling or acquire the missing evidence. It must not rephrase a blocked claim with synonyms that preserve unsupported certainty.

## Frontdoor Enforcement

```text
MECHANISM_EXISTS != MECHANISM_IS_ENFORCED
POLICY_TEXT_PRESENT != EXECUTION_PATH_ENFORCED
EVIDENCE_CLAIM_GATE_PRESENT != EVIDENCE_CLAIM_GATE_ENFORCED
```

Consumers claiming adoption must register this gate on the normal reasoning/routing path for material deployment and runtime claims, and keep a deterministic test that fails if the gate is disconnected.

## Authority Boundary

This gate calibrates claim strength only. It never grants:

- runtime access
- deployment authority
- write authority
- implementation approval

Capability, privacy, source authority, environment qualification, and human-authorization gates remain independent.
