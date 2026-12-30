import test from "node:test";
import assert from "node:assert/strict";
import { selectComponent, updateProfile } from "../src/engine/profile.ts";
import { readFileSync } from "node:fs";
import {
  assess,
  cacheBytes,
  rank,
  bestPerModel,
  compatibleCategories,
  GiB,
} from "../src/engine/index.ts";
import type { Model, Variant, Profile } from "../src/engine/index.ts";
const models: Model[] = JSON.parse(
  readFileSync(
    new URL("../data/models/catalogue.json", import.meta.url),
    "utf8",
  ),
);
const variants: Variant[] = JSON.parse(
  readFileSync(
    new URL("../data/quantizations/variants.json", import.meta.url),
    "utf8",
  ),
);
const model = models.find(
  (m) => m.id === "failspy/Llama-3-8B-Instruct-abliterated",
)!;
const variant = variants.find(
  (v) => v.checkpoint_id === model.id && v.precision.value === "Q4_K_M",
)!;
const base: Profile = {
  os: "linux",
  cpuArchitecture: "x86_64",
  ramGiB: 32,
  storageGiB: 100,
  mode: "dedicated",
  backend: "cuda",
  runtime: "llama.cpp",
  gpus: [{ manufacturer: "NVIDIA", vramGiB: 24 }],
  context: 4096,
  preference: "balanced",
  backendConfirmed: true,
  multiGpuConfirmed: false,
  osReserveGiB: 4,
  gpuReserveGiB: 1,
};
test("GQA F16 KV formula has known 512 MiB result", () =>
  assert.equal(cacheBytes(model, 4096), 512 * 1024 ** 2));
test("invalid GQA geometry and unsafe cache sizes stay unknown", () => {
  const malformed = structuredClone(model);
  malformed.dimensions.value!.num_key_value_heads = 3;
  assert.equal(cacheBytes(malformed, 4096), null);
  assert.equal(cacheBytes(model, Number.MAX_SAFE_INTEGER), null);
});
test("KoboldCpp leaves memory fit unknown without overhead evidence", () => {
  const fit = assess(model, variant, {
    ...base,
    runtime: "koboldcpp",
    mode: "cpu",
    backend: "cpu",
  });
  assert.equal(fit.status, "Unknown");
  assert.match(fit.reasons.join(" "), /estimator/);
});
test("explicit Qwen3 head dimension overrides hidden/head division", () => {
  const m = models.find((m) => m.family.value === "qwen3")!;
  const d = m.dimensions.value!;
  assert.equal(
    cacheBytes(m, 1000),
    2 * d.num_hidden_layers! * 1000 * d.num_key_value_heads! * d.head_dim! * 2,
  );
});
test("GPU headroom gives Good, never an unmeasured Optimal", () =>
  assert.equal(assess(model, variant, base).status, "Good"));
test("CPU-only fit gives Workable with no VRAM", () => {
  const r = assess(model, variant, { ...base, mode: "cpu" });
  assert.equal(r.status, "Workable");
  assert.equal(r.vramGiB, 0);
});
test("low-memory CPU fails", () =>
  assert.equal(
    assess(model, variant, { ...base, mode: "cpu", ramGiB: 2, osReserveGiB: 1 })
      .status,
    "Incompatible",
  ));
