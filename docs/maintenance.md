# Catalogue maintenance

The `Propose catalogue refresh` workflow runs every Monday at 05:37 UTC and can also be dispatched manually from GitHub Actions. It paginates all configured discovery queries, refreshes metadata for reviewed checkpoints, checks conversion lineage and pinned file inventories, identifies duplicate content, validates schemas, and regenerates the README catalogue.

New candidates remain unverified. A refresh never adds a new independent-verification claim, approves evidence, or merges its own changes. The workflow proposes changes on `codex/catalogue-refresh-<run id>` using the owner's Git identity and opens a draft PR for review. The live site changes only after reviewed changes reach `main`.

Before proposing changes, the workflow runs the Python catalogue tests, TypeScript engine tests, production website build and Chromium browser/accessibility tests against the refreshed inventory. These checks run inside the refresh workflow because events created by the built-in Actions token may not start another workflow. CI jobs on ordinary pushes and PRs remain separately configured.

## Review procedure

1. Inspect discovery coverage and failures. Incomplete queries are errors, not proof of complete coverage.
2. Inspect source audits, checkpoint revisions, license changes and conversion lineage. Review new claims against primary evidence before changing the review ledger.
3. Check the README, variant counts, duplicate groups and repository-level statistics. Weight-file size is not required RAM or VRAM.
4. Confirm every refresh validation step passed. Keep unsupported performance and compatibility values Unknown.
5. Approve and merge the reviewed PR manually, then verify the resulting Vercel deployment. See [deployment checks](deployment.md).

Audit receipts, discovery coverage and available browser failure artifacts are retained for 14 days. The metadata client honors server cooldowns up to 15 minutes, reports progress in intervals of at most 30 seconds, and makes at most six attempts per request. A failed source request stops the proposal pipeline; existing production data is preserved. Fix the source or collector issue before rerunning. No model weights or repository-supplied executable code are fetched.

## GitHub configuration

Default workflow-token permissions remain read-only. The refresh workflow explicitly requests contents and pull-request write permissions to publish its branch and draft. GitHub's bundled **Allow GitHub Actions to create and approve pull requests** setting was enabled with the owner's approval on 2026-12-23. This workflow contains no approval or merge operation.

## Operational validation

On 2026-12-23, [run 51319962515](https://github.com/notcoderhuman/abliterated/actions/runs/51319962515) completed successfully and created [draft PR #1](https://github.com/notcoderhuman/abliterated/pull/1). It confirmed all 117 repository inventories and passed 21 Python, 17 engine and 6 browser tests plus the production build. The client successfully waited through server-requested cooldowns, fixing the failure observed in the preceding run. The workflow was manually dispatched; the weekly cron is configured but its next scheduled execution has not yet occurred.

The proposed refresh records 30,129 discovery candidates, 13 publisher-claimed checkpoints and 770 configurations. It remains unmerged for source review. See [the implementation plan](../IMPLEMENTATION_PLAN.md).
