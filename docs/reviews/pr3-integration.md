# PR #3 integration record

Source PR: https://github.com/notcoderhuman/abliterated/pull/3
Source head: `331b8acef4e078618ac77fc6845f487f6b50b722`.
Target baseline: `b27f92d51ce9d865b1cad7f1d6bdb7ebbff59853`.
Local recovery commit: `09bc70f` (`backup/pre-pr3-local`); baseline backup:
`backup/pre-pr3-main-b27f92d`. Local squash branch: `codex/integrate-phase3`.

## Imported commits and files

All four source commits were fetched. Their net 59-file tree was imported with
`git merge --squash origin/pr-3`; before reconciliation, the staged tree exactly
matched the PR head. The individual source commits are not ancestors of the
maintainer integration commit.

- `331b8acef4e078618ac77fc6845f487f6b50b722` Save paused candidate inspection progress
- `6f4eb748a5bf06a9ad201e32b6ca413bc6e03555` Save in-progress candidate inspection ledger
- `f5871e001d1016de689d725520b4045a4816f965` Expand reviewed catalogue to 396 checkpoints with structured decisions
- `a9f6bbc2e8939bd182b0f9b23aaa2bcc71589bd3` Scale discovery and inspection, expand sourced hardware, add runtime-aware engine 2.0

[File accounting](pr3-file-accounting.json) lists all 59 paths and hashes.
All source paths remain present. Changes relative to that imported tree are
intentional reconciliation, regenerated outputs and the corrections below.

## Reconciliation

- Preserve all imported candidate inspection records; add the local-only record.
- Union candidate IDs, reviews and weight inventories. Add 16 manually reviewed
  local checkpoints and 554 local configurations absent from PR #3.
- Retain local production validation and publisher review documentation.
- Prefer existing manual decisions over conflicting automatic classifications;
  archive superseded incoming records in `data/sources/pr3-superseded-decisions.json`.
- Reclassify AI-SecurityAgent's FP16 release as a conversion of its explicitly
  named accepted parent. Keep every download; archive its original imported
  record in `data/sources/pr3-reclassified-checkpoints.json`.
- Preserve the local GPT-OSS expert-field alias correction and regression.
- Correct proposal application so absent cached cards cannot erase old decisions;
  prevent precision-conversion prose from establishing a new original checkpoint.

## Recalculated baseline

| Metric | Source PR head | Reconciled tree |
|---|---:|---:|
| discovered_candidates | 30,747 | 30,748 |
| source_inspected_candidates | 15,857 | 15,858 |
| accepted_checkpoints | 396 | 411 |
| independently_verified | 0 | 0 |
| rejected_candidates | 1,320 | 1,318 |
| conflicting_evidence | 349 | 340 |
| insufficient_evidence | 5,600 | 5,599 |
| weight_configurations | 3,163 | 3,716 |
| hardware_components | 167 | 167 |
| runtimes_documented | 11 | 11 |
| remaining_source_inspection | 14,877 | 14,877 |

All 26 incoming discovery queries report complete. The one locally preserved
candidate absent from the incoming queue does not imply another completed query.
Manual acceptance is publisher-claimed, never independently verified.

## Validation

Imported baseline: schema validation, 59 Python tests, 44 engine tests,
formatting, production build and type checking passed. A first browser pass
ran against an older build while reconciliation changed source counts; its two
count assertions failed. The rebuilt reconciled tree passed all 28 tests with
three workers in 52.0 seconds. Final integration Python regressions passed 64 tests; all 44 engine tests passed.
The production build, type check and formatting passed. npm audit reported zero
known vulnerabilities; that is not proof of absence of vulnerabilities.

The untracked `tests/Untitled-1.ts` is a user scratch component created during
validation. It is preserved untouched and not part of the integration.

## Remaining gates and limitations

Pinned inventory revalidation confirmed 1,038 active repositories with zero
unresolved checks. One original repository returned HTTP 401 twice; its record
is preserved in `data/sources/unavailable-distributions.json`, and its confirmed
mirror stays active. All 566 generated routes passed at 1440, 800 and 400 pixels
(1,698 checks), with no HTTP failures, missing headings, page errors or overflow.
GitHub CI and Vercel production verification are pending. PR #3 should stay open
until the replacement integration is merged and production verified. No physical
hardware measurements were performed; 30 hardware records retain source-review
flags. Automated candidate proposals require review before application. Daily and weekly workflows now cache and restore source-inspection receipts,
merging newer records while preserving committed evidence. Cache recovery never
promotes acceptances. The weekly draft includes the generated standalone
`docs/catalogue.md`. Inventory auditing uses four workers with a shared Hub
rate limiter and deterministic checkpoint writes. Regression tests cover receipt
recovery and partial failures. Full format validation of proposed commit files
passes; the separate user scratch file is not included.
