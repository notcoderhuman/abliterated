# Coverage and remaining gaps

The first discovery pass completed 11 configured queries: five name searches, three tags and three publisher inventories. It observed 50,854 results and deduplicated them into 29,955 candidate repository IDs. The 20,899 overlapping observations are repeated search results, **not** proof of duplicate model weights.

The initial evidence review covers 13 checkpoints from failspy, huihui-ai and mlabonne. All are publisher-claimed; none has independent weight-level verification. One Gemma entry is held for conflicting base-model and layer metadata. The remaining candidate queue requires review. Results are not exhaustive of the Hub or other distribution platforms.

Conversions are explored by complete paginated name and base-model relationship queries. A repository with copied ancestor metadata, an ambiguous name, a merge tag, missing direct lineage or unsupported formats stays out of recommendations. A failed request does not establish that a repository is absent or invalid. Read `data/sources/conversion-audit.json` for actual outcomes.

Current coverage emphasizes language and vision-language checkpoints. Categories without evidence remain visibly empty, including image generation, video, audio and embeddings. No capability, benchmark, hardware fit, license or download total is invented to fill a gap.

Not yet covered: systematic community-collection traversal, non-Hub distribution platforms, independent weight-difference reproduction, complete historical statistics, all conversion branches/revisions and all tensor formats. No physical inference benchmarks have been run.

File inventories establish published files at an observed revision; they do not prove successful full-payload downloads or safe contents. Complete hardware requirements and runtime compatibility are separate phases. See the implementation plan for delivery status.
