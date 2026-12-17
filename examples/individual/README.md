# Individual example: Home Garden Log

Minimal single-user Wayslate repository: one person tracking seasonal notes, decisions, and a compact re-entry capsule.

## Layout

- `CONTEXT.toml` — routing registry for the repository.
- `context.md` — current state (`GOAL`, `CURRENT`, `CONSTRAINTS`, `NEXT`).
- `decisions/001-drip-schedule.md` — a durable decision linked on demand.

To bootstrap a real repository with the full `AI_BOOTSTRAP.md`, thin provider adapters, and starter templates:

```sh
wayslate init /path/to/garden-log --name "Home Garden Log" --owner "Sam" --language en-US
```
