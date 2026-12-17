# Authority-First Workspace and Capability-Driven Execution

## Goal and Ownership

The framework coordinates work so operators do not administer internal gates by hand. Every durable fact has exactly one owner:

- **WorkContext:** project/domain owner for requirements, results, evidence, technical blockers, decisions, and next technical action. In a Git-based cooperative deployment, the accepted protected main branch is shared truth; a contributor branch holds *proposals*, not a second truth.
- **Private State (optional adapter, `modules/private-state/`):** owner-private agenda, selected work pointers, preferred role-to-executor mappings, environment selection, and personal execution references. Never duplicates task summaries, technical chronologies, or shared evidence.
- **Product / Source Repositories:** independently governed implementation and code changes.
- **Program / Framework Governance:** framework-level adoption and policy, not a prerequisite for ordinary task reads.
- **Secrets and Runtime Grants:** authorized external stores and explicit operation-bound permissions, never inferred from model choice or Git access.

Another contributor resumes shared work from accepted `WorkContext` without reading anyone else's private state.

## Operation Routing

The trusted adapter classifies the actual operation *before* any state write (`tools/authority_workspace.py`). Agents may not disable a guard by self-declaring a marker.

| Operation | Minimum Reads | Persist Only on Change | Non-Bypassable Boundary |
| --- | --- | --- | --- |
| Read or analyze shared task | WorkContext | None | Read ACL, provenance when evidence matters |
| Propose task delta | WorkContext + own proposal branch | Shared branch, scoped delta | Authenticated identity, scoped write intent, concurrent `HEAD` |
| Select task / change personal preference | Private state (if enabled) | Private CAS | Owner binding and versioned readback |
| Collect evidence | Relevant task + required capability | Owning task evidence when material | Target access, privacy, source provenance |
| Accept shared knowledge or protected main | Accepted owner + proposal | Accepted owner | Explicit human acceptance on reviewed `HEAD` |
| Change product / QA / production | Applicable product / runtime | Applicable owner | Separate maintainer/grant; never delegated here |

Do not require an unrelated private repository checkout merely to read shared work, and do not require unrelated projects to be fresh when their content is unused.

## Persistence and Recovery

- Persist only on a material change to authoritative state — never on every message, tool call, or no-op check.
- For an authorized shared write: scope-check, compare expected remote `HEAD` (or `epoch`), apply only changed files, and verify readback. Never silently overwrite a stale base.
- For private preference/agenda writes: owner-check, CAS, and readback; never create a private checkpoint for a shared-only task delta.
- Multi-repository work units are **sagas**: record operation ID and committed per-owner steps only when multiple writes occur, retry idempotently, and report partial completion truthfully. No fictional cross-repository atomic transaction.
- Local uncommitted changes must be preserved and reported during handoff, never reset automatically.
- Resume by loading the smallest relevant authority without chat reconstruction.

## Execution Role Preferences

The framework reasons over *roles and required capabilities*, not vendor or model names. Operators may assign ordered preferred executors for roles in their private configuration. Eligibility requires independently verified capability, authorization, availability, and target constraints. Self-reported executor availability never grants access; when no executor is eligible, block only the affected operation.

## Safety Classes

1. **Read:** authenticate only the resource actually accessed; no human approval, no write.
2. **Bounded reversible work:** trusted identity, scoped authorization, and optimistic concurrency in the owning store; no extra human confirmation within standing grants.
3. **Protected / external effect:** explicit applicable human approval or operation-bound runtime grant; product, client acceptance, and production protections remain unchanged.
