# Batch 8 · Gen11 core, context epoch, evidence contracts, and core documentation

This batch ports, generalizes, and tests the Gen11 adaptive context compiler (#46), uint64 context epoch (#33), bounded evidence contracts (F-025), peer drift classification, missing Gen10 core documentation surfaces, historical lineage notes, and the F-037 cross-platform tooling baseline.

## Source provenance

All ported surfaces originate from `RavenEibu/ai-context` (read-only):

| Surface | Source ref / commit | Target in Wayslate | Notes |
| --- | --- | --- | --- |
| Gen11 Context Compiler | `origin/gen11/context-compiler` (`e8e8d55f118223c3b44810ba3c27acc9dde7f017`) | `tools/context_compiler.py`, `tests/framework/test_context_compiler.py`, `core/CONTEXT_COMPILER.md` | Ported P0 pure planner verbatim and added P1 pure non-authorizing Rule Cards, strict vs. assisted fidelity verification (`check_fidelity`), and non-advancing `RULES_ONLY` overflow recovery (`materialize_recovery`). |
| Context Epoch (#33) | `main` (`f410dcb1ea954333cc06bb631c51b1fa5c748974`) | `tools/context_epoch.py`, `tests/framework/test_context_epoch.py`, `contracts/work-context.schema.json` | Ported uint64 hex codec and transition verifier; added optional non-negative integer `epoch` (uint64) to `WorkContext` schema preserving full backwards compatibility. |
| Evidence Contracts (F-025) | `main` (`f410dcb1ea954333cc06bb631c51b1fa5c748974`) | `tools/evidence_contracts.py`, `tests/framework/test_interactive_evidence_contracts.py` | Generalized to Python 3.11+ stdlib only (removed `jsonschema` dependency and repo-specific project paths), embedded default read-only 15-probe catalog, and rewrote all fixtures as synthetic. |
| Peer Drift Classifier | `main` (`f410dcb1ea954333cc06bb631c51b1fa5c748974`) | `tools/peer_drift.py`, `tests/framework/test_peer_drift.py` | Pure read-only drift classifier generalized to `wayslate/peer-drift-evidence/v1` with synthetic branch/ref fixtures. |
| Missing Core Docs (7) | `main` (`f410dcb1ea954333cc06bb631c51b1fa5c748974`) | `core/FRAMEWORK.md`, `core/EVOLUTION.md`, `core/EVIDENCE.md`, `core/SOURCE_COHERENCE.md`, `core/FRESHNESS.md`, `core/AUTHORITY.md`, `core/RESPONSE_CHECKPOINT.md` | Ported from `framework/{README,evolution,evidence-layer-claims,source-coherence,work-context-freshness,authority-first-workspace,response-checkpoint}.md`; rewritten in English with cooperative default framing and zero private markers. |
| History & Lineage | `main` (`f410dcb1ea954333cc06bb631c51b1fa5c748974`) | `docs/history/README.md` | Sanitized Gen1–Gen11 and multi-seat-to-cooperative lineage note. |
| Cross-Platform Baseline (F-037) | Native to Wayslate | `core/TOOLING_BASELINE.md`, `.gitattributes` | Documents Python 3.11+ stdlib-only, explicit UTF-8, LF enforcement, `pathlib` safety, and OS qualification policy; `.gitattributes` enforces LF across text/code/scripts/docs. |

## Boundary compliance

- Zero edits to integrator-owned files (`tools/wayslate/__main__.py`, `MANIFEST.toml`, `README.md`, `docs/cli.md`, `CHANGELOG.md`).
- Zero personal/company names, hosts, or private paths (`python3 tools/manifest_check.py` exits 0).
- Python 3.11+ standard library only across all ported tools and tests.