test("unknown architecture and multimodal do not use language formula", () => {
  for (const change of [
    { family: { ...model.family, value: "unknown" } },
    { model_type: { ...model.model_type, value: "vision-language" } },
  ])
    assert.equal(
      assess({ ...model, ...change }, variant, base).status,
      "Unknown",
    );
});
test("context and storage limits are enforced", () => {
  assert.equal(
    assess(model, variant, { ...base, context: 100000 }).status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, storageGiB: 0 }).status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, storageGiB: null }).status,
    "Unknown",
  );
});
test("malformed hardware cannot yield compatibility", () => {
  for (const ramGiB of [NaN, Infinity, -1, 0])
    assert.equal(assess(model, variant, { ...base, ramGiB }).status, "Unknown");
});
test("unsupported formats and runtimes remain unknown", () => {
  assert.equal(
    assess(model, { ...variant, format: "MLX" }, base).status,
    "Unknown",
  );
  assert.equal(
    assess(model, variant, { ...base, runtime: "other" }).status,
    "Unknown",
  );
});
test("NVIDIA and OS backend compatibility is checked", () => {
  assert.equal(
    assess(model, variant, {
      ...base,
      gpus: [{ manufacturer: "AMD", vramGiB: 24 }],
    }).status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, os: "macos" }).status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, backendConfirmed: false }).status,
    "Unknown",
  );
});
test("unified pool is never doubled", () => {
  const p = {
    ...base,
    mode: "unified" as const,
    os: "macos",
    cpuArchitecture: "arm64",
    backend: "metal",
    ramGiB: 8,
    osReserveGiB: 4,
  };
  assert.equal(assess(model, variant, p).status, "Incompatible");
  assert.equal(assess(model, variant, { ...p, ramGiB: 32 }).status, "Good");
});
test("offloading is conservative and explicit", () => {
  const r = assess(model, variant, {
    ...base,
    gpus: [{ manufacturer: "NVIDIA", vramGiB: 4 }],
  });
  assert.equal(r.status, "Workable");
  assert.equal(r.offloading, true);
  assert.equal(r.vramGiB, null);
});
test("multi-GPU does not pool without confirmed layer splitting", () => {
  const p = {
    ...base,
    gpus: [
      { manufacturer: "NVIDIA", vramGiB: 6 },
      { manufacturer: "NVIDIA", vramGiB: 6 },
    ],
  };
  assert.equal(assess(model, variant, p).status, "Unknown");
  const r = assess(model, variant, { ...p, multiGpuConfirmed: true });
  assert.equal(r.status, "Workable");
  assert.ok(r.perDeviceGiB.every((n) => n <= 6));
  assert.equal(
    assess(model, variant, {
      ...p,
      multiGpuConfirmed: true,
      gpus: [
        { manufacturer: "NVIDIA", vramGiB: 2 },
        { manufacturer: "NVIDIA", vramGiB: 2 },
      ],
    }).status,
    "Unknown",
  );
});
test("MoE keeps total file weights resident", () => {
  // A MoE checkpoint with a validated cache estimator and a sized GGUF variant.
  const v = variants.find((v) => {
    const owner = models.find((m) => m.id === v.checkpoint_id);
    return (
      v.format === "GGUF" &&
      v.weight_size_bytes.value !== null &&
      owner?.density.value === "moe" &&
      cacheBytes(owner, 4096) !== null
    );
  })!;
  const m = models.find((m) => m.id === v.checkpoint_id)!;
  const r = assess(m, v, {
    ...base,
    ramGiB: 256,
    storageGiB: 1000,
    mode: "cpu",
  });
  assert.equal(r.weightGiB, v.weight_size_bytes.value! / GiB);
});
test("exact boundary includes runtime and OS allowances", () => {
  const r = assess(model, variant, { ...base, mode: "cpu" });
  const minimum = r.ramGiB!;
  assert.equal(
    assess(model, variant, { ...base, mode: "cpu", ramGiB: minimum - 0.001 })
      .status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, mode: "cpu", ramGiB: minimum + 0.001 })
      .status,
    "Workable",
  );
});
test("rank only actual compatible variants, group checkpoints and filter categories", () => {
  const all = rank(models, variants, base);
  assert.ok(all.length);
  assert.ok(all.every((r) => variants.some((v) => v.id === r.variant.id)));
  const best = bestPerModel(all);
  assert.equal(new Set(best.map((r) => r.model.id)).size, best.length);
  assert.ok(!compatibleCategories(all).includes("audio-ai"));
  assert.ok(
    rank(models, variants, base, "coding").every((r) =>
      r.model.capabilities.some((c) => c.category === "coding"),
    ),
  );
});
test("preferences select different real precision tradeoffs", () => {
  const group = variants.filter((v) => v.checkpoint_id === model.id);
  const quality = rank([model], group, {
    ...base,
    preference: "quality",
    gpus: [{ manufacturer: "NVIDIA", vramGiB: 80 }],
  })[0];
  const speed = rank([model], group, {
    ...base,
    preference: "speed",
    gpus: [{ manufacturer: "NVIDIA", vramGiB: 80 }],
  })[0];
  assert.notEqual(quality.variant.id, speed.variant.id);
  assert.equal(quality.assessment.tokensPerSecond, null);
});

