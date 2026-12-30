# Contributing

Creator and maintainer: Ayush Vij (@notcoderhuman).

Submit a model with its canonical repository, base checkpoint, revision, explicit weight-abliteration evidence, method, license and task evidence. Names or uncensored branding are insufficient. Document converted checkpoints' direct source and all file shards. Submit hardware specifications from the manufacturer, and benchmarks with exact tested configuration and source.

Candidate discovery never implies acceptance. A reviewer must inspect the evidence, resolve contradictory lineage and add a pinned decision to `data/sources/reviews.json`. Use publisher-claimed unless independent checkpoint-specific verification exists. Do not silently inherit benchmark scores. Add unresolved candidates to the review ledger with a reason.

Run `python -m scripts.validate`, `python -m unittest discover -s tests -v`, and `python -m scripts.generate`. Generated README/category changes must accompany dataset changes. Include source refresh timestamps. Keep unknown values null. Do not commit weights, secrets, caches or remotely fetched executable code.

To refresh discovery, run `python -m scripts.discover`. To refresh reviewed snapshots, run `python -m scripts.catalogue collect`; newly changed source revisions require new review. Run `python -m scripts.catalogue conversions` for conversion proposals. Review the audit, then validate and regenerate. Submit a pull request; automation does not approve evidence or merge changes.

The weekly automation and review procedure are documented in [catalogue maintenance](docs/maintenance.md). Refresh proposals must pass catalogue, engine, production-build and browser checks before merge.

## Maintainer evidence review

Use the [offline evidence workspace](docs/evidence-workspace.md) to inspect pinned sources, compare lineage and export proposed decisions. Validate the export before manual review. Keep generated pages and private notes outside version control.

## Compatibility evidence

For a load or inference result, follow [the compatibility submission guide](docs/compatibility-testing.md). Validate the record locally and attach only redacted, reproducible evidence. Keep estimates separate from observed runs and never commit weights.
