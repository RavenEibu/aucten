# Batch 9 — diagnostics and governance

Source revision `f410dcb1ea954333cc06bb631c51b1fa5c748974` supplied
`tools/context_lint.py`, `tests/test_context_lint.py`,
`framework/provenance-preserving-privacy.md` and
`framework/benchmark-evaluation-integrity.md`. The port uses synthetic tests,
supports table and array project registries, and drops deployment-specific
markers and proving history. The integrator owns manifest and CLI dispatch.

## Read-only checks

Run `python3 tools/context_lint.py --root REPO --json` for the mechanical
bootstrap, registry, structured-file, decision, task, link and secret checks.
Budget warnings never authorize deleting evidence.

`python3 tools/context_doctor.py REPO --json` reports findings with relative
paths. Errors return 1. Warnings return 0. Markdown supports local links,
`ID:`, `Rule:`, `Status:`, `Evidence:` and `Supersedes:` lines. Registry facts
can use `current = true`, `status = "CURRENT"`, `supersedes` and
`superseded_by`. Duplicate lessons compare normalized bodies in the inbox and
applied directories. Startup and resume warnings use byte counts. Python
text I/O checks use syntax alone and can flag wrappers or dynamic encodings.

The doctor opens an existing index with SQLite read-only immutable mode,
checks stored home digests and looks for new home sources. Pending journals
and external roots remain unverified. Run against an idle checkout.
An optional root `upstream.lock.json` records a full hex `commit` or
`upstream_commit`, an optional ordered `genealogy` of distinct revisions
ending at that commit, and optional `files` mapping relative paths to SHA-256
digests. This checks local consistency only. No remote ancestry is inferred.

## Candidate discovery

`python3 tools/bounded_discovery.py --root PATH --max-depth 4 --max-files 1000 --json`
counts directory entries, including directories, against the file limit.
Root depth is zero. Hard ceilings are 32 levels and 100,000 entries.
A single lookahead detects overflow. An oversized directory is skipped as
a whole to avoid depending on enumeration order. Symlinks and junctions
are skipped. Git identity reads only HEAD and at most one loose ref, each
limited to 512 bytes plus one lookahead byte. Packed refs, gitfiles and
unknown identities stay unknown. Results are candidates for human review.
No result establishes absence or enrolls anything.

## Privacy and evaluation

`python3 tools/privacy_project.py INPUT --registry VALUES --salt-file KEY --scope SCOPE`
accepts JSON evidence objects or arrays and repeatable JSON string-array
registries. Keep the salt private. The projection uses scoped HMAC aliases,
redacts sensitive fields, validates immutable identities, and rejects unknown
fields or protected presentation before printing anything. An incidental
substring inside a validated hash retains its original bytes. Only supply
presentation built from checked primitives. See [privacy projection](../../core/PRIVACY_PROJECTION.md).

`python3 tools/eval_integrity.py BUNDLE --holdout-sha256 PIN` runs on the
controller after outputs freeze. Never give the bundle to the system under
test or repair worker. Store the pin independently before execution. It is
SHA-256 of the ASCII JSON object containing `benchmark_revision`, `cases`
and `expectations`, serialized with sorted keys, ASCII escapes and compact
separators. Each set maps case IDs to strings in `items`. See the
[schema](../../contracts/benchmark-evaluation.schema.json) and
[evaluation policy](../../core/BENCHMARK_INTEGRITY.md). The validator checks
declarations and consistency. The controller enforces actual access and
timing. Benchmark success grants no domain or promotion authority.
