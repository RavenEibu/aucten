---
name: local-model-run
description: Execute coding and reasoning tasks on small local models (<=27B) using compact P0 prompts, deterministic early exit, 1-retry anti-regression rollback, and inter-cycle context clearing. Use when running or orchestrating local or quantized models (profile-27b), sizing local context/VRAM, or for "run on local model", "local cascade", or "27B profile".
---

# Local model run

Run small local models (`<=27B`) with the same authority and evidence contracts as frontier models, enforced in deterministic tools rather than model memory, and shaped to avoid context bloat and destructive repair loops.

Core invariants: `ROUTING != AUTHORIZATION`; `LOWEST_SUFFICIENT_LAYER_WINS`; `100%_TEST_PASS -> EARLY_EXIT`.

## Steps

1. **Budget VRAM and context realistically**: account for `weights (all MoE experts) + KV cache + runtime buffers + OS margin` staying 100% in GPU VRAM before the CPU-offload cliff. Count tokens with the target model's real tokenizer; keep prompts to a compact P0 core (~4.8k tokens) plus at most 3 routed docs (never preload full policy manuals or >12k noisy input).
2. **Choose the entry tier (gate-driven cascade)**:
   - Deterministic test suite or linter already exists → start with a single local developer model inside a network-isolated, read-only-workspace sandbox (e.g., `bwrap --unshare-all`, with hidden holdout suites unmounted and symlink/TOCTOU checks active).
   - Spec is ambiguous or hides math, crypto, or concurrency invariants → run one upfront Architect pass to write explicit invariants and edge cases before coding.
3. **Stop on objective early exit**: if the test suite exits `0` with zero failures, return the solution immediately—zero extra critic or synthesis passes.
4. **Cap blind self-repair at 1 cycle with checkpoint rollback**: checkpoint the best passing version before each edit. Allow at most **1** local traceback repair cycle. If failures persist, oscillate on the same error signature, or regress below the prior best score, roll back to the best checkpoint and escalate to a stronger arbiter model (or frontier/human).
5. **Clear state between roles and cycles**: wipe intermediate chat reasoning between turns and pass only three clean inputs: immutable original spec, current diff, and structured sandbox failure report.
6. **Measure cleanly and log**: check `finish_reason=length` (exhausted reasoning tokens) separately from logic or quantization defects, poll VRAM continuously during benchmarks (not end-of-turn), and record outcomes via `wayslate route-log log`. Report in the human's language (`wayslate lang`).

## Known traps

- **Unconditional councils**: running a multi-agent panel on well-specified tasks adds 4–5x latency with no accuracy gain.
- **Over-editing spiral**: allowing 2+ blind self-repair attempts triggers whole-file rewrites that destroy partial working solutions.
- **Advertised context illusion**: small models lose retrieval accuracy well before their advertised context window, and irrelevant fragments hurt them more than frontier models.

## Do not

- Relax write gates, branch guards, or claim calibration for small models—enforce them in deterministic tools.
- Carry noisy failed chain-of-thought across repair cycles, or mount holdout tests inside the editing sandbox.
- Extrapolate another model's benchmark to a target local model without measuring on its real tokenizer.
