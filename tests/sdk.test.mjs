import test from "node:test";
import assert from "node:assert/strict";
import fs from "node:fs";
import { spawnSync } from "node:child_process";
import { join } from "node:path";
import { tmpdir } from "node:os";
import { createHash } from "node:crypto";
import { catalogue } from "../packages/forge/dist/packages/forge/library.js";
import { rank, assess, bestPerModel } from "../src/engine/index.ts";
const read = (p) => JSON.parse(fs.readFileSync(p));
const models = read("data/models/catalogue.json"),
  variants = read("data/quantizations/variants.json"),
  api = catalogue({ models, variants });
const loq = read("data/benchmarks/loq.input.json");
const root = "out/api/v1";
test("Snapshot uses a platform-neutral gzip header", () => {
  const bytes = fs.readFileSync(root + "/snapshot.gz");
  assert.equal(bytes[9], 255);
  assert.equal(
    createHash("sha256").update(bytes).digest("hex"),
    read(root + "/index.json").revision,
  );
});
test("Stable IDs and complete static routes", () => {
  const index = read(root + "/models.json");
  assert.deepEqual(
    index.map((r) => r.id),
    models.map((r) => r.id),
  );
  for (const r of index)
    assert.equal(
      r.model,
      "models/" + createHash("sha256").update(r.id).digest("hex") + ".json",
    );
  assert.match(
    fs.readFileSync("out/about/index.html", "utf8"),
    /api\/v1\/index.json/,
  );
  assert.deepEqual(
    read(root + "/compatibility/records.json"),
    read("data/benchmarks/measurements.json"),
  );
});
test("SDK is equivalent to engine rank including LOQ with and without confirmation", () => {
  for (const backendConfirmed of [false, true]) {
    const profile = {
      ...loq.profile,
      preference: "balanced",
      backendConfirmed,
    };
    const expected = rank(models, variants, profile);
    assert.deepEqual(
      rank(models, variants, profile, "", "", true),
      bestPerModel(expected),
    );
    assert.deepEqual(api.recommendModels(profile), expected);
    if (backendConfirmed) assert.ok(expected.length);
  }
});
test("CLI snapshot install, JSON filters, assessment and failure isolation", (t) => {
  const dir = fs.mkdtempSync(join(tmpdir(), "forge test "));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const run = (args, ok = true, extra = []) => {
    const child = spawnSync(
      process.execPath,
      [...extra, "packages/forge/cli.mjs", "--cache", dir, "--json", ...args],
      { encoding: "utf8" },
    );
    assert.equal(child.status, ok ? 0 : 1, child.stderr);
    if (ok) return JSON.parse(child.stdout);
    assert.equal(child.stdout, "");
    assert.ok(child.stderr);
  };
  const meta = run(["update", "--source", root]);
  assert.equal(meta.revision, read(root + "/index.json").revision);
  const search = run([
    "search",
    "qwen",
    "--format",
    "GGUF",
    "--quant",
    "Q4_K_M",
  ]);
  const expected = models.filter(
    (m) =>
      [
        m.name,
        m.publisher,
        m.id,
        m.family.value,
        m.base_model,
        ...(m.architecture.value ?? []),
      ].some((x) => x?.toLowerCase().includes("qwen")) &&
      variants.some(
        (v) =>
          v.checkpoint_id === m.id &&
          v.format === "GGUF" &&
          v.precision.value === "Q4_K_M",
      ),
  );
  assert.ok(expected.length);
  assert.deepEqual(
    search.result.map((m) => m.id),
    expected.map((m) => m.id),
  );
  const assessed = run([
    "recommend",
    "--profile",
    "data/benchmarks/loq.input.json",
    "--variant",
    loq.variantId,
  ]);
  const v = variants.find((x) => x.id === loq.variantId);
  assert.deepEqual(
    assessed.result.assessment,
    JSON.parse(
      JSON.stringify(
        assess(api.getModel(v.checkpoint_id), v, assessed.input.profile),
      ),
    ),
  );
  assert.equal(assessed.result.assessment.status, "Unknown");
  for (const args of [
    ["recommend", "--ram", "-1"],
    ["hardware", "show", "missing"],
    ["--fake"],
    ["recommend", "--device", "rtx-3050-laptop-6", "--vram", "8"],
    ["recommend", "--manufacturer", "AMD"],
    ["recommend", "--gpu", " "],
    ["stats", "--ram", "16"],
    ["search"],
    ["recommend", "--vram", "8", "--shared"],
  ])
    run(args, false);
  const stub = join(dir, "offline.cjs");
  fs.writeFileSync(stub, "global.fetch=async()=>{throw Error('offline')}");
  run(["update"], false, ["--require", stub]);
  fs.copyFileSync(root + "/index.json", join(dir, "index.json"));
  fs.writeFileSync(join(dir, "snapshot.gz"), "bad");
  run(["update", "--source", dir], false);
  assert.equal(run(["stats"]).revision, meta.revision);
  fs.writeFileSync(join(dir, "search.index"), "broken");
  assert.deepEqual(
    run(["search", "qwen", "--format", "GGUF", "--quant", "Q4_K_M"]).result,
    search.result,
  );
  fs.writeFileSync(join(dir, "catalogue.cache"), "damaged");
  run(["stats"], false);
  run(["update", "--source", root]);
  assert.equal(run(["stats"]).revision, meta.revision);
});

