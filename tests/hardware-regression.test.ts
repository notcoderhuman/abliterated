import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import {
  assess,
  cacheBytes,
  rank,
  runtimeSupport,
  runtimes,
  GiB,
} from "../src/engine/index.ts";
import type { Model, Variant, Profile, Fit } from "../src/engine/index.ts";
import { selectComponent } from "../src/engine/profile.ts";

const load = (path: string) =>
  JSON.parse(readFileSync(new URL(path, import.meta.url), "utf8"));
const models: Model[] = load("../data/models/catalogue.json");
const variants: Variant[] = load("../data/quantizations/variants.json");
const hardware: any[] = load("../data/hardware/components.json");
const hw = (id: string) => {
  const found = hardware.find((h) => h.id === id);
  assert.ok(found, "hardware record " + id);
  return found;
};
const model = (id: string) => models.find((m) => m.id === id)!;
const variant = (id: string) => {
  const found = variants.find((v) => v.id === id);
  assert.ok(found, "variant " + id);
  return found!;
};

const llama8 = model("failspy/Llama-3-8B-Instruct-abliterated");
const llama70 = model("failspy/llama-3-70B-Instruct-abliterated");
const q4 = variant(
  "mradermacher/Llama-3-8B-Instruct-abliterated-GGUF:Llama-3-8B-Instruct-abliterated.Q4_K_M.gguf",
);
const q8 = variant(
  "mradermacher/Llama-3-8B-Instruct-abliterated-GGUF:Llama-3-8B-Instruct-abliterated.Q8_0.gguf",
);
const f16 = variant(
  "mradermacher/Llama-3-8B-Instruct-abliterated-GGUF:Llama-3-8B-Instruct-abliterated.f16.gguf",
);
const bf16 = variant("failspy/Llama-3-8B-Instruct-abliterated:weights");
const q4_70 = variant(
  "mradermacher/llama-3-70B-Instruct-abliterated-GGUF:llama-3-70B-Instruct-abliterated.Q4_K_M.gguf",
);
const bf16_70 = variant("failspy/llama-3-70B-Instruct-abliterated:weights");

const cpu = (ramGiB: number, osReserveGiB = 2): Profile => ({
  os: "linux",
  cpuArchitecture: "x86_64",
  ramGiB,
  storageGiB: 500,
  mode: "cpu",
  backend: "cpu",
  runtime: "llama.cpp",
  gpus: [],
  context: 4096,
  preference: "balanced",
  backendConfirmed: false,
  multiGpuConfirmed: false,
  osReserveGiB,
  gpuReserveGiB: 1,
});
const withComponent = (
  id: string,
  ramGiB: number,
  extra: Partial<Profile> = {},
) =>
  ({
    ...selectComponent(cpu(ramGiB, 4), hw(id)),
    ramGiB,
    backendConfirmed: true,
    ...extra,
  }) as Profile;
const fit = (m: Model, v: Variant, p: Profile): Fit => assess(m, v, p).fit;

test("CPU-only 8 GB: a 4-bit 8B model is memory constrained; 8-bit does not fit", () => {
  const r = assess(llama8, q4, cpu(8));
  assert.equal(r.status, "Workable");
  assert.equal(r.fit, "memory-constrained");
  assert.equal(r.vramGiB, 0);
  const big = assess(llama8, q8, cpu(8));
  assert.equal(big.status, "Incompatible");
  assert.equal(big.fit, "insufficient-hardware");
});

test("CPU-only 16 GB: 8-bit 8B fits on CPU; 70B does not", () => {
  assert.equal(fit(llama8, q8, cpu(16, 3)), "cpu-possible");
  assert.equal(assess(llama70, q4_70, cpu(16, 3)).status, "Incompatible");
});

test("GTX 1650 laptop (4 GB) needs CPU offloading for a 4-bit 8B model", () => {
  const p = withComponent("gtx-1650-laptop", 16);
  assert.equal(p.gpus[0].vramGiB, 4);
  const r = assess(llama8, q4, p);
  assert.equal(r.status, "Workable");
  assert.equal(r.fit, "fits-offload");
  assert.equal(r.offloading, true);
});

