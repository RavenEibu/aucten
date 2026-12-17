---
name: benchmark-checklist
description: Review a performance measurement or a model comparison before reporting it or acting on it (bottleneck, tuning, limits, errors, repeatability, relevance and whether the work actually happened). Use when measuring latency, CPU or memory, comparing local models, or claiming a measured improvement or regression.
---

# Measurement checklist

Answer each question with evidence from a run, not an assumption about the code. For a ballpark number the user asked for, one run is enough: still check questions 4 and 7 and say it was a single run. A choice between options is never a ballpark.

## Before running

- Write the claim you expect to make, in the words you would report it with ("the daemon uses under 15 MB RSS at idle"). The questions test that sentence.
- Read the measurement script: what it times, what it counts and what it ignores.
- Check load and cores (`uptime`, `nproc`). If the machine is busy, know what is running; if it cannot be stopped, interleave the sides and say so.

## Questions

1. **Why not twice as fast?** Name the bottleneck with a profile taken on a run you do not report (profilers distort): CPU per process, `perf` or `py-spy`, I/O wait, syscall counts. If the load generator saturates first, you measured the generator.
2. **Was it tuned?** Each side runs as in production: release build, flags, batching, caches as cold or warm as there, same versions and data. If one side runs on defaults, you compared configurations, not implementations. For local models: same quantization, context and thread count.
3. **Did it break limits?** Do the math: bytes per second against disk and network bandwidth, operations per cost against cores, and time saved against the time of what changed. Removing something that takes 10% speeds things up by at most 11%. A result beyond a limit measured something else (a cache, a no-op, a fast error).
4. **Were there errors?** Count failures and unsuccessful responses and check the outputs are correct, not just present. Rejections are fast and retries are slow.
5. **Does it reproduce?** At least 5 runs per side, alternating (A, B, A, B…), with median and range. A difference smaller than the run-to-run variation is not a measurable difference.
6. **Does it matter?** Next to a micro number, measure the full path the user waits on, with realistic sizes and concurrency, and express the micro number as a share of the total.
7. **Did the work happen?** Confirm the work ran inside the timed region: the request arrived, rows were written, bytes were read and the result was used. Lazy code or timeouts produce numbers for work that never happened.

## Report

- Start with the verdict: faster, slower, no measurable difference, or inconclusive.
- Give the number with its unit, the run count, the range and the bottleneck: "p50 41 ms → 33 ms, median of 7 runs per side, range 32 to 35 ms, bound by JSON parsing on one core".
- It is **inconclusive** if a difference is claimed without being able to name the bottleneck, if one side ran untuned, or if 4 and 7 could not be verified. Name the gap.
- Keep runs, range and bottleneck evidence in a notes file, not in a PR body.

Adapted from `benchmark-checklist` (cursor/plugins, pstack, MIT).