test("Published layout installs offline with only the CLI, declarations, data and compiled engine", (t) => {
  const dir = fs.mkdtempSync(join(tmpdir(), "forge install "));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  const npm = (...args) => {
    const child = spawnSync(
      process.execPath,
      [
        process.env.npm_execpath,
        ...args,
        "--offline",
        "--ignore-scripts",
        "--no-audit",
        "--no-fund",
      ],
      { encoding: "utf8" },
    );
    assert.equal(child.status, 0, child.stderr);
    return child.stdout;
  };
  const pkg = read("packages/forge/package.json");
  assert.deepEqual(Object.keys(pkg.dependencies ?? {}), []);
  assert.equal(pkg.license, "MIT");
  assert.equal(
    fs.readFileSync("packages/forge/LICENSE", "utf8").replaceAll("\r", ""),
    fs.readFileSync("LICENSE", "utf8").replaceAll("\r", ""),
  );
  const [tar] = JSON.parse(
    npm("pack", "./packages/forge", "--pack-destination", dir, "--json"),
  );
  assert(
    tar.files.every((f) =>
      /^(LICENSE|README.md|package.json|cli.mjs|dist\/(data\/hardware|src\/engine|packages\/forge)\/[^/]+)$/.test(
        f.path,
      ),
    ),
  );
  npm("install", "--prefix", dir, join(dir, tar.filename));
  const probe = join(dir, "probe.mjs");
  fs.writeFileSync(
    probe,
    "import {catalogue,assess} from 'abliterated-forge'; if (typeof catalogue!=='function'||typeof assess!=='function') process.exit(1)",
  );
  const check = spawnSync(process.execPath, [probe], { encoding: "utf8" });
  assert.equal(check.status, 0, check.stderr);
  const installed = spawnSync(
    process.execPath,
    [join(dir, "node_modules", "abliterated-forge", "cli.mjs"), "--version"],
    { encoding: "utf8" },
  );
  assert.equal(installed.stdout.trim(), tar.version);
  const typed = join(dir, "consumer.mts");
  fs.writeFileSync(
    typed,
    "import {catalogue,assess,rank,selectComponent,type Profile,type Assessment,type Model,type Variant} from 'abliterated-forge'; const estimate:(m:Model,v:Variant,p:Profile)=>Assessment=assess; void [catalogue,rank,selectComponent,estimate]",
  );
  const compile = spawnSync(
    process.execPath,
    [
      "node_modules/typescript/bin/tsc",
      "--ignoreConfig",
      "--noEmit",
      "--strict",
      "--module",
      "NodeNext",
      "--target",
      "ES2023",
      typed,
    ],
    { encoding: "utf8" },
  );
  assert.equal(compile.status, 0, compile.stdout + compile.stderr);
  const prefix = join(dir, "global");
  npm("install", "--global", "--prefix", prefix, join(dir, tar.filename));
  const windows = process.platform === "win32";
  const bin = windows ? prefix : join(prefix, "bin");
  const execute = (...args) => {
    const result = spawnSync(
      windows ? "cmd.exe" : "abliterated-forge",
      windows ? ["/d", "/c", "abliterated-forge.cmd", ...args] : args,
      {
        cwd: dir,
        encoding: "utf8",
        env: {
          ...process.env,
          PATH: bin + (windows ? ";" : ":") + process.env.PATH,
        },
      },
    );
    assert.equal(result.status, 0, result.stderr);
    return JSON.parse(result.stdout);
  };
  fs.mkdirSync(join(dir, "source"));
  for (const file of ["index.json", "snapshot.gz"])
    fs.copyFileSync(join("public/api/v1", file), join(dir, "source", file));
  const update = () =>
    execute("update", "--source", "source", "--cache", "cache", "--json");
  const receipt = update();
  assert.equal(receipt.schema, "forge.cli.v1");
  assert.equal(receipt.revision, read("public/api/v1/index.json").revision);
  fs.writeFileSync(join(dir, "cache", "stats.index"), "broken");
  assert.deepEqual(
    execute("stats", "--cache", "cache", "--json").result,
    receipt.result,
  );
  update();
  assert.ok(fs.statSync(join(dir, "cache", "stats.index")).size > 64);
});

test("API v1 and CLI receipt contract", () => {
  const manifest = read(root + "/index.json");
  assert.equal(manifest.schema, "forge.catalogue.v1");
  for (const key of [
    "checkpoint",
    "variant",
    "distribution",
    "hardware",
    "runtime",
    "statistics",
    "profile",
    "assessment",
    "compatibility",
    "evidence",
  ]) {
    const path = manifest.schemas[key];
    assert.equal(
      path,
      key === "compatibility"
        ? "compatibility/schema.json"
        : "schemas/" + key + ".json",
    );
    assert.equal(read(root + "/" + path).type, "object");
  }
  for (const row of read(root + "/models.json")) {
    for (const key of [
      "id",
      "publisher",
      "name",
      "evidence",
      "model",
      "inventory",
    ])
      assert.equal(typeof row[key], "string");
    assert.equal(row.inventory, row.model.replace(/^models\//, "variants/"));
  }
  for (const v of variants)
    for (const file of v.files)
      assert.ok(file.url.includes("/resolve/" + v.revision + "/"));
});