test("device and runtime edits invalidate previous backend confirmations", () => {
  const confirmed = { ...base, multiGpuConfirmed: true };
  for (const [key, value] of [
    ["os", "windows"],
    ["cpuArchitecture", "arm64"],
    ["runtime", "other"],
    ["mode", "cpu"],
    ["backend", "vulkan"],
    ["gpus", [{ manufacturer: "AMD", vramGiB: 24 }]],
  ] as [keyof Profile, Profile[keyof Profile]][]) {
    const next = updateProfile(confirmed, key, value);
    assert.equal(next.backendConfirmed, false, key);
    assert.equal(next.multiGpuConfirmed, false, key);
  }
  assert.equal(
    updateProfile(confirmed, "context", 2048).backendConfirmed,
    true,
  );
});

test("selecting a CPU preserves the GPU setup and exact component identities", () => {
  const hardware = JSON.parse(
    readFileSync(
      new URL("../data/hardware/components.json", import.meta.url),
      "utf8",
    ),
  );
  const gpu = selectComponent(
    base,
    hardware.find((h: { id: string }) => h.id === "rtx-4090-laptop"),
  );
  const cpu = selectComponent(
    gpu,
    hardware.find((h: { id: string }) => h.id === "core-i7-13700h"),
  );
  assert.equal(cpu.mode, "dedicated");
  assert.equal(cpu.cpuId, "core-i7-13700h");
  assert.equal(cpu.gpus[0].id, "rtx-4090-laptop");
  assert.equal(cpu.gpus[0].vramGiB, 16);
  assert.equal(cpu.backendConfirmed, false);
  const edited = updateProfile(cpu, "gpus", [{ ...cpu.gpus[0], vramGiB: 8 }]);
  assert.equal(edited.gpus[0].id, undefined);
  const apple = selectComponent(
    base,
    hardware.find((h: { id: string }) => h.id === "m4-max-128"),
  );
  assert.equal(apple.mode, "unified");
  assert.equal(apple.backend, "metal");
  assert.equal(apple.os, "macos");
  assert.equal(apple.ramGiB, 128);
  assert.equal(apple.gpus.length, 0);
  assert.equal(apple.backendConfirmed, false);
});

test("simulated hardware capacity sweep never fabricates speed or Optimal status", () => {
  for (const vramGiB of [2, 4, 6, 8, 12, 16, 20, 24, 32, 48, 80, 96, 192]) {
    const p = { ...base, gpus: [{ manufacturer: "NVIDIA", vramGiB }] };
    const result = assess(model, variant, p);
    assert.notEqual(result.status, "Optimal");
    assert.equal(result.tokensPerSecond, null);
    if (result.status === "Good") assert.ok(result.vramGiB! <= vramGiB);
    assert.equal(
      assess(model, variant, { ...p, backendConfirmed: false }).status,
      "Unknown",
    );
  }
  const memory = [4, 8, 12, 16].map((ramGiB) =>
    assess(model, variant, { ...base, mode: "cpu", ramGiB, osReserveGiB: 1 }),
  );
  assert.equal(memory[0].status, "Incompatible");
  assert.equal(memory.at(-1)!.status, "Workable");
});

test("Android ARM64 GGUF requires an app-specific memory estimate", () => {
  const fit = assess(model, variant, {
    ...base,
    os: "android",
    cpuArchitecture: "arm64",
    runtime: "llama-android",
    mode: "cpu",
    backend: "cpu",
  });
  assert.equal(fit.status, "Unknown");
  assert.match(fit.reasons.join(" "), /estimator/);
});

test("SmolLM3 full attention allocates KV for all 36 layers", () => {
  const smol = models.find((m) => m.family.value === "smollm3")!;
  assert.equal(cacheBytes(smol, 4096), 288 * 1024 ** 2);
  const unrelated = structuredClone(smol);
  unrelated.model_type.value = "image-generation";
  assert.equal(cacheBytes(unrelated, 4096), null);
});

