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

Audit receipts, discovery coverage and available browser failure artifacts are retained for 14 days. A failed source request stops the proposal pipeline; existing production data is preserved. Fix the source or collector issue before rerunning. No model weights or repository-supplied executable code are fetched.

## GitHub configuration

Default workflow-token permissions remain read-only. The refresh workflow explicitly requests contents and pull-request write permissions to publish its branch and draft. GitHub additionally requires the repository's bundled **Allow GitHub Actions to create and approve pull requests** setting for automated draft creation. This workflow contains no approval or merge operation.

Operational validation status is tracked in [the implementation plan](../IMPLEMENTATION_PLAN.md).
