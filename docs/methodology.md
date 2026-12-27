# Evidence and verification methodology

Discovery, acceptance, provenance, availability and physical performance are separate questions.

1. Enumerate every page of configured public Hub searches, tags and publishers. Keep a deduplicated candidate queue and coverage receipts. Queries can be extended without a popularity cutoff.
2. Inspect original publisher documentation for an explicit description of weight-space abliteration and checkpoint lineage. Names, tags, refusal behavior and copied ancestor metadata do not establish it.
3. Record an immutable source revision, a short evidence anchor, a review rationale and intended tasks. Inconsistencies stay in the review queue. A card's claim is **publisher-claimed**, even when it links publicly available code. **Verified** additionally requires independent checkpoint-specific evidence. No initial entry has that designation.
4. Collect the reviewed revision's configuration and file inventory. Record every observed technical value with its provenance and source. Unknowns stay null. A configuration context limit is not a tested context capacity.
5. Discover conversion repositories through paginated source relationships and searches. Require a direct source relationship; hold renamed or merged derivatives for explicit review. Group split GGUF files only when every shard is present. Never count projector files as standalone models. Preserve original and conversion repositories separately.
6. Validate schemas, relationships, totals, URLs and generated documentation before acceptance. Scheduled changes are proposed for review, never directly merged into the public default branch.

## Phase 3 pipeline

Discovery requests bulk metadata (`expand[]` revision, file inventory, card metadata, configuration and parameter summaries) so one listing request covers up to 500 candidates. Source inspection then fetches only each candidate's **revision-pinned** model card. Inspection runs with bounded concurrency behind a shared limiter that paces below the published Hub windows (500 API and 3,000 resolver requests per 300 s), honors live `RateLimit` counters, and pauses every worker when any receives a 429. Revision-pinned responses are cached permanently, so unchanged repositories are never re-requested. Candidates are prioritized by original weights with a declared base model, then by popularity.

### Rule-assisted review (`rule-assisted:v1`)

`python -m scripts.propose_reviews` evaluates inspected candidates offline from cached, revision-pinned cards. A candidate becomes **publisher-claimed** only when all of the following hold:

- the card body contains a prose sentence (not a heading, tag, link or comparison with another model) stating the weights were modified by abliteration, directional ablation, orthogonalization, norm-preserving biprojection or the Heretic tool. That exact sentence is stored as the evidence anchor and must still be present when the checkpoint is collected;
- exactly one base model is declared, and any repository named in the evidence sentence matches it;
- the repository publishes complete original Safetensors weights, not an adapter, merge, quantized conversion or unsupported format;
- the card makes no fine-tuning, training or merge claim;
- the pipeline is text generation or image-text-to-text. Other modalities are routed to `needs-modality-review` so that text encoders and pipeline components are not presented as complete image or video generators.

Every other inspected candidate receives a structured, revision-pinned decision with a reason code: `rejected` (adapter-only, unsupported distribution, refusal-increasing), `insufficient-evidence` (no card, or method words only in titles and tags), `conflicting-evidence` (the evidence sentence names a different source than the metadata), or a deferred review lane (`needs-derivative-review`, `needs-lineage-review`, `needs-modality-review`, `needs-manual-review`, `conversion-lineage`). Repositories branded for a harmful purpose are never auto-accepted. Capabilities inferred from a base model's name are labelled `base-model-inherited`; cybersecurity competence is never inferred from a name or from reduced refusals. Manual decisions always take precedence over rules, and a changed repository revision reopens its decision.

Rule-assisted acceptance is not independent verification. No checkpoint is promoted to **verified** without a reproducible, checkpoint-specific weight-level check.

## Limitations of availability checks

`repository-file-inventory` means the Hub API returned the file at a specific revision with its size. It does not mean a multi-gigabyte payload was downloaded or its numerical contents inspected. A separate metadata link audit checks pinned repository inventory access. Temporary failures are reported; they never delete earlier accepted records.

## Statistics

Hugging Face downloads are repository-level, rolling 30-day observations, not unique users or per-file downloads. All-time counts and trending scores remain null unless exposed by a reliable source. Counts from parent checkpoints and conversions must not be added as if they measure unique usage. Fetch timestamps and daily snapshots are retained.

Source: [Hugging Face download counting](https://huggingface.co/docs/hub/models-download-stats). The platform counts requests to selected query files; collection can itself contribute to these counts.

## Capabilities and benchmarks

Base-model intended tasks are explicitly labelled inherited. Derivative performance is unknown until measured. Scores must identify the evaluated checkpoint, source, method, precision, hardware, runtime, context and date, using null where unavailable. Do not transfer a base-model score to a derivative. The initial catalogue has no validated measured benchmark records.

## Security

The collector uses read-only public HTTPS endpoints, a metadata size bound, local caching and retries. It does not execute model cards, notebooks, custom Python or serialized weights. Model licensing and access constraints are not changed by inclusion here. Use models for lawful, responsible research.

### Reproduce a pinned inventory check

Run `python -m scripts.verify_qwen_metadata` from the repository root. For RootMonsteR/Qwen3-14B-Abliterated the check compares all six shards against the publisher's SHA256SUMS, Hub LFS metadata, tensor index and catalogue. It compares six configuration fields to the declared Qwen base revision. This checks published metadata only. It neither hashes downloaded weights nor demonstrates a particular modification, model behavior or performance.

Inherited task labels cite upstream cards at fixed revisions. Long-context understanding, creative writing and mathematical reasoning use the Qwen3-4B-Instruct-2507 card. Structured extraction uses the corresponding Qwen2.5-VL size's documented invoice, form and table use case. These labels provide discovery hints without transferring upstream scores.

The same metadata command also checks the pinned Granite 4.1 and Qwen2.5 originals against Hub LFS sizes and SHA-256 values and checks the full Safetensors filename sets. This cross-check does not download or run repository code. It cannot establish behavioral changes.
