import { readFileSync, writeFileSync, mkdirSync, copyFileSync } from "node:fs";
const models = JSON.parse(readFileSync("data/models/catalogue.json", "utf8"));
const variants = JSON.parse(
  readFileSync("data/quantizations/variants.json", "utf8"),
);
mkdirSync("public/data/models", { recursive: true });
mkdirSync("public/assets", { recursive: true });
mkdirSync("src/lib", { recursive: true });
copyFileSync(
  "assets/abliterated-forge.svg",
  "public/assets/abliterated-forge.svg",
);
writeFileSync("public/data/variants.json", JSON.stringify(variants));
const summaries = {};
for (const m of models) {
  const group = variants.filter((v) => v.checkpoint_id === m.id);
  const sizes = group
    .map((v) => v.weight_size_bytes.value)
    .filter((v) => v !== null);
  summaries[m.id] = {
    formats: [...new Set(group.map((v) => v.format))].sort(),
    count: group.length,
    minWeight: Math.min(...sizes),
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
console.log("Prepared static catalogue assets from authoritative data.");
