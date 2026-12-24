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
  mode: "cpu" | "dedicated" | "unified";
  backend: string;
  runtime: string;
  gpus: { id?: string; vramGiB: number; manufacturer: string }[];
  context: number;
  preference: "quality" | "balanced" | "speed";
  backendConfirmed: boolean;
  multiGpuConfirmed: boolean;
  osReserveGiB: number;
  gpuReserveGiB: number;
  basic?: boolean;
};
export type Status =
  "Optimal" | "Good" | "Workable" | "Incompatible" | "Unknown";
export type Assessment = {
  status: Status;
  reasons: string[];
  confidence: "low" | "medium";
  weightGiB: number | null;
  kvGiB: number | null;
  runtimeGiB: number | null;
  ramGiB: number | null;
  vramGiB: number | null;
  storageGiB: number | null;
  context: number;
  offloading: boolean;
  perDeviceGiB: number[];
  headroom: number;
  tokensPerSecond: null;
  estimated: true;
};
export const GiB = 1024 ** 3;
const families = new Set([
  "llama",
  "qwen2",
  "qwen3",
  "qwen3_moe",
  "mistral",
  "phi3",
]);
const positive = (n: unknown): n is number =>
  typeof n === "number" && Number.isFinite(n) && n > 0;
const nonnegative = (n: unknown): n is number =>
  typeof n === "number" && Number.isFinite(n) && n >= 0;

export function cacheBytes(model: Model, context: number): number | null {
  if (
    model.model_type.value !== "language" ||
    !families.has(model.family.value ?? "") ||
    !Number.isInteger(context) ||
    context <= 0
  )
    return null;
  const d = model.dimensions.value;
  if (!d || !positive(d.num_hidden_layers) || !positive(d.num_key_value_heads))
    return null;
  const head =
    d.head_dim ??
    (positive(d.hidden_size) && positive(d.num_attention_heads)
      ? d.hidden_size / d.num_attention_heads
      : null);
  if (!positive(head) || !Number.isInteger(head)) return null;
  return 2 * d.num_hidden_layers * context * d.num_key_value_heads * head * 2;
}

