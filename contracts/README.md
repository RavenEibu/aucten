# contracts

JSON Schema (Draft 2020-12) contracts defining the machine-checked structures of Wayslate.

## Schemas

| File | Validates |
|---|---|
| `work-context.schema.json` | Canonical project/task `WorkContext` state, identities, freshness policy, capability requirements, and active handoffs |
| `deployment-v2.schema.json` | Deployment configuration (`INDIVIDUAL_WORK` or `GIT_REVIEWED_TEAM`), repositories, work-context bindings, optional `project_language`, optional per-user `language` (`BCP 47` or `auto`), and Git-reviewed team coordination rules |
| `durable-delta.schema.json` | Checkpoint delta records (`MATERIAL` operations or `NOOP`) with CAS base version and authority/freshness metadata |
| `environment.schema.json` | Execution environment records (`LOCAL_DEVICE`, `CLOUD_WORKSPACE`, `REMOTE_RUNTIME`, `OTHER`) and declared capabilities |
| `evolution.schema.json` | Framework evolution channel metadata, pinned surface blob SHAs, compatibility class, and consumer freshness/claim invariants |
| `storage-connector.schema.json` | Storage backend mounts, approval and write policy, capabilities, auth references, and the optional `storage_boundary` policy |
| `user-receipt.schema.json` | Deterministic per-user team continuity receipt (monotonic `epoch`, content digest, optional two-scope learning pointers) |
| `hosts.schema.json` | Optional user-defined host/environment awareness (`hosts.toml` or JSON): local probes and peers |

The optional per-user private state contract (`seat-context.schema.json`) lives under `modules/private-state/` because private seat state is an optional adapter, not required by the core kit.

## Validation

Check JSON syntax for every contract:

```bash
python3 -m json.tool contracts/<name>.schema.json > /dev/null
```
