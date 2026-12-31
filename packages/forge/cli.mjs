#!/usr/bin/env node
import fs from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";
import { parseArgs } from "node:util";
import { createHash, randomUUID } from "node:crypto";
import { gunzipSync } from "node:zlib";
import {
  catalogue,
  selectComponent,
  runtimes,
  allocationScenario,
} from "abliterated-forge";
const help = `abliterated-forge (Node 24+)
update [--source DIRECTORY]   download metadata or import a local api/v1 folder
stats | benchmarks | search QUERY | models list | model show ID | compare ID ID
hardware list | hardware show ID | runtimes list | runtime show ID
recommend [--variant ID] [--profile FILE] [--device ID] [--gpu ID]
  --ram GiB --vram GiB --manufacturer NAME --os windows --arch x86_64
  --backend cuda --runtime llama.cpp --context 4096 --batch 1 --confirmed
  --storage GiB --temporary GiB --shared --preference balanced
Search and recommend: --architecture NAME --evidence STATUS --min N --max N
  --format GGUF --quant Q4_K_M --limit N
Global: --cache DIRECTORY --json --version --help`;
const fail = (m) => {
  throw Error(m);
};
const digest = (b) => createHash("sha256").update(b).digest("hex");
const read = (p) => JSON.parse(fs.readFileSync(p, "utf8"));
const options = {};
for (const k of "cache source architecture evidence min max format quant limit variant profile device gpu ram vram manufacturer os arch backend runtime context batch storage temporary preference".split(
  " ",
))
  options[k] = { type: "string" };
for (const k of ["confirmed", "shared", "json", "help", "version"])
  options[k] = { type: "boolean" };
