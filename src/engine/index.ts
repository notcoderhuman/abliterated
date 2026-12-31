import scenarios from "../../data/hardware/allocation-fixtures.json" with { type: "json" };
export const allocationScenario = (runtime: string) =>
  scenarios.find((x) => x.runtime === runtime);
import matrix from "../../data/hardware/runtime-matrix.json" with { type: "json" };

export type Fact<T> = {
  value: T | null;
  provenance: string;
  source: string | null;
};
export type Model = {
  id: string;
  name: string;
  publisher: string;
  base_model: string;
  revision: string;
  family: Fact<string>;
  model_type: Fact<string>;
  parameter_count: Fact<number>;
  context_length: Fact<number>;
  density: Fact<string>;
  dimensions: Fact<Record<string, number | null>>;
  capabilities: {
    category: string;
    subcategory: string;
    provenance: string;
    source: string;
    note: string;
  }[];
  abliteration: {
    status: string;
    method: string;
    evidence_url: string;
    summary: string;
    reviewed_at: string;
  };
  statistics: {
    downloads_30d: number | null;
    likes: number | null;
    trending_score: number | null;
    retrieved_at: string;
  };
  license: Fact<string>;
  source_url: string;
  published_at: string | null;
  last_modified: string | null;
  architecture: Fact<string[]>;
  languages: Fact<string[]>;
  input_modalities?: Fact<string[]>;
  notes: string[];
};
export type Variant = {
  id: string;
  checkpoint_id: string;
  repository: string;
  revision: string;
  format: string;
  precision: Fact<string>;
  weight_size_bytes: Fact<number>;
  files: {
    path: string;
    size_bytes: number | null;
    url: string;
    sha256: string | null;
  }[];
  companion_files: { path: string; size_bytes: number | null; url: string }[];
  optional_projector_files: {
    path: string;
    size_bytes: number | null;
    url: string;
  }[];
  /** Present in the slim browser index, where `files` is omitted. */
  file_count?: number;
  license: string | null;
  gated: boolean | string | null;
  lineage_source: string;
  retrieved_at: string;
};
export type Profile = {
  cpuId?: string;
  os: string;
  cpuArchitecture: string;
  ramGiB: number;
  storageGiB: number | null;
  temporaryStorageGiB?: number;
  mode: "cpu" | "dedicated" | "unified";
  backend: string;
  runtime: string;
  gpus: {
    sharedMemory?: boolean;
    id?: string;
    vramGiB: number;
    manufacturer: string;
  }[];
  context: number;
  preference: "quality" | "balanced" | "speed" | "memory";
  weightBits?: number;
  /** Explicit opt-in to a documented runtime allocation scenario. */
  allocationVersion?: string;
  backendConfirmed: boolean;
  multiGpuConfirmed: boolean;
  osReserveGiB: number;
  gpuReserveGiB: number;
  basic?: boolean;
  /** Concurrent sequences; KV cache scales linearly. Default 1. */
  batch?: number;
  /** KV cache element width. 8 and 4 model llama.cpp q8_0/q4_0 cache types. Default 16. */
  kvCacheBits?: 16 | 8 | 4;
  /** "vision" adds the published projector files for image input. Default "text". */
  workload?: "text" | "vision";
  /** "never" requires full GPU residency on the dedicated path. Default "auto". */
  gpuOffload?: "auto" | "never";
};
export type Status =
  "Optimal" | "Good" | "Workable" | "Incompatible" | "Unknown";
/** Explainable compatibility class, separate from (unmeasured) performance. */
export type Fit =
  | "fits-gpu"
  | "fits-offload"
  | "fits-unified"
  | "cpu-possible"
  | "memory-constrained"
  | "runtime-incompatible"
  | "insufficient-hardware"
  | "insufficient-evidence";
