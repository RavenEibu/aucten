---
task: invoice-idempotency
title: Add idempotency-key replay protection to POST /v1/invoices
status: active
snapshot: 2026-12-17
canonical: true
owner: user/dana
---

# Task: invoice-idempotency

## GOAL

Reject duplicate `POST /v1/invoices` mutations that reuse an `Idempotency-Key` with a mismatched payload hash while replaying the stored response for identical retries.

## CURRENT

- Request-hash persistence and 24-hour TTL index implemented on `user/dana`.
- Unit test suite covers identical replay, mismatched payload (`409 Conflict`), and expired-key renewal.
- Draft edge-case notes staged in [candidates/retry-edge-cases.md](candidates/retry-edge-cases.md).

## CONSTRAINTS

- Do not alter webhook delivery retry headers owned by `tasks/webhook-backoff/`.
- Human reviewer verifies exact head SHA before merging PR #14.

## NEXT

1. Promote approved edge cases from [candidates/retry-edge-cases.md](candidates/retry-edge-cases.md) into the API contract doc.
2. Complete CI checks and hand PR #14 to `user/omar` for exact-head review.
