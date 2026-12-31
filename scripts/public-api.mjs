import { readFileSync, mkdirSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { gzipSync } from "node:zlib";
import { checkLedger } from "./compatibility.mjs";
const read = (p) => JSON.parse(readFileSync(p + ".json"));
const data = (p) => read("data/" + p);
const models = data("models/catalogue"),
  variants = data("quantizations/variants"),
  hardware = data("hardware/components"),
  matrix = data("hardware/runtime-matrix"),
  fixtures = data("hardware/allocation-fixtures"),
  statistics = data("statistics/summary"),
  benchmarks = data("benchmarks/measurements");
checkLedger(benchmarks);
const sha = (b) => createHash("sha256").update(b).digest("hex");
const root = "public/api/v1/";
for (const dir of ["models", "variants", "schemas", "compatibility"])
  mkdirSync(root + dir, { recursive: true });
const put = (name, x) =>
  writeFileSync(root + name + ".json", JSON.stringify(x));
const snapshot = {
  models,
  variants,
  hardware,
  matrix,
  fixtures,
  statistics,
  benchmarks,
  categories: data("categories/taxonomy"),
};
const bytes = gzipSync(JSON.stringify(snapshot));
// RFC 1952 OS field. The same catalogue must have one digest across build hosts.
bytes[9] = 255;
const revision = sha(bytes);
writeFileSync(root + "snapshot.gz", bytes);
const groups = Map.groupBy(variants, (v) => v.checkpoint_id);
const index = models.map((m) => {
  const key = sha(m.id),
    rows = groups.get(m.id);
  if (!rows?.length) throw Error(m.id);
  const distributions = Array.from(
    Map.groupBy(rows, (v) =>
      JSON.stringify([v.repository, v.revision]),
    ).values(),
    (vs) => ({
      repository: vs[0].repository,
      revision: vs[0].revision,
      variantIds: vs.map((v) => v.id),
    }),
  );
  const model = "models/" + key + ".json",
    inventory = "variants/" + key + ".json";
  put(model.slice(0, -5), {
    revision,
    checkpoint: m,
    distributions,
    inventory,
  });
  put(inventory.slice(0, -5), { revision, variants: rows });
  return {
    id: m.id,
    name: m.name,
    publisher: m.publisher,
    evidence: m.abliteration.status,
    architecture: m.architecture.value,
    parameters: m.parameter_count.value,
    model,
    inventory,
  };
});
put("models", index);
for (const field of ["hardware", "statistics", "categories"])
  put(field, snapshot[field]);
put("runtimes", matrix);
put("allocations", fixtures);
put("compatibility/records", benchmarks);
const string = { type: "string", minLength: 1 },
  positive = { type: "integer", minimum: 1 },
  number = { type: "number", minimum: 0 },
  flag = { type: "boolean" },
  list = (items) => ({ type: "array", items }),
  obj = (properties, required = Object.keys(properties)) => ({
    type: "object",
    properties,
    required,
  });
const checkpoint = read("schemas/models.schema").items,
  variant = read("schemas/variants.schema").items;
const profile = obj({
  ramGiB: number,
  storageGiB: { type: ["number", "null"], minimum: 0 },
  os: string,
  cpuArchitecture: string,
  backend: string,
  runtime: string,
  mode: { enum: ["cpu", "dedicated", "unified"] },
  context: positive,
  gpus: list(obj({ manufacturer: string, vramGiB: number })),
  backendConfirmed: flag,
  multiGpuConfirmed: flag,
  osReserveGiB: number,
  gpuReserveGiB: number,
});
Object.assign(profile.properties, {
  batch: positive,
  temporaryStorageGiB: number,
  workload: { enum: ["text", "vision"] },
  gpuOffload: { enum: ["auto", "never"] },
  kvCacheBits: { enum: [4, 8, 16] },
  preference: { enum: ["balanced", "quality", "speed", "memory"] },
});
const nullable = { type: ["number", "null"] };
const assessment = obj({
  estimated: { const: true },
  tokensPerSecond: { type: "null" },
  weightGiB: nullable,
  kvGiB: nullable,
  runtimeGiB: nullable,
  projectorGiB: nullable,
  ramGiB: nullable,
  vramGiB: nullable,
  storageGiB: nullable,
  offloading: flag,
  perDeviceGiB: list(number),
  status: { enum: ["Optimal", "Good", "Workable", "Unknown", "Incompatible"] },
  fit: string,
  reasons: list(string),
  confidence: string,
  context: positive,
  batch: positive,
});
const schemas = {
  checkpoint,
  variant,
  evidence: checkpoint.properties.abliteration,
  distribution: obj({
    repository: string,
    revision: string,
    variantIds: list(string),
  }),
  hardware: obj({
    id: string,
    name: string,
    kind: string,
    manufacturer: string,
    architecture: { type: "object" },
    ram_gib: obj({ value: nullable }),
    vram_gib: obj({ value: nullable }),
    unified_memory: flag,
  }),
  runtime: obj({
    id: string,
    name: string,
    source: string,
    formats: list(string),
    backends: list(
      obj({
        id: string,
        level: string,
        os: list(string),
        architectures: list(string),
      }),
    ),
  }),
  profile,
  assessment,
  statistics: obj(
    Object.fromEntries(
      Object.keys(statistics).map((k) => [
        k,
        k === "snapshot_at" ? string : { type: "integer", minimum: 0 },
      ]),
    ),
  ),
  compatibility: obj({
    schema: { const: "forge.compatibility.v1" },
    kind: { enum: ["estimate", "published", "measured"] },
    model: obj({
      id: string,
      variantId: string,
      revision: string,
      distributionRevision: string,
    }),
    profile,
    runtimeVersion: string,
    date: string,
    osVersion: string,
    instructions: string,
    workload: string,
    metrics: obj({
      peakRamMiB: nullable,
      peakVramMiB: nullable,
      promptTokensPerSecond: nullable,
      generationTokensPerSecond: nullable,
      timeToFirstTokenMs: nullable,
    }),
    load: string,
    estimate: { anyOf: [assessment, { type: "null" }] },
  }),
};
const paths = {};
for (const [name, schema] of Object.entries(schemas)) {
  const path =
    name === "compatibility" ? "compatibility/schema" : "schemas/" + name;
  put(path, {
    $schema: "https://json-schema.org/draft/2020-12/schema",
    ...schema,
  });
  paths[name] = path + ".json";
}
put("index", {
  schema: "forge.catalogue.v1",
  revision,
  snapshotAt: statistics.snapshot_at,
  snapshot: "snapshot.gz",
  bytes: bytes.length,
  schemas: paths,
  endpoints: [
    "models",
    "hardware",
    "statistics",
    "categories",
    "allocations",
    "runtimes",
    "compatibility/records",
  ].map((k) => k + ".json"),
});