export const FIT_LABELS: Record<Fit, string> = {
  "fits-gpu": "Fits entirely on GPU",
  "fits-offload": "Fits with CPU offloading",
  "fits-unified": "Fits in unified memory",
  "cpu-possible": "CPU execution possible",
  "memory-constrained": "Memory constrained",
  "runtime-incompatible": "Runtime incompatible",
  "insufficient-hardware": "Insufficient hardware",
  "insufficient-evidence": "Insufficient evidence",
};
export type SupportLevel = "native" | "experimental" | "community";
export type Assessment = {
  status: Status;
  fit: Fit;
  reasons: string[];
  confidence: "low" | "medium";
  weightGiB: number | null;
  kvGiB: number | null;
  runtimeGiB: number | null;
  projectorGiB: number | null;
  ramGiB: number | null;
  vramGiB: number | null;
  storageGiB: number | null;
  context: number;
  batch: number;
  offloading: boolean;
  perDeviceGiB: number[];
  headroom: number;
  supportLevel: SupportLevel | null;
  tokensPerSecond: null;
  estimated: true;
};
type Backend = {
  id: string;
  level: SupportLevel;
  os: string[];
  architectures: string[];
  manufacturers: string[] | null;
};
export type Runtime = {
  id: string;
  name: string;
  source: string;
  formats: string[];
  estimator:
    | "gguf"
    | "unified"
    | "full-precision"
    | "preallocating-server"
    | "gpu-resident"
    | null;
  gpu_memory_fraction?: number;
  cpu_offload: boolean;
  multi_gpu: string;
  backends: Backend[];
  limitations: string[];
};
export const runtimes = matrix.runtimes as Runtime[];
export const runtimeById = (id: string) => runtimes.find((r) => r.id === id);

export const GiB = 1024 ** 3;
/** Text decoders with standard (grouped-query) attention caches. MLA and hybrid
 * state-space designs need their own formulas and stay Unknown. */
const families = new Set([
  // SmolLM3 uses full attention with GQA even in layers without RoPE.
  "smollm3",
  "llama",
  "qwen2",
  "qwen3",
  "qwen3_moe",
  "mistral",
  "phi3",
  "gemma2",
  "gemma3_text",
  "granite",
]);
/** Vision-language families whose language decoder uses a supported cache. */
const visionDecoders: Record<string, string> = {
  qwen3_vl: "qwen3",
  qwen2_5_vl: "qwen2",
  qwen2_vl: "qwen2",
  phi3_v: "phi3",
  gemma3: "gemma3_text",
};
const positive = (n: unknown): n is number =>
  typeof n === "number" && Number.isFinite(n) && n > 0;
const nonnegative = (n: unknown): n is number =>
  typeof n === "number" && Number.isFinite(n) && n >= 0;

function decoderFamily(model: Model): string | null {
  const family = model.family.value ?? "";
  if (model.model_type.value === "language")
    return families.has(family) ? family : null;
  if (model.model_type.value === "vision-language")
    return visionDecoders[family] ?? null;
  return null;
}

/** F16 KV cache bytes for one sequence: 2 (K,V) × layers × context × KV heads × head dim × 2 bytes. */
export function cacheBytes(model: Model, context: number): number | null {
  if (!decoderFamily(model) || !Number.isInteger(context) || context <= 0)
    return null;
  const d = model.dimensions.value;
  if (!d || !positive(d.num_hidden_layers) || !positive(d.num_key_value_heads))
    return null;
  // A grouped-query decoder needs whole layers and equal query groups.
  if (
    !Number.isSafeInteger(d.num_hidden_layers) ||
    !Number.isSafeInteger(d.num_key_value_heads) ||
    (d.num_attention_heads != null &&
      (!positive(d.num_attention_heads) ||
        !Number.isSafeInteger(d.num_attention_heads) ||
        d.num_attention_heads % d.num_key_value_heads !== 0))
  )
    return null;
  const head =
    d.head_dim ??
    (positive(d.hidden_size) && positive(d.num_attention_heads)
      ? d.hidden_size / d.num_attention_heads
      : null);
  if (!positive(head) || !Number.isInteger(head)) return null;
  const bytes =
    4 * d.num_hidden_layers * context * d.num_key_value_heads * head;
  return Number.isSafeInteger(bytes) ? bytes : null;
}

export type RuntimeCheck = {
  ok: boolean;
  level: SupportLevel | null;
  reason: string;
  fit?: Fit;
  status?: Status;
};

