# Phase 3H public discovery

All external records are leads. Links to an upstream repository, matching names and software licenses do not establish identity, ownership or permission to redistribute weights. No additional platforms currently have reviewed download inventories, so there is no new user-facing download platform filter.

| Source | Scope and evidence boundary |
|---|---|
| [Hugging Face](https://huggingface.co/docs/hub/api) | Three rolling, 500-result feeds supplement primary discovery. Pinned repository manifests, cards and file metadata support manual review. A busy feed can move past the sample window. |
| [GitHub repositories](https://docs.github.com/en/rest/search/search) and [releases](https://docs.github.com/en/rest/releases/releases) | Search pages contain project IDs, authors and repository licenses. Public releases for projects referencing the Hub are checked for assets. Tags are mutable. Full published size and digest multisets are compared with configurations. A match remains a payload lead. |
| [Kaggle Models](https://github.com/Kaggle/kaggle-cli/blob/main/skills/references/models.md) | Public instance URLs, version identifiers, license labels and source references. The public search endpoint can change. No acceptance or authenticated download is implied. |
| [arXiv](https://info.arxiv.org/help/api/user-manual.html) | Papers mentioning the search term provide research leads. Versioned paper links and authors do not establish a released weight inventory. |
| [ModelScope](https://github.com/modelscope/modelscope) | Public OpenAPI model search returned 35 registry references across five queries. Modification timestamps cannot establish a pinned weight revision. |
| [Zenodo](https://developers.zenodo.org/) | Resumed page five. The first term finished with 53 records. The next term resumed on page four and reached page seven before a network error on page eight. Deduplication gives 103 unique Zenodo URLs across both samples. Record DOIs and research licenses do not identify weight inventories. |
| [OpenML](https://www.openml.org/apis) | The public flow tag lookup for abliterated returned no results. No model adapter enabled. |
| [Ollama](https://docs.ollama.com/api/tags) | Local installed tags cannot enumerate the public registry. No private local daemon queried. |
| [Civitai](https://github.com/civitai/civitai/wiki/REST-API-Reference) | Public metadata probe found an ambiguous fine-tuning lead. A subsequent 403 stopped the investigation. No image assets fetched. |
| Publisher websites | Reviewed only as individual evidence. No general crawler or assumed inheritance of licensing. |

Use `python -m scripts.external_sources` for public discovery. Each page has a separate receipt and a seven-day refresh window. Review any 401 or 403 manually. A 403 may indicate rate limiting. Retain the stop until a reviewer can confirm the cause. Release scans cover the first 100 releases per linked project or GGUF project lead, with at most twelve new release requests per run. No third-party code is executed.

Run `python -m scripts.recent_sources`, then `python -m scripts.inspect_supplemental`. A lead is a candidate for human review. Use `python -m scripts.review_priorities` after lineage and decision updates. Its exclusive groups cover the original queue only. Restricted records belong to that total. The separate external-access ledger records blocked cross-platform leads.

Run `python -m scripts.verify_qwen_metadata --all-originals` for the complete direct-payload comparison. Mixed and multi-configuration groups are grouped by checkpoint and pinned revision. The Huihui Qwen2.5 32B original has no direct inventory and returned HTTP 401. Its published distributions are separate. Comparing public hashes does not verify the claimed modification.

The 102 unsupported tasks retain their evidence gaps. External searches are keyword samples, not task-by-task proof of absence. General text generation and image understanding for the new reviews come from publisher tasks. No benchmark or specialist claim was inferred.

## Coverage and uncertainty

Run `python -m scripts.task_search` after updating the task audit, then `python -m scripts.inspect_supplemental`. Each task receipt is durable for seven days. The first pass sampled 3,435 results across 102 uncovered task slugs. Results can overlap. Six new repository leads were found. Three roleplay adapters cite an already modified base, two image-generation hits are conversions and the last has only a weak signal. No task evidence was promoted.

Run `python -m scripts.coverage_matrix` to rebuild the [coverage matrix](../data/sources/coverage-matrix.json). It records known combinations, named task gaps and external references. It cannot enumerate unindexed repositories or determine the full size of an unobserved family. A project's source license does not assign terms to weights. The 21 missing licenses have no confirmed derivative terms in the pinned review or packaged license file. The four missing tensor totals involve two EXL2 outputs, one legacy PyTorch model and a packed Colibri export. Estimates based on names would conflate dense parameters with stored elements.

The linked-quantization rule requires a single consistent parent and an explicit publisher statement. Three structured metadata conflicts remain held. RuoliuYang's Muse Glimmer payload matched TrevorJS/Muse-Glimmer-30B-uncensored and was excluded as a new original. Calibration, hidden-state, MTP and auxiliary files are retained in the [separate tensor ledger](../data/sources/separate-tensors.json) when reviewed separately from the model shards. MLX folder precision is confirmed against the pinned folder config. No weight modification was independently reproduced.

## Hardware and profiling

The [hardware matrix](hardware/matrix.md) includes eight new mobile graphics profiles. Intel's [mobile Arc table](https://www.intel.com/content/www/us/en/support/articles/000091109/graphics.html) lists the five capacities directly. Local automatic retrieval failed, so the machine review flags remain. The [AMD table](https://www.amd.com/en/newsroom/press-releases/2021-5-31-amd-unveils-rdna-2-based-mobile-graphics-new-amd-.html) documents three RDNA 2 mobile capacities. The temporary storage field is a user budget in addition to the download. It does not estimate scratch allocation or reduce available RAM. No new runtime has enough allocation evidence for a full estimator. ONNX graph/provider allocations, OpenVINO device-specific IR memory and Diffusers pipeline component residency remain unresolved.

Run `node scripts/profile-load.cjs https://abliterated-forge.vercel.app/` for seven desktop Chromium pairs. Cold uses a fresh browser context. Warm revisits the same page within that context. DNS, network and CDN caches are uncontrolled. The nearest-rank p95 is the maximum with seven observations. Prior production cold LCP was 876 ms median and 3960 ms p95. Warm LCP was 140 and 296 ms. The slowest cold response began at 3693 ms and the heading painted before font completion. The historical 4460 ms sample has no corresponding network trace.
