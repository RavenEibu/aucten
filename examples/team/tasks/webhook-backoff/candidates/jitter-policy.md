# Candidate: Webhook Full-Jitter Policy

Author: `user/omar`
Status: CANDIDATE (awaiting human review before promotion)

- Base delay: `5s`
- Cap delay: `900s` (15 minutes)
- Formula: `sleep = random_between(0, min(cap, base * 2 ** attempt))`
- Max attempts: `12` (dead-letter after attempt 12 with structured receipt)