test("RTX 3050 laptop 6 GB + 16 GB RAM is not treated as full GPU residency", () => {
  const p = withComponent("rtx-3050-laptop-6", 16);
  assert.equal(hw("rtx-3050-laptop-6").variant, "laptop");
  assert.equal(fit(llama8, q4, p), "fits-offload");
  // 4.58 GiB weights + 0.06 GiB cache + 0.5 GiB allowance = 5.14 GiB > 5 GiB usable.
  assert.equal(fit(llama8, q4, { ...p, context: 512 }), "fits-offload");
  assert.equal(
    fit(llama8, q4, { ...p, context: 512, gpuReserveGiB: 0.25 }),
    "fits-gpu",
  );
});

test("RTX 3060 12 GB desktop fully fits a 4-bit 8B model", () => {
  const r = assess(llama8, q4, withComponent("rtx-3060-12", 32));
  assert.equal(r.status, "Good");
  assert.equal(r.fit, "fits-gpu");
});

test("RTX 4060 8 GB: 4-bit fits on GPU, F16 needs offloading", () => {
  const p = withComponent("rtx-4060", 32);
  assert.equal(fit(llama8, q4, p), "fits-gpu");
  assert.equal(fit(llama8, f16, p), "fits-offload");
  assert.equal(
    assess(llama8, f16, { ...p, gpuOffload: "never" }).status,
    "Incompatible",
  );
});

test("RTX 4090 24 GB: F16 8B fits; 70B 4-bit requires offloading or a tight split", () => {
  assert.equal(fit(llama8, f16, withComponent("rtx-4090", 64)), "fits-gpu");
  assert.equal(
    fit(llama70, q4_70, withComponent("rtx-4090", 64)),
    "fits-offload",
  );
  const tight = assess(llama70, q4_70, withComponent("rtx-4090", 32));
  assert.equal(tight.status, "Workable");
  assert.equal(tight.fit, "memory-constrained");
  assert.equal(
    assess(llama70, q4_70, withComponent("rtx-4090", 16)).status,
    "Incompatible",
  );
});

test("RTX 5090 32 GB still cannot hold 70B 4-bit with its cache and allowance", () => {
  const r = assess(llama70, q4_70, withComponent("rtx-5090", 64));
  assert.equal(hw("rtx-5090").vram_gib.value, 32);
  assert.equal(r.fit, "fits-offload");
});

test("Apple unified memory 8/16/24/32/64 GB is monotonic and never pools RAM with VRAM", () => {
  const ids = ["m1-8", "m2-16", "m2-24", "m4-32", "m2-max-64"];
  const fits = ids.map((id) => {
    const p = { ...withComponent(id, hw(id).ram_gib.value), osReserveGiB: 3 };
    assert.equal(p.mode, "unified");
    assert.equal(p.gpus.length, 0);
    return assess(llama8, q4, p);
  });
  assert.equal(fits[0].status, "Incompatible");
  for (const r of fits.slice(1)) {
    assert.equal(r.fit, "fits-unified");
    assert.equal(r.vramGiB, null);
  }
  const max = withComponent("m4-max-128", 128);
  assert.equal(fit(llama70, q4_70, max), "fits-unified");
});

test("AMD Radeon: CUDA is incompatible, Vulkan and ROCm paths are evaluated", () => {
  const p = withComponent("rx-7900-xtx", 32);
  assert.equal(p.backend, "vulkan");
  assert.equal(fit(llama8, f16, p), "fits-gpu");
  const cuda = assess(llama8, q4, { ...p, backend: "cuda" });
  assert.equal(cuda.status, "Incompatible");
  assert.equal(cuda.fit, "runtime-incompatible");
  assert.equal(fit(llama8, q4, { ...p, backend: "rocm" }), "fits-gpu");
  assert.equal(
    assess(llama8, q4, { ...p, backend: "rocm", os: "macos" }).fit,
    "runtime-incompatible",
  );
});

test("Intel Arc: SYCL is documented for llama.cpp but not for Ollama", () => {
  const p = withComponent("arc-b580", 32, { backend: "sycl" });
  assert.equal(fit(llama8, q4, p), "fits-gpu");
  assert.equal(
    assess(llama8, q4, { ...p, runtime: "ollama" }).fit,
    "runtime-incompatible",
  );
});

