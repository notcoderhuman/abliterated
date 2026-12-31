import {
  rank,
  bestPerModel,
  compatibleCategories,
} from "../src/engine/index.ts";
import fs from "node:fs";
import assert from "node:assert/strict";
const read = (p) => JSON.parse(fs.readFileSync(p));
const models = read("src/lib/models.generated.json");
const compact = read("public/data/variants-index.json");
import { expandInventory } from "../src/engine/analysis.ts";
assert.deepEqual(expandInventory(read("public/data/analysis.json")), compact);
const full = new Map(
  read("data/quantizations/variants.json").map((v) => [v.id, v]),
);
assert.equal(compact.length, full.size);
const original = compact.map((v) => {
  const raw = full.get(v.id);
  for (const key of ["precision", "weight_size_bytes"]) {
    assert.deepEqual(
      v[key],
      raw[key].source === raw.lineage_source
        ? { ...raw[key], source: null }
        : raw[key],
    );
  }
  return {
    ...v,
    precision: raw.precision,
    weight_size_bytes: raw.weight_size_bytes,
  };
});
for (const mode of ["cpu", "dedicated", "unified", "mixed"]) {
  const profile = {
    ramGiB: 16,
    backendConfirmed: true,
    multiGpuConfirmed: true,
    osReserveGiB: 3,
    gpuReserveGiB: 1,
    storageGiB: 100,
    mode: mode === "mixed" ? "dedicated" : mode,
    backend: mode === "unified" ? "metal" : mode === "cpu" ? "cpu" : "cuda",
    cpuArchitecture: mode === "unified" ? "arm64" : "x86_64",
    runtime: "llama.cpp",
    context: 4096,
    preference: "balanced",
    os: mode === "unified" ? "macos" : "windows",
    gpus: [
      { manufacturer: "NVIDIA", vramGiB: 6, sharedMemory: mode === "mixed" },
    ],
  };
  const measure = (v) =>
    rank(models, v, profile).map((r) => [
      r.variant.id,
      r.score,
      r.assessment,
      r.rankingExplanation,
    ]);
  const ranked = rank(models, compact, profile);
  assert.deepEqual(
    compatibleCategories(bestPerModel(ranked)),
    compatibleCategories(ranked),
  );
  const expected = measure(original);
  assert.deepEqual(measure(compact), expected);
  console.log(mode, expected.length);
}