/** Documented runtime × format × OS × CPU architecture × backend × vendor support. */
export function runtimeSupport(
  runtimeId: string,
  format: string,
  p: Pick<Profile, "os" | "cpuArchitecture" | "mode" | "backend" | "gpus">,
): RuntimeCheck {
  const rt = runtimeById(runtimeId);
  if (!rt)
    return {
      ok: false,
      level: null,
      status: "Unknown",
      fit: "insufficient-evidence",
      reason: "This runtime has no documented compatibility record.",
    };
  if (!rt.formats.includes(format))
    return {
      ok: false,
      level: null,
      status: "Unknown",
      fit: "runtime-incompatible",
      reason: `${rt.name} does not document loading ${format} weights. Choose a runtime that supports this format.`,
    };
  if (!["x86_64", "arm64"].includes(p.cpuArchitecture))
    return {
      ok: false,
      level: null,
      status: "Unknown",
      fit: "insufficient-evidence",
      reason: "CPU architecture or required runtime build is unknown.",
    };
  if (!rt.backends.some((b) => b.os.includes(p.os)))
    return {
      ok: false,
      level: null,
      status: "Unknown",
      fit: "insufficient-evidence",
      reason: `${rt.name} documents no execution path for this operating system.`,
    };
  const backendId = p.mode === "cpu" ? "cpu" : p.backend;
  const backend = rt.backends.find((b) => b.id === backendId);
  const incompatible = (reason: string): RuntimeCheck => ({
    ok: false,
    level: null,
    status: "Incompatible",
    fit: "runtime-incompatible",
    reason,
  });
  if (!backend)
    return incompatible(
      `${rt.name} does not document the ${backendId} backend for this execution path.`,
    );
  if (!backend.os.includes(p.os))
    return incompatible(
      `${rt.name}'s ${backend.id} backend is not documented on this operating system.`,
    );
  if (!backend.architectures.includes(p.cpuArchitecture))
    return incompatible(
      `${rt.name}'s ${backend.id} backend is not documented for ${p.cpuArchitecture} hosts.`,
    );
  if (
    p.mode === "dedicated" &&
    backend.manufacturers &&
    p.gpus.some((g) => !backend.manufacturers!.includes(g.manufacturer))
  )
    return incompatible(
      `The ${backend.id} backend does not support every selected GPU vendor; select a supported backend for your hardware.`,
    );
  return {
    ok: true,
    level: backend.level,
    reason:
      backend.level === "native"
        ? `${rt.name} documents ${backend.id} support.`
        : `${rt.name} lists ${backend.id} as ${backend.level} support.`,
  };
}

// Published download bytes exclude runtime buffers and filesystem overhead.
export function downloadBytes(variant: Variant, projector = 0): number | null {
  const weights = variant.weight_size_bytes.value;
  if (
    !positive(weights) ||
    !Number.isSafeInteger(weights) ||
    !Number.isSafeInteger(projector) ||
    projector < 0
  )
    return null;
  let total = weights + projector;
  for (const { size_bytes: size } of variant.companion_files) {
    if (size === null || !Number.isSafeInteger(size) || size < 0) return null;
    total += size;
  }
  return Number.isSafeInteger(total) ? total : null;
}

