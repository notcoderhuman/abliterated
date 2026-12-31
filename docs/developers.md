# Abliterated Forge developer guide

## Local installation

Use Node 24 and a checkout of this repository. The CLI has no runtime dependencies. The package is private pending a separate registry release decision. From the repository root run

```sh
npm ci
npm run build
npm run build:sdk
npm pack ./packages/forge
npm install --global ./abliterated-forge-0.1.0.tgz
abliterated-forge update --source out/api/v1
abliterated-forge stats --json
```

To avoid a global install use `node packages/forge/cli.mjs` after the SDK build. Windows PowerShell users with restricted script execution can use npm.cmd and abliterated-forge.cmd. Use a trusted checkout. No model weights are needed.

## Read-only HTTP interface

Serve the exported out directory. Paths below are relative to `/api/v1/`. The production URL requires deployment of this milestone. Static hosting has no server-side filtering or write interface. Browser integrations should use same-origin requests unless their host explicitly supplies cross-origin headers.

| Path | Response |
| --- | --- |
| index.json | forge.catalogue.v1 manifest, snapshotAt, revision, byte length, schema and endpoint paths |
| models.json | Summary array with exact source IDs, evidence, architecture, parameter counts and two relative paths per model |
| models/{key}.json | revision, checkpoint, distributions grouped by repository and revision, inventory path |
| variants/{key}.json | revision and variants including precision, sizes, shard URLs, published hashes when available, companions and projectors |
| categories.json | Authoritative task taxonomy |
| hardware.json | Sourced hardware profiles with separate memory pools |
| runtimes.json and allocations.json | Runtime matrix and documented allocation scenarios |
| statistics.json | Catalogue totals and source snapshot timestamp |
| compatibility/records.json | Validated measurement ledger, currently empty |
| compatibility/schema.json | forge.compatibility.v1 record schema |
| schemas/{name}.json | Draft 2020-12 checkpoint, evidence, variant, distribution, profile, assessment, hardware, runtime and statistics schemas |
| snapshot.gz | Gzip JSON of public data for offline clients |

Use the model and inventory links returned by models.json. The key is SHA-256 of the exact UTF-8 checkpoint ID. Never normalize case for lookups. The revision is SHA-256 of snapshot.gz as served, distinct from each upstream repository revision. Revalidate the manifest on refresh and retain the last good dataset on failure. Compare partition revisions with the manifest before combining responses across deployments. The snapshot timestamp describes the catalogue. Inspect individual retrieval dates and matrix checked_at for source freshness. V1 may gain optional fields. Breaking changes require a new version path and explicit migration. Consumers should ignore unknown fields, preserve nulls and avoid hard-coding counts.

### Inspect a model in Node 24

```js
const base = new URL("http://127.0.0.1:4173/api/v1/")
async function get(path) {
  const response = await fetch(new URL(path, base))
  if (!response.ok) throw Error(String(response.status))
  return response.json()
}
const [manifest, models] = await Promise.all([get("index.json"), get("models.json")])
const item = models.find(m => m.id === "failspy/Llama-3-8B-Instruct-abliterated")
const detail = await get(item.model)
if (detail.revision !== manifest.revision) throw Error("Refresh manifest")
console.log(detail.checkpoint.abliteration, detail.distributions)
```

### Count evidence classifications with Python

Start the local server with `python -m scripts.serve_web` in another terminal.

```python
from collections import Counter
from urllib.request import urlopen
import json

with urlopen("http://127.0.0.1:4173/api/v1/models.json", timeout=15) as response:
    print(Counter(m["evidence"] for m in json.load(response)))
```

## Command reference

