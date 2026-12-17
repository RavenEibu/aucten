# Source, Remote, and Checkout Coherence Contract

## Purpose

A Git remote name is not an authority identity. A local checkout, a fetch transport, a push destination, a mirror, and the canonical source may all be different surfaces. Resolve those surfaces explicitly before any material source decision or mutation.

The failure class this contract prevents is:

```text
same remote name
  -> fetches from mirror A
  -> pushes to authority B
  -> controller assumes A == B
  -> reads or mutates the wrong surface
```

## Permanent Invariants

```text
REMOTE_NAME != AUTHORITY_ID
FETCH_TRANSPORT != PUSH_AUTHORITY
MIRROR != CANONICAL_SOURCE
LOCAL_CHECKOUT != REMOTE_SOURCE
FETCH_SUCCESS != PUSH_TARGET_VERIFIED
REMOTE_TRACKING_REF != CANONICAL_REMOTE_PROOF
LOCAL_BRANCH_NAME != UPSTREAM_IDENTITY

MECHANISM_EXISTS != MECHANISM_IS_ENFORCED
KNOWN_ROUTE != AUTHORIZED_MUTATION_TARGET
```

A split remote is valid when deliberate. Do not normalize it away or assume fetch and push point at the same repository.

## Required Preflight

Before any material source operation, `tools/source_coherence.py` resolves at least:

- repository root
- current `HEAD`
- current branch or detached state
- worktree cleanliness and changed paths
- configured remote name
- raw and effective fetch URL(s)
- push URL(s)
- fetch refspec(s)
- branch remote, merge target, and upstream when available
- `url.*.insteadOf` rewrites

When the operation is a remote mutation, the target surface must be explicit:

```text
FETCH_SURFACE | PUSH_SURFACE | EXPLICIT_ENDPOINT
```

No remote mutation may rely only on the token `origin` when the actual endpoint matters.

## Dirty Checkout Protection

A dirty checkout is evidence, not disposable residue:

```text
DIRTY_WORKTREE + DESTRUCTIVE_LOCAL_RECONCILIATION
  => BLOCK
  => PRESERVE / CLASSIFY LOCAL DELTA FIRST
```

Never automatically run destructive local commands (`reset --hard`, `clean`, overwrite checkout, or equivalent history/worktree replacement) merely to match a remote. A dirty worktree does not automatically block a logically independent remote read or remote-ref mutation, provided the remote target is resolved explicitly and authorization is separate.

## Mirror Semantics

A mirror is a transport/cache surface unless separately declared authoritative. Mirror freshness and canonical freshness are distinct observations:

```text
MIRROR_IN_SYNC != CANONICAL_SOURCE_CONFIRMED
MIRROR_REF_EXISTS != PUSH_AUTHORITY_REF_EXISTS
DELETE_ON_PUSH_AUTHORITY != DELETE_ON_FETCH_MIRROR
```

Cleaning both a canonical remote and a mirror requires two explicit operations against two explicit endpoints. Never guess a server filesystem path from an SSH Git URL; prefer the Git protocol endpoint unless a separately authorized filesystem surface is known.

## Environment and Authority Boundaries

Source coherence is environment-scoped:

```text
ENVIRONMENT_A_GIT_TOPOLOGY != ENVIRONMENT_B_GIT_TOPOLOGY
SIMILAR_MACHINE != SAME_ENVIRONMENT
CLOUD_REPO_ACCESS != LOCAL_CHECKOUT_CAPABILITY
```

Preflight proves observed topology only and never grants mutation authority:

```text
PREFLIGHT_PASS != AUTHORIZATION
TECHNICALLY_WRITABLE != AUTHORIZED
GREEN_CI != HUMAN_GATE
```

## Controller Rule

```text
resolve environment
  -> run source-coherence preflight
  -> resolve exact source/remote role
  -> resolve authority
  -> preserve local delta when material
  -> execute only the bounded authorized operation
  -> verify the exact target afterwards
```

If the target surface cannot be established, stop with a structured blocker instead of selecting a remote by convention or prose inference.
