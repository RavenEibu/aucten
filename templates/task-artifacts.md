# Task <id> — external artifact identity

Preferred local directory (outside the context repository):

```text
<local-artifacts-dir>/<id>/
```

This index records artifacts actually observed or supplied. It does not assert that they exist on every workstation.

| Observed filename | Logical role | SHA-256 | Size bytes | Observed/supplied | Local presence |
|---|---|---|---:|---|---|
| <file> | <role or UNKNOWN> | <hash or PENDING> | <bytes or UNKNOWN> | YYYY-MM-DD | PENDING_LOCAL_PRESENCE_CHECK |

Rules:
- SHA-256 identifies exact bytes; filename alone does not.
- Never invent a hash from a similarly named document.
- Browser/download suffixes such as `(1)` are not semantic version numbers.
- When a newer version is supplied, update deliberately if it changes task state.
- Never store binary artifacts, secrets, or large logs in the context repository.