```sh
abliterated-forge --version
abliterated-forge --help
abliterated-forge update
abliterated-forge search qwen --format GGUF --quant Q4_K_M --evidence publisher-claimed --json
abliterated-forge models list --architecture LlamaForCausalLM --min 1000000000 --max 9000000000
abliterated-forge model show failspy/Llama-3-8B-Instruct-abliterated
abliterated-forge compare failspy/Llama-3-8B-Instruct-abliterated R41NH4RD/Qwen3-1.7B-Refusal-Removed
abliterated-forge hardware list
abliterated-forge hardware show rtx-3050-laptop-6
abliterated-forge runtimes list
abliterated-forge runtime show llama.cpp
abliterated-forge benchmarks
abliterated-forge recommend --ram 16 --storage 100 --context 4096 --batch 1 --format GGUF --preference memory
abliterated-forge recommend --device core-i5-12450hx --gpu rtx-3050-laptop-6 --os windows --ram 16 --runtime llama.cpp --storage 100 --temporary 2
abliterated-forge recommend --profile data/benchmarks/loq.input.json --variant mradermacher/Llama-3-8B-Instruct-abliterated-GGUF:Llama-3-8B-Instruct-abliterated.Q4_K_M.gguf --json
```

The last two examples represent the Lenovo LOQ with 6 GiB dedicated graphics and 16 GiB RAM. The storage values are hypothetical. Unconfirmed CUDA can produce an empty ranking. Inspect one exact variant for reasons including Unknown. Only pass --confirmed after verifying the actual driver, build and backend. A profile file accepts a profile object or the profile property from a Phase 5C scenario. For a version-specific allocation scenario set allocationVersion inside the profile. The outer benchmark fields are ignored. Use profile files for multi-GPU, KV-cache width, offloading and vision workloads. Keep shared memory separate from dedicated VRAM. --shared returns conservative uncertainty. Select Apple unified devices with --device. Custom dedicated graphics accept --vram, --manufacturer and --backend. CPU defaults are Windows x86_64, 16 GiB, 4096 context, batch one, llama.cpp and unknown free storage. Capacities use GiB. Preferences are balanced, quality, memory and speed. Ranking heuristics do not measure quality or throughput.

--limit caps lists or recommendations. Parameter filters use counts, inclusive. Architecture is exact. Format and quantization must match the same variant. --json writes one forge.cli.v1 envelope with revision, timestamp, inputs, result and limitations. Errors go to stderr and exit 1. Empty selections exit 0. Cache files under ~/.abliterated-forge or --cache DIRECTORY contain a 64-byte ASCII digest followed by the compressed snapshot. Only update uses the network. It makes at most two attempts per file with a 15-second timeout, validates SHA-256 and runtime definitions, and replaces the cache by same-directory rename. Integrity checks detect corruption but do not authenticate a malicious local source. Use only trusted directories. A snapshot older than seven days triggers a warning. No telemetry, model execution or automatic downloads of weights.

## Typed integration

Install the tarball locally in your project. Import catalogue, assess, rank, selectComponent and runtimeSupport from abliterated-forge. The package compiles the website engine directly. For example in Node ESM with a trusted local snapshot

```js
import { readFileSync } from "node:fs"
import { gunzipSync } from "node:zlib"
import { catalogue } from "abliterated-forge"
const data = JSON.parse(gunzipSync(readFileSync("out/api/v1/snapshot.gz")))
const api = catalogue(data)
const hits = api.searchModels("qwen", { format: "GGUF", quant: "Q4_K_M" })
console.log(api.getModel(hits[0].id).source_url)
console.log(api.compareModels(hits.slice(0, 2).map(m => m.id)).map(m => m.license))
```

Use estimateMemory(variantId, profile) to inspect a single assessment and recommendModels(profile, filters) for eligible ranked configurations. Use typed inputs from the same snapshot and compatible SDK release. Validate untrusted JSON against the advertised schemas before calling the library. The library expects the caller to supply valid profiles. The CLI also checks runtime and hardware selections. The engine does not require React.

## Evidence and contributions

A publisher claim, matching payload, verified repository metadata and established conversion relationship each answer different questions. None alone independently establishes a modification. Estimated, measured and externally published compatibility records use separate kinds. Validate records with `node scripts/compatibility.mjs check FILE` before review. Use the model's own license and access requirements. MIT covers project code. No downstream rights to model weights or third-party content are granted by this interface.

Change authoritative data or generator sources, never exported files. Include manufacturer sources for devices, revision-pinned publisher evidence for models and regression fixtures for allocation changes. Keep private review notes out of public inputs. Run `python -m pip install -r requirements.txt`, `python -m scripts.validate`, `npm run build`, `npm run test:sdk`, `npm run test:engine`, `npm run typecheck`, `npm run format:check` and `npm run test:web` with Chromium installed. Include a migration note for schema changes. Test package contents with `npm pack ./packages/forge --dry-run`.