test("multi-GPU: layer split is conservative and VRAM is never pooled without confirmation", () => {
  const pair = (id: string) => {
    const one = withComponent(id, 128);
    return { ...one, gpus: [one.gpus[0], { ...one.gpus[0] }] } as Profile;
  };
  assert.equal(assess(llama70, q4_70, pair("rtx-3090")).status, "Unknown");
  const confirmed = { ...pair("rtx-3090"), multiGpuConfirmed: true };
  assert.equal(assess(llama70, q4_70, confirmed).status, "Unknown");
  const ada = { ...pair("rtx-6000-ada"), multiGpuConfirmed: true };
  const r = assess(llama70, q4_70, ada);
  assert.equal(r.status, "Workable");
  // The first device holds the fixed buffers, leaving under 10% headroom.
  assert.equal(r.fit, "memory-constrained");
  assert.equal(r.perDeviceGiB.length, 2);
  assert.ok(r.perDeviceGiB.every((n) => n <= 48));
});

test("cloud instance exposes separate accelerator pools and tensor-parallel constraints", () => {
  const p5 = withComponent("aws-p5-48xlarge", 2048, {
    runtime: "vllm",
    multiGpuConfirmed: true,
  });
  assert.equal(p5.gpus.length, 8);
  assert.ok(p5.gpus.every((g) => g.vramGiB === 80));
  assert.equal(fit(llama70, bf16_70, p5), "fits-gpu");
  const two = { ...p5, gpus: p5.gpus.slice(0, 2) };
  assert.equal(assess(llama70, bf16_70, two).status, "Incompatible");
  const three = { ...p5, gpus: p5.gpus.slice(0, 3) };
  assert.equal(assess(llama70, bf16_70, three).fit, "runtime-incompatible");
});

test("vLLM pre-allocates GPU memory, never offloads, and rejects GGUF", () => {
  const p = withComponent("rtx-4090", 64, { runtime: "vllm" });
  assert.equal(fit(llama8, bf16, p), "fits-gpu");
  assert.equal(
    assess(llama8, bf16, withComponent("rtx-4060", 64, { runtime: "vllm" }))
      .status,
    "Incompatible",
  );
  assert.equal(assess(llama8, q4, p).fit, "runtime-incompatible");
  assert.equal(assess(llama8, bf16, { ...p, os: "macos" }).status, "Unknown");
});

test("Transformers estimates full-precision CPU execution with a larger runtime allowance", () => {
  const r = assess(llama8, bf16, { ...cpu(32, 4), runtime: "transformers" });
  assert.equal(r.fit, "cpu-possible");
  assert.ok(r.runtimeGiB! >= 1);
});

test("MLX runs only on Apple silicon unified memory", () => {
  const mlx = variants.find(
    (v) =>
      v.format === "MLX" &&
      v.precision.value === "8-bit" &&
      v.checkpoint_id === "mlabonne/Meta-Llama-3.1-8B-Instruct-abliterated",
  )!;
  const m = model(mlx.checkpoint_id);
  const mac = withComponent("m2-16", 16, { runtime: "mlx", osReserveGiB: 3 });
  assert.equal(fit(m, mlx, mac), "fits-unified");
  const partial = {
    ...mac,
    runtime: "mlx-swift",
    context: 4097,
    backendConfirmed: true,
  };
  const concurrent = assess(m, mlx, { ...partial, batch: 2 });
  assert.equal(concurrent.status, "Unknown");
  assert.equal(concurrent.kvGiB, null);
  assert.ok(concurrent.storageGiB);
  const swift = assess(m, mlx, partial);
  assert.equal(swift.status, "Unknown");
  assert.equal(swift.ramGiB, null);
  assert.ok(swift.kvGiB && swift.reasons.some((s) => s.includes("4352")));
  assert.equal(
    assess(m, mlx, { ...partial, context: 4352 }).kvGiB,
    swift.kvGiB,
  );
  assert.equal(
    assess(m, mlx, { ...partial, backendConfirmed: false }).kvGiB,
    null,
  );
  assert.equal(
    assess(m, mlx, { ...cpu(64), runtime: "mlx" }).status,
    "Unknown",
  );
  assert.equal(assess(m, mlx, cpu(64)).fit, "runtime-incompatible");
});

