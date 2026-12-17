# Candidate: Invoice Idempotency Retry Edge Cases

Author: `user/dana`
Status: CANDIDATE (awaiting human review before promotion)

1. **Concurrent in-flight duplicate:** Return `409 Conflict` with `Retry-After: 2` when the same `Idempotency-Key` is still processing.
2. **Client-side 4xx validation error:** Do not cache malformed request payloads; allow immediate retry after client fix.
3. **Header normalization:** Trim surrounding whitespace and require 16 to 128 visible ASCII characters.
