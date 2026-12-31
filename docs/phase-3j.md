# Phase 3 exit assessment

## Release decision

Ship the validated catalogue and move recurring checks to maintenance. Keep evidence review open. Neither exhaustive discovery nor independent proof of modification has been achieved.

## Performance

Playwright Chromium 161.0.8219.4, Windows i5-12450HX, 390 × 844, reduced motion, localhost gzip, Codestral search then Basic CPU estimate. Five fresh browsers per condition, alternating order for the two 438-checkpoint builds. Trace runs excluded. Values are median / nearest-rank P95, which is the maximum for five samples.

| Build | Search ms | First analysis ms | Inventory read + JSON parse ms | Post-analysis heap MiB |
|---|---:|---:|---:|---:|
| 933a074 | 42 / 63 | 173 / 181 | 41.8 / 43.3 | 23 / 23 |
| Same data, grouped analysis payload | 43 / 52 | 160 / 165 | 14.8 / 21.3 | 16 / 27 |
| Final 439-checkpoint build | 41 / 47 | 164 / 186 | 29.7 / 42.1 | 16 / 24 |

A separate final five-run stage probe measured 38 ms median search, including 10.7 ms from input to updated DOM. First analysis took 173 ms including 25.1 ms resource duration. Use node scripts/profile-interactions.cjs against python -m scripts.serve_web after building. Browser automation latency includes waiting for the control and result. Resource duration excludes JSON decoding. The read/parse probe excludes object reconstruction, which is included in end-to-end analysis.

The old build also met median targets under controlled conditions. The historical slow regime remains unexplained. Do not attribute the entire historical difference to this patch. An isolated seven-pass Node probe measured median JSON parsing around 73 ms and ranking around 30 ms. A fixture yielded 4,081 matching variants but only 137 models. Grouping identical metadata reduces the final hardware transfer from 549,661 to 408,594 bytes at gzip level one. Ranking still evaluates every eligible variant. Only the best per model is retained for the result view. Tests compare expanded inventory, assessments, ordering and categories. No worker or speculative search rewrite was warranted.

## Evidence and coverage

The recent feed added 88 supplemental records and revisited 68 changed revisions. Two entered the strongest review lane. The MiniCPM card credits a different repository, so it remains a possible mirror. The Muse-Glimmer publisher identifies the upstream checkpoint and a permanent weight edit. All twelve published shards match the pinned metadata. One other Qwen candidate returned HTTP 404 during collection. No new specialist tasks were inferred.

The primary queue fell by 69, all from needs-lineage-review. 41 AWQ and 28 BnB cards match the exact source, publisher, format and creator header. Training language is separated only when it appears in the inherited section under the fixed template. A second pass added zero decisions. Supplemental acceptance is tracked separately. The [backlog profile](../data/sources/backlog-profile.json) and [priorities](../data/sources/review-priorities.json) retain unresolved cases.

The [maintenance queue](../data/sources/maintenance-review.json) lists pinned metadata gaps, hardware sources requiring review and six runtime limitations. Resolve 21 licenses only with derivative-specific terms, four counts with authoritative tensor or configuration evidence, and one absent inventory only when direct public files become available. Neither the 438 verified inventories nor the 439 publisher claims establish independent weight modification. All 13 categories have records but 102 of 128 tasks lack acceptable evidence.

## Hardware and ongoing work

228 profiles include 121 GPUs, 65 devices, 24 CPUs and 18 cloud profiles. Six [Apple M5 Pro and Max configurations](https://support.apple.com/en-us/148301) and [Snapdragon 8 Gen 3](https://www.qualcomm.com/smartphones/products/8-series/snapdragon-8-gen-3-mobile-platform) add capacity choices without guessing NPU support. No physical benchmarks. Eight full estimators remain. Android and KoboldCpp need application and workspace budgets, and MLX Swift needs cache class and concurrency evidence. ONNX Runtime GenAI needs graph and provider allocations, OpenVINO needs compiled IR and device-specific budgets, and Diffusers needs pipeline-specific spatial and encoder allocations. Retain Unknown until those inputs exist.

The weekly draft workflow refreshes recent releases, metadata and conversions, checks duplicates, inventories and documentation, fetches up to 250 missing lineage cards, and emits review receipts. Link checks reuse only fresh matching successes. Broad task searches now require explicit dispatch after source or taxonomy changes. Daily inspection remains separate. Human review is required before publication. Manufacturer specifications and runtime allocation changes still require manual validation.

Next priorities are a reviewer interface for conflicting parent claims, versioned runtime allocation fixtures and repeated low-power device profiling. Revisit unsupported tasks when new publisher evidence appears.
