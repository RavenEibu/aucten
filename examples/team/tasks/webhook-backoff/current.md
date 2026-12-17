---
task: webhook-backoff
title: Audit exponential backoff and jitter in webhook consumer
status: active
snapshot: 2026-12-17
canonical: true
owner: user/omar
---

# Task: webhook-backoff

## GOAL

Eliminate synchronized retry storms during downstream gateway brownouts by adding bounded full jitter to webhook delivery retries.

## CURRENT

- Replayed 48-hour synthetic outage trace against current fixed-interval worker; confirmed thundering-herd spikes at 60s and 300s marks.
- Candidate jitter parameters staged in [candidates/jitter-policy.md](candidates/jitter-policy.md).
- Zero file overlap with `tasks/invoice-idempotency/`.

## CONSTRAINTS

- Keep maximum total retry window under 24 hours.
- Preserve existing dead-letter queue schema.

## NEXT

1. Review [candidates/jitter-policy.md](candidates/jitter-policy.md) with the billing team.
2. Open draft PR from `user/omar` once parameters are approved.
