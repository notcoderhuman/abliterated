# Continuation validation

The existing saved UI work was recovered on `codex/stabilize-and-expand` from
`fb46421`, with a local recovery archive before edits. The baseline passed
21 Python, 17 engine and 24 browser tests with the normal three Playwright
workers. The production build, type check and formatting check also passed.

## Hydration investigation

The historical Codestral one-result-versus-twelve failure did not reproduce in
that parallel baseline. Its original artifacts are unavailable, so its exact
cause remains unconfirmed. The existing search readiness guard waits for the
mount effect to initialize URL filters. Other native filters and controls did
not have that protection. They now remain disabled until the same initialization
completes, preserving their existing URL parameters and state behavior.

A deterministic regression holds Next.js script requests, inspects parsed
server-rendered controls while hydration is blocked, releases scripts, checks
the initial `q=Phi` filter, then types Codestral and requires exactly one result.
No serial-worker workaround or fixed hydration sleep is used. A separate
no-JavaScript test checks real statistics, static navigation and disabled search.

Initial new-test failures included an exact-label locator that did not match a
select label and an attempt to inspect controls before the HTML body was parsed.
The tests now use the accessible combobox role and await body attachment. A
later route-load timeout occurred in a full parallel run (25 passed, one failed).
The existing Google Fonts stylesheet was an external page-load dependency. The
same DM Sans and IBM Plex Mono families and weights are now served locally with
original source URLs, hashes and OFL notices. No measured performance gain is
claimed. The subsequent full parallel browser suite passed **27/27**.

A later full pass exposed a separate infrastructure failure (26 passed, one
failed). The captured parallel trace recorded `ERR_CONNECTION_REFUSED` for a
required JavaScript chunk and local fonts, while adjacent requests succeeded.
The controls remained disabled because hydration had not run. Python's default
five-connection pending queue can reject asset bursts; the loopback-only test
server now uses a 128-connection queue with the same three Playwright workers.
This evidence identifies that failure mechanism, not the unrecorded historical
Codestral failure. The tests and their timeouts remain intact.
The full suite then passed **27/27 with three workers in 18.4 seconds**. The
final local data/engine checks passed 34 Python and 20 engine tests, formatting,
type checking and the production build. All 242 pinned repository inventories
were confirmed with zero unresolved checks.

## Data and hardware fixes

- Added complete legacy PyTorch weight inventories without loading pickle files
  or executing repository code. Partial shards are excluded.
- Separated monolithic and sharded alternative precisions; they must not be
  summed as a single oversized configuration. Unknown per-group dtype stays null.
- Added a further-training contradiction check after a GGUF repository with Hub
  quantization tags explicitly described itself as a fine-tune. Its conversion
  record is retained under excluded derivatives and needs separate review.
- Added atomic-write retry for transient Windows reader locks, plus resumable
  source, conversion and pinned-file inspection receipts.
- Invalidated stale backend confirmations and preserved GPU selection when a
  CPU is chosen. Exact component identifiers remain optional for manual entry.
- Preserved the saved proximity-sidebar implementation byte-for-byte after
  newline normalization, apart from required upstream copyright comments.

Current counters are generated in [the progress report](../data/statistics/progress.json).
Final publication and live checks must be recorded separately; local tests are
not evidence of deployment.

## Publication CI follow-up

PR #2's first pull-request run passed catalogue and engine checks but found
light-theme contrast failures (26/27 browser tests), while its parallel branch
run passed. The evidence note used #6e6e73 on #e8e8ed (4.15:1), and the disabled
search group's opacity also faded its explanatory result count (2.02:1).
Light secondary text now uses #65656a and the group no longer fades all children;
the input remains disabled until initialization. The slow-hydration regression
now runs the full WCAG A/AA scan while scripts remain blocked, deterministically
covering this initial state. The rebuilt full suite passed 27/27 with three
workers in 17.3 seconds. No accessibility rules were disabled.

## Verified production milestone

PR [#2](https://github.com/notcoderhuman/abliterated/pull/2) merged as
`b27f92d51ce9d865b1cad7f1d6bdb7ebbff59853` after both branch and PR checks passed
at `c443fc8`. Post-merge CI [51582551566](https://github.com/notcoderhuman/abliterated/actions/runs/51582551566)
also passed catalogue, engine and website jobs.

[Vercel production deployment](https://vercel.com/mpadber2-9595/abliterated-forge/J9mKrxge18E3c41NPnjS235Eswdv)
succeeded. On 24 December 2026, the public production domain served an exact JSON
match for all 1,547 validated configurations covering 26 checkpoints. Its SVG
matched `assets/abliterated-forge.svg` byte for byte. All 27 browser tests passed
against production with three workers in 27.8 seconds. An additional complete
route pass checked 178 published content routes at 1440, 800 and 400 pixel widths
(534 checks): all returned HTTP 200, had a visible heading, and showed no page
errors or page-wide horizontal overflow. This does not assert screen-reader
certification or physical hardware performance. The browser suite separately
covers not-found behavior, keyboard navigation, reduced motion and axe checks.

Further discovery/review proceeds on `codex/continue-candidate-review`; it is
separate from this published, validated milestone.
