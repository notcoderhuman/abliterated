import test from "node:test";
import assert from "node:assert/strict";
import { estimate, validate, checkLedger } from "../scripts/compatibility.mjs";
import scenario from "../data/benchmarks/loq.input.json" with { type: "json" };

test("LOQ simulation binds both revisions and never asserts execution", () => {
  const record = estimate(scenario);
  assert.equal(record.estimate.status, "Unknown");
  assert.equal(record.estimate.tokensPerSecond, null);
  assert.equal(record.estimate.kvGiB, 0.5);
  assert.equal(record.load, "untested");
  assert.ok(Object.values(record.metrics).every((x) => x === null));
  assert.throws(
    () => estimate({ ...scenario, revision: "0".repeat(40) }),
    /Pinned/,
  );
  assert.throws(
    () => estimate({ ...scenario, distributionRevision: "1".repeat(40) }),
    /Pinned/,
  );
  assert.throws(() => checkLedger([record]), /Estimates/);
  assert.throws(
    () =>
      validate({
        ...record,
        estimate: { ...record.estimate, status: "Optimal" },
      }),
    /replay/,
  );
  assert.throws(
    () =>
      validate({ ...record, metrics: { ...record.metrics, peakRamMiB: 1024 } }),
    /measured/,
  );
});

test("records reject altered quantization, invalid builds and mismatched hardware", () => {
  const record = estimate(scenario);
  assert.throws(
    () =>
      validate({
        ...record,
        model: { ...record.model, quantization: "other" },
      }),
    /mismatch/,
  );
  assert.throws(
    () => validate({ ...record, runtimeVersion: "latest" }),
    /Exact runtime/,
  );
  const profile = structuredClone(record.profile);
  profile.gpus[0].vramGiB = 12;
  assert.throws(() => validate({ ...record, profile }), /GPU inventory/);
  profile.mode = "unified";
  assert.throws(() => validate({ ...record, profile }), /shared memory/);
  assert.throws(
    () => validate({ ...record, date: "2026-02-31" }),
    /Invalid ISO/,
  );
});

// Schema-only objects. Never write these to the real observations ledger.
test("load failures need receipts and cannot report successful inference", () => {
  const base = estimate(scenario);
  const fixture = {
    ...base,
    kind: "measured",
    osVersion: "Fixture OS",
    instructions: "Fixture validation only",
    source: "fixture://test",
    load: "failed",
    failure: "test-only failure",
    estimate: null,
  };
  validate(fixture);
  assert.throws(() => validate({ ...fixture, source: null }), /source/);
  assert.throws(() => validate({ ...fixture, failure: null }), /failure/);
  assert.throws(
    () =>
      validate({
        ...fixture,
        metrics: { ...fixture.metrics, timeToFirstTokenMs: 1 },
      }),
    /Failed loads/,
  );
  assert.throws(() => checkLedger([fixture, fixture]), /Duplicate/);
  assert.throws(() => validate({ ...fixture, kind: "published" }), /HTTPS/);
  const external = {
    ...fixture,
    kind: "published",
    source: "https://example.invalid/fixture",
    load: "loaded",
    failure: null,
  };
  validate(external);
  assert.throws(() => checkLedger([external]), /observed metric/);
  checkLedger([
    { ...external, metrics: { ...external.metrics, peakRamMiB: 128 } },
  ]);
  assert.throws(
    () => validate({ ...external, estimate: base.estimate }),
    /calculated/,
  );
  assert.throws(
    () =>
      validate({
        ...external,
        metrics: { ...external.metrics, peakVramMiB: -1 },
      }),
    /positive/,
  );
});

test("CPU-only and unified records cannot present shared RAM as VRAM", () => {
  const record = estimate(scenario);
  const cpu = { ...scenario.profile, mode: "cpu", backend: "cpu", gpus: [] };
  for (const profile of [
    cpu,
    {
      ...cpu,
      mode: "unified",
      cpuId: "m5-pro-24",
      ramGiB: 24,
      cpuArchitecture: "arm64",
      backend: "metal",
      os: "macos",
    },
  ]) {
    const row = {
      ...record,
      profile,
      kind: "measured",
      osVersion: "Fixture OS",
      source: "fixture://test",
      instructions: "Fixture validation",
      load: "loaded",
      estimate: null,
      metrics: { ...record.metrics, peakVramMiB: 1 },
    };
    assert.throws(() => validate(row), /shared RAM/);
  }
});
