# Offline evidence review

The review workspace is a local snapshot of the primary discovery queue. It is separate from the Next.js app. It starts no server, requires no token and has no repository write endpoint.

## Start a session

From the repository root with the project Python environment active, run these commands in PowerShell.

```powershell
python -m pip install -r requirements.txt
python -m scripts.review_workspace
Start-Process -FilePath (Resolve-Path .cache/review/index.html).Path
```

On other systems open the printed file URL. Regenerate after pulling new evidence. The HTML embeds indexed evidence, the Forge SVG and local fonts. Keep it in the ignored cache. Never publish the file, the working notes or the test export.

## Review a candidate

1. Select pending, conflicting, insufficient, restricted or staged records. The pending count follows the primary queue in scripts/progress.py. Restricted records overlap with pending. The workspace does not add supplemental discoveries or accepted models to this count.
2. Narrow the list by repository, publisher, architecture, missing field and latest classification. Select a row to inspect it. The selected ID stays visible above the decision form while you filter the list.
3. Inspect the pinned card, recorded evidence signals and previous checks. External links require a deliberate click and internet access. Do not run downloaded code. A parent link points to the locally known revision, which may differ from the publisher's source revision. Resolve contradictory declarations before proposing a positive decision.
4. Search duplicate groups by repository or SHA-256. The grouping covers complete published file sets for inventoried variants only. One matching variant does not establish an entire checkpoint mirror. Check all relevant files and revisions. Missing groups are inconclusive.
5. Enter your reviewer identity, action, confidence, citation and rationale. For an original, quote the publisher's modification statement and cite the checkpoint and upstream revision. For conversions, record the explicit conversion declaration and direct source. For mirrors, record the digest evidence. When evidence is missing, request the exact missing record or defer. Never circumvent restricted access.
6. Stage each proposal. Export the batch before closing or regenerating. Use one tab per workspace. Browser storage for local files varies and is only a convenience. Only staged records can be exported. Import merges compatible drafts and rejects conflicting batches without applying partial changes.

## Check and apply

```powershell
python -m scripts.review_workspace --check "$HOME/Downloads/forge-proposals.json"
```

The forge.review.v1 envelope contains a decisions array. Each record carries its candidate ID, source URL, inspected revision, snapshot receipt, action, related repository, reviewer, timezone-aware timestamp, confidence, cited evidence and notes. The receipt binds the record to local inputs, including previous decisions, parent observations and payload groups. It is not a cryptographic signature or proof of reviewer identity. Access-restricted or unpinned candidates may only be deferred or sent for more evidence. Marking access restricted additionally requires a recorded 401 or 403.

The checker rejects unknown fields, duplicate IDs, stale pins or receipts, missing notes and unsupported positive proposals. It also runs the standard catalogue validator. This checks the current catalogue and proposal structure separately. It does not prove the truth of a reviewer's statement or simulate the resulting catalogue.

There is deliberately no automatic apply operation. A maintainer must inspect the proposal before adding a supported outcome to data/candidates/review-decisions.json or a fully evidenced original to data/sources/reviews.json. Preserve the source revision and reviewed evidence. Keep unresolved notes in the private export if no current ledger outcome fits. Use the existing collection and duplicate checks, rerun generation, validation and tests on the resulting tree, then submit a reviewed PR. Metadata consistency never upgrades publisher claims to independent verification.

## Test locally

Use Node 24 and the locked dependencies. The browser test uses an isolated Chromium context and writes a synthetic proposal only inside .cache/review.

```powershell
npm ci
npx playwright install chromium
python -m unittest discover -s tests
python -m scripts.review_workspace
node --test tests/review-workspace.test.cjs
python -m scripts.review_workspace --check .cache/review/test-proposals.json
```
