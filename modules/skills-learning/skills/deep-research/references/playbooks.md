# Domain playbooks for deep research

Load only the playbook(s) relevant to the current investigation.

## A. Repository & multi-repo codebase deep dive

1. **Map before reading:** inspect entrypoints, manifests/configs, directory tree, and routing files first; fan out read-only subagents (1 per module/repo) when 10+ files must be audited, writing intermediate notes to a scratch file to avoid context rot.
2. **Trace real behavior end-to-end:** follow entry -> validation -> state mutation -> persistence -> error paths, citing exact `file:line`.
3. **Check git history for "why":** use `git log -S` / `git log -L` / merge commits to distinguish intentional invariants from legacy accidents.
4. **Docs vs code check:** compare README/specs against real implementation and tests; flag mismatches as `CONFLICTING_SOURCE`.
5. **Hidden edges & Coverage Manifest:** check dynamic imports, reflection, env vars, YAML/TOML hooks, CI workflows, and sibling repos. Always report what directories/repos were audited in full, sampled, or skipped.

## B. Technology, library, or architecture comparison

1. Pin exact versions and release dates for every candidate; tag >12-month sources `STALE_RISK` until checked against the latest release notes.
2. Verify license (`SPDX`) directly in each repo's `LICENSE` file, plus runtime dependencies and OS/platform support.
3. Inspect maintenance health directly: latest release date, commit cadence, open critical issues, breaking-change policy.
4. Run adversarial queries: `"<tool>" limitations OR migration away OR regression OR postmortem`.
5. Verify numbers/TCO/sizing with an executed Python script; for performance numbers pair with `benchmark-checklist`.

## C. Post-cutoff facts, APIs, standards, and specs

1. Cross-check web search with primary endpoints: official changelogs, RFCs, JSON/OpenAPI schemas, GitHub releases, arXiv API, HN Algolia.
2. If a raw HTTP fetch returns an empty SPA/JS shell (<500 chars useful text) or 403/paywall, escalate to rendered reading or mark `UNCHECKED (JS/paywall)`.
3. Quote exact section/version and observation date (`YYYY-MM-DD`); report doc-vs-runtime mismatches as `CONFLICTING_SOURCE`.

## D. Market, product, and competitor analysis

1. Inspect live product pages, pricing pages, public docs, status pages, and changelogs directly.
2. Cross-check marketing claims against independent user reports (GitHub issues, postmortems, technical forums).
3. Separate shipped facts from roadmap promises (`ROADMAP != SHIPPED`) and verify pricing math with a script.

## E. Scientific, medical, legal, or policy evidence synthesis

1. Prioritize primary peer-reviewed studies, systematic reviews, official statutes, or regulatory texts over press summaries.
2. Note sample size, methodology, publication date, jurisdiction, and funding/conflicts of interest where visible.
3. State clearly where licensed legal/medical verification remains `UNCHECKED`.

## F. Naming, brand, and package namespace audits

Before recommending or approving any project, brand, or package name:
1. Run the bundled stdlib multi-source checker (0 dependencies):
   ```bash
   python3 <skill-dir>/scripts/check_name.py <candidate-1> [candidate-2 ...]
   ```
   Checks PyPI, npm, crates.io, RubyGems, Homebrew (formula/cask), GitHub (handle + repos), GitLab.com, Codeberg, and DNS/HTTP on `.com/.dev/.io/.ai/.org/.app`, `get<name>.com`, `use<name>.com`.
2. Run exact-match web queries: `"<name>"`, `"<name>" software OR app OR tool`, `"<name>" gitlab OR codeberg OR forgejo OR sourcehut`, `"<name>" trademark OR company`.
3. Classify every hit honestly:
   - `BLOCKER`: active product/company in same or adjacent space, active commercial domain, registered trademark, or taken required registry.
   - `CAUTION`: phonetic/spelling collision, parked domain, or active project in another category.
   - `NOISE`: dead 0-star hobby repo in an unrelated category or unrelated handle.
   - `UNCHECKED`: rate-limited APIs or manual trademark databases (USPTO `tmsearch.uspto.gov`, EUIPO `euipo.europa.eu/eSearch/`, WIPO `branddb.wipo.int`, local IP offices).
