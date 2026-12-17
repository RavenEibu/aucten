# AI bootstrap: working on Wayslate itself

Read this first when you work **on** this repository (not when you use Wayslate in another repo).

1. **Language:** everything here is English (code, docs, schemas, commit messages). Talk to the human in their own language.
2. **Source of truth:** until extraction finishes, framework content lives in `RavenEibu/ai-context`. Move it here only through `MANIFEST.toml`: set the surface's `disposition`, copy it, and record the source commit. Never edit a copy here and forget the source.
3. **Planning:** `RavenEibu/ai-framework-control` decides priority (roadmap lanes K0–K6). This repo does not invent scope.
4. **Nothing private:** no personal data, hostnames, work systems, customer or employer names. Examples are synthetic. Run `python3 tools/manifest_check.py` before committing.
5. **Changes:** branch and pull request; the owner merges. No AI attribution: no `Co-Authored-By` trailers in commits and no "Generated with" footers in pull requests. Agents never change the repository's visibility or add an open license.
