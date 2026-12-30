# Phase 3H evidence and diagnostics

## Why the backlog slowed

The previous rules examined only candidates already in the unresolved lineage queue. Publisher tags inherited from the parent had routed many conversions to derivative review. A separate queue held known-parent conversion leads without checking them against the same pinned declarations.

The [manifest review](../scripts/manifest_review.py) checks the exact publisher, revision, GGUF inventory, single structured parent, quantizer field, manifest marker, declaration and section boundaries. The declaration must agree with the parent. Other claims in the conversion section or conflicting parent lines prevent confirmation. A conversion decision says nothing about whether its parent qualifies as an original.

| Previous queue | Pinned evidence | Confirmed |
|---|---|---:|
| Derivative | Publisher manifest | 651 |
| Unresolved lineage | Publisher manifest | 128 |
| Known-parent lead | Publisher manifest | 13 |
| Known-parent lead | Structured quantization | 130 |
| Known-parent lead | Quantizer source section | 86 |
| Known-parent lead | Explicit linked quantization | 11 |

The two additional reviewed originals specify their base and explicitly claim abliteration. Both contain training terminology. Neither is presented as an independently verified edit. [External review](../data/sources/external-review.json) recorded two gated parents, two ordinary upstream references and one derivative needing review. No external platform link was promoted to a checkpoint. Task evidence remains unchanged.

Each [backlog dimension](../data/sources/backlog-profile.json) covers the same outstanding candidates. Never sum dimensions. Naming and tool tags are triage signals. A missing duplicate flag means unknown. A model card without a confirmed derivative license remains unresolved even where upstream terms are available.

## Shared memory and NPU limitations

The six new CPU profiles expose their integrated Radeon graphics in the component picker. Installed RAM depends on the system. A discrete GPU in the same laptop may still be assessed separately. Mark shared graphics when entering a custom GPU. This removes the unsupported dedicated-memory calculation. A CPU estimate is available separately.

| Platform | Deployment evidence | What remains unconfirmed |
|---|---|---|
| AMD XDNA | [Ryzen AI and Vitis AI](https://onnxruntime.ai/docs/execution-providers/Vitis-AI-ExecutionProvider.html) require the vendor software stack and compilation for supported graphs on Windows. | Compiled partition placement and available shared memory. |
| Intel AI Boost | [OpenVINO 2025 NPU](https://docs.openvino.ai/2025/openvino-workflow/running-inference/inference-devices-and-modes/npu-device.html) documents static shape constraints. | Device plugin version, graph specialization and workspace for the selected export. |
| Qualcomm Hexagon | [QNN HTP](https://onnxruntime.ai/docs/execution-providers/QNN-ExecutionProvider.html) documents quantized execution and operator-specific type limits. | Supported graph partitions, device binaries and application memory ceiling. |
| Apple Neural Engine | [Core ML execution provider](https://onnxruntime.ai/docs/execution-providers/CoreML-ExecutionProvider.html) offers compute unit selection. | Actual per-operator placement and resident allocation. |

These are deployment prerequisites only. No new full fit is returned for ONNX Runtime GenAI, OpenVINO or Diffusers. A language KV calculation cannot determine image or video pipeline residency. Android, KoboldCpp and MLX Swift partial footprints remain Unknown.

## Transport audit

Run the following with a fresh output filename per session.

    node scripts/profile-load.cjs https://abliterated-forge.vercel.app/ .cache/production.jsonl
    node scripts/profile-load.cjs http://127.0.0.1:4173/ .cache/local.jsonl

Use the local command only while the static preview is running. The profiler creates seven new browser contexts and measures a same-context revisit after each successful cold navigation. It persists one JSON line per attempt and exits nonzero after any failure. It preserves failed URLs, pending requests, browser errors, response status, protocol, DNS and connection timing, cache and edge headers, service-worker involvement and paint timing. Only successful navigations contribute to the timing distribution. With seven or fewer samples the nearest-rank p95 is the maximum.

The pre-release run recorded one failed cold hydration. Five JavaScript requests reset after the heading had already painted. The same chunk URLs returned HTTP 200 on other attempts. Cache hits for immutable assets included a one-year max-age. These observations cannot localize the failure to the client, network, CDN or application. Only one network location was available. No reload loop, timeout extension or protocol override was introduced.
