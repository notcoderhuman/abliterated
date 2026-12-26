# Current coverage — PR #3 integration

Current reconciled data: 30,748 discovered candidates across 26 completed queries;
15,858 source-inspected; 411 publisher-claimed checkpoints; zero independently
verified; 3,716 active weight configurations. 14,877 candidates still require
source inspection. Nine categories and 17 subcategories are populated. The
hardware database contains 167 records and 11 runtime entries; 30 hardware
records still require manual source review.

Source inspection and acceptance are separate. Rejected: 1,318; conflicting
evidence: 340; insufficient evidence: 5,599. Failed requests awaiting retry: 24.
The original inaccessible distribution is retained in an archive with its
observed HTTP 401 status; its confirmed mirror remains available.

See [integration evidence](reviews/pr3-integration.md),
[generated progress](../data/statistics/progress.json), and
[publisher review](reviews/2026-12-24-publisher-review.md).

The following describes the earlier PR #2 research checkpoint and its unresolved
research leads. Its counts are historical, not current.

## Historical PR #2 coverage


The latest completed discovery pass records 30,129 candidate repositories from
11 fully paginated queries. Five additional queries (lorablated,
orthogonalization, p-e-w, RootMonsteR and IamLucif3r inventories) are configured
for subsequent discovery; they are not counted as completed coverage yet.
Overlapping search observations are not proof of duplicate weight payloads.

The reviewed catalogue now contains 26 checkpoints and 1,547 weight
configurations. All 26 are publisher-claimed; none has independent weight-level
verification. Source inspection succeeded for 1,013 candidates, with 45 failed
requests retained for retry. 29,103 candidates still need source inspection;
30,101 lack a final acceptance or rejection decision. These different counts
deliberately distinguish automated inspection from evidence review. Two explicit
rejections and the earlier unresolved Gemma lineage conflict are recorded in
the decision ledger. See [generated progress](../data/statistics/progress.json).

The small original acceptance count was a pipeline gap: discovery enumerated
the backlog, but collection only visited the 13 curated reviews. The new
resumable inspector supplies evidence-review and conversion-lineage queues; it
does not automatically promote keyword matches. A refusal-increasing parody
and an SFT-only release demonstrate why names alone are insufficient.

Conversions are explored by complete paginated name and base-model relationship queries. A repository with copied ancestor metadata, an ambiguous name, a merge tag, missing direct lineage or unsupported formats stays out of recommendations. A failed request does not establish that a repository is absent or invalid. Read `data/sources/conversion-audit.json` for actual outcomes.

Current coverage emphasizes language and vision-language checkpoints. Categories without evidence remain visibly empty, including image generation, video, audio and embeddings. No capability, benchmark, hardware fit, license or download total is invented to fill a gap.

Not yet covered: systematic community-collection traversal, non-Hub distribution platforms, independent weight-difference reproduction, complete historical statistics, all conversion branches/revisions and all tensor formats. No physical inference benchmarks have been run.

Research outside the existing queue located the publisher's
[Ollama inventory](https://ollama.com/huihui_ai), and the
[Offgrid Research catalogue](https://github.com/Offgrid-Research/awesome-abliterated-models).
They remain discovery leads, not accepted third-party mirrors. Media searches
found [ERNIE-Image encoder modifications](https://huggingface.co/ponpoke/ERNIE-Image-Abliterated)
and [Qwen-Image conditioning encoders](https://huggingface.co/retrocool/qwen3vl-8b-int8-convrot-abliterated).
Neither is listed as a standalone image generator. A
[ZAYA diffusion-language model](https://huggingface.co/luvette/ZAYA1.5-8B-Diffusion-abliterated)
is a language candidate, not evidence of image or video generation. These leads
need pinned evidence, complete component lineage and workload-specific support
before inclusion. Empty categories are research gaps, not proof of absence.

File inventories establish published files at an observed revision; they do not prove successful full-payload downloads or safe contents. Complete hardware requirements and runtime compatibility are separate phases. See the implementation plan for delivery status.
