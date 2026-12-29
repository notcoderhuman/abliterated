# Memory estimation and hardware compatibility (engine 2.0)

This estimator reports conservative planning estimates, not physical measurements or guaranteed fit. Component capacity is a manufacturer specification; OS reservations and runtime buffers are explicit, adjustable assumptions. GB on vendor pages is displayed as nominal GiB capacity; users can override actual available capacity. Memory feasibility is reported separately from performance, and tokens per second stay unknown until measured.

## 1. Runtime compatibility comes first

Every assessment first checks the documented [runtime matrix](../../data/hardware/runtime-matrix.json): runtime × weight format × operating system × CPU architecture × backend × GPU vendor, with each backend labelled `native`, `experimental` or `community`. Sufficient memory never implies compatibility.

| Runtime | Formats | Estimator |
|---|---|---|
| llama.cpp, Ollama, LM Studio | GGUF (LM Studio also MLX) | GGUF allocator with CPU offloading and layer split |
| MLX (mlx-lm) | MLX | Unified memory, Apple silicon only |
| Transformers | Safetensors, PyTorch, AWQ, GPTQ | Full-precision allocator (larger runtime allowance), CPU offloading |
| vLLM, SGLang | Safetensors, AWQ, GPTQ | Pre-allocating server (0.9 / 0.88 GPU fraction), tensor parallel, no offloading |
| ExLlamaV2 | EXL2, GPTQ | GPU-resident only |
| ONNX Runtime GenAI, OpenVINO, Diffusers | ONNX, OpenVINO IR, diffusion pipelines | None: **Insufficient evidence** |

A format the runtime cannot load is *runtime incompatible* (status Unknown, because another runtime may run it). A documented backend that excludes the OS, CPU architecture or GPU vendor (for example CUDA with an AMD GPU, or vLLM on macOS) is *runtime incompatible* and Incompatible or Unknown accordingly.

## 2. Supported architectures and modalities

KV-cache formulas exist only for decoders with standard grouped-query attention: Llama, Qwen2, Qwen3, Qwen3-MoE, Mistral, Phi-3, Gemma 2/3 text and Granite. Vision-language checkpoints are supported when their language decoder maps to one of these (Qwen2/2.5/3-VL, Phi-3-V, Gemma 3). MLA (DeepSeek-V2/V3), recurrent and hybrid state-space designs, image, video and audio generation, speech and embeddings return **Insufficient evidence**. Text formulas are never applied to other modalities.

## 3. Memory terms

- **Weights**: the actual complete published weight-file group. Quantization scales and metadata are already included. Mixture-of-experts models keep every expert resident; active parameters affect speed, not memory.
- **KV cache**: `2 × layers × context × KV heads × head dimension × 2 bytes` per sequence, multiplied by the number of concurrent sequences (batch). GGUF runtimes can model 8-bit or 4-bit caches (×½, ×¼). Other runtimes assume F16. Full attention is assumed for sliding-window models, which is an upper bound.
- **Vision projector**: for the image-input workload with GGUF, the largest published `mmproj` file is added. A missing or unsized projector returns Unknown; text-only checkpoints are incompatible with image input.
- **Runtime allowance**: `max(0.5 GiB, 10 % of weights)`, or `max(1 GiB, 20 %)` for Transformers. These are planning allowances, not measured constants.
- **Reserves**: an OS reserve on system RAM and a per-GPU reserve on every device.
- **Storage**: weights, companion files and the projector, compared with available storage.

## 4. Execution paths and classifications

| Classification | Meaning |
|---|---|
| Fits entirely on GPU | Weights, cache, projector and allowance fit one device (or every device of a confirmed split) |
| Fits with CPU offloading | Full GPU residency fails, but the whole allocation fits in usable RAM |
| Fits in unified memory | Apple Metal/MLX within `min(RAM − OS reserve, 70 % of RAM)`; RAM and VRAM are never added |
| CPU execution possible | Whole allocation fits in usable system RAM |
| Memory constrained | Fits with under 10 % headroom, or only a GPU/RAM split fits |
| Runtime incompatible | Format, OS, CPU architecture, backend or vendor is not documented for the runtime |
| Insufficient hardware | A known memory or storage requirement fails |
| Insufficient evidence | Missing architecture, metadata, estimator or valid input |

