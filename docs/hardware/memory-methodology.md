# Memory estimation and hardware compatibility

This estimator reports conservative planning estimates, not physical measurements or guaranteed fit. Component capacity is a manufacturer specification; OS reservations and runtime buffers are explicit adjustable assumptions. GB on vendor pages is displayed as nominal GiB capacity for configuration; users can override actual available capacity.

## Supported initial scope

The initial calculation supports decoder-only Llama, Qwen2, Qwen3, Qwen3 MoE, Mistral and Phi-3 GGUF configurations in llama.cpp. It uses each checkpoint's observed dimensions. Vision-language, diffusion, video, audio, unknown architectures, MLA, recurrent/hybrid architectures and unsupported formats return **Unknown** until an appropriate workload-specific estimator exists. No universal modality formula is used.

## Weight and cache memory

- Weight storage comes from the actual complete weight-file group. GGUF quantization scales and metadata are already included; do not count them twice.
- For full attention with equal key/value head dimensions, F16 KV bytes = `2 × layers × context_tokens × KV_heads × head_dimension × 2`. Batch/concurrent sequence count is one. A checkpoint's explicit `head_dim` takes precedence over `hidden_size / attention_heads`.
- This intentionally uses full attention allocation for supported sliding-window models as a conservative upper bound. It does not promise that context fits or estimate runtime throughput from context alone.
- MoE requires all resident expert weights. Active parameter count is never substituted for actual weight size.
- Runtime reserve is `max(0.5 GiB, 10% of weight size)` plus a separate OS reservation. These are configurable planning allowances, not measured architecture constants. Large batches, backend implementations and graph buffers can require more.
- Storage includes observed non-weight companion files once. Optional multimodal projectors are not estimated because multimodal models are outside the initial estimator.

## Execution paths

CPU uses system memory after the OS reserve. Dedicated GPU paths reserve memory on each device and keep a host staging allowance. Offloading requires the entire conservative CPU allocation to fit in system RAM; the estimator does not promise that a guessed distribution between RAM and VRAM will load.

Unified memory is one pool, never RAM plus VRAM. Apple Metal uses a conservative 70% of installed memory as an additional planning limit, not a claimed OS hard limit. Other shared-memory GPUs require a confirmed backend or use CPU-only assessment.

Multi-GPU assessment requires explicitly confirmed CUDA layer-split support and per-device capacities. It reserves non-layer weights on the first device, assigns whole estimated layer units to individual devices, and checks each allocation. It does not blindly add VRAM. Layer weights are approximated uniformly; resulting status is at most Workable and needs runtime validation. Unsupported splits return Unknown.

## Status and ranking

Unknown means evidence is missing. Incompatible means a known required constraint fails. Workable means memory may fit with narrow headroom, CPU execution, offloading or split compromises. Good means estimated fit with headroom on a confirmed accelerated backend. Optimal is reserved for evidence-backed measured configurations and is not emitted by this initial estimator.

Quality mode favors greater available precision among feasible variants. Speed mode favors fully accelerated execution and lower weight traffic; balanced mode targets conventional 4–6-bit GGUF with headroom. These are transparent planning heuristics, not intelligence scores or measured speed predictions. Capability evidence filters tasks; downloads and parameter counts are not ranking scores. All expected tokens-per-second values remain unknown until exact measurements exist.

Sources: [llama.cpp build/backends](https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md), [multi-GPU behavior](https://github.com/ggml-org/llama.cpp/blob/master/docs/multi-gpu.md), and the revision-pinned model configurations in the catalogue.
