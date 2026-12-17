# GenX changelog

## Wayslate port

The launcher uses the pre-display helpers bundled with Wayslate. The external
tools pin remains available when explicitly configured. Help, status messages,
and model prompt instructions are in English. The prompt asks the model to
answer in the operator's language.

## 0.1.2

Updated the external tools pin from `44b7d6739bc99af907232ef15399c89204ef3575`
to `495b284fcf26e88c24139dace45ae6a24d453115`.

`--detail 1|2|3` selects concise, normal, or detailed status output. The flag
takes precedence over `GENX_DETAIL` and the `detail` value in
`$GENX_HOME/config.json`. Normal is the default. Errors appear at every level
and model output is independent of status verbosity.

## 0.1.1

- `genx grant work on|off` restores or revokes work access while preserving
  context. With a revoked work grant, new turns exit with code 2 and
  `WORK_SCOPE_REVOKED`. Scope reads are restricted.
- `genx grant status` shows the local account, scopes, and grants. While work
  access is revoked, `genx status` shows protected status without reading context.
- The grant is checked in the commit critical section and again before
  publication. Revocation waits for active critical sections to finish, up to
  `GENX_DRAIN_SECONDS` (10 seconds by default). If the wait times out, new grant
  checks still see the revocation.
- Updates to `grants.json` are serialized and atomic. Existing stores that omit
  the `work` field continue to treat work as granted.
- A chat session stays open through a revocation in another terminal. A write
  committed before revocation remains in the store even if the corresponding
  response is withheld.
- Exit codes retain their meanings. Status and turn failures share permission
  recovery hints.

## 0.1.0

First packaged release with a provider-neutral core, the Claude Code adapter,
and a reversible installer.