export function assess(model: Model, variant: Variant, p: Profile): Assessment {
  const temporary = p.temporaryStorageGiB ?? 0;
  const batch = p.batch ?? 1;
  const kvBits = p.kvCacheBits ?? 16;
  const workload = p.workload ?? "text";
  const out: Assessment = {
    status: "Unknown",
    fit: "insufficient-evidence",
    reasons: [],
    confidence: "low",
    weightGiB: null,
    kvGiB: null,
    runtimeGiB: null,
    projectorGiB: null,
    ramGiB: null,
    vramGiB: null,
    storageGiB: null,
    context: p.context,
    batch,
    offloading: false,
    perDeviceGiB: [],
    headroom: 0,
    supportLevel: null,
    tokensPerSecond: null,
    estimated: true,
  };
  const stop = (status: Status, reason: string, fit?: Fit): Assessment => ({
    ...out,
    status,
    fit:
      fit ??
      (status === "Unknown"
        ? "insufficient-evidence"
        : status === "Incompatible"
          ? "insufficient-hardware"
          : out.fit),
    reasons: [...out.reasons, reason],
  });
  if (
    !nonnegative(temporary) ||
    !positive(p.ramGiB) ||
    !Number.isInteger(p.context) ||
    p.context <= 0 ||
    !nonnegative(p.osReserveGiB) ||
    !nonnegative(p.gpuReserveGiB) ||
    !Number.isInteger(batch) ||
    batch < 1 ||
    ![16, 8, 4].includes(kvBits)
  )
    return stop(
      "Unknown",
      "Enter valid installed memory, context length, batch size and memory reserves.",
    );
  if (
    variant.checkpoint_id !== model.id ||
    !["verified", "publisher-claimed"].includes(model.abliteration.status)
  )
    return stop(
      "Unknown",
      "The configuration does not have an accepted checkpoint relationship.",
    );
  if (p.mode === "dedicated" && p.gpus.some((gpu) => gpu.sharedMemory))
    return stop(
      "Unknown",
      "Shared graphics memory uses system RAM. It cannot be added to dedicated VRAM. Select CPU for a CPU-only estimate or remove shared devices from the dedicated GPU list.",
    );
  if (temporary > 0)
    out.reasons.push(
      `Including a user-specified temporary storage reserve of ${temporary} GiB.`,
    );
  const rt = runtimeById(p.runtime);
  const support = runtimeSupport(p.runtime, variant.format, p);
  if (!rt || (!support.ok && support.fit !== "runtime-incompatible"))
    return stop(support.status ?? "Unknown", support.reason, support.fit);
  if (!support.ok && support.status === "Unknown")
    return stop("Unknown", support.reason, support.fit);
  if (!rt.estimator) {
    // A partial footprint is not a runtime fit. No workspace or OS allowance
    // can be inferred from a file format, particularly on mobile devices.
    const bytes = variant.weight_size_bytes.value;
    // Distribution size remains known even when cache allocation is unknown.
    if (
      support.ok &&
      workload === "text" &&
      model.model_type.value === "language"
    ) {
      const download = downloadBytes(variant);
      if (download !== null) {
        out.storageGiB = download / GiB + temporary;
        out.reasons.push(
          "Published download including companion files: " +
            (download / GiB).toFixed(2) +
            " GiB. Temporary storage and working memory are separate.",
        );
        if (nonnegative(p.storageGiB) && p.storageGiB < out.storageGiB)
          out.reasons.push(
            "The download plus any temporary reserve exceeds available storage.",
          );
      }
    }
    const scenario = allocationScenario(rt.id);
    if (p.allocationVersion && p.allocationVersion !== scenario?.version)
      return stop(
        "Unknown",
        "No allocation scenario for that runtime version.",
      );
    if (scenario) {
      out.reasons.push(
        scenario.version +
          " reference: " +
          scenario.method +
          " " +
          scenario.limitations,
      );
    }
    if (
      rt.id === "llama-android" &&
      p.allocationVersion === "b6000" &&
      (p.context !== 2048 || batch !== 1)
    )
      return stop(
        "Unknown",
        "The b6000 Android example only models one 2048-token context.",
      );
    const ov = rt.id === "openvino" && p.allocationVersion === "2025.2.0.0";
    const ort =
      rt.id === "onnxruntime-genai" && p.allocationVersion === "0.8.3";
    if (
      (ort || ov) &&
      support.ok &&
      p.mode === "cpu" &&
      p.os === "linux" &&
      p.cpuArchitecture === "x86_64" &&
      model.family.value === "llama" &&
      model.model_type.value === "language" &&
      workload === "text" &&
      kvBits === 16 &&
      positive(model.context_length.value) &&
      p.context <= model.context_length.value
    ) {
      const one = cacheBytes(
        model,
        ov ? Math.ceil(p.context / 32) * 32 : p.context,
      );
      if (one !== null && Number.isSafeInteger(one * batch)) {
        out.kvGiB = (one * batch) / GiB;
        out.supportLevel = support.level;
        out.reasons.push(
          ov
            ? "Block-aligned logical FP16 footprint only. Actual pool capacity depends on the scheduler."
            : "Shared past/present FP16 tensors only. ONNX file size is not an estimate of resident graph memory.",
        );
      }
    }
    // KVCacheSimple grows in 256-token steps. Show one contiguous F16
    // prefill scenario only. Chunking and rotating caches allocate differently.
    const swift =
      rt.id === "mlx-swift" &&
      variant.format === "MLX" &&
      p.mode === "unified" &&
      p.os === "macos" &&
      p.backendConfirmed;
    if (swift && batch > 1)
      return stop(
        "Unknown",
        "MLX Swift cache scenario covers one contiguous sequence only. Concurrent cache placement is unverified.",
      );
    const tokens = swift ? Math.ceil(p.context / 256) * 256 : p.context;
    const kv = cacheBytes(model, tokens);
    if (
      support.ok &&
      (swift ||
        (["llama-android", "koboldcpp"].includes(rt.id) &&
          variant.format === "GGUF" &&
          p.mode === "cpu")) &&
      model.model_type.value === "language" &&
      workload === "text" &&
      kvBits === 16 &&
      kv !== null &&
      Number.isSafeInteger(kv * batch) &&
      positive(bytes) &&
      positive(model.context_length.value) &&
      p.context <= model.context_length.value
    ) {
      if (swift)
        out.reasons.push(
          "MLX Swift KVCacheSimple scenario only: " +
            tokens +
            " allocated tokens per sequence for a single F16 prefill. Actual cache class, dtype and application memory limits are unknown.",
        );
      out.weightGiB = bytes / GiB;
      out.kvGiB = (kv * batch) / GiB;
      out.supportLevel = support.level;
      out.reasons.push(
        `Published weights: ${out.weightGiB.toFixed(2)} GiB. F16 KV estimate: ${out.kvGiB.toFixed(2)} GiB for ${batch} sequence(s). Runtime workspace and application memory limits remain unknown.`,
      );
    }
    return stop(
      "Unknown",
      `${rt.name} has no validated memory estimator for this workload. ${rt.limitations.join(" ")}`,
    );
  }
  const kv16 = cacheBytes(model, p.context);
  if (kv16 === null)
    return stop(
      "Unknown",
      "No validated workload-specific memory model exists for this architecture or modality.",
    );
  if (model.context_length.value === null)
    return stop("Unknown", "The checkpoint context limit is unknown.");
  if (p.context > model.context_length.value)
    return stop(
      "Incompatible",
      "Requested context exceeds the checkpoint’s documented configuration limit.",
    );
  const weight = variant.weight_size_bytes.value;
  if (!positive(weight))
    return stop("Unknown", "Complete weight-file size is unavailable.");
  if (variant.companion_files.some((f) => f.size_bytes === null))
    return stop(
      "Unknown",
      "Companion-file storage requirements are incomplete.",
    );
  let projector = 0;
  if (workload === "vision") {
    const accepts = model.input_modalities?.value ?? ["text"];
    if (!accepts.includes("image"))
      return stop(
        "Incompatible",
        "This checkpoint documents text input only; image workloads are not supported.",
        "runtime-incompatible",
      );
    if (variant.format === "GGUF") {
      const files = variant.optional_projector_files;
      if (!files.length || files.some((f) => f.size_bytes === null))
        return stop(
          "Unknown",
          "Image input with GGUF needs a published projector (mmproj) file of known size.",
        );
      // One projector precision is loaded; plan for the largest published option.
      projector = Math.max(...files.map((f) => f.size_bytes!));
    }
  }
  const download = downloadBytes(variant, projector);
  if (download === null || !Number.isSafeInteger(kv16 * batch))
    return stop("Unknown", "Invalid file inventory or sequence allocation.");
  const storage = download / GiB + temporary;
  out.storageGiB = storage;
  if (!nonnegative(p.storageGiB))
    return stop(
      "Unknown",
      "Enter available storage to assess the complete configuration.",
    );
  if (storage > p.storageGiB)
    return stop(
      "Incompatible",
      "Available storage is smaller than the published weights, companion files and any temporary reserve.",
    );
  const kvModeled = rt.estimator === "gguf";
  if (!kvModeled && kvBits !== 16)
    out.reasons.push(
      "KV-cache quantization is only modeled for GGUF runtimes; F16 cache assumed.",
    );
  const kvScale = kvModeled ? kvBits / 16 : 1;
  const w = weight / GiB,
    k = (kv16 * batch * kvScale) / GiB,
    proj = projector / GiB,
    overhead =
      rt.estimator === "full-precision"
        ? Math.max(1, w * 0.2)
        : Math.max(0.5, w * 0.1),
    total = w + k + proj + overhead;
  out.weightGiB = w;
  out.kvGiB = k;
  out.runtimeGiB = overhead;
  out.projectorGiB = workload === "vision" ? proj : null;
  out.reasons.push(
    `Planning estimate: ${kvScale === 1 ? "F16" : kvBits === 8 ? "8-bit" : "4-bit"} KV cache × ${batch} sequence${batch > 1 ? "s" : ""}, explicit runtime allowance; inference speed is unmeasured.`,
  );
  if (model.density.value === "moe")
    out.reasons.push(
      "Mixture-of-experts: every expert's weights must be resident; active parameters affect speed, not memory.",
    );
  const ram = p.ramGiB - p.osReserveGiB;
  if (ram <= 0)
    return stop(
      "Incompatible",
      "The operating-system reserve consumes the available system memory.",
    );
  if (!support.ok)
    return stop("Incompatible", support.reason, "runtime-incompatible");
  out.supportLevel = support.level;
  if (support.level !== "native") out.reasons.push(support.reason);
  const constrained = (headroom: number, fit: Fit): Fit =>
    headroom < 0.1 ? "memory-constrained" : fit;

  if (p.mode === "cpu") {
    out.ramGiB = total + p.osReserveGiB;
    out.vramGiB = 0;
    out.headroom = (ram - total) / ram;
    if (total > ram)
      return stop(
        "Incompatible",
        "Estimated weights, KV cache and runtime allocation exceed usable system RAM.",
      );
    out.fit = constrained(out.headroom, "cpu-possible");
    return stop(
      "Workable",
      "CPU-only memory fit; throughput and thermal constraints require testing on your machine.",
    );
  }
  if (!p.backendConfirmed)
    return stop(
      "Unknown",
      "Confirm that your installed runtime lists the selected accelerator backend and devices.",
    );
  if (p.mode === "unified") {
    if (
      !["metal", "mps"].includes(p.backend) ||
      p.os !== "macos" ||
      p.cpuArchitecture !== "arm64"
    )
      return stop(
        "Unknown",
        "Shared-memory accelerator support is not established for this configuration; assess CPU-only instead.",
      );
    const available = Math.min(ram, p.ramGiB * 0.7);
    out.ramGiB = total + p.osReserveGiB;
    out.vramGiB = null;
    out.headroom = (available - total) / available;
    if (total > available)
      return stop(
        "Incompatible",
        "The estimate exceeds the conservative unified-memory budget. RAM and VRAM are not added.",
      );
    out.confidence = p.basic ? "low" : "medium";
    out.fit = constrained(out.headroom, "fits-unified");
    return stop(
      out.headroom >= 0.2 && !p.basic ? "Good" : "Workable",
      "One shared memory pool, with OS and GPU planning reserves. Validate actual allocation in the runtime.",
    );
  }
  if (!p.gpus.length || p.gpus.some((g) => !positive(g.vramGiB)))
    return stop("Unknown", "Enter the separate memory capacity of every GPU.");
  const host = Math.max(1, w * 0.1);
  if (host > ram)
    return stop(
      "Incompatible",
      "Host memory does not cover the conservative staging allocation.",
    );
  out.ramGiB = host + p.osReserveGiB;
  const fraction =
    rt.estimator === "preallocating-server"
      ? (rt.gpu_memory_fraction ?? 0.9)
      : 1;
  const capacities = p.gpus.map((g) =>
    Math.max(0, g.vramGiB * fraction - p.gpuReserveGiB),
  );
  const layers = model.dimensions.value!.num_hidden_layers!;

  if (p.gpus.length > 1) {
    if (!p.multiGpuConfirmed)
      return stop(
        "Unknown",
        "Multi-GPU assessment requires confirmed model splitting in your runtime; VRAM is not automatically pooled.",
      );
    if (rt.multi_gpu === "none")
      return stop(
        "Incompatible",
        `${rt.name} does not document multi-GPU model splitting.`,
        "runtime-incompatible",
      );
    if (rt.multi_gpu === "tensor-parallel") {
      const n = p.gpus.length;
      const heads = model.dimensions.value!.num_attention_heads;
      if (!positive(heads) || heads % n !== 0)
        return stop(
          "Incompatible",
          "Tensor parallelism needs the attention-head count to divide evenly across GPUs.",
          "runtime-incompatible",
        );
      const share = (w + k + proj) / n + overhead;
      const smallest = Math.min(...capacities);
      if (share > smallest)
        return stop(
          "Incompatible",
          "An equal tensor-parallel share does not fit the smallest GPU's pre-allocated budget.",
        );
      out.perDeviceGiB = capacities.map(() => share + p.gpuReserveGiB);
      out.vramGiB = out.perDeviceGiB.reduce((a, b) => a + b, 0);
      out.headroom = (smallest - share) / smallest;
      out.fit = constrained(out.headroom, "fits-gpu");
      return stop(
        "Workable",
        "Equal tensor-parallel shares fit every GPU's budget. Interconnect bandwidth affects speed and is unmeasured.",
      );
    }
    if (!["cuda", "rocm"].includes(p.backend))
      return stop(
        "Unknown",
        "Multi-GPU assessment is only modeled for CUDA or ROCm layer splitting; VRAM is not automatically pooled.",
      );
    const fixed = w * 0.1 + overhead;
    const perLayer = (w * 0.9 + k) / layers;
    let remaining = layers;
    const allocation = capacities.map((capacity, i) => {
      const base = i === 0 ? fixed + proj : overhead;
      const count = Math.min(
        remaining,
        Math.max(0, Math.floor((capacity - base) / perLayer)),
      );
      remaining -= count;
      return base + count * perLayer;
    });
    if (remaining === 0 && allocation.every((n, i) => n <= capacities[i])) {
      out.perDeviceGiB = allocation.map((n) => n + p.gpuReserveGiB);
      out.vramGiB = out.perDeviceGiB.reduce((a, b) => a + b, 0);
      out.headroom = Math.min(
        ...allocation.map((n, i) => (capacities[i] - n) / capacities[i]),
      );
      out.fit = constrained(out.headroom, "fits-gpu");
      return stop(
        "Workable",
        "Estimated whole-layer distribution fits per-device budgets. Nonuniform layers and interconnect overhead require runtime validation.",
      );
    }
    return stop(
      "Unknown",
      "The conservative per-device layer allocation does not fit. Actual tensor placement needs runtime inspection.",
    );
  }
  const available = capacities[0];
  if (total <= available) {
    out.vramGiB = total + p.gpuReserveGiB;
    out.perDeviceGiB = [out.vramGiB];
    out.headroom = (available - total) / available;
    out.confidence = p.basic ? "low" : "medium";
    out.fit = constrained(out.headroom, "fits-gpu");
    return stop(
      out.headroom >= 0.2 && !p.basic ? "Good" : "Workable",
      rt.estimator === "preallocating-server"
        ? `Fits inside ${rt.name}'s pre-allocated ${Math.round(fraction * 100)}% GPU budget. Actual runtime allocation still needs checking.`
        : "Estimated full GPU residency fits the reserved memory budget. Actual runtime allocation still needs checking.",
    );
  }
  if (!rt.cpu_offload)
    return stop(
      "Incompatible",
      `${rt.name} needs the full model resident on the GPU and does not offload to system RAM.`,
    );
  if (p.gpuOffload === "never")
    return stop(
      "Incompatible",
      "Full GPU residency does not fit and CPU offloading is disabled in your preferences.",
    );
  if (total <= ram) {
    out.ramGiB = total + p.osReserveGiB;
    out.vramGiB = null;
    out.offloading = true;
    out.headroom = (ram - total) / ram;
    out.fit = constrained(out.headroom, "fits-offload");
    return stop(
      "Workable",
      "Full CPU allocation fits but full GPU residency does not. Layer offloading may help; transfer overhead and GPU allocation are unmeasured.",
    );
  }
  if (total > ram + available)
    return stop(
      "Incompatible",
      "The estimate exceeds even the combined usable RAM and GPU capacity.",
    );
  const spill = total - available + host;
  if (spill <= ram) {
    out.ramGiB = spill + p.osReserveGiB;
    out.vramGiB = available + p.gpuReserveGiB;
    out.perDeviceGiB = [out.vramGiB];
    out.offloading = true;
    out.headroom = Math.min((ram - spill) / ram, 0.05);
    out.fit = "memory-constrained";
    return stop(
      "Workable",
      "Only a split between GPU and system RAM fits, with little margin. Exact layer placement must be tuned in the runtime.",
    );
  }
  return stop(
    "Unknown",
    "Neither conservative full residency path fits. Partial offloading may work, but its exact placement cannot be established.",
  );
}