test("i5-12450HX and 6 GB RTX 3050 laptop never inherit backend confirmation", () => {
  const hardware = JSON.parse(
    readFileSync(
      new URL("../data/hardware/components.json", import.meta.url),
      "utf8",
    ),
  );
  const find = (id: string) =>
    hardware.find((h: { id: string }) => h.id === id);
  const cpu = selectComponent(
    { ...base, os: "windows", ramGiB: 16 },
    find("core-i5-12450hx"),
  );
  const laptop = selectComponent(cpu, find("rtx-3050-laptop-6"));
  assert.equal(laptop.cpuId, "core-i5-12450hx");
  assert.equal(laptop.ramGiB, 16);
  assert.equal(laptop.gpus[0].vramGiB, 6);
  assert.equal(laptop.backendConfirmed, false);
  assert.equal(assess(model, variant, laptop).status, "Unknown");
  const fit = assess(model, variant, { ...laptop, backendConfirmed: true });
  assert.equal(fit.tokensPerSecond, null);
  assert.ok(fit.weightGiB && fit.kvGiB);
  const longer = assess(model, variant, {
    ...laptop,
    backendConfirmed: true,
    context: 8192,
  });
  assert.equal(longer.kvGiB, fit.kvGiB * 2);
  const paired = assess(model, variant, {
    ...laptop,
    backendConfirmed: true,
    batch: 2,
  });
  assert.equal(paired.kvGiB, longer.kvGiB);
  assert.equal(paired.weightGiB, fit.weightGiB);
});

test("partial GGUF footprints never become positive recommendations", () => {
  const cpu: Profile = {
    ...base,
    mode: "cpu",
    backend: "cpu",
    runtime: "koboldcpp",
    batch: 2,
  };
  const fit = assess(model, variant, cpu);
  assert.equal(fit.kvGiB, 1);
  assert.equal(fit.ramGiB, null);
  assert.equal(fit.status, "Unknown");
  assert.equal(assess(model, variant, { ...cpu, kvCacheBits: 8 }).kvGiB, null);
  const unknown = assess(model, variant, { ...cpu, kvCacheBits: 8 });
  assert.equal(unknown.storageGiB, fit.storageGiB);
  assert.equal(unknown.status, "Unknown");
  assert.equal(rank([model], [variant], cpu).length, 0);
});

test("partial runtime storage includes companions and never implies a memory fit", () => {
  const p: Profile = {
    ...base,
    mode: "cpu",
    backend: "cpu",
    runtime: "koboldcpp",
    storageGiB: 0,
  };
  const file = {
    path: "tokenizer.json",
    url: "https://example.org/tokenizer.json",
    size_bytes: 1024,
  };
  const result = assess(model, { ...variant, companion_files: [file] }, p);
  assert.equal(result.status, "Unknown");
  assert.equal(
    result.storageGiB,
    (variant.weight_size_bytes.value! + 1024) / 1024 ** 3,
  );
  assert.ok(
    result.reasons.some((s) => s.includes("exceeds available storage")),
  );
  assert.equal(
    assess(
      model,
      { ...variant, companion_files: [{ ...file, size_bytes: -1 }] },
      p,
    ).storageGiB,
    null,
  );
});

test("temporary disk reserve affects storage only and cannot confirm a partial fit", () => {
  const original = assess(model, variant, base);
  const withReserve = assess(model, variant, {
    ...base,
    temporaryStorageGiB: 2,
  });
  assert.equal(withReserve.storageGiB, original.storageGiB! + 2);
  assert.equal(withReserve.kvGiB, original.kvGiB);
  assert.equal(
    assess(model, variant, {
      ...base,
      storageGiB: original.storageGiB!,
      temporaryStorageGiB: 1,
    }).status,
    "Incompatible",
  );
  assert.equal(
    assess(model, variant, { ...base, temporaryStorageGiB: -1 }).status,
    "Unknown",
  );
  const partial = assess(model, variant, {
    ...base,
    runtime: "koboldcpp",
    mode: "cpu",
    backend: "cpu",
    temporaryStorageGiB: 3,
  });
  assert.equal(partial.status, "Unknown");
  assert.equal(partial.storageGiB, original.storageGiB! + 3);
});

test("shared GPU memory never augments dedicated capacity even in mixed systems", () => {
  const shared = { manufacturer: "AMD", vramGiB: 16, sharedMemory: true };
  for (const gpus of [[shared], [...base.gpus, shared]]) {
    const result = assess(model, variant, {
      ...base,
      gpus,
      multiGpuConfirmed: true,
    });
    assert.equal(result.status, "Unknown");
    assert.equal(result.vramGiB, null);
    assert.match(result.reasons.join(" "), /Shared graphics/);
  }
  const cpu = { ...base, mode: "cpu" as const, backend: "cpu" };
  assert.equal(
    assess(model, variant, { ...cpu, gpus: [shared] }).ramGiB,
    assess(model, variant, cpu).ramGiB,
  );
});
