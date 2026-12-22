# Evidence and verification methodology

Discovery, acceptance, provenance, availability and physical performance are separate questions.

1. Enumerate every page of configured public Hub searches, tags and publishers. Keep a deduplicated candidate queue and coverage receipts. Queries can be extended without a popularity cutoff.
2. Inspect original publisher documentation for an explicit description of weight-space abliteration and checkpoint lineage. Names, tags, refusal behavior and copied ancestor metadata do not establish it.
3. Record an immutable source revision, a short evidence anchor, a review rationale and intended tasks. Inconsistencies stay in the review queue. A card's claim is **publisher-claimed**, even when it links publicly available code. **Verified** additionally requires independent checkpoint-specific evidence. No initial entry has that designation.
4. Collect the reviewed revision's configuration and file inventory. Record every observed technical value with its provenance and source. Unknowns stay null. A configuration context limit is not a tested context capacity.
5. Discover conversion repositories through paginated source relationships and searches. Require a direct source relationship; hold renamed or merged derivatives for explicit review. Group split GGUF files only when every shard is present. Never count projector files as standalone models. Preserve original and conversion repositories separately.
6. Validate schemas, relationships, totals, URLs and generated documentation before acceptance. Scheduled changes are proposed for review, never directly merged into the public default branch.

## Limitations of availability checks

`repository-file-inventory` means the Hub API returned the file at a specific revision with its size. It does not mean a multi-gigabyte payload was downloaded or its numerical contents inspected. A separate metadata link audit checks pinned repository inventory access. Temporary failures are reported; they never delete earlier accepted records.

## Statistics

Hugging Face downloads are repository-level, rolling 30-day observations, not unique users or per-file downloads. All-time counts and trending scores remain null unless exposed by a reliable source. Counts from parent checkpoints and conversions must not be added as if they measure unique usage. Fetch timestamps and daily snapshots are retained.

Source: [Hugging Face download counting](https://huggingface.co/docs/hub/models-download-stats). The platform counts requests to selected query files; collection can itself contribute to these counts.

## Capabilities and benchmarks

Base-model intended tasks are explicitly labelled inherited. Derivative performance is unknown until measured. Scores must identify the evaluated checkpoint, source, method, precision, hardware, runtime, context and date, using null where unavailable. Do not transfer a base-model score to a derivative. The initial catalogue has no validated measured benchmark records.

## Security

The collector uses read-only public HTTPS endpoints, a metadata size bound, local caching and retries. It does not execute model cards, notebooks, custom Python or serialized weights. Model licensing and access constraints are not changed by inclusion here. Use models for lawful, responsible research.
