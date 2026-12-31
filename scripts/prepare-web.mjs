import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
const models = JSON.parse(readFileSync("data/models/catalogue.json", "utf8"));
const variants = JSON.parse(
  readFileSync("data/quantizations/variants.json", "utf8"),
);
const hardware = JSON.parse(
  readFileSync("data/hardware/components.json", "utf8"),
);
mkdirSync("public/data/models", { recursive: true });
mkdirSync("public/assets", { recursive: true });
mkdirSync("src/lib", { recursive: true });
copyFileSync(
  "assets/abliterated-forge.svg",
  "public/assets/abliterated-forge.svg",
);

// Values the browser needs; provenance stays, repeated source URLs are dropped
// where the interface never links them. Authoritative records stay in data/.
const keepSource = new Set(["license"]);
const slimFact = (key, f) =>
  f && typeof f === "object" && "value" in f
    ? {
        value: f.value,
        provenance: f.provenance,
        source: keepSource.has(key) ? f.source : null,
      }
    : f;
const clientKeys = [
  "id",
  "name",
  "publisher",
  "base_model",
  "revision",
  "family",
  "model_type",
  "parameter_count",
  "context_length",
  "density",
  "dimensions",
  "capabilities",
  "abliteration",
  "statistics",
  "license",
  "source_url",
  "published_at",
  "last_modified",
  "architecture",
  "input_modalities",
  "notes",
];
const slimModels = models.map((m) => {
  const out = {};
  for (const key of clientKeys) out[key] = slimFact(key, m[key]);
  const { evidence_anchor: _anchor, ...abliteration } = m.abliteration;
  out.abliteration = abliteration;
  return out;
});
writeFileSync("src/lib/models.generated.json", JSON.stringify(slimModels));

const slimHardware = hardware.map((h) => {
  const {
    source_check: check,
    instruction_sets: _isa,
    backend_support: _b,
    ...rest
  } = h;
  return {
    ...rest,
    manual_review_required: Boolean(check?.manual_review_required),
  };
});
writeFileSync("src/lib/hardware.generated.json", JSON.stringify(slimHardware));

// Analysis needs sizes, formats and lineage, not every file URL and hash.
const sum = (files) =>
  files.every((f) => f.size_bytes !== null)
    ? files.reduce((n, f) => n + f.size_bytes, 0)
    : null;
// A null duplicate source in this browser projection refers to lineage_source.
// Preserve distinct pinned sources such as MLX folder configurations.
const variantFact = (fact, source) =>
  fact.source === source ? { ...fact, source: null } : fact;
const index = variants.map((v) => ({
  id: v.id,
  checkpoint_id: v.checkpoint_id,
  repository: v.repository,
  revision: v.revision,
  format: v.format,
  precision: variantFact(v.precision, v.lineage_source),
  weight_size_bytes: variantFact(v.weight_size_bytes, v.lineage_source),
  files: [],
  file_count: v.files.length,
  companion_files: v.companion_files.length
    ? [{ path: "companion files", size_bytes: sum(v.companion_files), url: "" }]
    : [],
  optional_projector_files: v.optional_projector_files.map((f) => ({
    path: f.path,
    size_bytes: f.size_bytes,
    url: f.url,
  })),
  license: v.license,
  gated: v.gated,
  lineage_source: v.lineage_source,
  retrieved_at: v.retrieved_at,
}));
writeFileSync("public/data/variants-index.json", JSON.stringify(index));
// Intern repeated repository metadata without changing variant order or provenance.
const groups = [];
const groupIds = new Map();
const rows = index.map(
  ({ id, precision, weight_size_bytes, file_count, ...shared }) => {
    const key = JSON.stringify(shared);
    if (!groupIds.has(key)) {
      groupIds.set(key, groups.length);
      groups.push(shared);
    }
    return [groupIds.get(key), id, precision, weight_size_bytes, file_count];
  },
);
writeFileSync("public/data/analysis.json", JSON.stringify({ groups, rows }));

const summaries = {};
const byCheckpoint = new Map();
for (const v of variants) {
  if (!byCheckpoint.has(v.checkpoint_id)) byCheckpoint.set(v.checkpoint_id, []);
  byCheckpoint.get(v.checkpoint_id).push(v);
}
for (const m of models) {
  const group = byCheckpoint.get(m.id) ?? [];
  const sizes = group
    .map((v) => v.weight_size_bytes.value)
    .filter((v) => v !== null);
  summaries[m.id] = {
    formats: [...new Set(group.map((v) => v.format))].sort(),
    count: group.length,
    minWeight: sizes.length ? Math.min(...sizes) : null,
    precisions: [
      ...new Set(group.map((v) => v.precision.value).filter(Boolean)),
    ],
  };
  writeFileSync(
    "public/data/models/" + m.id.replaceAll("/", "--") + ".json",
    JSON.stringify(group),
  );
}
writeFileSync("src/lib/summaries.generated.json", JSON.stringify(summaries));
console.log(
  `Prepared ${slimModels.length} checkpoints, ${index.length} variant index entries and ${slimHardware.length} hardware records.`,
);
import "./public-api.mjs";
