# Phase 3I

## Evidence

The primary queue excludes accepted IDs and uses only the latest decision for each candidate. Phase 3H's 1,019 conversions came from 651 derivative reviews, 240 conversion-lineage decisions and 128 needs-lineage-review decisions. Subtracting all conversions from a single queue would overstate progress.

In this pass 895 targeted card requests yielded 41 confirmations under existing rules. A new RichardErkhov rule resolved 23 further BnB distributions by matching a publisher declaration, quantization title, creator and unique source before the inherited model description. Contradictory structured metadata prevents promotion. These 64 decisions and three reviewed originals took the queue from 11,973 to 11,906, including 9,164 still needing lineage review. See the revision pins in the [decision log](../data/candidates/review-decisions.json) and [reviews](../data/sources/reviews.json).

438 publisher claims, 10,628 configurations, 1,291 external distribution repositories, 20,695 distinct file URLs and 9,447 weight payload groups. Six separate ComfyUI tensors in the new Gemma repository are inventoried separately. An initial verification mismatch exposed these files. All 437 available original inventories now match published metadata. The huihui-ai Qwen2.5 32B original is still unavailable. No independent modification verification. 21 licenses and four parameter counts remain unknown.

Zenodo now contributes 113 references. GitHub has 801, arXiv 41, ModelScope 35 and Kaggle 15. References are discovery leads only. Task coverage remains 26/128. No repeated exhaustive task scan.

## Local profiling

Windows, Playwright Chromium 161.0.8219.4, 390 by 844 CSS pixels, reduced motion. Five fresh browsers per condition in alternating order, Codestral search and first Basic CPU estimate. Each pair is median / nearest-rank P95 (maximum at this sample size). Extra trace, CPU and heap captures excluded.

| Condition | Search ms | Analysis ms | Inventory read and parse ms | Heap MiB |
|---|---:|---:|---:|---:|
| 3G source on 3H inventory |46 / 124|196 / 460|49.8 / 125.3|25 / 33|
| 3H same inventory |122 / 134|446 / 471|123.5 / 126.9|33 / 34|
| 3H second comparison |40 / 43|175 / 191|46.2 / 53.9|25 / 26|
| 3H with compact inventory only |40 / 136|175 / 182|36.7 / 52.5|23 / 23|

Both original builds entered fast and slow regimes. The dedicated GPU guard short-circuits for CPU. The unchanged 3H control was much faster in the second comparison. No single cause for the historical slowdown was isolated. Heap captures showed repeated source URLs. Removing only exact duplicates of lineage_source in the browser projection reduced 12,282,158 bytes to 9,559,174 and level-one gzip from 644,145 to 548,620. Full per-model evidence remains intact. The smaller projection reduced median parse time and heap without a demonstrated end-to-end median speedup. Search text is now built lazily and reused between keystrokes.

## Hardware

[221 profiles](hardware/matrix.md) including three additional Intel laptop CPUs and two Snapdragon mobile platforms. Installed memory is user supplied. No GPU or NPU backend is confirmed by a product name. MLX Swift's contiguous prefill scenario is limited to one sequence. Concurrent memory placement stays unknown and storage remains separate. Eight full estimators, three partial scenarios and three without allocation estimates. No physical inference benchmarks.

## Final build

On the Core i5-12450HX host with Windows Balanced power mode, the expanded catalogue produced a 549,383-byte compressed inventory. Five untraced fresh-browser runs measured search 126 / 145 ms, first CPU analysis 421 / 451 ms, inventory read and parse 102.3 / 104 ms, and post-analysis heap 26 / 29 MiB. The first run measured 46 and 174 ms, followed by four slower runs. Heap met the target. Search and analysis did not. The before/after inventory comparison above controls for data growth. CI reports interaction timings separately from correctness gates.
