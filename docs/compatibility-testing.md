# Compatibility submissions

Use Node 24 from a checkout of the repository. The tools read tracked metadata and call the same assessment function as the hardware finder. They do not fetch model files, install runtimes, run contributor commands or establish that a measurement is true.

## Reproduce an estimate

In PowerShell 7, from the repository root, run the following commands.

```powershell
New-Item -ItemType Directory -Force .cache | Out-Null
node scripts/compatibility.mjs estimate data/benchmarks/loq.input.json > .cache/loq-estimate.json
node scripts/compatibility.mjs check .cache/loq-estimate.json
node --test tests/compatibility.test.mjs
```

[The LOQ input](../data/benchmarks/loq.input.json) is a planning scenario. It assumes an i5-12450HX, 6 GiB RTX 3050 laptop GPU, 16 GiB RAM, one sequence, 4,096 tokens and an F16 cache. The example supplies illustrative storage and OS reserves. GPU backend confirmation is false. Unknown is expected even when a subset of memory figures is calculable. No installed build, physical load or measured performance is claimed.

Copy the input privately to change hardware or workload. Use IDs from data/hardware/components.json. Take the checkpoint revision from data/models/catalogue.json and distribution revision and variant ID from data/quantizations/variants.json. Use the exact runtime build as the scenario version. Recheck both pins when the catalogue changes. See [allocation scenarios](hardware-engine-3.md) for restrictions on partial estimates.

## Submit an observation

```powershell
node scripts/compatibility.mjs template data/benchmarks/loq.input.json > .cache/observation.json
# Edit the private draft with the actual environment, evidence and outcome.
node scripts/compatibility.mjs check .cache/observation.json
node scripts/compatibility.mjs ledger
```

The template is intentionally incomplete. Start with an input matching the real hardware and variant. A template is neither a measurement nor a command to load a model. Only use a trusted, already installed runtime and legitimately available local files. Never enable remote model code. Do not paste private prompts, secrets, machine identifiers or personal paths into evidence.

Submit via the benchmark issue template or a reviewed PR. Use the same benign task across compared runs, for example summarizing the water cycle in two sentences. Record the exact prompt, tokenizer and input/output token counts. Report cold and warm trials separately. Note warmup count, repeats, statistic, sampling settings, driver version, KV precision, offload layers, GPU split and monitoring tool in instructions. Do not combine readings from different runs into a fictitious single run.

### Record contract

The envelope is forge.compatibility.v1. The validator checks strict keys and local catalogue identity.

| Field | Meaning |
|---|---|
| kind | estimate, measured by the submitting tester, or published by an external source |
| model | Checkpoint ID, checkpoint revision, variant ID, distribution repository and revision, format and exact precision label |
| profile | Documented hardware IDs, architecture, installed RAM, separate GPU pools, storage, reserves, mode, backend, runtime ID, context, concurrent sequence count, workload, cache width, offloading and confirmation flags |
| osVersion / runtimeVersion | Exact OS release and runtime version, build number or 40-character commit |
| date | ISO calendar date of the test or estimate |
| workload / instructions | Benign prompt or workload description and reproduction steps, including any auxiliary files |
| source | Null for estimates, a redacted receipt reference for local measurements or an HTTPS citation for published evidence |
| load / failure | untested for estimates, loaded for successful loads, or failed with an explanation |
| metrics | peakRamMiB and peakVramMiB for memory, promptTokensPerSecond and generationTokensPerSecond for rates, timeToFirstTokenMs for latency |
| estimate | Replayed assessment for estimates only. Always null for observations |

Use null when a metric was not measured. Report the memory sampling method, baseline and whether values are process or system peaks. Do not add unified RAM and GPU-reported usage. For multiple dedicated devices, specify the per-device breakdown and sampling instant in the reproduction notes. Measure first-token latency from submission to first emitted token. Separate prompt processing from generation and explain whether the first token is counted. Failed loads can include measured peaks but cannot include tokens per second or time to first token.

Only reviewed measured or published records belong in data/benchmarks/measurements.json. The validator rechecks current metadata and detects repeated receipts. If a pin becomes historical, keep the original receipt for review rather than changing it to a new revision. The checker cannot authenticate an author, confirm a remote citation, prove a run took place or establish independent weight modification. Benchmark submissions never automatically promote models or change recommendations.