export function assess(model: Model, variant: Variant, p: Profile): Assessment {
  const out: Assessment = {
    status: "Unknown",
    reasons: [],
    confidence: "low",
    weightGiB: null,
    kvGiB: null,
    runtimeGiB: null,
    ramGiB: null,
    vramGiB: null,
    storageGiB: null,
    context: p.context,
    offloading: false,
    perDeviceGiB: [],
    headroom: 0,
    tokensPerSecond: null,
    estimated: true,
  };
  const stop = (status: Status, reason: string) => ({
    ...out,
    status,
    reasons: [...out.reasons, reason],
  });
  if (
    !positive(p.ramGiB) ||
    !Number.isInteger(p.context) ||
    p.context <= 0 ||
    !nonnegative(p.osReserveGiB) ||
    !nonnegative(p.gpuReserveGiB)
  )
    return stop(
      "Unknown",
      "Enter valid installed memory, context length and memory reserves.",
    );
  if (
    variant.checkpoint_id !== model.id ||
    !["verified", "publisher-claimed"].includes(model.abliteration.status)
  )
    return stop(
      "Unknown",
      "The configuration does not have an accepted checkpoint relationship.",
    );
  if (p.runtime !== "llama.cpp" || variant.format !== "GGUF")
    return stop(
      "Unknown",
      "This runtime or format does not yet have a validated estimator.",
    );
  const kv = cacheBytes(model, p.context);
  if (kv === null)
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
  const storage =
    (weight +
      variant.companion_files.reduce((n, f) => n + (f.size_bytes ?? 0), 0)) /
    GiB;
  out.storageGiB = storage;
  if (!nonnegative(p.storageGiB))
    return stop(
      "Unknown",
      "Enter available storage to assess the complete configuration.",
    );
  if (storage > p.storageGiB)
    return stop(
      "Incompatible",
      "Available storage is smaller than the published weights and companion files.",
    );
  const w = weight / GiB,
    k = kv / GiB,
    overhead = Math.max(0.5, w * 0.1),
    total = w + k + overhead;
  out.weightGiB = w;
  out.kvGiB = k;
  out.runtimeGiB = overhead;
  out.reasons.push(
    "Planning estimate: F16 KV cache, one sequence, explicit runtime allowance; inference speed is unmeasured.",
  );
  const ram = p.ramGiB - p.osReserveGiB;
  if (ram <= 0)
    return stop(
      "Incompatible",
      "The operating-system reserve consumes the available system memory.",
    );
  if (!["x86_64", "arm64"].includes(p.cpuArchitecture))
    return stop(
      "Unknown",
      "CPU architecture or required runtime build is unknown.",
    );
  if (!["linux", "windows", "macos", "android"].includes(p.os))
    return stop(
      "Unknown",
      "This operating system has no validated runtime path in the estimator.",
    );
  if (p.mode === "cpu") {
    out.ramGiB = total + p.osReserveGiB;
    out.vramGiB = 0;
    out.headroom = (ram - total) / ram;
    if (total > ram)
      return stop(
        "Incompatible",
        "Estimated weights, KV cache and runtime allocation exceed usable system RAM.",
      );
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
      p.backend !== "metal" ||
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
    return stop(
      out.headroom >= 0.2 && !p.basic ? "Good" : "Workable",
      "One shared memory pool, with OS and Metal planning reserves. Validate actual allocation in the runtime.",
    );
  }
  if (!["cuda", "vulkan"].includes(p.backend))
    return stop(
      "Incompatible",
      "The selected backend is incompatible with this dedicated-GPU execution path.",
    );
  if (!["linux", "windows"].includes(p.os))
    return stop(
      "Incompatible",
      "This dedicated-GPU backend/OS combination is not supported by this execution path.",
    );
  if (!p.gpus.length || p.gpus.some((g) => !positive(g.vramGiB)))
    return stop("Unknown", "Enter the separate memory capacity of every GPU.");
  if (p.backend === "cuda" && p.gpus.some((g) => g.manufacturer !== "NVIDIA"))
    return stop(
      "Incompatible",
      "CUDA requires NVIDIA devices; select a supported backend for your hardware.",
    );
  const host = Math.max(1, w * 0.1);
  if (host > ram)
    return stop(
      "Incompatible",
      "Host memory does not cover the conservative staging allocation.",
    );
  out.ramGiB = host + p.osReserveGiB;
  const capacities = p.gpus.map((g) =>
    Math.max(0, g.vramGiB - p.gpuReserveGiB),
  );
  if (p.gpus.length > 1) {
    if (p.backend !== "cuda" || !p.multiGpuConfirmed)
      return stop(
        "Unknown",
        "Multi-GPU assessment requires confirmed CUDA layer splitting; VRAM is not automatically pooled.",
      );
    const layers = model.dimensions.value!.num_hidden_layers!;
    const fixed = w * 0.1 + overhead;
    const perLayer = (w * 0.9 + k) / layers;
    let remaining = layers;
    const allocation = capacities.map((capacity, i) => {
      const base = i === 0 ? fixed : overhead;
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
    return stop(
      out.headroom >= 0.2 && !p.basic ? "Good" : "Workable",
      "Estimated full GPU residency fits the reserved memory budget. Actual runtime allocation still needs checking.",
    );
  }
  if (total <= ram) {
    out.ramGiB = total + p.osReserveGiB;
    out.vramGiB = null;
    out.offloading = true;
    out.headroom = (ram - total) / ram;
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
  return stop(
    "Unknown",
    "Neither conservative full residency path fits. Partial offloading may work, but its exact placement cannot be established.",
  );
}

export function precisionBits(v: Variant): number | null {
  const p = v.precision.value?.toUpperCase();
  if (!p) return null;
  if (["BF16", "F16", "FP16"].includes(p)) return 16;
  if (["F32", "FP32"].includes(p)) return 32;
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
  const results: Recommendation[] = [];
  for (const variant of variants) {
    const model = eligible.get(variant.checkpoint_id);
    if (!model) continue;
    const assessment = assess(model, variant, profile);
    if (!["Optimal", "Good", "Workable"].includes(assessment.status)) continue;
    const bits = precisionBits(variant);
    if (bits === null) continue;
    const acceleration =
      profile.mode !== "cpu" && !assessment.offloading ? 1 : 0;
    const evidence = model.abliteration.status === "verified" ? 1 : 0;
    const headroom = Math.max(0, assessment.headroom);
    const score =
      profile.preference === "quality"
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
            evidence;
    results.push({
      model,
      variant,
      assessment,
      score,
      rankingExplanation:
        profile.preference === "quality"
          ? "Precision-first among feasible configurations; no benchmark-based intelligence claim."
          : profile.preference === "speed"
            ? "Accelerator residency and weight traffic proxy; tokens per second are unknown."
            : "Balances conventional 4–6-bit precision, estimated headroom and accelerator residency.",
    });
  }
  return results.sort(
    (a, b) => b.score - a.score || a.variant.id.localeCompare(b.variant.id),
  );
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