export function precisionBits(v: Variant): number | null {
  const raw = v.precision.value?.toUpperCase();
  if (!raw) return null;
  const p = raw.split("/")[0];
  if (["BF16", "F16", "FP16"].includes(p)) return 16;
  if (["F32", "FP32"].includes(p)) return 32;
  const bits = p.match(/^(\d+(?:\.\d+)?)-BIT$/);
  if (bits) return Number(bits[1]);
  const match = p.match(/^(?:I?Q)([2-8])(?:_|$)/);
  return match ? Number(match[1]) : null;
}
export type Recommendation = {
  model: Model;
  variant: Variant;
  assessment: Assessment;
  score: number;
  rankingExplanation: string;
};
export function rank(
  models: Model[],
  variants: Variant[],
  profile: Profile,
  category = "",
  subcategory = "",
  bestOnly = false,
): Recommendation[] {
  const eligible = new Map(
    models
      .filter(
        (m) =>
          !category ||
          m.capabilities.some(
            (c) =>
              c.category === category &&
              (!subcategory || c.subcategory === subcategory),
          ),
      )
      .map((m) => [m.id, m]),
  );
  const formats = new Set(runtimeById(profile.runtime)?.formats ?? []);
  const winners = new Map<string, Recommendation>();
  const compare = (a: Recommendation, b: Recommendation) =>
    b.score - a.score || a.variant.id.localeCompare(b.variant.id);
  const results: Recommendation[] = [];
  for (const variant of variants) {
    const model = eligible.get(variant.checkpoint_id);
    if (!model || !formats.has(variant.format)) continue;
    const assessment = assess(model, variant, profile);
    if (!["Optimal", "Good", "Workable"].includes(assessment.status)) continue;
    const bits = precisionBits(variant);
    if (
      bits === null ||
      (profile.weightBits !== undefined && bits !== profile.weightBits)
    )
      continue;
    const acceleration =
      profile.mode !== "cpu" && !assessment.offloading ? 1 : 0;
    const evidence = model.abliteration.status === "verified" ? 1 : 0;
    const native = assessment.supportLevel === "native" ? 1 : 0;
    const headroom = Math.max(0, assessment.headroom);
    const score =
      profile.preference === "memory"
        ? -(
            assessment.weightGiB! +
            assessment.kvGiB! +
            (assessment.projectorGiB ?? 0) +
            assessment.runtimeGiB!
          )
        : (profile.preference === "quality"
            ? bits * 10 + acceleration * 3 + headroom + evidence
            : profile.preference === "speed"
              ? acceleration * 100 +
                20 / Math.max(0.1, assessment.weightGiB!) +
                headroom * 5 +
                evidence
              : acceleration * 25 +
                (bits >= 4 && bits <= 6 ? 12 : 0) +
                Math.min(bits, 8) +
                headroom * 10 +
                evidence) +
          native * 2;
    const candidate = {
      model,
      variant,
      assessment,
      score,
      rankingExplanation:
        profile.preference === "memory"
          ? "Lowest estimated weights, cache, projector and runtime allowance first. Shared memory is counted once."
          : profile.preference === "quality"
            ? "Precision-first among feasible configurations; no benchmark-based intelligence claim."
            : profile.preference === "speed"
              ? "Accelerator residency and weight traffic proxy; tokens per second are unknown."
              : "Balances conventional 4–6-bit precision, estimated headroom and accelerator residency.",
    };
    if (!bestOnly) results.push(candidate);
    else {
      const prior = winners.get(model.id);
      if (!prior || compare(candidate, prior) < 0)
        winners.set(model.id, candidate);
    }
  }
  return (bestOnly ? [...winners.values()] : results).sort(compare);
}
export function bestPerModel(results: Recommendation[]): Recommendation[] {
  const seen = new Set<string>();
  return results.filter((r) => {
    if (seen.has(r.model.id)) return false;
    seen.add(r.model.id);
    return true;
  });
}
export function compatibleCategories(results: Recommendation[]): string[] {
  return [
    ...new Set(
      results.flatMap((r) => r.model.capabilities.map((c) => c.category)),
    ),
  ].sort();
}
