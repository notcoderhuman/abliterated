---
name: Benchmark submission
about: Submit a reproducible checkpoint-specific measurement
title: 'Benchmark: '
---

Exact checkpoint and revision:

Benchmark, score, units and evaluation method:

Quantization and files:

Hardware, operating system and runtime version:

Context, batch size, prompt/output lengths and measurement date:

Source URL and reproduction instructions:

For an inference report, attach a redacted forge.compatibility.v1 record validated with node scripts/compatibility.mjs check. See docs/compatibility-testing.md.

- Evidence class (local measurement or published source)
- Checkpoint and distribution revision pins
- Backend, driver, offloading and cache configuration
- Load outcome and error if applicable
- Peak RAM and dedicated VRAM in MiB, including sampling method
- Prompt and generation rates, first-token latency and repeat count
- Exact benign workload and reproduction instructions

Leave unmeasured values null. Never attach model files or private logs.

Attach a redacted JSON receipt validated with `node scripts/compatibility.mjs check FILE`. Include exact runtime and OS versions, model and distribution revisions, driver version and commands to reproduce. Mark the source as measured or published and link external measurements. Leave unknown metrics null. Do not submit generated estimates as observations.
