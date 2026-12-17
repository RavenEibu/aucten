---
name: cooperative-sync
description: Run read-only peer drift checks across user branches, verify single-checkout and branch-ownership guards, and prepare exact-head PRs/MRs with human merge-gate validation. Use before shared team edits, when checking teammate drift, opening a team PR/MR, or for "sync team status", "check peer branches", or "verify merge gate".
---

# Cooperative sync

Coordinate shared team repositories through authenticated Git identities, one persistent branch per human (`<user-branch>/<login>`), read-only drift observation, and exact-head human merge gates.

Core invariants: `SEAT = AUTHENTICATED_USER`; `FETCH != MUTATE`; `SOURCE_HEAD + TARGET_BASE = APPROVAL_CHALLENGE`; `MR_CREATED != HUMAN_GATE`.

## Steps

1. **Verify identity and single-checkout hygiene**:
   - Confirm the live authenticated Git provider login, exact `origin` repository URL, and current branch `<user-branch>/<login>` (never `main` or another contributor's branch), or run `python3 modules/team/tools/cooperative_branch_guard.py --action startup`.
   - Check `git worktree list`: steady state requires one primary checkout. Remove ephemeral linked worktrees as soon as delegated work ends, only on clean state after a verified `git bundle --all` backup when unpushed commits exist.
2. **Observe peer branches read-only**: run `git fetch` into remote-tracking refs only (never pull, reset, rebase, merge, or checkout). Without a fresh fetch, label observations `CACHED_REMOTE_REFS_ONLY` or `UNVERIFIED`.
3. **Classify drift with non-mutating merge simulation**: compute merge-base and changed paths against `origin/main` and peer tips, and run `git merge-tree --write-tree` to test real conflicts (never judge conflict or completeness by commit count):
   - `CONFIRMED_MERGE_CONFLICT` or `SHARED_CONTRACT_DRIFT` → stop and coordinate with teammates before editing or integrating.
   - `SHARED_FILE_DRIFT` or `SAME_TASK_DRIFT` → inspect exact diffs (advisory).
   - Disjoint paths → no conflict alert.
4. **Verify optional peer receipts at exact tip SHA**: read each peer's optional coordination record and checksum receipt from that peer's exact remote tip (`git show <tip>:...`), never the caller's worktree; refresh your own with `python3 modules/team/tools/team_receipt.py update`. A valid checksum proves byte integrity only—not truth, remote freshness, or unpushed local work.
5. **Prepare and gate exact-head PRs/MRs**:
   - Open draft/review PRs or MRs from `<user-branch>/<login>` targeting `main` (for example with `python3 modules/team/tools/cooperative_mr.py preview` and `submit`); never self-approve or self-merge.
   - For the human merge gate: record `challenge_head = H` and `challenge_target_base = T`, require manual human approval after challenge time, re-verify both `H` and `T` are unchanged before merging (for example with `cooperative_mr.py review <id> --comment <cid>`; any move requires re-approval), and immediately verify the resulting merge commit has parents `T + H` (stop and escalate `POST_MERGE_REVISION_RACE` on mismatch).
6. **Report status** in the human's language (`wayslate lang`) with exact refs, drift classes, and any unverified boundaries.

## Known traps

- **Client hooks are not server ACLs**: `pre-commit`/`pre-push` hooks can be bypassed with `--no-verify` or direct API calls, and branch names do not isolate pushes. Report `CLIENT_FAIL_CLOSED_SERVER_ACL_UNVERIFIED` until server branch protections are verified across accounts.
- **Target-base race**: merge APIs often enforce expected source SHA without atomic target-base CAS, making post-merge parentage readback mandatory.

## Do not

- Create per-chat, per-model, or per-task branches in a user-branch cooperative repo, or edit another contributor's coordination record.
- Copy personal profiles, private paths, credentials, or local configs into the shared repository.
- Invoke approval or merge endpoints on a human's behalf, or run `--force` worktree removal on dirty checkouts.
