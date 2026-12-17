# private-state

Optional adapter for each user's private state. **Not required by the core kit.**

## Scope

- Stores only an individual user's private working state: personal agenda pointers (`active_topics`), local environment/capability references, and private promotion candidates.
- Shared project and task truth always belongs in the project's canonical `WorkContext` (`contracts/work-context.schema.json`), never duplicated as a competing authority here.
- Private state stays isolated per user and must never leak credentials, personal notes, or private datasets into shared project repositories.
- Unavailability of a user's private state store must not block independent reads of shared project context.

## Files

| File | Role |
|---|---|
| `seat-context.schema.json` | JSON Schema (Draft 2020-12) for a user's private `SeatContext` snapshot |
| `reconcile.py` | Optional adapter (F-021): optimistic multi-writer reconciliation (`STALE_BASE` -> disjoint reconcile or explicit conflict) |
| `acl_gateway.py` | Optional adapter (F-022): provider-neutral `Identity/ACL/Gateway` interface and reference implementation |

> Note: `reconcile.py` and `acl_gateway.py` are **optional adapters** and are **NOT required** for default `INDIVIDUAL_WORK` or `GIT_REVIEWED_TEAM` mode.
