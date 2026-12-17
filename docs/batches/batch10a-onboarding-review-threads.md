# Batch 10A

The integrator registers the five command modules in the CLI dispatcher. Each
module exports `register(commands)`. Tests invoke that same argparse interface.
The tools use Python 3.11+ and the standard library. Team preflight also uses Git.

## First run and readiness

```sh
wayslate onboard project --project sample --user-id owner --language auto \
  --mode INDIVIDUAL_WORK --source docs --methodology incremental \
  --verification tests --collaboration review --specialist editor \
  --calibration concise --generation local
wayslate preflight project/deployment.json --user-id owner
```

Omit inputs to pause at the first incomplete stage or use `--stop-at`.
Run onboard again for the same directory with any remaining flags. The
checkpoint and work profile live under `$WAYSLATE_HOME/.wayslate-state/onboarding/`
keyed by the resolved project directory. Use a separate home for each user.
`--private-state` seeds a private SeatContext there. The shared deployment
uses `wayslate:kit` to reference the running kit without embedding a machine path.

The blueprint creates a thin adapter (L0), startup and current context (L1),
a task template (L2), source routes and specialist binding (L3), and an
on-demand history index (L4). Specialist binding grants no authority. The JSON
`upstream.lock` records the adopted generation and SHA-256 of the copied kit
template. The scaffold checks all targets before creating missing files and
rejects differing content. Completed onboarding leaves subsequent edits alone.

For `GIT_REVIEWED_TEAM`, choose `--provider github` or `--provider gitlab`.
Preflight checks the current branch or an explicit proposed `--branch user/owner/task`.
It checks local project routes, repository and context bindings, user language
and the declared human review policy. Exit 0 means ready. It does not inspect
remote branch protection.

## Learning and threads

Use `review nominate INBOX_FILENAME --origin HUMAN_NOMINATED --ownership-level PROJECT --severity LOW`
after capture with `learn`. The lesson body digest identifies the candidate.
`review list` shows high severity first. Use `review decide ID KEEP_LOCAL --reason TEXT`
and `review history ID` for ordered receipts under
`$WAYSLATE_HOME/learning/decisions/ID/`. Approval records intent only.
The original lesson stays in the inbox.

Every thread action requires `--project ID --work-context ID`. The local
ledger in `$WAYSLATE_HOME/threads/` uses both identifiers. Start and fork take
`--title` and repeatable `--depends-on ID`. Fork names the parent as its
positional argument. Pause and block are resumable. Block requires a summary.
Join and supersede require a source ID, `--target ID` and `--summary TEXT`.
Both participants retain the event. Terminal records remain visible in list.

## Explicit cleanup

A workspace producer writes `$WAYSLATE_HOME/.wayslate-state/ephemeral.json`
according to the ephemeral workspace contract. Set owner to the current user
and list exact relative file paths under `$WAYSLATE_HOME/ephemeral/OWNER/`,
each with its SHA-256 and disposition. Run `clean --plan` to inspect and
`clean --apply` to recheck and act. No automatic collection runs.

Active files remain. Unknown entries stop the entire plan before deletion.
Promotion copies to the same relative path under `$WAYSLATE_HOME/promoted/OWNER/`
and verifies the destination before deleting the source. Cleanup never
recurses or discovers siblings. Use a quiescent workspace during apply.
Operations are per file. After a partial failure, reconcile the manifest
against the remaining files before retrying.

## Verification

```sh
python3 tools/manifest_check.py
PYTHONPATH=tests python3 -m unittest framework.test_onboarding framework.test_steward_review framework.test_task_threads framework.test_ephemeral_workspace
python3 -m unittest discover -s tests -p test_cli.py
```