test("unknown or custom hardware returns explicit Unknown instead of a guess", () => {
  assert.equal(
    assess(llama8, q4, { ...cpu(16), cpuArchitecture: "other" }).status,
    "Unknown",
  );
  const ios = assess(llama8, q4, { ...cpu(16), os: "ios" });
  assert.equal(ios.status, "Unknown");
  assert.equal(ios.fit, "insufficient-evidence");
  assert.equal(
    assess(llama8, q4, { ...cpu(16), runtime: "custom" }).fit,
    "insufficient-evidence",
  );
});

test("invalid inputs and missing metadata never produce compatibility", () => {
  for (const change of [
    { batch: 0 },
    { batch: 1.5 },
    { kvCacheBits: 5 as 8 },
    { context: -1 },
  ])
    assert.equal(
      assess(llama8, q4, { ...cpu(64), ...change }).status,
      "Unknown",
    );
  const noContext = {
    ...llama8,
    context_length: { ...llama8.context_length, value: null },
  };
  assert.equal(assess(noContext, q4, cpu(64)).status, "Unknown");
  const noSize = {
    ...q4,
    weight_size_bytes: { ...q4.weight_size_bytes, value: null },
  };
  assert.equal(assess(llama8, noSize, cpu(64)).status, "Unknown");
  const incomplete = {
    ...q4,
    companion_files: [{ path: "x.json", size_bytes: null, url: "" }],
  };
  assert.equal(assess(llama8, incomplete, cpu(64)).status, "Unknown");
});

test("non-text model types never use the text-generation formula", () => {
  for (const type of [
    "image-generation",
    "video-generation",
    "speech",
    "embedding",
  ]) {
    const m = { ...llama8, model_type: { ...llama8.model_type, value: type } };
    const r = assess(m, q4, cpu(64));
    assert.equal(r.status, "Unknown");
    assert.equal(r.kvGiB, null);
  }
});

test("vision workloads add a projector or stop when its size is unknown", () => {
  assert.equal(
    assess(llama8, q4, { ...cpu(64), workload: "vision" }).fit,
    "runtime-incompatible",
  );
  // Vision-language checkpoints whose language decoder has a validated estimator.
  const vision = models.filter(
    (m) =>
      m.model_type.value === "vision-language" && cacheBytes(m, 4096) !== null,
  );
  const withProjector = variants.find(
    (v) =>
      v.format === "GGUF" &&
      v.optional_projector_files.length > 0 &&
      v.optional_projector_files.every((f) => f.size_bytes !== null) &&
      vision.some((m) => m.id === v.checkpoint_id),
  );
  if (withProjector) {
    const m = model(withProjector.checkpoint_id);
    const r = assess(m, withProjector, { ...cpu(64), workload: "vision" });
    assert.ok(r.projectorGiB! > 0, r.reasons.join(" "));
  }
  const withoutProjector = variants.find(
    (v) =>
      v.format === "GGUF" &&
      v.optional_projector_files.length === 0 &&
      vision.some((m) => m.id === v.checkpoint_id),
  );
  if (withoutProjector)
    assert.equal(
      assess(model(withoutProjector.checkpoint_id), withoutProjector, {
        ...cpu(64),
        workload: "vision",
      }).status,
      "Unknown",
    );
});

test("batch size and KV precision change the cache estimate proportionally", () => {
  const one = assess(llama8, q4, cpu(64));
  const four = assess(llama8, q4, { ...cpu(64), batch: 4 });
  const q8cache = assess(llama8, q4, { ...cpu(64), kvCacheBits: 8 });
  assert.equal(four.kvGiB, one.kvGiB! * 4);
  assert.equal(q8cache.kvGiB, one.kvGiB! / 2);
  assert.equal(one.kvGiB, 0.5);
});

test("weights fitting nominal VRAM alone is never reported as full GPU residency", () => {
  const vramGiB = q4.weight_size_bytes.value! / GiB + 1 + 0.05;
  const p = {
    ...withComponent("rtx-3060-12", 32),
    gpus: [{ manufacturer: "NVIDIA", vramGiB }],
  };
  const r = assess(llama8, q4, p);
  assert.notEqual(r.fit, "fits-gpu");
  assert.notEqual(r.status, "Good");
});

