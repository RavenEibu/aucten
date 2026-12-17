# Batch 5 framework tools and GenX

## Source revisions

- `framework-evolution` at `95afdf6439686182f727e96fb86f91d36d3c6e34`
- `main` at `f410dcb1ea954333cc06bb631c51b1fa5c748974`

Both commits are from the source `ai-context` repository. The port uses the
evolution ref wherever it contains the source file and uses `main` for the files
available only there. The `seat_state.py` port starts from the evolution ref and
also applies the `main` duplicate-version precheck so recovery rejects conflicting
records before applying any event. The full `main` blob for that file is
`6449d6a0ea8ecb2f3bb051af10a124668b2d9bf0`.

The inventory records each source blob before translation or relocation. Test
fixtures use reserved example domains and synthetic data. The old deployment-v1
schema is present as a test fixture for the v1 tools.

## Manifest rows

| Source | Target | Ref | Source blob | Port notes |
| --- | --- | --- | --- | --- |
| `clients/genx/CHANGELOG.md` | `clients/genx/CHANGELOG.md` | `main` | `af2f3ee3305263369efe803c10f8930279685940` | Translated release notes and documented bundled tools. |
| `clients/genx/README.md` | `clients/genx/README.md` | `main` | `05d1d47906aed6e8387247e89f3e4468a80dd91d` | Translated usage and documented running from the checkout with synthetic examples. |
| `clients/genx/SHA256SUMS` | `clients/genx/SHA256SUMS` | `main` | `fd23ffb5060f24bd9726a1821536c2bfdb4bfd50` | Regenerated for the 16 shipped client files, including the relocated helpers. |
| `clients/genx/VERSION` | `clients/genx/VERSION` | `main` | `d917d3e26adc9854b4569871e20111c38de2606f` | Copied unchanged. |
| `clients/genx/adapters/__init__.py` | `clients/genx/adapters/__init__.py` | `main` | `c5b962e5e0ec00540738c1cf29c6f2f14179ffab` | Copied unchanged. |
| `clients/genx/adapters/claude_code.py` | `clients/genx/adapters/claude_code.py` | `main` | `866ae0e4dcfb15def030c0b87ceb661472c7a0f5` | Copied unchanged. |
| `clients/genx/adapters/codex.py` | `clients/genx/adapters/codex.py` | `main` | `10b12a739f3b7152dcc009046ad5ad72806594b8` | Copied unchanged. |
| `clients/genx/genx` | `clients/genx/genx` | `main` | `c254a6429606a0d3c8fb2d06b53b1d6429addf61` | Copied unchanged. |
| `clients/genx/genx_core/__init__.py` | `clients/genx/genx_core/__init__.py` | `main` | `e69de29bb2d1d6434b8b29ae775ad8c2e48c5391` | Copied unchanged. |
| `clients/genx/genx_core/cli.py` | `clients/genx/genx_core/cli.py` | `main` | `ce716899c075a68c46dcce25831c5ca0589910c1` | Translated messages and prompts, bundled tools by default, and retained explicit external pin verification. |
| `clients/genx/genx_core/detail.py` | `clients/genx/genx_core/detail.py` | `main` | `601d6f369c5cfd42baaee9fd7a9442eba84917e0` | Translated all status detail levels. |
| `clients/genx/genx_core/gate01.py` | `clients/genx/genx_core/gate01.py` | `main` | `0388086eaca8a1d0103b1f1910008b4efbd4826b` | Copied unchanged. |
| `clients/genx/genx_core/host_store.py` | `clients/genx/genx_core/host_store.py` | `main` | `2aa552c27b8352005367d869c9a48cbe76fbfa3c` | Copied unchanged. |
| `clients/genx/pins.json` | `clients/genx/pins.json` | `main` | `f16c3c3c2f370b169c3bf41ee5b1cfb0012aecc7` | Removed the private remote and retained the legacy external tools commit pin. |
| `framework/contracts/deployment.schema.json` | `tests/framework/fixtures/deployment.schema.json` | `framework-evolution` | `13757a5a894529863b67c37690df0731a6b08983` | Sanitized schema identifiers for test use. |
| `framework/contracts/durable-delta.schema.json` | `tests/framework/fixtures/durable-delta.schema.json` | `framework-evolution` | `db8ce5dc857bdc1c318256c6c302807d30087d3d` | Sanitized schema identifiers for test use. |
| `framework/contracts/evolution.schema.json` | `tests/framework/fixtures/evolution.schema.json` | `framework-evolution` | `db5eab8ac02eed800ff34d5e6f523c8506f8c163` | Sanitized schema identifiers for test use. |
| `framework/contracts/seat-context.schema.json` | `tests/framework/fixtures/seat-context.schema.json` | `framework-evolution` | `0af5f8091c6c121cc9aca5410357ccf9837762a2` | Sanitized schema identifiers for test use. |
| `framework/contracts/work-context.schema.json` | `tests/framework/fixtures/work-context.schema.json` | `framework-evolution` | `6b1248c059f709bd1e5a7e63fdf70549296d05cd` | Sanitized schema identifiers for test use. |
| `tests/test_gen9_features.py` | `tests/framework/test_gen9_features.py` | `framework-evolution` | `9cf4ce3b896634c9056b0939d56070eab155663c` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_genx10_facade.py` | `tests/framework/test_genx10_facade.py` | `main` | `bad992f0b1744bf03a8f99f269414b0a8c3a5bdd` | Used a synthetic product marker and the relocated facade. |
| `tests/test_genx10_predisplay.py` | `tests/framework/test_genx10_predisplay.py` | `main` | `e4e715fd8aa5f6addede4ea2a2f710810fc1ed4d` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_genx10_predisplay_process.py` | `tests/framework/test_genx10_predisplay_process.py` | `main` | `b71861e0eef1c8ff7ad4e2042ca3940a1c0c16e4` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_gx_offline_recovery_and_corruption.py` | `tests/framework/test_gx_offline_recovery_and_corruption.py` | `main` | `072200bd0955fbe98e2b9253036de88eb0427fbe` | Uses synthetic seat data, temporary Git repositories, and the relocated private-state tools. |
| `tools/agent_process.py` | `clients/genx/agent_process.py` | `main` | `d7d18a04d7756d41f114a30aa2a7b415a7326015` | Relocated the existing implementation. |
| `tools/authority_workspace.py` | `tools/authority_workspace.py` | `framework-evolution` | `be7803cf319ee50af51a298dc521ad22534069a9` | Copied unchanged. |
| `tools/capability_action.py` | `modules/capabilities/capability_action.py` | `framework-evolution` | `8351f6b16dec2eab2c034998909daf0c6455034d` | Relocated the existing implementation. |
| `tools/context_budget_probe.py` | `tools/dev/context_budget_probe.py` | `framework-evolution` | `88d36cc6a37b37610334ab9d53cea259b37549ff` | Moved the read-only measurement utility into the development tools directory. |
| `tools/evidence_claim_gate.py` | `tools/evidence_claim_gate.py` | `framework-evolution` | `fba26be2bdd416c318135341004381e36dc07dfd` | Copied unchanged. |
| `tools/framework_evolution.py` | `tools/framework_evolution.py` | `framework-evolution` | `c63ca0663a5c5c6329b2aa565987eb96b81e7979` | Supports the Wayslate channel identifier and the legacy wire identifier. |
| `tools/framework_setup.py` | `tools/init/framework_setup.py` | `framework-evolution` | `12ec7b935d68fef01686859df53398450119c7a1` | Adjusted the default root after the move. Kept deployment v1. |
| `tools/genx10_facade.py` | `clients/genx/genx10_facade.py` | `main` | `3ae66cf07baa6ed6a2aa094d35764a6be1c6fca8` | Updated framework references in the planner documentation. |
| `tools/phase_context_plan.py` | `tools/phase_context_plan.py` | `framework-evolution` | `daa6f3fdf1dc3ec8f10a2abcb220667def639c59` | Copied unchanged. |
| `tools/predisplay_controller.py` | `clients/genx/predisplay_controller.py` | `main` | `7f035bc3facc13893291e935eb979d791a772ce5` | Relocated the existing implementation. |
| `tools/response_checkpoint.py` | `tools/response_checkpoint.py` | `framework-evolution` | `a4cbdeaa544d509c54b461f679a218000ec6af5f` | Copied unchanged. |
| `tools/route_context.py` | `tools/route_context.py` | `framework-evolution` | `0fe563812ae99037ed5731426bc3c094e4bec9a1` | Added a workspace root option for the registry, task paths, and validation. |
| `tools/seat_state.py` | `modules/private-state/seat_state.py` | `framework-evolution` | `1fbae76e9d22e788a01ca0c132ffdc3707a8e0b7` | Adjusted the default root and applied the duplicate-event precheck from source `main`. |
| `tools/source_coherence.py` | `tools/source_coherence.py` | `framework-evolution` | `ad8a5ee1c86b5dadfb86a55a410672979eac9107` | Copied unchanged. |
| `tools/synthetic_answer_citation_gate.py` | `tools/synthetic_answer_citation_gate.py` | `framework-evolution` | `62e698a5b89e1ff649441d3bb5926e65d1dc7513` | Copied unchanged. |
| `tools/work_context_freshness.py` | `tools/work_context_freshness.py` | `framework-evolution` | `b444dbc6a4f1ea01f75c50a0e0e204b4d445000f` | Copied unchanged. |
| `tools/workspace_mapper.py` | `tools/init/workspace_mapper.py` | `framework-evolution` | `c56272e4a75404a156aca88b21ef93302f659137` | Adjusted the default root after the move. Kept deployment v1. |

## Supporting tools, tests, and fixtures

| Source | Target | Ref | Source blob | Port notes |
| --- | --- | --- | --- | --- |
| `clients/genx/tests/test_gate01_coverage.py` | `tests/framework/test_gate01_coverage.py` | `main` | `78c21e30a2a422d14c1dcf448fce1ec40d8c789b` | Uses the relocated client and a neutral prompt. |
| `clients/genx/tests/test_gate01_violation.py` | `tests/framework/test_gate01_violation.py` | `main` | `d64f9e0da5aa410de4aa8a8c3a1d417234703633` | Uses the bundled client for receipt status and clearing. |
| `clients/genx/tests/test_genx_host.py` | `tests/framework/test_genx_host.py` | `main` | `5e76e8d287c9e5008ee383105b2e72a863f3eeb8` | Translated test inputs and expected messages. Uses bundled tools and synthetic model subprocesses. |
| `clients/genx/tests/test_gx033_detail_levels.py` | `tests/framework/test_gx033_detail_levels.py` | `main` | `7189cb4beb7dc07335424ddbd847789bce64bfb2` | Updated expectations for the English status messages. |
| `clients/genx/tests/test_revocation.py` | `tests/framework/test_revocation.py` | `main` | `a57db46158fef1bf2560bcb4860049add79daf0c` | Translated test inputs and expected messages. Uses bundled tools and passes the final chat line to communicate. |
| `tests/test_capability_action.py` | `tests/framework/test_capability_action.py` | `framework-evolution` | `4dff7f0e38714db1140776d63f8bfa547333d283` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_evidence_claim_gate.py` | `tests/framework/test_evidence_claim_gate.py` | `framework-evolution` | `1ef5f1df40515aa0ace6c5a9d5452ca507584a67` | Kept executable gate tests. Left source policy-document assertions to integration. |
| `tests/test_framework_evolution.py` | `tests/framework/test_framework_evolution.py` | `framework-evolution` | `fc8b59ef510525555f4124016c2f8e6075f2d8e4` | Used a synthetic manifest and a temporary Git remote. Dropped source publication and registration assertions. |
| `tests/test_framework_setup.py` | `tests/framework/test_framework_setup.py` | `framework-evolution` | `c792dca5e79f17828dcb596849998b6c654f5998` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_phase_context_plan.py` | `tests/framework/test_phase_context_plan.py` | `main` | `7a1338cc8dd30626e5d92dae54d9f9b0c567a842` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_route_context.py` | `tests/framework/test_route_context.py` | `framework-evolution` | `cec54f6f90ad374ae48eeaad08ae6979c0ed0c6e` | Uses a synthetic registry, project IDs, repository names, and English queries. |
| `tests/test_single_seat_framework.py` | `tests/framework/test_single_seat_framework.py` | `framework-evolution` | `9a895917b2a9da1a1843d3cb4ae335ecd0970589` | Used a synthetic v1 workspace and fixture schemas for validation and mapper tests. |
| `tests/test_source_coherence.py` | `tests/framework/test_source_coherence.py` | `framework-evolution` | `881955f8de4d1bcd119782dd2a1060e6e6efb82d` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_synthetic_answer_citation_gate.py` | `tests/framework/test_synthetic_answer_citation_gate.py` | `main` | `29e9b9da2f2aa535ef488ddd7d9633a76a5da53a` | Updated imports and paths for isolated unittest discovery. |
| `tests/test_work_context_freshness.py` | `tests/framework/test_work_context_freshness.py` | `framework-evolution` | `543d0c2c4d050b5fd1ae8e1ca5db8aee19b7a492` | Uses the synthetic framework schema instead of reading source checkout schemas. |
| `tools/local_state.py` | `modules/private-state/local_state.py` | `framework-evolution` | `cb99a759ae6e10e81e2ddf0d0478a7fef4a3b914` | Adjusted the default workspace after the move. Used by the offline recovery suite. |
| `tools/test_context_budget_probe.py` | `tests/framework/test_context_budget_probe.py` | `main` | `cc1a00acb17a8395a729f89385056d14bfdce53b` | Uses synthetic task IDs and calls the relocated probe. |

`tests/framework/__init__.py` enables unittest discovery of the test package.

## Verification

The suite needs Python 3.11 or later, Git, and `jsonschema`.

- `python3 -m unittest discover -s tests -v` discovered 260 tests. All 259
  enabled tests passed in the 40-second run. The real-model smoke test was
  skipped and remains opt-in via `GENX_REAL_MODEL=1`.
- `python3 tools/manifest_check.py` reports
  `OK: 14 surfaces, 57 gen10 dispositions, 0 problems`.
- `sha256sum -c SHA256SUMS` from `clients/genx` verifies all 16 entries.

## Integration questions

- How should `wayslate init` supply the v1 contracts when running the legacy
  setup, mapper, and private-state tools? These tools still read the target
  workspace's `framework/contracts/` for v1 validation.
- Does the integrator want a separate release package for GenX? This batch
  runs the client from the Wayslate checkout. The standalone installer and build
  scripts have no matching rows in this batch's manifest scope.
