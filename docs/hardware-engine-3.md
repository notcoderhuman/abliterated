# Hardware Engine 3.0

The finder operates on local catalogue metadata. Choose a runtime and an operating system, enter installed RAM, dedicated VRAM and free storage, then confirm only backends actually available in your installation. Changing the configuration requires another analysis. Open **Compare weights and inspect exclusions** to select any checkpoint and compare two inventories, including unsupported options.

## Interpreting results

The runtime matrix describes documented execution paths. Successful backend matching alone cannot confirm a device driver, an export's operators or peak memory. The fit calculation checks storage, context, working memory and placement. No speed or quality benchmark is implied. The Memory preference minimizes estimated weights, cache, projector and runtime overhead among eligible variants. Quality uses precision as a proxy. Speed uses residency and weight traffic. The optional bit filter uses the engine's existing precision parser. It does not turn an unknown precision into a supported configuration.

The comparison panel uses the analyzed profile. It evaluates alternatives only after opening and does not change rankings. Download size includes companion files. A GGUF vision estimate separately accounts for the largest published projector. Storage includes any temporary reserve. A shared-memory accelerator cannot be added as a second pool alongside system RAM. Apple unified estimates retain the original conservative cap. A multi-GPU fit requires explicit splitting support and per-device capacity. A CPU fallback cannot establish an exact layer split or speed.

## Reproducible scenarios

[The fixture set](../data/hardware/allocation-fixtures.json) holds six versioned source links and synthetic inputs. Run npm run test:engine. The numerical cases use a 32-layer Llama-shaped decoder with eight KV heads, head dimension 128, two tensors per layer and two bytes per element. This yields 131,072 bytes per token and sequence. The cases verify formulas and guard conditions. They are not device measurements.

| Runtime | Allocation boundary |
|---|---|
| llama.android b6000 | Example binding uses 2,048 tokens. The explicit scenario limits the calculation to one such sequence. |
| KoboldCpp 1.88 | CPU GGUF, quantkv 0 and 4,096 configured tokens. Quantized cache behavior depends on flash attention. |
| MLX Swift LM 2.25.9 | A single KVCacheSimple F16 prefill at 4,097 tokens occupies 4,352 token slots. Do not extrapolate to rotating or concurrent caches. |
| ONNX Runtime GenAI 0.8.3 | Opt-in Linux x86-64 CPU, Llama, shared FP16 past/present and one beam. Maximum length determines reserved sequence length. No estimate for graph residency. |
| OpenVINO GenAI 2025.2.0.0 | Opt-in Linux x86-64 CPU dynamic continuous batching with confirmed unpadded FP16 head shapes. Round independent sequences to 32-token blocks. This is logical occupancy, not pool capacity. No extrapolation to GPU or NPU. |
| Diffusers 0.35.1 | Single-GPU model offload is component-based. Resolution, pipeline components and activation peaks are required. No text KV estimate. |

Eight runtimes retain full planning estimates. Five have partial cache scenarios. Diffusers remains unestimated. Partial scenarios always return Unknown. The ONNX and OpenVINO fixtures exercise hypothetical exports and do not add downloadable exports to the catalogue. Version-specific estimates require explicit opt-in. A saved setup cannot confirm them.

## Validation

Run the production build before the browser projection test. Use node --test tests/browser-index.test.mjs tests/transport.test.cjs, npm run test:web and npm run test:engine. For local interaction samples run python -m scripts.serve_web after building and node scripts/profile-interactions.cjs in a second terminal. Timings include browser automation. Network and local allocation results are distinct.

### Local comparison

Alternating five fresh Chromium sessions per production build at 390 × 844 with reduced motion, same host, identical analysis payload, Codestral search and Basic CPU estimate. Median and nearest-rank P95 (maximum at this size) are shown below.

| Build | Search ms | Analysis ms | Heap MiB |
|---|---:|---:|---:|
| Local Phase 3J | 41 / 43 | 169 / 176 | 16 / 26 |
| Phase 5B | 36 / 42 | 169 / 195 | 16 / 26 |

These samples support target compliance on this host. They cannot establish a general speedup. Direct comparison against 69510d5 produced identical ordered IDs, scores, explanations and assessments for CPU (4,081), dedicated (4,396), unified (3,918) and mixed shared (zero) fixtures.