test("rank only returns variants whose format the selected runtime can load", () => {
  const p = withComponent("rtx-4090", 64, { runtime: "vllm" });
  const results = rank(models, variants, p);
  assert.ok(results.length > 0);
  assert.ok(
    results.every((r) =>
      ["Safetensors", "AWQ", "GPTQ"].includes(r.variant.format),
    ),
  );
  assert.ok(results.every((r) => r.assessment.tokensPerSecond === null));
});

test("every documented runtime cites a source and support levels are explicit", () => {
  for (const rt of runtimes) {
    assert.match(rt.source, /^https:\/\//);
    assert.ok(rt.formats.length > 0);
    for (const b of rt.backends)
      assert.ok(["native", "experimental", "community"].includes(b.level));
  }
  assert.equal(
    runtimeSupport("llama.cpp", "GGUF", {
      ...cpu(8),
      mode: "dedicated",
      backend: "cuda",
      gpus: [{ manufacturer: "AMD", vramGiB: 8 }],
    }).ok,
    false,
  );
});

test("integrated and mobile profiles do not allocate dedicated memory", () => {
  for (const id of [
    "core-i3-1215u",
    "core-i5-1135g7",
    "core-ultra-5-125h",
    "snapdragon-8-gen-2",
    "snapdragon-7-gen-3",
  ]) {
    const component = hw(id);
    assert.equal(component.ram_gib.value, null);
    assert.equal(component.vram_gib.value, null);
    assert.equal(
      component.architecture.value,
      id.startsWith("core") ? "x86_64" : "arm64",
    );
  }
});

test("M5 Pro and Max use one installed pool and Snapdragon capacity stays user supplied", () => {
  for (const [chip, sizes] of [
    ["pro", [24, 48, 64]],
    ["max", [48, 64, 128]],
  ] as const) {
    for (const size of sizes) {
      const entry = hw("m5-" + chip + "-" + size);
      assert.equal(entry.ram_gib.value, size);
      assert.equal(entry.vram_gib.value, null);
      assert.equal(withComponent(entry.id, size).mode, "unified");
    }
  }
  assert.equal(hw("snapdragon-8-gen-3").ram_gib.value, null);
});
test("Versioned allocation scenarios never imply full compatibility", () => {
  const scenarios = load("../data/hardware/allocation-fixtures.json");
  assert.deepEqual(
    scenarios.map((s: any) => s.runtime).sort(),
    runtimes
      .filter((rt) => !rt.estimator)
      .map((rt) => rt.id)
      .sort(),
  );
  for (const scenario of scenarios) {
    const {
      runtime,
      version,
      context,
      batch,
      format,
      backend,
      os,
      dimensions,
      architecture,
      expectedKvBytes,
    } = scenario;
    assert.ok(
      scenario.source.includes("/blob/") && scenario.source.includes(version),
    );
    const m = {
      ...llama8,
      family: { ...llama8.family, value: architecture },
      dimensions: { ...llama8.dimensions, value: dimensions },
    };
    const v = { ...q4, format };
    const p: Profile = {
      ...cpu(32),
      runtime,
      allocationVersion: version,
      context: context ?? 4096,
      batch,
      backend,
      os,
      backendConfirmed: true,
      cpuArchitecture: os === "android" || os === "macos" ? "arm64" : "x86_64",
      mode:
        backend === "metal"
          ? "unified"
          : backend === "cuda"
            ? "dedicated"
            : "cpu",
      gpus: backend === "cuda" ? [{ manufacturer: "NVIDIA", vramGiB: 16 }] : [],
    };
    const a = assess(m, v, p);
    assert.equal(a.status, "Unknown", runtime);
    assert.equal(
      a.kvGiB === null ? null : a.kvGiB * GiB,
      expectedKvBytes,
      runtime,
    );
    assert.equal(a.tokensPerSecond, null);
    assert.equal(a.runtimeGiB, null);
    assert.equal(
      assess(m, v, { ...p, allocationVersion: "unknown" }).kvGiB,
      null,
    );
    if (runtime === "openvino") {
      assert.equal(assess(m, v, { ...p, context: 4096 }).kvGiB, 0.5);
      assert.equal(
        assess(m, v, { ...p, allocationVersion: undefined }).kvGiB,
        null,
      );
      assert.equal(
        assess(m, v, {
          ...p,
          backend: "npu",
          mode: "dedicated",
          gpus: [{ manufacturer: "Intel", vramGiB: 8 }],
        }).kvGiB,
        null,
      );
    }
    if (runtime === "onnxruntime-genai") {
      for (const patch of [
        { allocationVersion: undefined },
        { kvCacheBits: 8 as const },
        { workload: "vision" as const },
        { context: 9999999 },
      ]) {
        assert.equal(assess(m, v, { ...p, ...patch }).kvGiB, null);
      }
      assert.equal(assess(m, v, { ...p, batch: 1 }).kvGiB, 0.5);
      assert.equal(a.weightGiB, null);
    }
    if (runtime === "llama-android")
      assert.equal(assess(m, v, { ...p, context: 4096 }).kvGiB, null);
  }
});

test("Memory preference and weight precision only rank feasible configurations", () => {
  const p = { ...cpu(32), preference: "memory" as const };
  const choices = [q8, q4, f16];
  assert.deepEqual(
    rank([llama8], choices, p).map((r) => r.variant.id),
    [q4.id, q8.id, f16.id],
  );
  assert.deepEqual(
    rank([llama8], choices, { ...p, weightBits: 8 }).map((r) => r.variant.id),
    [q8.id],
  );
  assert.equal(rank([llama8], choices, { ...p, storageGiB: 1 }).length, 0);
  assert.equal(rank([llama8], choices, { ...p, weightBits: 3 }).length, 0);
});

test("Laptop profiles, LOQ and mixed pools require explicit accelerator support", () => {
  for (const [id, size] of Object.entries({
    "rx-7900m": 16,
    "rx-7600m": 8,
    "rx-7600m-xt": 8,
    "rx-7600s": 8,
    "rx-7700s": 8,
    "rtx-2070-max-q": 8,
    "rtx-2080-max-q": 8,
    "arc-a770m": 16,
    "rtx-3050-laptop-6": 6,
  })) {
    const p = selectComponent({ ...cpu(16), cpuId: "core-i5-12450hx" }, hw(id));
    assert.equal(p.gpus[0].vramGiB, size);
    assert.equal(assess(llama8, q4, p).status, "Unknown");
    assert.equal(
      assess(llama8, q4, {
        ...p,
        backendConfirmed: true,
        multiGpuConfirmed: true,
        gpus: [
          ...p.gpus,
          { manufacturer: "AMD", sharedMemory: true, vramGiB: 16 },
        ],
      }).status,
      "Unknown",
    );
  }
  const integrated = selectComponent(cpu(16), hw("ryzen-7-8840u"));
  assert.equal(integrated.mode, "cpu");
  assert.equal(assess(llama8, q4, integrated).vramGiB, 0);
  const arm = selectComponent(cpu(12), hw("snapdragon-8-gen-3"));
  assert.equal(arm.cpuArchitecture, "arm64");
  assert.equal(
    runtimeSupport("llama.cpp", "GGUF", { ...arm, os: "windows" }).ok,
    true,
  );
  assert.equal(
    runtimeSupport("llama.cpp", "GGUF", {
      ...arm,
      os: "android",
      mode: "dedicated",
      backend: "vulkan",
      gpus: [{ manufacturer: "Qualcomm", vramGiB: 0, sharedMemory: true }],
    }).ok,
    true,
  );
  assert.equal(
    runtimeSupport("openvino", "OpenVINO", {
      ...arm,
      os: "windows",
      mode: "dedicated",
      backend: "npu",
    }).ok,
    false,
  );
});

test("Switching from Apple Silicon to a laptop CPU clears unified Metal mode", () => {
  const mac = withComponent("m5-pro-24", 24);
  const cpuProfile = selectComponent(mac, hw("core-i5-12450hx"));
  assert.equal(cpuProfile.mode, "cpu");
  assert.equal(cpuProfile.backend, "cpu");
  assert.equal(cpuProfile.backendConfirmed, false);
});