## Local validation measurements

Windows 11 build 26300, Node 24.19.0, Playwright Chromium, reduced motion, 390 × 844 CSS pixels. Two sets of five alternating fresh-browser runs per build against separate local static servers used identical analysis data. Nearest-rank P95 is the maximum for these sample sizes. These are interaction timings on one machine and cannot establish a performance guarantee.

| Metric | Phase 5C median / P95 | Phase 5D median / P95 |
| --- | --- | --- |
| End-to-end search, ms | 119.5 / 138 | 115 / 201 |
| Input event to changed rows, ms | 37.9 / 39.6 | 37.0 / 38.6 |
| First basic CPU analysis, ms | 353.5 / 438 | 352.5 / 408 |
| Immediate JS heap, MiB | 27.5 / 35 | 35 / 35 |

The end-to-end search, analysis and immediate heap targets were missed. In five separate diagnostic runs per build after explicit garbage collection both retained 13 MiB in every run. This does not remove the transient memory cost. CLI subprocess samples with the local cache (seven per command) gave median / P95 times of 165 / 201 ms for version, 600 / 632 ms for statistics, 569 / 595 ms for Qwen search and 591 / 622 ms for one LOQ variant estimate. These include Node startup. Offline commands decompress the snapshot per process. Reuse a library instance for repeated queries. The API manifest was 722 bytes, model list 173,665 bytes and snapshot 1,867,502 bytes on this build.
## Phase 5E release candidate

The private 0.1.0 tarball targets Node 22.18+ within 22.x, 24.x and 26.x on Windows, macOS and Linux. It uses the website engine and requires no runtime dependencies. This release adds offline query indexes, conservative allocation explanations and exact variant lookup. The API v1 data contract is unchanged.

Run `abliterated-forge update` once to build indexes. For an offline machine, use `abliterated-forge update --source out/api/v1`. Statistics and search use separate indexes. Exact assessments use one of sixteen partitions selected by the variant ID digest. Full rankings and model details still use the full snapshot. The CLI validates the snapshot digest on every operation and checks each partition's digest, key and revision. Old caches and missing or damaged indexes fall back to the snapshot. Allow extra disk space for local indexes. A cache is trusted local data. Hashes detect corruption, not malicious replacement of a snapshot and its digest together.

### Using the SDK for repeated assessments

Load the catalogue once as in the typed integration example above. With the repository checkout available, reuse it for a context sweep.

```js
const scenario = JSON.parse(readFileSync("data/benchmarks/loq.input.json"))
for (const context of [2048, 4096, 8192]) {
  const assessment = api.estimateMemory(scenario.variantId, {
    ...scenario.profile, preference: "balanced", context
  })
  console.log(context, assessment.status, assessment.reasons)
}
```

The unconfirmed backend may return Unknown. Do not publish estimates as measured performance.

### Release procedure

1. Require explicit maintainer authorization before changing the private package flag or publishing. Check registry name ownership, maintainer credentials and two-factor authentication.
2. Use a clean checkout and Node 24. Run `npm ci`, `npm run build`, `npm run test:sdk`, `npm run test:package` and `npm audit --omit=dev`. Require the three operating-system jobs and website validation.
3. In an approved release PR remove the private flag only in packages/forge/package.json. Review MIT licensing, third-party attribution, declarations, CLI executable and bundled runtime fixtures. Keep the root application private.
4. Run `npm pack ./packages/forge --json`, inspect the files and integrity digest, install the exact tarball into an empty directory, then check `npm publish ./abliterated-forge-0.1.0.tgz --dry-run`. After authorization publish that audited tarball using the maintainer account and verify the registry integrity digest before announcing it.

### Starter contributions

- Add a regression fixture for a second documented unified-memory device. Check that dedicated VRAM stays separate.
- Document one missing runtime allocation using a pinned source, version, backend and reproduction steps. Keep Unknown where workspace or peak overlap is unresolved.
- Submit a real compatibility receipt using the benchmark template and validator. Redact local paths and private identifiers.
