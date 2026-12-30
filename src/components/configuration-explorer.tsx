import { useMemo, useState } from "react";
import {
  allocationScenario,
  assess,
  downloadBytes,
  GiB,
  precisionBits,
  runtimeSupport,
  FIT_LABELS,
} from "../engine/index";
import type { Model, Profile, Variant } from "../engine/index";

function size(n: number | null) {
  return n === null
    ? "Unknown"
    : n > 0 && n < 0.01
      ? "<0.01 GiB"
      : n.toFixed(2) + " GiB";
}

export function AllocationReference({ runtime }: { runtime: string }) {
  const scenario = allocationScenario(runtime);
  if (!scenario) return null;
  return (
    <p className="result-note">
      <a href={scenario.source} target="_blank" rel="noreferrer">
        {scenario.runtime} {scenario.version} reference ↗
      </a>{" "}
      · {scenario.method} {scenario.limitations} Overall fit remains unknown.
    </p>
  );
}

function Breakdown({
  model,
  variant,
  profile,
}: {
  model: Model;
  variant: Variant;
  profile: Profile;
}) {
  const a = assess(model, variant, profile);
  const support = runtimeSupport(profile.runtime, variant.format, profile);
  const download = downloadBytes(variant);
  const bits = precisionBits(variant);
  const memory =
    a.status === "Unknown"
      ? "Unknown"
      : a.status === "Incompatible"
        ? "No confirmed fit"
        : "Estimated fit";
  const backend = profile.mode === "cpu" ? "cpu" : profile.backend;
  const facts = [
    ["Runtime path", profile.runtime + " · " + backend],
    ["Configuration", a.status + " · " + FIT_LABELS[a.fit]],
    ["Memory feasibility", memory],
    [
      "Context",
      profile.context +
        " requested / " +
        (model.context_length.value ?? "unknown") +
        " model limit",
    ],
    ["Sequences", String(a.batch)],
    ["Weight memory", size(a.weightGiB)],
    ["KV cache", size(a.kvGiB)],
    ["Runtime allowance", size(a.runtimeGiB)],
    [
      profile.mode === "unified"
        ? "Unified pool incl. OS"
        : "System RAM incl. OS",
      size(a.ramGiB),
    ],
    [
      "Dedicated VRAM",
      profile.mode === "dedicated" ? size(a.vramGiB) : "No separate pool",
    ],
    [
      "CPU offload",
      a.offloading
        ? "CPU fallback · exact split unknown"
        : profile.mode !== "dedicated"
          ? "Not applicable"
          : profile.gpuOffload === "never"
            ? "Disabled"
            : "No split estimated",
    ],
    [
      "Files incl. companions",
      download === null ? "Unknown" : size(download / GiB),
    ],
    ["Temporary reserve", size(profile.temporaryStorageGiB ?? 0)],
    ["Storage incl. reserve", size(a.storageGiB)],
    ["Performance", "Unmeasured"],
  ];
  if (profile.workload === "vision")
    facts.push([
      "Image projector",
      variant.format === "GGUF" ? size(a.projectorGiB) : "Runtime dependent",
    ]);
  if (profile.mode === "dedicated" && profile.gpus.length > 1)
    facts.push([
      "Per GPU",
      a.perDeviceGiB.length
        ? a.perDeviceGiB.map(size).join(" / ")
        : "Split unverified",
    ]);
  return (
    <article>
      <h4>
        {variant.format} · {variant.precision.value ?? "Unknown precision"}
      </h4>
      <p>
        {support.reason}{" "}
        {profile.mode !== "cpu" && !profile.backendConfirmed
          ? "Installation unconfirmed."
          : ""}
      </p>
      {bits === null ? (
        <p>Precision unknown. Excluded from ranking.</p>
      ) : profile.weightBits !== undefined && profile.weightBits !== bits ? (
        <p>Outside the selected weight precision.</p>
      ) : null}
      <dl>
        {facts.map(([label, value]) => (
          <div key={label}>
            <dt>{label}</dt>
            <dd>{value}</dd>
          </div>
        ))}
      </dl>
      <p>{a.reasons.join(" ")}</p>
      <a
        href={
          "https://huggingface.co/" +
          variant.repository +
          "/tree/" +
          variant.revision
        }
        target="_blank"
        rel="noreferrer"
      >
        {variant.repository} · {variant.revision.slice(0, 10)} ↗
      </a>
    </article>
  );
}

function Choices({
  model,
  variants,
  profile,
}: {
  model: Model;
  variants: Variant[];
  profile: Profile;
}) {
  const options = useMemo(
    () =>
      variants
        .filter((v) => v.checkpoint_id === model.id)
        .map((v) => {
          const a = assess(model, v, profile);
          return {
            v,
            status: a.status,
            feasible: ["Good", "Optimal", "Workable"].includes(a.status),
          };
        })
        .sort(
          (a, b) =>
            Number(b.feasible) - Number(a.feasible) ||
            (a.v.weight_size_bytes.value ?? Infinity) -
              (b.v.weight_size_bytes.value ?? Infinity),
        ),
    [model, variants, profile],
  );
  const [first, setFirst] = useState(0);
  const [second, setSecond] = useState(1);
  if (!options.length) return <p>No published weight inventory.</p>;
  const fits = options.filter((x) => x.feasible).length;
  return (
    <>
      <p>
        {fits} of {options.length} configurations have estimated fits before
        precision filtering. Listed by fit, then file size.
      </p>
      <div className="allocation-columns">
        {[first, second]
          .slice(0, Math.min(2, options.length))
          .map((choice, i) => (
            <div key={i}>
              <label>
                Configuration {i + 1}
                <select
                  value={choice}
                  onChange={(e) =>
                    (i ? setSecond : setFirst)(Number(e.target.value))
                  }
                >
                  {options.map(({ v, status }, index) => (
                    <option key={v.id} value={index}>
                      {status} · {v.format} · {v.precision.value ?? "Unknown"} ·{" "}
                      {v.id}
                    </option>
                  ))}
                </select>
              </label>
              <Breakdown
                model={model}
                variant={options[choice].v}
                profile={profile}
              />
            </div>
          ))}
      </div>
    </>
  );
}

export function ConfigurationExplorer({
  models,
  variants,
  profile,
  initial,
}: {
  models: Model[];
  variants: Variant[];
  profile: Profile;
  initial?: string;
}) {
  const [opened, setOpened] = useState(false);
  const [id, setId] = useState(initial ?? models[0].id);
  const model = models.find((m) => m.id === id) ?? models[0];
  return (
    <details
      className="allocation-explorer"
      onToggle={(e) => setOpened(e.currentTarget.open)}
    >
      <summary>Compare weights and inspect exclusions</summary>
      {opened && (
        <>
          <p>
            Uses your last analyzed setup. Choose any checkpoint, including
            those outside the shortlist.
          </p>
          <label>
            Inspect checkpoint
            <select value={model.id} onChange={(e) => setId(e.target.value)}>
              {models.map((m) => (
                <option key={m.id} value={m.id}>
                  {m.id}
                </option>
              ))}
            </select>
          </label>
          <Choices
            key={model.id}
            model={model}
            variants={variants}
            profile={profile}
          />
        </>
      )}
    </details>
  );
}
