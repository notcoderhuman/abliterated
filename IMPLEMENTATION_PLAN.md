# Abliterated Forge implementation

Owner and maintainer: Ayush Vij (@notcoderhuman).

## Delivery gates

- [x] Phase 1 initial catalogue foundation: versioned schemas, full taxonomy, paginated discovery, evidence review, model and quantization metadata, statistics, generated catalogue, maintenance workflows and validation. Continuing evidence review remains maintenance work; coverage gaps are documented.
- [x] Phase 2 initial hardware foundation: 17 sourced component records, runtime constraints, explicit memory methodology and documented absence of physical measurements. Four hardware-data tests passed; coverage gaps remain explicit and manual configuration is required for unlisted components.
- [x] Phase 3 initial recommendation engine: pure TypeScript, conservative architecture-specific cache calculation, individual GPU allocation, unified/CPU/offload paths, real-variant ranking, dynamic categories and 17 passing boundary tests. Unmeasured speed and unsupported modalities remain Unknown. No Optimal status is emitted without physical evidence.
- [x] Phase 4 initial website: 167 static pages, original branding, responsive light/dark UI, accessible Radix comparison dialog, local hardware analysis and real file inventories. Production build, browser behavior and automated WCAG A/AA checks pass. Chromium tested; physical inference and broader browser certification remain outside the current evidence.
- [x] Phase 5: production build, GitHub publication, Vercel deployment and live verification. Public production domain: https://abliterated-forge.vercel.app/.
- [x] Phase 6: weekly maintenance and contributor review process. Manual end-to-end execution of the scheduled workflow passed and opened draft PR #1; future scheduled executions remain subject to source availability.

## Decisions

- JSON records are the authoritative data; generated Markdown and website indexes are derived outputs.
- Discovery is not acceptance. Names and tags create candidates; reviewed primary-source evidence determines acceptance.
- Publisher documentation alone does not become independent verification.
- Unknown technical values remain null. Model capability, hardware fit and performance must retain their evidence provenance.
- No model weights or remote repository code are downloaded or executed.
- Discovery coverage is reported per query, with pagination, failures and timestamps. Coverage is never described as exhaustive.
- Use the configured owner Git identity without co-author trailers.

## Initial feasibility

The workspace is an empty Git repository. Node and Python are available. No Git remote is configured and the GitHub CLI is absent; connected GitHub access and publication will be checked independently. Public model metadata access will be tested before choosing the collector implementation. Hardware compatibility can be estimated, but physical performance cannot be certified without exact measurements.

## Progress

- Inspected workspace and approved specification.
- Started Phase 1 source and API feasibility checks.
- Completed all pages of 11 public Hub queries: 29,955 unique candidates; 13 initial publisher-claimed checkpoint reviews. One contradictory Gemma card held for clarification.
- Phase 1 gate passed: 13 checkpoints, 773 weight configurations, 117 repository inventories checked without unresolved errors, 15 tests passing, schema/relationship validation and byte-reproducible documentation. Found 82 duplicate-content groups; kept alternative sources. No model weights downloaded and no independent verification claimed.
- Created the public `notcoderhuman/abliterated` repository using the owner's signed-in account.
- Phase 4 visual review caught three calibration importance-matrix GGUF files incorrectly included as weights. Removed them from the public inventory, preserved their records in `data/sources/excluded-artifacts.json`, and added a collector regression test. Corrected inventory: 770 configurations; discovery still 29,955 candidates and 13 reviewed checkpoints.
- Phase 4 local gate: production export succeeds; 20 Python tests, 17 engine tests and 6 browser tests pass, including automated light/dark/mobile accessibility checks. Commit `eb04107` records this milestone under the owner's identity.
- Phase 5 gate passed on 2026-12-23: deployment `bf1b29f` reached Ready, all six live browser tests passed, and 168 route checks passed (166 content routes plus two expected 404 responses). The original SVG and full 770-configuration inventory match the repository. Cleared Vercel's persisted output-directory override through `vercel.json`; documented repeatable live checks.
- Phase 6 gate passed on 2026-12-23: [refresh run 51319962515](https://github.com/notcoderhuman/abliterated/actions/runs/51319962515) honored Hugging Face cooldowns, confirmed 117 repository inventories with zero unresolved checks, passed 21 Python, 17 engine and 6 browser tests, and opened [draft PR #1](https://github.com/notcoderhuman/abliterated/pull/1). The proposal contains 30,129 candidates, 13 publisher-claimed checkpoints, 770 configurations and no independent-verification claims. It remains unmerged for source review. The owner's approved GitHub permission change enables draft creation; default token permissions remain read-only.

## Phase 4 design additions

Approved foundations: shadcn/ui, Base UI, Radix UI. Choose one primitive system for overlapping components.
Approved specialist resources: Sonner, Vaul, cmdk, NumberFlow; Beautiful UI, RareUI, Magic UI, Aceternity UI and 21st.dev may be used selectively.
Use meaningful micro-interactions, animated statistics and responsive feedback, while preserving accessibility, reduced-motion preferences, light/dark themes and performance. Avoid unnecessary dependencies. Follow existing Abliterated Forge branding and SVG logo; locate the existing logo before designing a replacement.

Finalized logo: https://chatgpt.com/library?file_id=libfile_20fb97583f0481919ccaf2091289901d&account_id=e3da1b2c-aba1-4cd9-ba95-4e1183dacf44. Retrieve without redesign to `assets/abliterated-forge.svg`; use in README and website.
