---
name: tdd
description: Test-driven development (red-green-refactor) in vertical slices against public interfaces. Use when implementing features, fixing bugs test-first or when the user asks for TDD.
---

# TDD

A `red → green → refactor` loop in vertical slices (tracer bullets), never writing all the tests up front before implementing.

## What makes a good test

- **It tests observable behavior, not internals.** It lives at the public boundary (seam). If you change the implementation and keep the behavior, the test still passes.
- **No tautological values.** Never recompute the expected value with the same formula as the code under test; the expectation comes from the spec or a known literal.
- **Minimal mocks.** Mock only external boundaries (network, clock, external systems), never internal collaborators you can test directly.

## Loop rules

1. **Agree on the seams first.** Before writing tests, list which public interface or boundary will be tested and what each one covers or leaves out.
2. **Red before green.** Write a single test that fails for the expected reason and run it to confirm the failure.
3. **Minimal vertical slice.** Write only the code needed for that test to pass, run again, and repeat with the next case.
4. **Refactor outside the loop.** Clean up duplication or names only when the tests are green (or in review), without breaking behavior.

Adapted from `tdd` (mattpocock/skills, MIT) and `tdd` / `test-behavior-not-implementation` (cursor/plugins, pstack, MIT).