Pre-allocating servers check the configured GPU fraction and never offload. GPU-resident runtimes fail when VRAM is insufficient. When the user chooses *GPU only*, offloading is disabled.

**Multi-GPU** VRAM is never pooled without explicit confirmation. Layer-split runtimes (CUDA/ROCm) place fixed buffers on the first device and whole layers on each device in order. Tensor-parallel runtimes require the attention-head count to divide evenly across GPUs and an equal share to fit the smallest GPU's budget. Cloud instances are expanded into their separate accelerators.

## 5. Status and ranking

Status remains Good / Workable / Incompatible / Unknown for compatibility with earlier views. Good requires a confirmed accelerated backend and at least 20 % headroom. Optimal is reserved for evidence-backed measured configurations and is never emitted. Ranking only considers formats the selected runtime can load and prefers native backends. Quality, balanced and speed preferences are transparent heuristics, not intelligence scores.

Validation: `npm run test:engine` runs 44 tests, including the hardware regression suite in `tests/hardware-regression.test.ts` (CPU-only 8/16 GB, GTX 1650 laptop, RTX 3050 laptop 6 GB, RTX 3060/4060/4090/5090, Apple 8–128 GB, AMD Vulkan/ROCm/CUDA, Intel SYCL, multi-GPU, AWS p5 tensor parallelism, vLLM, MLX, unknown hardware, invalid input, missing metadata, vision projectors, batch and KV precision, and nominal-VRAM boundary cases).

Sources: the runtime documentation linked from each runtime-matrix entry and the revision-pinned model configurations in the catalogue.

### Engine 2.1

[SmolLM3](https://huggingface.co/HuggingFaceTB/SmolLM3-3B) uses grouped-query attention. The [configuration](https://huggingface.co/HuggingFaceTB/SmolLM3-3B/blob/main/config.json) specifies 36 layers, 16 query heads, four KV heads, a hidden size of 2,048 and no sliding window. Full F16 KV storage for one 4,096-token sequence is 288 MiB. This is an allocation estimate, not a throughput measurement. Hybrid and unsupported modalities still require workload-specific estimates.

[MLX Swift](https://github.com/ml-explore/mlx-swift) provides Apple silicon examples. A compatible device alone cannot establish a particular model implementation or app memory budget. The runtime remains without a validated estimator.

## Engine 2.2 partial estimates

For [llama.cpp Android](https://github.com/ggml-org/llama.cpp/blob/master/docs/android.md) and [KoboldCpp](https://github.com/LostRuins/koboldcpp/blob/concedo/koboldcpp.py), supported CPU text profiles can show the published GGUF bytes and estimated F16 KV cache per concurrent sequence within documented context. These values exclude workspace, allocator and OS limits. Overall fit remains Unknown. MLX Swift application residency, ONNX Runtime GenAI execution providers, OpenVINO compiled graphs and Diffusers pipeline allocations still lack calibrated budgets. Media generation receives no language cache estimate.

## Engine 2.3 storage accounting

Partial CPU estimates include the complete published weight and companion file sum where known. Low disk space produces a separate warning. No workspace, driver, application limit or throughput is inferred. Overall feasibility stays Unknown on partial runtimes. Invalid file sizes and unsafe integer totals cannot yield full fit recommendations. Existing GPU profiles and backend confirmation rules remain unchanged.

## Engine 2.4

For confirmed macOS Metal MLX Swift profiles, show a conditional single-prefill F16 cache estimate for supported text decoders. [KVCacheSimple](https://github.com/ml-explore/mlx-swift-lm/blob/main/Libraries/MLXLMCommon/KVCache.swift) defaults to 256-token allocation steps. Quantized, rotating and chunked caches may differ. Driver, transient allocations and application limits remain unknown. The estimate cannot promote a model into a supported fit. ONNX Runtime GenAI graph settings, OpenVINO compiled buffers and Diffusers pipeline-specific offload remain outside the validated formulas. The two CPU GGUF partial estimates remain conservative.

Regenerate the [hardware matrix](matrix.md) using `python -m scripts.hardware_coverage`.
