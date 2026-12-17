---
project: billing-api
status: active
---

# Current state

## GOAL
Add idempotency-key replay protection to `POST /v1/invoices` without breaking existing webhook retries.

## CURRENT
- `user/dana`: working on [tasks/invoice-idempotency/current.md](tasks/invoice-idempotency/current.md); implemented request-hash storage and unit tests, draft PR #14 open against `main`.
- `user/omar`: working on [tasks/webhook-backoff/current.md](tasks/webhook-backoff/current.md); auditing retry-backoff behavior in webhook consumer, no overlapping files with PR #14.

## CONSTRAINTS
- Each human works on their own `user/<login>` branch from one primary checkout.
- Keep task-specific drafts inside `tasks/<id>/candidates/` until integrated by human review.
- Human reviewer verifies exact `head` and `base` SHAs via `cooperative_mr.py review` before merging.
- Never self-approve or self-merge.

## NEXT
Run `python3 modules/team/tools/cooperative_mr.py review 14` after CI finishes on PR #14.
