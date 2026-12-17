# Batch 2 CLI provenance

The CLI ports the owner's hub tools described in [transfer plan section B](../transfer-plan.md#b-owners-tools-agent-hub-bin--tools-under-one-cli). All entries below come from hub commit `1846f32f96b5894fac8c3586e2c047bfd1719f32`.

| Hub source | Aucten entry point | Port |
|---|---|---|
| `bin/hub-lesson` | `aucten learn` | Lesson inbox, secret-value rejection, exact deduplication, and best-effort Git commit |
| `bin/hub-apply` | `aucten apply` | Git patch validation, full patch commit, proposal archive, and provider sync |
| `bin/hub-sync` | `aucten sync` | Configurable provider symlinks and pruning scoped to this home's dangling direct-child targets |
| `bin/hub-skills` | `aucten skills list\|usage\|activate\|retire` | Active and catalog listing, approximate session-log counts, and skill change proposals |
| `bin/hub-lang`, `config/humans.toml` | `aucten lang`, `config/humans.toml` | Per-human language and default resolution using a generic configuration template |
| `bin/hub-goal` | `aucten goal set\|check\|status\|clear\|stop-hook` | Project-scoped verification and fail-open provider responses |
| `bin/hub-routing` | `aucten route-log log\|summary` | English routing records and recent summaries |
| Aucten home layout | `aucten init-home` | Home directories and starter configuration |

See the [CLI reference](../cli.md) for configuration and examples.
