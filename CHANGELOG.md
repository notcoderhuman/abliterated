# Changelog

## Phase 3J

- Grouped hardware inventory metadata, retained per-model recommendations and added stage timings.
- Added Muse-Glimmer, 69 conversion decisions and seven hardware profiles.
- Bounded weekly evidence fetches and added a [Phase 3 exit assessment](docs/phase-3j.md).

## Phase 3I

- Added three reviewed originals and resolved 64 conversions with pinned evidence.
- Added five shared-memory device profiles and bounded the MLX Swift scenario.
- Reduced duplicate inventory URLs and added [controlled profiling results](docs/phase-3i.md).

## Phase 3H

- Confirmed 1,019 pinned conversion relationships and accepted two reviewed originals. The primary queue retains 11,973 outstanding decisions including 9,231 lineage cases.
- Added a cross-lane publisher manifest check, [backlog profile](data/sources/backlog-profile.json), field-level metadata follow-up and five external reference reviews.
- Added six shared-memory Radeon laptop platforms and protected mixed configurations from counting system RAM as dedicated VRAM.
- Added per-navigation network receipts and failure-aware percentile reporting. See [diagnostics and evidence limits](docs/phase-3h.md).

## Phase 3G

- Added four publisher-claimed originals and four conversion repositories. Corrected six auxiliary-only configurations. The catalogue now contains 433 checkpoints and 10,613 configurations.
- Confirmed 58 linked conversions. Three additional existing candidates were accepted after review. The original queue retains 12,994 unresolved decisions, including 9,359 lineage cases.
- Added task search receipts, external reference classification and a [coverage matrix](data/sources/coverage-matrix.json).
- Expanded hardware to 210 profiles and added a configurable temporary storage reserve. See [review and profiling notes](docs/public-sources.md).

## Phase 3F

- Added two publisher-claimed originals and four linked GGUF configurations. A third candidate failed collection with a 404. Three complete payload matches remain mirror leads. No independent modification claim changed.
- Recorded 434 structured conversion declarations. The original review queue has 13,055 outstanding decisions, including 9,417 lineage cases. Supplemental inspections are separate.
- Added ModelScope and Zenodo discovery receipts and expanded release checks. See [source limits](docs/public-sources.md).
- Added four Ampere laptop memory profiles. Published text download size remains available when cache precision prevents a partial estimate. Temporary space and runtime fit remain separate unknowns.
- Reuse the inventory on repeated hardware submissions. Local Chromium medians over five mobile samples moved from 67 to 66 ms for search and 267 to 262 ms for first CPU analysis. Sampled heaps stayed at 12 and 30 MiB. Compressed inventory grew from 641505 to 642176 bytes. Three mixed-width navigation samples moved from 73 to 77 ms and overview LCP from 228 to 212 ms. Small differences are inconclusive. Delayed hydration retained the same sidebar DOM node.

## Phase 3E

- Add six publisher-claimed originals, four reviewed Dory GGUF configurations and one Muse-Glimmer mirror. Prior records remain unchanged.
- Record 1,094 more declared conversions, 293 additional supplemental IDs and public GitHub, Kaggle and arXiv leads.
- Compare 426 direct inventories with pinned metadata. Keep independent modification verification at zero.
- Add seven consumer GPU profiles, a hardware matrix and a conditional MLX Swift cache estimate.

## Phase 3D and workspace upgrade

- Published the shared workspace and interactive Forge pipeline in PR #12.
- Resolved 1,144 more declared conversions and checked 411 distinct Safetensors originals.
- Reviewed ten new leads, recorded separate auxiliary payloads and added three 8 GB consumer boards.
- Added partial download accounting and conservative validation of sequence and file totals.

## Phase 3C

- Indexed 14,513 lineage cases and recorded 2,424 explicit conversion relationships.
- Added three checkpoints, twelve GGUF conversions and nine pinned license corrections.
- Added three consumer hardware profiles and partial GGUF memory estimates for two runtimes.

## Phase 3B — Evidence resolution and specialist coverage

- Reviewed all 394 supplemental leads and separated pinned conversions from unresolved parent claims.
- Added five publisher-claimed originals, five alternate sources and four conversion repositories.
- Added a task audit with inherited specialist evidence for debugging, document images, OCR and visual reasoning.
- Documented four consumer GPU configurations and MLX Swift LM. Added SmolLM3 cache geometry.
- Extended published inventory checks and suppressed automatic retries of access-restricted sources.

## 0.3.0 — Catalogue expansion and hardware compatibility

- Discovery: bulk listing metadata (`expand[]`) covers 500 candidates per API request; 26 fully paginated queries, including the five previously pending and ten new method, tool and publisher queries.
- Inspection: concurrent, resumable, revision-pinned card inspection with a shared rate limiter (live `RateLimit` counters, shared 429 cooldowns), permanent caching of immutable responses, prioritization of original checkpoints with declared lineage, and new lanes (merge, derivative, missing card, weak signal).
- Evidence review: rule-assisted acceptance with exact anchors, lineage-consistency, training, merge, comparison and harmful-branding guards. Every inspected candidate gets a structured decision. Manual reviews for multimodal audio and translation checkpoints. Media components (text encoders, nested diffusion pipelines) are recorded as components, not generators.
- Collection: incremental, concurrent and checkpointed. Gated repositories are recorded as access-restricted, never bypassed. Byte-identical re-uploads are folded into their earliest source by published weight hashes. Conversion lineage comes from the discovery snapshot.
- Hardware: 167 source-checked records across NVIDIA, AMD, Intel, Apple, Qualcomm, embedded and cloud platforms. Unconfirmed bandwidth is unknown; unconfirmed capacity is flagged.
- Engine 2.0: runtime matrix for 11 runtimes (formats, OS, CPU architecture, backends, vendors, support level), runtime-specific allocators, explicit fit classifications, batch size, KV precision, vision projectors, GPU-only preference, tensor-parallel constraints and cloud instances. 24 new hardware regression tests.
- Website: slim browser indexes for models, hardware and variants; runtime selector driven by the matrix; new workload inputs; fit classifications in results.
- Automation: daily cached inspection workflow; the weekly refresh produces proposals without applying them.

## 0.2.0 — Hardware finder and website

- Added 17 sourced hardware records and a conservative, architecture-aware recommendation engine with 17 boundary tests.
- Added 167 statically generated pages, local hardware analysis, search, filters, comparisons, pinned downloads and explicit evidence limitations.
- Added responsive copper branding, light/dark mode, reduced motion and a keyboard-accessible Radix dialog.
- Added browser interaction, mobile overflow and automated WCAG A/AA checks to CI.


## 0.1.0 — Catalogue foundation

- Added paginated discovery, pinned evidence review, structured facts, conversion inventories and repository statistics.
- Added schema and lineage validation, generated catalogue documentation and contributor policies.
- Preserved the owner's finalized SVG logo without design changes.
