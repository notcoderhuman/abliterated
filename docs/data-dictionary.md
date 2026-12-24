# Data dictionary

The JSON files under `data/` are authoritative. README and category documents are generated.

| Dataset | Meaning |
|---|---|
| `models/catalogue.json` | One record per reviewed original checkpoint; immutable evidence revision |
| `quantizations/variants.json` | Actual downloadable weight groups, linked by `checkpoint_id` |
| `categories/taxonomy.json` | Categories and their scoped subcategory IDs |
| `sources/reviews.json` | Explicit acceptance decisions and evidence anchors |
| `candidates/queue.json` | Discovery observations, not accepted models |
| `candidates/review-decisions.json` | Rejected or unresolved candidates and reasons |
| `sources/*-audit.json` | Collection outcomes, including failures and unresolved lineage |
| `sources/discovery-coverage.json` | Query scope, page counts, completion and overlap |
| `statistics/YYYY-MM-DD.json` | Repository-level daily observations |

Technical facts use `{value, provenance, source}`. Provenance is `independently-measured`, `publisher-reported`, `base-model-inherited`, `calculated-estimate` or `unknown`. Null requires unknown provenance; a populated value requires a source.

Sizes are bytes; display GiB uses 2^30 bytes. Parameter counts are counts, not billions. Context lengths are tokens reported in configuration. Timestamps are UTC ISO 8601. IDs are case-preserving Hub repository IDs; duplicates are checked case-insensitively. Revision-pinned download URLs are generated only from observed files.

`weight_size_bytes` sums the weight group only. Companion files and optional projectors are separate. It is not runtime memory or necessarily total storage needed. Safetensors precision uses the Hub tensor inventory when available; configuration dtype may be stale. Split GGUF groups need all numbered parts.

Variant IDs retain case-sensitive repository file paths, even when filenames differ only by case. Content hashes can identify byte-identical files without discarding alternative download sources.

The schemas are JSON Schema Draft 2020-12. Additional properties are rejected for public model and variant records. Cross-record validation enforces category membership, checkpoint lineage, review existence and safe pinned file URLs.
# Hardware bandwidth units

The legacy key `bandwidth_gbps` denotes decimal **gigabytes per second (GB/s)**,
not gigabits per second (Gb/s). Its explicit `unit` is `GB/s`; divide a source
expressed in Gb/s by eight before storing it. `qualifier` retains `up-to` or
`peak-theoretical` where applicable. Unknown values and qualifiers remain null.
This reference specification is not measured sustained bandwidth and is not
converted into tokens-per-second estimates.
