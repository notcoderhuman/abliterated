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
| `statistics/progress.json` | Generated counters: inspection, evidence states, decisions, variants, hardware, runtimes |
| `sources/candidate-progress.json` | Per-candidate inspection ledger: revision, lane, lineage, formats, evidence signals, category hints |
| `sources/review-proposals.json` | Latest rule-assisted proposals and decision counts (`rule-assisted:v1`) |
| `hardware/components.json` | Sourced hardware records with `source_check` results |
| `hardware/source-checks.json` | Per-record source fetch status and confirmed/unconfirmed facts |
| `hardware/runtime-matrix.json` | Documented runtime × format × OS × architecture × backend × vendor support |

Decision records carry `decision` (`rejected`, `insufficient-evidence`, `conflicting-evidence`, `needs-derivative-review`, `needs-lineage-review`, `needs-modality-review`, `needs-manual-review`, `needs-clarification`, `conversion-lineage`), a `reason_code`, the inspected `revision`, `decided_by` (`rule-assisted:v1` or a person) and `reviewed_at`. Reviews accepted by rule carry `review_method: rule-assisted:v1` and their exact `evidence_anchor`.

The local `.cache/snapshot.json` (not committed) holds compact bulk-discovery metadata; it is rebuilt by `python -m scripts.discover`.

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