async function main() {
  const { values: o, positionals: args } = parseArgs({
    options,
    allowPositionals: true,
  });
  if (o.help || (!args.length && !o.version)) return console.log(help);
  if (o.version)
    return console.log(
      read(new URL("./package.json", import.meta.url)).version,
    );
  const [cmd, op, id] = args;
  const permitted = new Set(["json", "cache"]);
  if (cmd === "update") permitted.add("source");
  if (["models", "search", "recommend"].includes(cmd) || op === "list")
    permitted.add("limit");
  if (["models", "search", "recommend"].includes(cmd))
    for (const k of [
      "min",
      "max",
      "quant",
      "architecture",
      "format",
      "evidence",
    ])
      permitted.add(k);
  if (cmd === "recommend")
    for (const k of "variant profile device gpu ram vram manufacturer os arch backend runtime context batch storage temporary preference confirmed shared".split(
      " ",
    ))
      permitted.add(k);
  for (const k of Object.keys(o))
    if (!permitted.has(k)) fail("Unexpected --" + k + " for " + cmd);
  for (const [key, value] of Object.entries(o))
    if (typeof value === "string" && !value.trim())
      fail("Empty value for --" + key);
  const dir = o.cache ?? join(homedir(), ".abliterated-forge");
  const file = join(dir, "catalogue.cache");
  async function load(name) {
    if (o.source) return fs.readFileSync(join(o.source, name));
    for (let i = 0; i < 2; i++) {
      let r;
      try {
        r = await fetch("https://abliterated-forge.vercel.app/api/v1/" + name, {
          signal: AbortSignal.timeout(15000),
          redirect: "error",
        });
      } catch (e) {
        if (i) throw Error("Network unavailable. Existing cache preserved.");
        continue;
      }
      if (!r.ok) {
        if (!i && r.status >= 500) continue;
        fail("HTTP " + r.status);
      }
      return Buffer.from(await r.arrayBuffer());
    }
  }
  let revision, bytes;
  if (cmd === "update") {
    const idx = JSON.parse(await load("index.json"));
    if (idx.schema !== "forge.catalogue.v1")
      fail("Unsupported catalogue version");
    revision = idx.revision;
    bytes = await load("snapshot.gz");
  } else {
    if (!fs.existsSync(file)) fail("Run abliterated-forge update first");
    const cache = fs.readFileSync(file);
    revision = cache.toString("ascii", 0, 64);
    bytes = cache.subarray(64);
  }
  if (digest(bytes) !== revision)
    fail("Cache integrity check failed. Run update.");
  // Keep the original snapshot authoritative for old caches and damaged partitions.
  const bucket = (id) => digest(id).slice(0, 1);
  const part =
    cmd === "stats"
      ? "stats"
      : cmd === "recommend" && o.variant
        ? "variant-" + bucket(o.variant)
        : ["search", "models"].includes(cmd)
          ? "search"
          : null;
  function readPart() {
    if (!part || cmd === "update") return;
    try {
      const buf = fs.readFileSync(join(dir, part + ".index"));
      const payload = buf.subarray(64);
      if (buf.toString("ascii", 0, 64) !== digest(payload)) return;
      const entry = JSON.parse(payload);
      if (entry.revision === revision && entry.key === part) return entry.data;
    } catch {
      return;
    }
  }
  const fast = readPart();
  const data =
    fast ??
    JSON.parse(gunzipSync(bytes, { maxOutputLength: 128 * 1024 * 1024 }));
  const { models, variants, hardware, statistics, benchmarks } = data;
  if (
    (!fast && models.length !== statistics.checkpoints) ||
    (!fast && variants.length !== statistics.variants) ||
    JSON.stringify(data.matrix.runtimes) !== JSON.stringify(runtimes) ||
    data.fixtures.some(
      (f) =>
        JSON.stringify(f) !== JSON.stringify(allocationScenario(f.runtime)),
    )
  )
    fail("Incompatible snapshot. Check CLI version.");
  if (cmd === "update") {
    fs.mkdirSync(dir, { recursive: true });
    const tmp = file + "." + randomUUID();
    fs.writeFileSync(tmp, Buffer.concat([Buffer.from(revision), bytes]), {
      flag: "wx",
    });
    function writePart(key, content) {
      const payload = Buffer.from(
        JSON.stringify({ revision, key, data: content }),
      );
      const name = join(dir, key + ".index");
      const stage = name + "." + randomUUID();
      fs.writeFileSync(
        stage,
        Buffer.concat([Buffer.from(digest(payload)), payload]),
        { flag: "wx" },
      );
      fs.renameSync(stage, name);
    }
    const core = {
      matrix: data.matrix,
      fixtures: data.fixtures,
      statistics,
      hardware: { length: hardware.length },
      models: [],
      variants: [],
    };
    writePart("stats", core);
    const summaries = models.map(
      ({
        id,
        name,
        publisher,
        base_model,
        family,
        architecture,
        parameter_count,
        abliteration,
      }) => ({
        id,
        name,
        publisher,
        base_model,
        family,
        architecture,
        parameter_count,
        abliteration: { status: abliteration.status },
      }),
    );
    writePart("search", {
      ...core,
      models: summaries,
      variants: variants.map(({ checkpoint_id, format, precision }) => ({
        checkpoint_id,
        format,
        precision: { value: precision.value },
      })),
    });
    for (const [key, rows] of Map.groupBy(variants, (v) => bucket(v.id))) {
      const ids = new Set(rows.map((v) => v.checkpoint_id));
      writePart("variant-" + key, {
        ...core,
        hardware,
        models: models.filter((m) => ids.has(m.id)),
        variants: rows,
      });
    }
    fs.renameSync(tmp, file);
  }
  if (Date.now() - Date.parse(statistics.snapshot_at) > 7 * 86400000)
    console.error("Snapshot older than seven days: " + statistics.snapshot_at);
  const api = catalogue(data);
  const num = (k, d, min = 0, integer = false) => {
    if (o[k] === undefined) return d;
    const v = Number(o[k]);
    if (
      !o[k].trim() ||
      !Number.isFinite(v) ||
      v < min ||
      (integer && !Number.isSafeInteger(v))
    )
      fail("Invalid --" + k);
    return v;
  };
  const filters = { ...o, min: num("min"), max: num("max") };
  if (filters.min > filters.max) fail("Invalid parameter range");
  const limit = num("limit", cmd === "recommend" ? 10 : models.length, 1, true);
  const find = (rows, key) =>
    rows.find((r) => r.id === key) ?? fail("Unknown ID " + key);
  const brief = (m) => ({
    id: m.id,
    name: m.name,
    evidence: m.abliteration.status,
    parameters: m.parameter_count.value,
    architecture: m.architecture.value,
  });
  let result, profile;
  if (["update", "stats"].includes(cmd) && args.length === 1)
    result = {
      ...statistics,
      hardware: hardware.length,
      runtimes: runtimes.length,
    };
  else if (cmd === "benchmarks" && args.length === 1) result = benchmarks;
  else if (
    (cmd === "search" && args.length === 2) ||
    (cmd === "models" && op === "list" && args.length === 2)
  )
    result = api
      .searchModels(cmd === "search" ? op : "", filters)
      .slice(0, limit)
      .map(brief);
  else if (cmd === "model" && op === "show" && args.length === 3)
    result = {
      model: api.getModel(id),
      variants: variants.filter((v) => v.checkpoint_id === id),
    };
  else if (cmd === "compare" && args.length >= 3)
    result = api.compareModels(args.slice(1)).map(brief);
  else if (["hardware", "runtimes", "runtime"].includes(cmd)) {
    const rows = cmd === "hardware" ? hardware : runtimes;
    if (op === "list" && args.length === 2) result = rows.slice(0, limit);
    else if (op === "show" && args.length === 3) result = find(rows, id);
    else fail(help);
  } else if (cmd === "recommend" && args.length === 1) {
    let p = {
      os: "windows",
      cpuArchitecture: "x86_64",
      ramGiB: 16,
      storageGiB: null,
      temporaryStorageGiB: 0,
      mode: "cpu",
      backend: "cpu",
      runtime: "llama.cpp",
      gpus: [],
      context: 4096,
      batch: 1,
      preference: "balanced",
      backendConfirmed: false,
      multiGpuConfirmed: false,
      osReserveGiB: 3,
      gpuReserveGiB: 1,
    };
    if (o.profile) {
      if (
        Object.keys(o).some((k) =>
          "device gpu ram vram manufacturer os arch backend runtime context batch storage temporary shared confirmed"
            .split(" ")
            .includes(k),
        )
      )
        fail("Use a profile or hardware flags");
      const input = read(o.profile);
      if (
        !input ||
        typeof input !== "object" ||
        !(input.profile ?? input).ramGiB
      )
        fail("Expected a hardware profile");
      p = { ...p, ...(input.profile ?? input) };
    } else {
      if (
        o.device &&
        find(hardware, o.device).kind === "gpu" &&
        (o.gpu || o.vram || o.shared)
      )
        fail("Choose a GPU device or custom GPU memory, not both");
      if (o.manufacturer && !o.vram && !o.shared)
        fail("--manufacturer requires --vram or --shared");
      if (o.gpu && find(hardware, o.gpu).kind !== "gpu")
        fail("Expected a GPU ID");
      for (const key of [o.device, o.gpu].filter(Boolean))
        p = selectComponent(p, find(hardware, key));
      if (o.vram || o.shared) {
        if (o.gpu || (o.shared && o.vram)) fail("Choose one GPU memory source");
        p.mode = "dedicated";
        p.backend = "vulkan";
        p.gpus = [
          {
            manufacturer: o.manufacturer ?? "Unknown",
            vramGiB: num("vram", 0, 0.01),
            sharedMemory: !!o.shared,
          },
        ];
      }
      Object.assign(p, {
        backend: o.backend ?? p.backend,
        os: o.os ?? p.os,
        cpuArchitecture: o.arch ?? p.cpuArchitecture,
        runtime: o.runtime ?? p.runtime,
        ramGiB: num("ram", p.ramGiB, 0.01),
        storageGiB: num("storage", null),
        temporaryStorageGiB: num("temporary", 0),
        context: num("context", 4096, 1, true),
        batch: num("batch", 1, 1, true),
        backendConfirmed: !!o.confirmed,
      });
    }
    p.preference = o.preference ?? p.preference;
    find(runtimes, p.runtime);
    const valid = (x) => Number.isFinite(x) && x >= 0;
    if (
      !["balanced", "speed", "quality", "memory"].includes(p.preference) ||
      !["cpu", "unified", "dedicated"].includes(p.mode) ||
      !Array.isArray(p.gpus) ||
      (p.mode === "dedicated") !== !!p.gpus.length ||
      (p.mode === "cpu") !== (p.backend === "cpu") ||
      ![p.batch, p.context].every((n) => Number.isSafeInteger(n) && n > 0) ||
      ![
        p.ramGiB,
        p.osReserveGiB,
        p.gpuReserveGiB,
        p.temporaryStorageGiB,
        p.storageGiB ?? 0,
      ].every(valid) ||
      !p.ramGiB ||
      p.gpus.some((g) => !valid(g.vramGiB) || !g.manufacturer) ||
      typeof p.backendConfirmed !== "boolean" ||
      typeof p.multiGpuConfirmed !== "boolean"
    )
      fail("Invalid hardware profile");
    if (
      !["windows", "linux", "macos", "android", "ios"].includes(p.os) ||
      !["x86_64", "arm64"].includes(p.cpuArchitecture) ||
      !["text", "vision"].includes(p.workload ?? "text") ||
      ![4, 8, 16].includes(p.kvCacheBits ?? 16) ||
      !["auto", "never"].includes(p.gpuOffload ?? "auto")
    )
      fail("Invalid platform or workload");
    if (p.cpuId) {
      const cpu = find(hardware, p.cpuId);
      if (
        cpu.kind === "gpu" ||
        (cpu.ram_gib.value !== null && cpu.ram_gib.value !== p.ramGiB) ||
        (cpu.architecture.value &&
          cpu.architecture.value !== p.cpuArchitecture) ||
        (p.mode === "unified" && !cpu.unified_memory)
      )
        fail("Hardware and installed memory disagree");
    }
    for (const gpu of p.gpus)
      if (gpu.id) {
        const device = find(hardware, gpu.id);
        if (
          device.kind !== "gpu" ||
          gpu.manufacturer !== device.manufacturer ||
          device.vram_gib.value !== gpu.vramGiB
        )
          fail("GPU and VRAM disagree");
      }
    profile = p;
    if (o.variant) {
      const v = find(variants, o.variant);
      result = {
        ...brief(api.getModel(v.checkpoint_id)),
        variant: v.id,
        assessment: api.estimateMemory(v.id, p),
      };
    } else {
      result = api
        .recommendModels(p, filters)
        .slice(0, limit)
        .map(({ model, variant, assessment, rankingExplanation }) => ({
          ...brief(model),
          variant: variant.id,
          assessment,
          rankingExplanation,
        }));
      if (!result.length)
        console.error(
          "No supported fit. Inspect a specific --variant for reasons. Check runtime, backend confirmation and storage.",
        );
    }
  } else fail(help);
  const output = {
    schema: "forge.cli.v1",
    revision,
    snapshotAt: statistics.snapshot_at,
    input: {
      args,
      options: {
        ...o,
        cache: undefined,
        source: undefined,
        profile: undefined,
      },
      profile,
    },
    result,
    limitations: [
      "Estimates only. No measured speed or independent modification verification is implied.",
    ],
  };
  if (o.json) console.log(JSON.stringify(output));
  else if (Array.isArray(result) && cmd !== "recommend" && cmd !== "benchmarks")
    console.table(
      result.map(({ id, name, evidence, parameters }) => ({
        id,
        name,
        ...(evidence ? { evidence, parameters } : {}),
      })),
    );
  else console.log(JSON.stringify(result, null, 2));
}
main().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
