import fs from "node:fs";
import { pathToFileURL } from "node:url";
import assert from "node:assert/strict";
import { assess, runtimeById } from "../src/engine/index.ts";

const read = (name) =>
  JSON.parse(
    fs.readFileSync(
      new URL("../data/" + name + ".json", import.meta.url),
      "utf8",
    ),
  );
const models = new Map(read("models/catalogue").map((m) => [m.id, m]));
const variants = new Map(read("quantizations/variants").map((v) => [v.id, v]));
const hardware = new Map(read("hardware/components").map((h) => [h.id, h]));
const schema = "forge.compatibility.v1";
const metrics = [
  "peakRamMiB",
  "peakVramMiB",
  "promptTokensPerSecond",
  "generationTokensPerSecond",
  "timeToFirstTokenMs",
];
const blank = () => Object.fromEntries(metrics.map((k) => [k, null]));
const text = (x) => typeof x === "string" && Boolean(x.trim());
const positive = (x) => Number.isFinite(x) && x > 0;
const nonnegative = (x) => Number.isFinite(x) && x >= 0;
const count = (x) => Number.isSafeInteger(x) && x > 0;
function keys(obj, expected) {
  assert(
    obj && typeof obj === "object" && !Array.isArray(obj),
    "Expected an object",
  );
  assert.deepEqual(
    Object.keys(obj).sort(),
    [...expected].sort(),
    "Missing or unknown fields: " + expected.join(", "),
  );
}
function identity(id) {
  const v = variants.get(id);
  assert(v, "Unknown variant ID");
  const m = models.get(v.checkpoint_id);
  assert(m, "Unknown original");
  return {
    id: m.id,
    revision: m.revision,
    variantId: id,
    repository: v.repository,
    distributionRevision: v.revision,
    format: v.format,
    quantization: v.precision.value,
  };
}
function profileCheck(p) {
  keys(p, [
    "cpuId",
    "os",
    "cpuArchitecture",
    "ramGiB",
    "storageGiB",
    "temporaryStorageGiB",
    "mode",
    "backend",
    "runtime",
    "gpus",
    "context",
    "batch",
    "workload",
    "kvCacheBits",
    "gpuOffload",
    "backendConfirmed",
    "multiGpuConfirmed",
    "osReserveGiB",
    "gpuReserveGiB",
  ]);
  const cpu = hardware.get(p.cpuId);
  assert(
    cpu && cpu.kind !== "gpu" && cpu.architecture.value === p.cpuArchitecture,
    "Check CPU or device ID and architecture",
  );
  assert(
    positive(p.ramGiB) &&
      (!cpu.ram_gib.value || cpu.ram_gib.value === p.ramGiB),
    "Invalid installed RAM",
  );
  assert(
    [
      p.storageGiB,
      p.temporaryStorageGiB,
      p.osReserveGiB,
      p.gpuReserveGiB,
    ].every(nonnegative),
    "Invalid capacity or reserve",
  );
  assert(
    count(p.batch) && count(p.context) && [4, 8, 16].includes(p.kvCacheBits),
    "Invalid batch, context or cache width",
  );
  assert(
    ["text", "vision"].includes(p.workload) &&
      ["auto", "never"].includes(p.gpuOffload),
    "Invalid workload or offload choice",
  );
  assert(
    ["linux", "windows", "android", "macos", "ios"].includes(p.os) &&
      text(p.backend) &&
      runtimeById(p.runtime),
    "Unknown platform or runtime",
  );
  assert(
    ["cpu", "unified", "dedicated"].includes(p.mode) && Array.isArray(p.gpus),
    "Invalid memory mode",
  );
  assert(
    typeof p.backendConfirmed === "boolean" &&
      typeof p.multiGpuConfirmed === "boolean",
    "Confirmation flags must be boolean",
  );
  assert(
    (p.mode === "dedicated") === p.gpus.length > 0,
    "Do not count shared memory as a second GPU pool",
  );
  assert(
    (p.mode === "cpu") === (p.backend === "cpu"),
    "CPU path and backend disagree",
  );
  if (p.mode === "unified")
    assert(cpu.unified_memory, "A documented unified device is required");
  for (const g of p.gpus) {
    keys(g, ["id", "manufacturer", "vramGiB"]);
    const h = hardware.get(g.id);
    assert(
      h?.kind === "gpu" &&
        positive(g.vramGiB) &&
        h.vram_gib.value === g.vramGiB &&
        g.manufacturer === h.manufacturer,
      "GPU inventory mismatch",
    );
  }
}
export function estimate(input) {
  keys(input, [
    "variantId",
    "revision",
    "distributionRevision",
    "profile",
    "runtimeVersion",
    "date",
    "osVersion",
    "instructions",
  ]);
  const model = identity(input.variantId);
  assert(
    input.revision === model.revision &&
      input.distributionRevision === model.distributionRevision,
    "Pinned scenario changed. Review both revisions before replay.",
  );
  const row = {
    schema,
    kind: "estimate",
    model,
    profile: input.profile,
    runtimeVersion: input.runtimeVersion,
    date: input.date,
    osVersion: input.osVersion,
    instructions: input.instructions,
    workload: "Summarize the water cycle in two sentences.",
    source: null,
    load: "untested",
    failure: null,
    metrics: blank(),
    estimate: null,
  };
  row.estimate = replay(row);
  validate(row);
  return row;
}
function replay(row) {
  return assess(models.get(row.model.id), variants.get(row.model.variantId), {
    ...row.profile,
    preference: "balanced",
    allocationVersion: row.runtimeVersion,
  });
}
export function validate(row) {
  keys(row, [
    "schema",
    "kind",
    "model",
    "profile",
    "runtimeVersion",
    "date",
    "osVersion",
    "instructions",
    "workload",
    "source",
    "load",
    "failure",
    "metrics",
    "estimate",
  ]);
  assert(
    row.schema === schema &&
      ["estimate", "measured", "published"].includes(row.kind),
    "Invalid schema or evidence class",
  );
  assert.deepEqual(
    row.model,
    identity(row.model.variantId),
    "Checkpoint, revision, format or quantization mismatch",
  );
  profileCheck(row.profile);
  assert(
    text(row.runtimeVersion) &&
      /^(?:v?\d+\.\d+(?:\.\d+)*(?:[-+][\w.-]+)?|b\d+|[a-f0-9]{40})$/.test(
        row.runtimeVersion,
      ),
    "Exact runtime version, build or commit required",
  );
  assert(
    text(row.date) &&
      /^\d{4}-\d{2}-\d{2}$/.test(row.date) &&
      new Date(row.date).toISOString().slice(0, 10) === row.date,
    "Invalid ISO date",
  );
  assert(
    [row.instructions, row.workload, row.osVersion].every(text),
    "OS version, benign workload and instructions required",
  );
  keys(row.metrics, metrics);
  for (const value of Object.values(row.metrics))
    assert(
      value === null || positive(value),
      "Use a positive measurement or null",
    );
  if (row.kind === "estimate") {
    assert(
      row.source === null && row.load === "untested" && row.failure === null,
      "Estimates cannot assert a load outcome",
    );
    assert.deepEqual(
      row.metrics,
      blank(),
      "Estimates cannot contain measured metrics",
    );
    assert.deepEqual(
      row.estimate,
      replay(row),
      "Stored assessment differs from engine replay",
    );
    return;
  }
  assert(
    row.estimate === null,
    "Measurements cannot contain calculated assessments",
  );
  assert(text(row.source), "Measurement source required");
  assert(
    !row.osVersion.includes("(scenario)"),
    "Provide the actual OS version",
  );
  assert(
    !row.instructions.includes("Replay this simulated"),
    "Replace the example with real reproduction steps",
  );
  if (row.kind === "published") {
    const url = new URL(row.source);
    assert(
      url.protocol === "https:" && !url.username && !url.password,
      "Public HTTPS citation required",
    );
  }
  if (row.load === "failed") {
    assert(text(row.failure), "Explain load failure");
    for (const metric of metrics.slice(2))
      assert(
        row.metrics[metric] === null,
        "Failed loads cannot report throughput or latency",
      );
  } else {
    assert(
      row.load === "loaded" && row.failure === null,
      "Load outcome required",
    );
  }
  if (row.profile.mode !== "dedicated")
    assert(
      row.metrics.peakVramMiB === null,
      "Do not report shared RAM again as dedicated VRAM",
    );
}
export function checkLedger(rows) {
  assert(Array.isArray(rows), "Expected an array of records");
  const seen = new Set();
  for (const row of rows) {
    const id = JSON.stringify([
      row?.model?.variantId,
      row?.model?.distributionRevision,
      row?.source,
      row?.date,
      row?.instructions,
      row?.profile?.cpuId,
      row?.profile?.runtime,
      row?.runtimeVersion,
      row?.profile?.context,
      row?.profile?.batch,
      row?.profile?.backend,
      row?.metrics,
      row?.failure,
    ]);
    assert(!seen.has(id), "Duplicate measurement receipt");
    seen.add(id);
    validate(row);
    assert(
      row.kind !== "estimate",
      "Estimates belong outside the measurements ledger",
    );
    if (row.load === "loaded")
      assert(
        metrics.some((key) => row.metrics[key] !== null),
        "Include at least one observed metric for a successful ledger submission",
      );
  }
}
function main([command, file]) {
  const load = () => JSON.parse(fs.readFileSync(file, "utf8"));
  if (command === "estimate")
    return console.log(JSON.stringify(estimate(load()), null, 2));
  if (command === "template") {
    const row = estimate(load());
    return console.log(
      JSON.stringify(
        {
          ...row,
          kind: "measured",
          estimate: null,
          load: null,
          source: null,
          date: null,
          instructions: null,
        },
        null,
        2,
      ),
    );
  }
  if (command === "check") {
    const row = load();
    validate(row);
    return console.log(
      "Valid " +
        row.kind +
        " record. No publication or independent verification implied.",
    );
  }
  if (command === "ledger") {
    const rows = read("benchmarks/measurements");
    checkLedger(rows);
    return console.log(rows.length + " measurement records validated.");
  }
  throw Error("Use estimate INPUT, template INPUT, check RECORD or ledger");
}
if (
  process.argv[1] &&
  pathToFileURL(process.argv[1]).href === import.meta.url
) {
  try {
    main(process.argv.slice(2));
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
