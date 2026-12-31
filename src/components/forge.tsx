"use client";
import { expandInventory } from "../engine/analysis";
import {
  ConfigurationExplorer,
  AllocationReference,
} from "./configuration-explorer";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useRef } from "react";
import { Pipeline } from "./pipeline";
import { Icon } from "./ui/icon";
import { selectComponent, updateProfile } from "../engine/profile";
import { SiteFaq } from "./site-faq";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "./ui/collapsible";
import ProximitySidebar from "./ui/proximity-sidebar";
import SiteProximitySidebar from "./ui/site-proximity-sidebar";
import {
  Breadcrumb,
  BreadcrumbList,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from "./ui/breadcrumb";
import { Badge } from "./ui/badge";
import { AnimatedShinyText } from "./ui/animated-shiny-text";
import {
  InputGroup,
  InputGroupAddon,
  InputGroupInput,
  InputGroupText,
} from "./ui/input-group";
import { AnimatedThemeToggler } from "./ui/animated-theme-toggler";
import NumberFlow from "@number-flow/react";
import { Button } from "./ui/button";
import { useEffect, useMemo, useState } from "react";
import * as Dialog from "@radix-ui/react-dialog";
import {
  allocationScenario,
  assess,
  rank,
  compatibleCategories,
  GiB,
  FIT_LABELS,
  runtimes,
} from "../engine/index";
import type {
  Model,
  Variant,
  Profile,
  Recommendation,
  Assessment,
} from "../engine/index";
import {
  models,
  categories,
  hardware,
  summary,
  summaries,
  repo,
  modelHref,
  formatNumber,
  parameters,
} from "../lib/data";

const methodologySections = [
  { id: "discovery", label: "Discovery" },
  { id: "evidence-levels", label: "Evidence levels" },
  { id: "memory-estimates", label: "Memory estimates" },
  { id: "statistics", label: "Statistics" },
  { id: "privacy", label: "Your setup" },
];
const initialHardwareProfile: Profile = {
  os: "linux",
  cpuArchitecture: "x86_64",
  ramGiB: 32,
  storageGiB: 100,
  mode: "dedicated",
  backend: "cuda",
  runtime: "llama.cpp",
  gpus: [{ manufacturer: "NVIDIA", vramGiB: 12 }],
  context: 4096,
  preference: "balanced",
  backendConfirmed: false,
  multiGpuConfirmed: false,
  osReserveGiB: 4,
  gpuReserveGiB: 1,
};
function Stat({ value, label }: { value: number; label: string }) {
  const [shown, setShown] = useState(value);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setShown(value);
      return;
    }
    setShown(0);
    const frame = requestAnimationFrame(() => setShown(value));
    return () => cancelAnimationFrame(frame);
  }, [value]);
  return (
    <div className="stat">
      <span className="stat-number" aria-hidden="true">
        <NumberFlow value={shown} />
      </span>
      <span className="sr-only">{formatNumber(value)}</span>
      <span>{label}</span>
    </div>
  );
}
function FlowNumber({ value }: { value: number | null | undefined }) {
  return value == null ? (
    "Unknown"
  ) : (
    <NumberFlow value={value} locales="en-US" />
  );
}
function FlowMemory({ value }: { value: number | null | undefined }) {
  if (value == null) return "Unknown";
  const digits = value < 10 ? 2 : 1;
  return (
    <NumberFlow
      value={value}
      locales="en-US"
      format={{
        useGrouping: false,
        minimumFractionDigits: digits,
        maximumFractionDigits: digits,
      }}
      suffix=" GiB"
    />
  );
}
function FlowParameters({ model }: { model: Model }) {
  const value = model.parameter_count.value;
  return value == null ? (
    "Unknown"
  ) : (
    <NumberFlow
      value={value / 1e9}
      locales="en-US"
      format={{
        useGrouping: false,
        minimumFractionDigits: 1,
        maximumFractionDigits: 1,
      }}
      suffix="B"
    />
  );
}
function Status({ value }: { value: string }) {
  return (
    <Badge variant="outline" className={"status " + value.toLowerCase()}>
      <i />
      {value}
    </Badge>
  );
}
function FactCell({ label, value }: { label: string; value: React.ReactNode }) {
  return (
    <div className="fact">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}
function Field({
  label,
  children,
  id,
}: {
  label: string;
  children: React.ReactNode;
  id?: string;
}) {
  return (
    <label id={id} className="field">
      <span>{label}</span>
      {children}
    </label>
  );
}

// Ephemeral workspace data never leaves this browser tab.
let draft: { profile: Profile; compare: string[]; search: string } | undefined;
export default function Forge({ route }: { route: string[] }) {
  const view = route[0] ?? "home";
  const selectedModel =
    view === "models" && route.length === 3
      ? models.find((m) => m.id === route.slice(1).join("/"))
      : undefined;
  const [query, setQuery] = useState("");
  const [category, setCategory] = useState(
    view === "categories" ? (route[1] ?? "") : "",
  );
  const [subcategory, setSubcategory] = useState(route[2] ?? "");
  const [sort, setSort] = useState(
    view === "most-downloaded"
      ? "downloads"
      : view === "recent"
        ? "recent"
        : view === "trending"
          ? "trending"
          : "name",
  );
  const [format, setFormat] = useState("");
  const [publisher, setPublisher] = useState("");
  const [license, setLicense] = useState("");
  const [evidence, setEvidence] = useState("");
  const [taskSource, setTaskSource] = useState("");
  const [maxMemory, setMaxMemory] = useState("");
  const [profile, setProfile] = useState<Profile>(initialHardwareProfile);
  const [basic, setBasic] = useState(false);
  const [variants, setVariants] = useState<Variant[]>([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [analysisId, setAnalysisId] = useState(0);
  const [results, setResults] = useState<Recommendation[] | null>(null);
  const [analysisProfile, setAnalysisProfile] = useState<Profile | null>(null);
  const [compare, setCompare] = useState<string[]>([]);
  const [compareOpen, setCompareOpen] = useState(false);
  const [notice, setNotice] = useState("");
  const [limit, setLimit] = useState(12);
  const [filtersReady, setFiltersReady] = useState(false);
  useEffect(() => {
    const q = new URLSearchParams(window.location.search);
    if (draft) {
      setProfile({ ...draft.profile, backendConfirmed: false });
      setCompare(draft.compare);
    }
    setQuery(
      q.get("q") ??
        (view === "models" && !selectedModel && !q.size
          ? (draft?.search ?? "")
          : ""),
    );
    setFormat(q.get("format") ?? "");
    setPublisher(q.get("publisher") ?? "");
    setLicense(q.get("license") ?? "");
    setEvidence(q.get("evidence") ?? "");
    setTaskSource(q.get("taskSource") ?? "");
    setMaxMemory(q.get("maxWeight") ?? "");
    if (q.has("subcategory")) setSubcategory(q.get("subcategory") ?? "");
    if (q.has("category")) setCategory(q.get("category") ?? "");
    if (q.has("sort")) setSort(q.get("sort") ?? "name");
    if (q.has("compare"))
      setCompare(
        (q.get("compare") ?? "")
          .split(",")
          .filter((id) => models.some((m) => m.id === id))
          .slice(0, 4),
      );
    setFiltersReady(true);
  }, []);
  useEffect(() => {
    if (filtersReady)
      draft = {
        profile,
        compare,
        search:
          view === "models" && !selectedModel ? query : (draft?.search ?? ""),
      };
  }, [filtersReady, profile, compare, query, view, selectedModel]);
  useEffect(() => {
    if (!selectedModel && view !== "quantizations") return;
    const controller = new AbortController();
    setBusy(true);
    fetch(
      selectedModel
        ? "/data/models/" + selectedModel.id.replaceAll("/", "--") + ".json"
        : "/data/variants-index.json",
      { signal: controller.signal },
    )
      .then((r) => {
        if (!r.ok) throw new Error("Catalogue inventory could not be loaded.");
        return r.json();
      })
      .then(setVariants)
      .catch((e) => {
        if (e.name !== "AbortError") setError(e.message);
      })
      .finally(() => setBusy(false));
    return () => controller.abort();
  }, [selectedModel, view]);
  function selectCompare(id: string) {
    setCompare((ids) =>
      ids.includes(id)
        ? ids.filter((x) => x !== id)
        : ids.length < 4
          ? [...ids, id]
          : ids,
    );
  }
  function update<K extends keyof Profile>(key: K, value: Profile[K]) {
    setProfile((p) => updateProfile(p, key, value));
  }
  async function analyze(e: React.FormEvent) {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      let vs = variants;
      if (!vs.length) {
        const response = await fetch("/data/analysis.json");
        if (!response.ok)
          throw new Error(
            "Unable to load the published inventory. Please retry.",
          );
        vs = expandInventory(await response.json());
        setVariants(vs);
      }
      const p = {
        ...profile,
        basic,
        allocationVersion: basic ? undefined : profile.allocationVersion,
      };
      setResults(rank(models, vs, p, "", "", true));
      setAnalysisProfile(p);
      setAnalysisId((n) => n + 1);
      setLimit(12);
      setNotice(
        "Analysis complete. Results use estimates, not measured performance.",
      );
    } catch (e) {
      setError(
        e instanceof Error ? e.message : "Analysis failed. Please retry.",
      );
    } finally {
      setBusy(false);
    }
  }
  function saveSetup() {
    try {
      localStorage.setItem("forge-hardware", JSON.stringify(profile));
      setNotice("Hardware setup saved on this device only.");
    } catch {
      setNotice("Your browser could not save this setup.");
    }
  }
  function loadSetup() {
    try {
      const saved = JSON.parse(
        localStorage.getItem("forge-hardware") ?? "null",
      );
      if (
        !saved ||
        !Array.isArray(saved.gpus) ||
        typeof saved.ramGiB !== "number"
      )
        throw Error();
      setProfile({
        ...initialHardwareProfile,
        ...saved,
        allocationVersion: undefined,
        backendConfirmed: false,
        multiGpuConfirmed: false,
      });
      setNotice(
        "Saved setup restored. Review it and reconfirm the installed backend before analyzing.",
      );
    } catch {
      setNotice("No valid saved setup is available on this device.");
    }
  }
  function shareFilters() {
    const filterSearchParams = new URLSearchParams();
    if (query) filterSearchParams.set("q", query);
    if (category) filterSearchParams.set("category", category);
    if (subcategory) filterSearchParams.set("subcategory", subcategory);
    if (format) filterSearchParams.set("format", format);
    if (publisher) filterSearchParams.set("publisher", publisher);
    if (license) filterSearchParams.set("license", license);
    if (evidence) filterSearchParams.set("evidence", evidence);
    if (taskSource) filterSearchParams.set("taskSource", taskSource);
    if (maxMemory) filterSearchParams.set("maxWeight", maxMemory);
    filterSearchParams.set("sort", sort === "recommended" ? "name" : sort);
    const url =
      window.location.origin +
      window.location.pathname +
      "?" +
      filterSearchParams;
    window.history.replaceState(null, "", url);
    navigator.clipboard
      ?.writeText(url)
      .then(() =>
        setNotice("Filter link copied. Hardware information is not included."),
      )
      .catch(() =>
        setNotice(
          "Filters are saved in the address bar. Copy the URL to share.",
        ),
      );
  }
  const ranked = useMemo(() => results ?? [], [results]);
  const resultMap = useMemo(
    () => new Map(ranked.map((r) => [r.model.id, r])),
    [ranked],
  );
  const activeCategories = results
    ? compatibleCategories(results)
    : categories.map((c) => c.id);
  // Static catalogue data stays unchanged for the life of this page.
  const hasQuery = Boolean(query);
  const searchText = useMemo(
    () =>
      hasQuery
        ? models.map((m) =>
            [
              m.id,
              m.base_model,
              m.family.value,
              m.architecture.value?.join(" "),
              parameters(m),
              ...m.capabilities.map((c) => c.category + " " + c.subcategory),
              ...summaries[m.id].formats,
              ...summaries[m.id].precisions,
            ]
              .join(" ")
              .toLowerCase(),
          )
        : [],
    [hasQuery],
  );
  const filtered = useMemo(() => {
    const needle = query.toLowerCase();
    let list = models.filter((m, index) => {
      return (
        (!needle || searchText[index].includes(needle)) &&
        ((!category && !taskSource) ||
          m.capabilities.some(
            (c) =>
              (!category || c.category === category) &&
              (!taskSource || c.provenance === taskSource) &&
              (!subcategory || c.subcategory === subcategory),
          )) &&
        (!format || summaries[m.id].formats.includes(format)) &&
        (!publisher || m.publisher === publisher) &&
        (!license || m.license.value === license) &&
        (!evidence || m.abliteration.status === evidence) &&
        (!maxMemory ||
          (summaries[m.id].minWeight ?? Infinity) / GiB <= Number(maxMemory)) &&
        (!results || resultMap.has(m.id))
      );
    });
    if (view === "trending")
      list = list.filter((m) => m.statistics.trending_score !== null);
    return list.sort((a, b) =>
      sort === "downloads"
        ? (b.statistics.downloads_30d ?? -1) -
          (a.statistics.downloads_30d ?? -1)
        : sort === "likes"
          ? (b.statistics.likes ?? -1) - (a.statistics.likes ?? -1)
          : sort === "memory"
            ? (summaries[a.id].minWeight ?? Infinity) -
                (summaries[b.id].minWeight ?? Infinity) || 0
            : sort === "parameters"
              ? (b.parameter_count.value ?? 0) - (a.parameter_count.value ?? 0)
              : sort === "recent"
                ? b.abliteration.reviewed_at.localeCompare(
                    a.abliteration.reviewed_at,
                  )
                : sort === "updated"
                  ? (b.last_modified ?? "").localeCompare(a.last_modified ?? "")
                  : sort === "trending"
                    ? (b.statistics.trending_score ?? -1) -
                      (a.statistics.trending_score ?? -1)
                    : sort === "recommended"
                      ? (resultMap.get(b.id)?.score ?? 0) -
                        (resultMap.get(a.id)?.score ?? 0)
                      : a.name.localeCompare(b.name),
    );
  }, [
    searchText,
    query,
    category,
    subcategory,
    format,
    publisher,
    license,
    evidence,
    taskSource,
    maxMemory,
    results,
    resultMap,
    sort,
    view,
  ]);
  const compared = models.filter((m) => compare.includes(m.id));
  const isCatalogue =
    [
      "home",
      "hardware",
      "models",
      "search",
      "most-downloaded",
      "recent",
      "trending",
    ].includes(view) && !selectedModel;
  const currentCategory = categories.find((c) => c.id === category);

  function comparison() {
    return compared.length ? (
      <>
        {compared.length > 1 && (
          <p className="comparison-scroll-hint">
            Scroll horizontally to compare checkpoints
          </p>
        )}
        <div
          className="comparison-grid"
          tabIndex={0}
          role="region"
          aria-label="Checkpoint comparison; scroll horizontally for more"
          style={{
            gridTemplateColumns: `repeat(${compared.length},minmax(230px,1fr))`,
          }}
        >
          {compared.map((m) => (
            <article className="comparison-card" key={m.id}>
              <Button
                variant="outline"
                aria-label={"Remove " + m.name + " from comparison"}
                onClick={() => selectCompare(m.id)}
              >
                Remove
              </Button>
              <span className="mono">{m.publisher}</span>
              <h3>
                <Link prefetch={false} href={modelHref(m)}>
                  {m.name}
                </Link>
              </h3>
              <Status value="Publisher-claimed" />
              <FactCell
                label="Parameters / architecture"
                value={
                  <>
                    <FlowParameters model={m} /> / {m.family.value}
                  </>
                }
              />
              <FactCell
                label="Documented context"
                value={
                  <>
                    <FlowNumber value={m.context_length.value} /> tokens
                  </>
                }
              />
              <FactCell
                label="Actual formats"
                value={summaries[m.id].formats.join(", ")}
              />
              <FactCell
                label="Smallest weight group"
                value={
                  <FlowMemory
                    value={
                      summaries[m.id].minWeight === null
                        ? null
                        : summaries[m.id].minWeight! / GiB
                    }
                  />
                }
              />
              <FactCell
                label="RAM / VRAM / speed"
                value="Configuration-dependent / unmeasured"
              />
              <FactCell
                label="Checkpoint benchmark"
                value="No validated measurement"
              />
              <FactCell label="License" value={m.license.value ?? "Unknown"} />
              <FactCell
                label="Downloads · 30 days"
                value={<FlowNumber value={m.statistics.downloads_30d} />}
              />
              <FactCell
                label="Abliteration method"
                value={m.abliteration.method}
              />
              <p>
                {m.capabilities
                  .map((c) => c.subcategory.replaceAll("-", " "))
                  .join(", ")}{" "}
                <small>
                  —{" "}
                  {m.capabilities.some(
                    (c) => c.provenance === "publisher-reported",
                  )
                    ? "includes publisher task claims"
                    : "inherited task evidence"}
                </small>
              </p>
              <Link
                prefetch={false}
                className="text-link"
                href={m.abliteration.evidence_url}
              >
                Read source evidence ↗
              </Link>
            </article>
          ))}
        </div>
      </>
    ) : (
      <div className="empty">
        <Icon name="compare" />
        <h3>Build your comparison.</h3>
        <p>Select up to four checkpoints above.</p>
      </div>
    );
  }
  function table(list: Model[]) {
    return (
      <div className="table-scroll">
        <table className="model-table">
          <thead>
            <tr>
              <th className="selection-col">
                <span className="sr-only">Compare</span>
              </th>
              <th>MODEL / PUBLISHER</th>
              <th>PARAMETERS</th>
              <th>FORMATS</th>
              <th>{results ? "ESTIMATED FIT" : "WEIGHTS FROM"}</th>
              <th>
                DOWNLOADS <span>30D</span>
              </th>
              <th>
                <span className="sr-only">Details</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {list.map((m) => {
              const r = resultMap.get(m.id);
              return (
                <tr key={m.id}>
                  <td>
                    <input
                      disabled={
                        !filtersReady ||
                        (!compare.includes(m.id) && compare.length >= 4)
                      }
                      type="checkbox"
                      aria-label={"Compare " + m.name}
                      checked={compare.includes(m.id)}
                      onChange={() => selectCompare(m.id)}
                    />
                  </td>
                  <td>
                    <Link
                      prefetch={false}
                      className="model-name"
                      href={modelHref(m)}
                    >
                      {m.name}
                    </Link>
                    <span className="model-meta">
                      {m.publisher}
                      <span className="dot-separator">·</span>
                      <Badge variant="outline" className="evidence-label">
                        Publisher-claimed
                      </Badge>
                    </span>
                  </td>
                  <td className="mono">
                    <FlowParameters model={m} />
                    <small>
                      {m.density.value === "moe" ? "MoE · total" : "Dense"}
                    </small>
                  </td>
                  <td>
                    <div className="format-tags">
                      {summaries[m.id].formats.slice(0, 3).map((f) => (
                        <Badge variant="outline" key={f}>
                          {f}
                        </Badge>
                      ))}
                    </div>
                  </td>
                  <td>
                    {r ? (
                      <>
                        <Status value={r.assessment.status} />
                        <small>{FIT_LABELS[r.assessment.fit]}</small>
                        <small>
                          {r.variant.format} · {r.variant.precision.value} ·{" "}
                          <FlowMemory value={r.assessment.weightGiB} /> weights
                        </small>
                      </>
                    ) : (
                      <>
                        <span className="mono">
                          <FlowMemory
                            value={
                              summaries[m.id].minWeight === null
                                ? null
                                : summaries[m.id].minWeight! / GiB
                            }
                          />
                        </span>
                        <small>File size, not RAM</small>
                      </>
                    )}
                  </td>
                  <td className="mono">
                    <FlowNumber value={m.statistics.downloads_30d} />
                    <small>
                      <FlowNumber value={m.statistics.likes} /> likes
                    </small>
                  </td>
                  <td>
                    <Link
                      prefetch={false}
                      className="icon-link"
                      aria-label={"View " + m.name}
                      href={modelHref(m)}
                    >
                      <Icon name="arrow" />
                    </Link>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    );
  }
  function catalogue() {
    return (
      <section className="catalogue-section" id="catalogue">
        <div className="section-heading">
          <div>
            <p className="eyebrow">THE COLLECTION</p>
            <h2>
              {results
                ? "Matched to your setup"
                : view === "most-downloaded"
                  ? "Most downloaded"
                  : view === "recent"
                    ? "Recently reviewed"
                    : view === "trending"
                      ? "Trending models"
                      : "Explore the catalogue"}{" "}
              <span className="count-badge">
                <NumberFlow value={filtered.length} />
              </span>
            </h2>
          </div>
          <Link prefetch={false} className="text-link" href="/categories/">
            Browse categories <Icon name="arrow" />
          </Link>
        </div>
        <div className="toolbar">
          <InputGroup className="search-box">
            <InputGroupAddon>
              <Icon name="search" />
            </InputGroupAddon>
            <InputGroupInput
              disabled={!filtersReady}
              aria-label="Search models"
              placeholder="Search models, publishers, tasks or formats…"
              value={query}
              onChange={(e) => {
                setQuery(e.target.value);
                setLimit(12);
              }}
            />
            <InputGroupAddon align="inline-end" aria-hidden="true">
              <InputGroupText>
                <NumberFlow value={filtered.length} />{" "}
                {filtered.length === 1 ? "result" : "results"}
              </InputGroupText>
            </InputGroupAddon>
          </InputGroup>
          <select
            disabled={!filtersReady}
            aria-label="Sort models"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="name">Model name</option>
            <option value="recommended" disabled={!results}>
              Recommended for setup
            </option>
            <option value="downloads">Most downloaded</option>
            <option value="likes">Most liked</option>
            <option value="memory">Lowest weight size</option>
            <option value="parameters">Most parameters</option>
            <option value="recent">Recently reviewed</option>
            <option value="updated">Recently updated</option>
            <option value="trending">Trending score</option>
          </select>
          <Button
            disabled={!filtersReady}
            variant="outline"
            className="button quiet"
            onClick={shareFilters}
          >
            Share filters ↗
          </Button>
        </div>
        <div className="filter-row">
          <select
            disabled={!filtersReady}
            aria-label="Category"
            value={category}
            onChange={(e) => {
              setCategory(e.target.value);
              setSubcategory("");
            }}
          >
            <option value="">All categories</option>
            {categories
              .filter((c) => activeCategories.includes(c.id))
              .map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
          </select>
          <select
            disabled={!filtersReady}
            aria-label="Format"
            value={format}
            onChange={(e) => setFormat(e.target.value)}
          >
            <option value="">All formats</option>
            {[
              ...new Set(Object.values(summaries).flatMap((s) => s.formats)),
            ].map((f) => (
              <option key={f}>{f}</option>
            ))}
          </select>
          <select
            disabled={!filtersReady}
            aria-label="Evidence status"
            value={evidence}
            onChange={(e) => setEvidence(e.target.value)}
          >
            <option value="">All accepted evidence</option>
            <option value="publisher-claimed">Publisher-claimed</option>
            <option value="verified">Independently verified</option>
          </select>
          <details className="advanced-filters">
            <summary>More filters +</summary>
            <div>
              <Field label="Task evidence">
                <select
                  disabled={!filtersReady}
                  aria-label="Task evidence"
                  value={taskSource}
                  onChange={(e) => setTaskSource(e.target.value)}
                >
                  <option value="">All task sources</option>
                  <option value="publisher-reported">
                    Checkpoint publisher
                  </option>
                  <option value="base-model-inherited">
                    Inherited from base
                  </option>
                </select>
              </Field>
              <Field label="Publisher">
                <select
                  disabled={!filtersReady}
                  value={publisher}
                  onChange={(e) => setPublisher(e.target.value)}
                >
                  <option value="">All publishers</option>
                  {[...new Set(models.map((m) => m.publisher))].map((p) => (
                    <option key={p}>{p}</option>
                  ))}
                </select>
              </Field>
              <Field label="License">
                <select
                  disabled={!filtersReady}
                  value={license}
                  onChange={(e) => setLicense(e.target.value)}
                >
                  <option value="">All licenses</option>
                  {[
                    ...new Set(
                      models
                        .map((m) => m.license.value)
                        .filter((s): s is string => !!s),
                    ),
                  ].map((p) => (
                    <option key={p}>{p}</option>
                  ))}
                </select>
              </Field>
              <Field label="Maximum weight size (GiB)">
                <input
                  disabled={!filtersReady}
                  type="number"
                  min="0"
                  value={maxMemory}
                  onChange={(e) => setMaxMemory(e.target.value)}
                />
              </Field>
            </div>
          </details>
          {results && (
            <button
              disabled={!filtersReady}
              className="text-link"
              onClick={() => {
                setResults(null);
                setAnalysisProfile(null);
              }}
            >
              Clear hardware filter ×
            </button>
          )}
        </div>
        {results && (
          <p className="result-note">
            Using <FlowNumber value={analysisProfile?.ramGiB} /> GiB RAM ·{" "}
            <FlowNumber value={analysisProfile?.context} /> context ·{" "}
            {analysisProfile?.preference} preference. Edit and analyze again to
            update results. Unknown or incompatible configurations are omitted.
          </p>
        )}
        {results && analysisProfile && view === "hardware" && (
          <ConfigurationExplorer
            key={analysisId}
            initial={ranked[0]?.model.id}
            profile={analysisProfile}
            models={models}
            variants={variants}
          />
        )}
        {view === "trending" && (
          <p className="notice">
            Trending scores are unavailable in this snapshot. Download counts
            are not presented as a substitute.
          </p>
        )}
        {filtered.length ? (
          table(filtered.slice(0, limit))
        ) : (
          <div className="empty">
            <Icon name="search" />
            <h3>
              {results
                ? "No supported fit found."
                : "No matching reviewed models."}
            </h3>
            <p>
              {results
                ? "Check backend confirmation, memory and context. Unsupported formats or modalities return Unknown; this does not prove they cannot run."
                : "Try broader filters. Empty categories are research gaps, not invented entries."}
            </p>
            <Button
              disabled={!filtersReady}
              className="button"
              onClick={() => {
                setQuery("");
                setCategory("");
                setSubcategory("");
                setFormat("");
                setEvidence("");
                setTaskSource("");
                setPublisher("");
                setLicense("");
                setMaxMemory("");
              }}
            >
              Reset catalogue filters
            </Button>
          </div>
        )}
        <div className="table-footer">
          <span>
            <FlowNumber value={Math.min(limit, filtered.length)} /> of{" "}
            <FlowNumber value={filtered.length} /> checkpoints ·
            repository-level statistics
          </span>
          {filtered.length > limit && (
            <button
              disabled={!filtersReady}
              className="text-link"
              onClick={() => setLimit((n) => n + 12)}
            >
              Load 12 more ↓
            </button>
          )}
          <Link prefetch={false} href={repo + "/tree/main/data"}>
            Inspect the dataset ↗
          </Link>
        </div>
        {results && ranked.length > 0 && (
          <div className="recommendation-notes">
            <h3>Why these configurations?</h3>
            {ranked.slice(0, 3).map((r) => (
              <details key={r.model.id}>
                <summary>
                  {r.model.name} · {r.variant.precision.value}
                </summary>
                <p>
                  <strong>{FIT_LABELS[r.assessment.fit]}</strong>
                  {r.assessment.supportLevel &&
                    r.assessment.supportLevel !== "native" &&
                    ` · ${r.assessment.supportLevel} runtime support`}
                </p>
                <p>{r.rankingExplanation}</p>
                <p>{r.assessment.reasons.join(" ")}</p>
                <div className="fact-grid">
                  <FactCell
                    label="Estimated RAM incl. reserve"
                    value={<FlowMemory value={r.assessment.ramGiB} />}
                  />
                  <FactCell
                    label="Estimated VRAM incl. reserve"
                    value={<FlowMemory value={r.assessment.vramGiB} />}
                  />
                  <FactCell
                    label="KV cache"
                    value={<FlowMemory value={r.assessment.kvGiB} />}
                  />
                </div>
                <Link
                  prefetch={false}
                  href={
                    "https://huggingface.co/" +
                    r.variant.repository +
                    "/tree/" +
                    r.variant.revision
                  }
                >
                  Open this exact weight configuration ↗
                </Link>
              </details>
            ))}
          </div>
        )}
      </section>
    );
  }

  function hardwareForm() {
    return (
      <form id="setup" onSubmit={analyze} className="hardware-panel">
        <div className="panel-top">
          <span className="panel-icon">
            <Icon name="chip" />
          </span>
          <div>
            <h2>Your hardware. Your shortlist.</h2>
            <p>Private, in-browser estimates.</p>
          </div>
          <span className="live-dot" title="Calculations run locally" />
        </div>
        <div className="mode-switch" aria-label="Configuration detail">
          <button
            disabled={!filtersReady}
            type="button"
            className={!basic ? "selected" : ""}
            onClick={() => setBasic(false)}
          >
            Detailed setup
          </button>
          <button
            disabled={!filtersReady}
            type="button"
            className={basic ? "selected" : ""}
            onClick={() => {
              setBasic(true);
              setProfile((p) => ({
                ...p,
                mode: "cpu",
                backend: "cpu",
                backendConfirmed: false,
                multiGpuConfirmed: false,
              }));
            }}
          >
            Basic · CPU estimate
          </button>
        </div>
        <p className="sample-note">
          Sample values below. Enter your actual hardware; nothing is
          auto-detected.
        </p>
        <h3 className="setup-heading">System and runtime</h3>
        <div className="form-grid">
          <Field label="Operating system">
            <select
              disabled={!filtersReady}
              value={profile.os}
              onChange={(e) => update("os", e.target.value)}
            >
              <option value="linux">Linux</option>
              <option value="windows">Windows</option>
              <option value="macos">macOS</option>
              <option value="android">Android</option>
              <option value="ios">iOS / iPadOS · unknown support</option>
            </select>
          </Field>
          <Field label="System RAM · GiB">
            <input
              disabled={!filtersReady}
              type="number"
              min="1"
              step="1"
              required
              value={profile.ramGiB}
              onChange={(e) => update("ramGiB", Number(e.target.value))}
            />
          </Field>
          {!basic && (
            <>
              <Field label="Compute path">
                <select
                  disabled={!filtersReady}
                  value={profile.mode}
                  onChange={(e) => {
                    const mode = e.target.value as Profile["mode"];
                    setProfile((p) => ({
                      ...p,
                      mode,
                      backend:
                        mode === "cpu"
                          ? "cpu"
                          : mode === "unified"
                            ? "metal"
                            : "cuda",
                      backendConfirmed: false,
                      multiGpuConfirmed: false,
                    }));
                  }}
                >
                  <option value="dedicated">Dedicated GPU</option>
                  <option value="unified">Unified memory</option>
                  <option value="cpu">CPU only</option>
                </select>
              </Field>
              <Field label="CPU architecture">
                <select
                  disabled={!filtersReady}
                  value={profile.cpuArchitecture}
                  onChange={(e) => update("cpuArchitecture", e.target.value)}
                >
                  <option value="x86_64">x86-64 · Intel / AMD</option>
                  <option value="arm64">ARM64 · Apple / ARM</option>
                  <option value="other">Other / unknown</option>
                </select>
              </Field>
            </>
          )}
          {!basic && (
            <Field label="Find a documented component">
              <input
                disabled={!filtersReady}
                list="hardware-list"
                placeholder="RTX 4090, M1 Max, Ryzen…"
                onChange={(e) => {
                  const h = hardware.find((h) => h.name === e.target.value);
                  if (!h) return;
                  setProfile((p) => selectComponent(p, h));
                }}
              />
              <datalist id="hardware-list">
                {hardware.map((h) => (
                  <option key={h.id} value={h.name} />
                ))}
              </datalist>
            </Field>
          )}
          {!basic && (
            <Field label="Inference runtime">
              <select
                disabled={!filtersReady}
                value={profile.runtime}
                onChange={(e) => update("runtime", e.target.value)}
              >
                {runtimes.map((rt) => (
                  <option key={rt.id} value={rt.id}>
                    {rt.name} · {rt.formats.join(", ")}
                    {rt.estimator ? "" : " · no full estimate"}
                  </option>
                ))}
              </select>
            </Field>
          )}
        </div>
        {profile.mode === "dedicated" && !basic && (
          <div className="gpu-fields">
            {profile.gpus.map((g, i) => (
              <div className="form-grid gpu-row" key={i}>
                <Field label={"GPU " + (i + 1) + " manufacturer"}>
                  <select
                    disabled={!filtersReady}
                    value={g.manufacturer}
                    onChange={(e) =>
                      update(
                        "gpus",
                        profile.gpus.map((x, n) =>
                          n === i ? { ...x, manufacturer: e.target.value } : x,
                        ),
                      )
                    }
                  >
                    <option>NVIDIA</option>
                    <option>AMD</option>
                    <option>Intel</option>
                    <option>Other</option>
                  </select>
                </Field>
                <Field label={"GPU " + (i + 1) + " VRAM · GiB"}>
                  <input
                    disabled={!filtersReady || g.sharedMemory}
                    type="number"
                    min="1"
                    required
                    value={g.vramGiB}
                    onChange={(e) =>
                      update(
                        "gpus",
                        profile.gpus.map((x, n) =>
                          n === i
                            ? { ...x, vramGiB: Number(e.target.value) }
                            : x,
                        ),
                      )
                    }
                  />
                </Field>
                <label className="check-label">
                  <input
                    type="checkbox"
                    disabled={!filtersReady}
                    checked={g.sharedMemory ?? false}
                    onChange={(e) =>
                      update(
                        "gpus",
                        profile.gpus.map((x, n) =>
                          n === i
                            ? { ...x, sharedMemory: e.target.checked }
                            : x,
                        ),
                      )
                    }
                  />
                  GPU {i + 1} uses shared system RAM
                </label>
                {g.sharedMemory && (
                  <p>
                    Shared RAM cannot count as dedicated VRAM. Choose CPU for a
                    memory estimate.
                  </p>
                )}
                {i > 0 && (
                  <button
                    disabled={!filtersReady}
                    type="button"
                    className="text-link"
                    onClick={() =>
                      update(
                        "gpus",
                        profile.gpus.filter((_, n) => i !== n),
                      )
                    }
                  >
                    Remove GPU {i + 1}
                  </button>
                )}
              </div>
            ))}
            <button
              disabled={!filtersReady}
              type="button"
              className="text-link"
              onClick={() =>
                update("gpus", [
                  ...profile.gpus,
                  { manufacturer: "NVIDIA", vramGiB: 12 },
                ])
              }
            >
              + Add another GPU
            </button>
          </div>
        )}
        <h3 className="setup-heading">Inference settings</h3>
        <div className="form-grid">
          <Field label="Desired context · tokens">
            <input
              disabled={!filtersReady}
              type="number"
              min="1"
              step="1"
              required
              value={profile.context}
              onChange={(e) => update("context", Number(e.target.value))}
            />
          </Field>
          <Field label="Available storage · GiB">
            <input
              disabled={!filtersReady}
              type="number"
              min="0"
              required
              value={profile.storageGiB ?? ""}
              onChange={(e) =>
                update(
                  "storageGiB",
                  e.target.value === "" ? null : Number(e.target.value),
                )
              }
            />
          </Field>
          <Field label="Temporary storage reserve · GiB">
            <input
              disabled={!filtersReady}
              type="number"
              min="0"
              step="any"
              placeholder="Optional"
              value={profile.temporaryStorageGiB ?? ""}
              onChange={(e) =>
                update(
                  "temporaryStorageGiB",
                  e.target.value === "" ? undefined : Number(e.target.value),
                )
              }
            />
          </Field>
        </div>
        {!basic && (
          <div className="form-grid">
            <Field label="Workload">
              <select
                disabled={!filtersReady}
                value={profile.workload ?? "text"}
                onChange={(e) =>
                  update("workload", e.target.value as Profile["workload"])
                }
              >
                <option value="text">Text chat / generation</option>
                <option value="vision">Image input · adds projector</option>
              </select>
            </Field>
            <Field label="Concurrent sequences">
              <input
                disabled={!filtersReady}
                type="number"
                min="1"
                max="256"
                step="1"
                value={profile.batch ?? 1}
                onChange={(e) => update("batch", Number(e.target.value))}
              />
            </Field>
            <Field label="KV cache precision">
              <select
                disabled={!filtersReady}
                value={profile.kvCacheBits ?? 16}
                onChange={(e) =>
                  update(
                    "kvCacheBits",
                    Number(e.target.value) as Profile["kvCacheBits"],
                  )
                }
              >
                <option value="16">F16 · default</option>
                <option value="8">8-bit · GGUF runtimes</option>
                <option value="4">4-bit · GGUF runtimes</option>
              </select>
            </Field>
            {profile.mode === "dedicated" && (
              <Field label="GPU offloading">
                <select
                  disabled={!filtersReady}
                  value={profile.gpuOffload ?? "auto"}
                  onChange={(e) =>
                    update(
                      "gpuOffload",
                      e.target.value as Profile["gpuOffload"],
                    )
                  }
                >
                  <option value="auto">Allow CPU offloading</option>
                  <option value="never">GPU only</option>
                </select>
              </Field>
            )}
          </div>
        )}
        {!basic && profile.mode !== "cpu" && (
          <>
            <Field label="Accelerator backend">
              <select
                disabled={!filtersReady}
                value={profile.backend}
                onChange={(e) => {
                  update("backend", e.target.value);
                  update("backendConfirmed", false);
                }}
              >
                <option value="cuda">CUDA · NVIDIA</option>
                <option value="rocm">ROCm / HIP · AMD</option>
                <option value="vulkan">Vulkan</option>
                <option value="sycl">SYCL · Intel</option>
                <option value="metal">Metal · Apple</option>
                <option value="mps">PyTorch MPS · Apple</option>
              </select>
            </Field>
            <label className="check-label">
              <input
                disabled={!filtersReady}
                type="checkbox"
                checked={profile.backendConfirmed}
                onChange={(e) => update("backendConfirmed", e.target.checked)}
              />
              My runtime lists this backend and the selected devices. Without
              confirmation, GPU fits may be Unknown and omitted from matches. If
              unsure, try the Basic CPU estimate.
            </label>
            {profile.gpus.length > 1 && profile.mode === "dedicated" && (
              <label className="check-label">
                <input
                  disabled={!filtersReady}
                  type="checkbox"
                  checked={profile.multiGpuConfirmed}
                  onChange={(e) =>
                    update("multiGpuConfirmed", e.target.checked)
                  }
                />
                I have confirmed my runtime splits the model across these GPUs
                (layer split or tensor parallel).
              </label>
            )}
          </>
        )}
        <div className="form-grid">
          <Field label="Weight precision">
            <select
              disabled={!filtersReady}
              value={profile.weightBits ?? ""}
              onChange={(e) =>
                update(
                  "weightBits",
                  e.target.value ? Number(e.target.value) : undefined,
                )
              }
            >
              <option value="">Any documented precision</option>
              {[2, 3, 4, 5, 6, 8, 16, 32].map((n) => (
                <option key={n} value={n}>
                  {n}-bit
                </option>
              ))}
            </select>
          </Field>
        </div>
        <AllocationReference runtime={profile.runtime} />
        {!basic &&
          ["onnxruntime-genai", "openvino", "llama-android"].includes(
            profile.runtime,
          ) && (
            <label>
              <input
                type="checkbox"
                checked={Boolean(profile.allocationVersion)}
                disabled={!filtersReady}
                onChange={(e) =>
                  update(
                    "allocationVersion",
                    e.target.checked
                      ? allocationScenario(profile.runtime)?.version
                      : undefined,
                  )
                }
              />
              Use this exact version and cache scenario for a partial estimate
            </label>
          )}
        <fieldset className="preferences">
          <legend>Optimize for</legend>
          {(["quality", "balanced", "speed", "memory"] as const).map((mode) => (
            <label
              key={mode}
              className={profile.preference === mode ? "selected" : ""}
            >
              <input
                disabled={!filtersReady}
                type="radio"
                name="preference"
                checked={profile.preference === mode}
                onChange={() => update("preference", mode)}
              />
              {mode === "quality"
                ? "Quality"
                : mode === "speed"
                  ? "Speed"
                  : mode === "memory"
                    ? "Memory"
                    : "Balanced"}
            </label>
          ))}
        </fieldset>
        <details className="reserves">
          <summary>Memory reserves & saved setup</summary>
          <div className="form-grid">
            <Field label="OS reserve · GiB">
              <input
                disabled={!filtersReady}
                type="number"
                min="0"
                step="0.5"
                value={profile.osReserveGiB}
                onChange={(e) => update("osReserveGiB", Number(e.target.value))}
              />
            </Field>
            <Field label="Per-GPU reserve · GiB">
              <input
                disabled={!filtersReady}
                type="number"
                min="0"
                step="0.5"
                value={profile.gpuReserveGiB}
                onChange={(e) =>
                  update("gpuReserveGiB", Number(e.target.value))
                }
              />
            </Field>
          </div>
          <button
            disabled={!filtersReady}
            type="button"
            className="text-link"
            onClick={saveSetup}
          >
            Save on this device
          </button>
          <button
            disabled={!filtersReady}
            type="button"
            className="text-link"
            onClick={loadSetup}
          >
            Restore saved setup
          </button>
        </details>
        <Button
          disabled={!filtersReady || busy}
          className="button primary analyze"

          type="submit"
        >
          <Icon name="chip" />
          {busy ? "Analyzing configurations…" : "Find models for your hardware"}
          <Icon name="arrow" />
        </Button>
        <p className="form-footnote">
          <span>◇ No account. No hardware uploads.</span>
          <Link prefetch={false} href="/methodology/">
            How estimates work ↗
          </Link>
        </p>
      </form>
    );
  }

  function modelDetail(m: Model) {
    const rows = variants.filter((v) => v.checkpoint_id === m.id);
    return (
      <>
        <Breadcrumb className="breadcrumb">
          <BreadcrumbList>
            <BreadcrumbItem>
              <BreadcrumbLink href="/models/">All models</BreadcrumbLink>
            </BreadcrumbItem>
            <BreadcrumbSeparator />
            <BreadcrumbItem>
              <span>{m.publisher}</span>
            </BreadcrumbItem>
            <BreadcrumbSeparator />
            <BreadcrumbItem>
              <BreadcrumbPage>{m.name}</BreadcrumbPage>
            </BreadcrumbItem>
          </BreadcrumbList>
        </Breadcrumb>
        <section className="detail-header">
          <p className="eyebrow">CHECKPOINT RECORD</p>
          <h1>{m.name}</h1>
          <div className="detail-actions">
            <Status value="Publisher-claimed" />
            <span>
              {m.family.value} · {m.density.value}
            </span>
            <Link
              prefetch={false}
              className="button primary"
              href={m.source_url}
            >
              Open checkpoint ↗
            </Link>
            <Button
              disabled={!filtersReady}
              className="button"
              onClick={() => selectCompare(m.id)}
            >
              {compare.includes(m.id)
                ? "Remove from comparison"
                : "Add to comparison"}
            </Button>
          </div>
        </section>
        <div className="fact-grid four">
          <FactCell
            label="Total parameters"
            value={<FlowParameters model={m} />}
          />
          <FactCell
            label="Documented context"
            value={<FlowNumber value={m.context_length.value} />}
          />
          <FactCell
            label="Downloads · 30 days"
            value={<FlowNumber value={m.statistics.downloads_30d} />}
          />
          <FactCell
            label="License"
            value={m.license.value ?? "Unknown · check publisher"}
          />
        </div>
        <div id="model-evidence" className="detail-columns">
          <article className="paper">
            <p className="eyebrow">PROVENANCE</p>
            <h2>Evidence before assumptions.</h2>
            <p>{m.abliteration.summary}</p>
            <dl>
              <dt>Method</dt>
              <dd>{m.abliteration.method}</dd>
              <dt>Base checkpoint</dt>
              <dd>
                <Link
                  prefetch={false}
                  href={"https://huggingface.co/" + m.base_model}
                >
                  {m.base_model} ↗
                </Link>
              </dd>
              <dt>Reviewed revision</dt>
              <dd className="mono break">{m.revision}</dd>
              <dt>Reviewed</dt>
              <dd>{m.abliteration.reviewed_at.slice(0, 10)}</dd>
            </dl>
            <Link
              prefetch={false}
              className="text-link"
              href={m.abliteration.evidence_url}
            >
              Read pinned evidence ↗
            </Link>
            {m.notes.map((n) => (
              <p className="notice" key={n}>
                {n}
              </p>
            ))}
          </article>
          <article className="paper">
            <p className="eyebrow">CAPABILITY RECORD</p>
            <h2>What is documented.</h2>
            {m.capabilities.map((c) => (
              <div className="capability" key={c.subcategory}>
                <strong>{c.subcategory.replaceAll("-", " ")}</strong>
                <span>{c.provenance}</span>
                <p>{c.note}</p>
              </div>
            ))}
            <p>
              Validated checkpoint benchmarks and inference speed:{" "}
              <strong>Unknown</strong>. Base-model scores are not transferred to
              this derivative.
            </p>
            <p>
              Statistics retrieved {m.statistics.retrieved_at.slice(0, 10)}.
              Counts refer to the checkpoint repository.
            </p>
          </article>
        </div>
        <section className="paper">
          <div className="section-heading">
            <div>
              <p className="eyebrow">ACTUAL PUBLISHED FILES</p>
              <h2 id="model-files">Choose a weight configuration.</h2>
            </div>
            <Link prefetch={false} className="text-link" href="/hardware/">
              Estimate hardware fit →
            </Link>
          </div>
          <p>
            File sizes are not runtime RAM/VRAM. Download all shards in a group
            and inspect companion files. Review license and gated-access
            requirements before use.
          </p>
          {busy ? (
            <p role="status">Loading revision-pinned inventories…</p>
          ) : (
            <VariantTable items={rows} />
          )}
          <details>
            <summary>Local installation guidance</summary>
            <p>
              Install an established runtime from its official documentation.
              For a GGUF configuration, download every listed weight shard at
              the pinned revision, then select the first shard through your
              runtime’s model loader. Set context explicitly and check actual
              memory use. Do not execute custom repository code by default.
            </p>
            <Link
              prefetch={false}
              href="https://github.com/ggml-org/llama.cpp/blob/master/docs/build.md"
            >
              Official llama.cpp installation and backend documentation ↗
            </Link>
          </details>
        </section>
      </>
    );
  }

  return (
    <>
      {" "}
      <main tabIndex={-1} id="main" className="typeset typeset-forge">
        <div className="mobile-brand" data-not-typeset>
          <Link prefetch={false} href="/">
            <img
              src="/assets/abliterated-forge.svg"
              alt="Abliterated Forge"
              width="250"
              height="30"
            />
          </Link>
          <nav aria-label="Mobile navigation">
            <Link prefetch={false} href="/models/">
              Models
            </Link>
            <Link prefetch={false} href="/hardware/">
              Hardware
            </Link>
            <Link prefetch={false} href="/compare/">
              Compare
            </Link>
            <Link prefetch={false} href="/categories/">
              Categories
            </Link>
          </nav>
        </div>
        <SiteProximitySidebar
          view={view}
          selectedModel={!!selectedModel}
          currentCategory={!!currentCategory}
        />
        {view === "home" && (
          <>
            <section className="hero">
              <div className="hero-copy">
                <p className="eyebrow">
                  <span className="small-dot" />
                  INDEPENDENT CATALOGUE · OPEN SOURCE
                </p>
                <h1>
                  Open weights.
                  <br />
                  Clear evidence.
                  <br />
                  <em>Your hardware.</em>
                </h1>
                <p className="hero-description">
                  Explore abliterated checkpoints, compare weight files and
                  estimate what fits your machine. Publisher claims are distinct
                  from independent verification.
                </p>
                <div className="hero-links">
                  <Link
                    prefetch={false}
                    className="button dark discover"
                    href="#hardware-finder"
                  >
                    <AnimatedShinyText>Find my model</AnimatedShinyText>{" "}
                    <Icon name="arrow" />
                  </Link>
                  <Link prefetch={false} className="text-link" href="/models/">
                    Explore all models ↗
                  </Link>
                </div>
              </div>
              <Pipeline />{" "}
            </section>
            <section className="stats-strip" aria-label="Catalogue statistics">
              <Stat value={summary.checkpoints} label="Reviewed checkpoints" />
              <Stat value={summary.variants} label="Weight configurations" />
              <Stat value={summary.candidates} label="Candidates discovered" />
              <Stat
                value={summary.independently_verified}
                label="Independently verified"
              />
            </section>
            <section className="finder-section" id="hardware-finder">
              <div className="finder-intro">
                <p className="eyebrow">START WITH YOUR MACHINE</p>
                <h2>
                  Less searching.
                  <br />
                  More understanding.
                </h2>
                <p>
                  Memory is only the beginning. We account for context, cache,
                  runtime reserves and how your devices share the work.
                </p>
                <ol>
                  <li>
                    <span>01</span>
                    <div>
                      <strong>Describe your setup</strong>
                      <p>Use a sourced component or enter your own.</p>
                    </div>
                  </li>
                  <li>
                    <span>02</span>
                    <div>
                      <strong>Choose your trade-off</strong>
                      <p>Quality, balanced, or speed-oriented estimates.</p>
                    </div>
                  </li>
                  <li>
                    <span>03</span>
                    <div>
                      <strong>Inspect the evidence</strong>
                      <p>
                        See why a configuration fits—and what remains unknown.
                      </p>
                    </div>
                  </li>
                </ol>
                <Link
                  prefetch={false}
                  className="text-link"
                  href="/methodology/"
                >
                  Read the methodology ↗
                </Link>
              </div>
              {hardwareForm()}
            </section>
          </>
        )}
        {view === "hardware" && (
          <>
            <div className="page-heading">
              <p className="eyebrow">HARDWARE FINDER</p>
              <h1>A model that fits your machine.</h1>
              <p>
                Enter the actual configuration. Estimates stay on this device
                and never become performance guarantees.
              </p>
            </div>
            <div className="standalone-finder">
              {hardwareForm()}
              <article id="results-guide" className="paper">
                <h2>Understand the result</h2>
                {[
                  [
                    "Good",
                    "Estimated accelerated fit with comfortable headroom.",
                  ],
                  [
                    "Workable",
                    "CPU execution, offloading, tight headroom or a multi-GPU compromise.",
                  ],
                  ["Incompatible", "A known required constraint fails."],
                  [
                    "Unknown",
                    "Evidence or an appropriate estimator is missing.",
                  ],
                ].map(([s, d]) => (
                  <div className="status-explainer" key={s}>
                    <Status value={s} />
                    <p>{d}</p>
                  </div>
                ))}
                <p>
                  Optimal is reserved for measured configurations. None is
                  claimed in this initial dataset. Basic mode provides a
                  lower-confidence CPU estimate; GPU recommendations require
                  detailed backend confirmation.
                </p>
                <Link prefetch={false} href="/hardware-reference/">
                  View sourced hardware references →
                </Link>
              </article>
            </div>
          </>
        )}
        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}
        <div className="live-notice" role="status" aria-live="polite">
          {notice}
        </div>
        {isCatalogue && (
          <>
            {!["home", "hardware"].includes(view) && (
              <div className="page-heading">
                <p className="eyebrow">DOCUMENTED. DOWNLOADABLE. OPEN.</p>
                <h1>
                  {view === "search"
                    ? "Search the collection."
                    : view === "most-downloaded"
                      ? "What people are downloading."
                      : view === "recent"
                        ? "The latest reviewed records."
                        : view === "trending"
                          ? "Trends, when there is evidence."
                          : "A catalogue with receipts."}
                </h1>
                <p>
                  <FlowNumber value={models.length} /> initial publisher-claimed
                  checkpoints. No invented benchmarks. Browse the evidence
                  behind every record.
                </p>
              </div>
            )}
            {catalogue()}
          </>
        )}
        {selectedModel && modelDetail(selectedModel)}
        {view === "categories" && (
          <>
            <div className="page-heading">
              <p className="eyebrow">TASK EXPLORER</p>
              <h1>
                {currentCategory?.name ?? "Start with what you want to do."}
              </h1>
              <p>
                Categories are populated only where documented tasks support the
                assignment. Empty areas remain visible research gaps.
              </p>
            </div>
            {currentCategory ? (
              <>
                <div className="category-chips">
                  <button
                    disabled={!filtersReady}
                    className={!subcategory ? "selected" : ""}
                    onClick={() => setSubcategory("")}
                  >
                    All {currentCategory.name}
                  </button>
                  {currentCategory.subcategories.map((s) => (
                    <Link
                      prefetch={false}
                      className={subcategory === s.id ? "selected" : ""}
                      href={
                        "/categories/" + currentCategory.id + "/" + s.id + "/"
                      }
                      key={s.id}
                    >
                      {s.name}
                    </Link>
                  ))}
                </div>
                {catalogue()}
              </>
            ) : (
              <div id="category-grid" className="category-grid">
                {categories.map((c, i) => {
                  const count = models.filter((m) =>
                    m.capabilities.some((cap) => cap.category === c.id),
                  ).length;
                  return (
                    <Link
                      prefetch={false}
                      className="category-card"
                      key={c.id}
                      href={"/categories/" + c.id + "/"}
                    >
                      <div className="category-card-top">
                        <span className="mono">
                          {String(i + 1).padStart(2, "0")}
                        </span>
                        <Icon name="arrow" />
                      </div>
                      <h2>{c.name}</h2>
                      <p>
                        {c.subcategories
                          .slice(0, 3)
                          .map((s) => s.name)
                          .join(" · ")}
                      </p>
                      <span className={count ? "category-count" : "muted"}>
                        {count ? (
                          <>
                            <FlowNumber value={count} /> reviewed checkpoints
                          </>
                        ) : (
                          "No reviewed qualifying model yet"
                        )}
                      </span>
                    </Link>
                  );
                })}
              </div>
            )}
          </>
        )}
        {view === "compare" && (
          <>
            <div className="page-heading">
              <p className="eyebrow">SIDE BY SIDE</p>
              <h1>Make the trade-offs visible.</h1>
              <p>
                Compare up to four actual checkpoints. Measured, reported and
                unknown values stay distinct.
              </p>
            </div>
            <Collapsible
              id="select-models"
              className="comparison-chooser"
              defaultOpen={compare.length === 0}
            >
              <CollapsibleTrigger className="comparison-chooser-trigger">
                <span>
                  <strong>Choose checkpoints</strong>
                  <small>Select up to four models to compare</small>
                </span>
                <span className="comparison-chooser-count">
                  {compare.length} / 4 selected{" "}
                  <span
                    className="comparison-chooser-chevron"
                    aria-hidden="true"
                  >
                    ⌄
                  </span>
                </span>
              </CollapsibleTrigger>
              <CollapsibleContent>
                <div className="comparison-picker">
                  {models.map((m) => (
                    <label key={m.id}>
                      <input
                        disabled={
                          !filtersReady ||
                          (!compare.includes(m.id) && compare.length >= 4)
                        }
                        type="checkbox"
                        checked={compare.includes(m.id)}

                        onChange={() => selectCompare(m.id)}
                      />
                      {m.name}
                    </label>
                  ))}
                </div>
                <Link
                  prefetch={false}
                  className="comparison-view-link text-link"
                  href="#comparison"
                >
                  View comparison ↓
                </Link>
              </CollapsibleContent>
            </Collapsible>
            <div id="comparison">{comparison()}</div>
          </>
        )}
        {view === "quantizations" && (
          <>
            <div className="page-heading">
              <p className="eyebrow">REAL CONFIGURATIONS</p>
              <h1>Every precision has a trade-off.</h1>
              <p>
                Compare published formats and exact file sizes. Lower precision
                may reduce quality; checkpoint-specific quality deltas and
                speeds are unknown.
              </p>
            </div>
            <Field id="configurations" label="Checkpoint">
              <select
                disabled={!filtersReady}
                value={query}
                onChange={(e) => setQuery(e.target.value)}
              >
                <option value="">All reviewed checkpoints</option>
                {models.map((m) => (
                  <option key={m.id} value={m.id}>
                    {m.name}
                  </option>
                ))}
              </select>
            </Field>
            {busy ? (
              <p role="status">Loading available configurations…</p>
            ) : (
              <VariantTable
                items={variants.filter(
                  (v) => !query || v.checkpoint_id === query,
                )}
              />
            )}
          </>
        )}
        {view === "hardware-reference" && (
          <>
            <div className="page-heading">
              <p className="eyebrow">MANUFACTURER SOURCES</p>
              <h1>Know the exact component.</h1>
              <p>
                Laptop and desktop variants are distinct. Nominal capacity is
                not free memory, and a specification is not runtime
                certification.
              </p>
            </div>
            <div id="hardware-references" className="hardware-grid">
              {hardware.map((h) => (
                <article className="paper" key={h.id}>
                  <p className="eyebrow">
                    {h.manufacturer} · {h.variant}
                  </p>
                  <h3>{h.name}</h3>
                  <FactCell
                    label={
                      h.vram_gib.value ? "Dedicated VRAM" : "Installed RAM"
                    }
                    value={
                      (h.vram_gib.value ?? h.ram_gib.value) ? (
                        <FlowMemory
                          value={h.vram_gib.value ?? h.ram_gib.value}
                        />
                      ) : (
                        "User configured"
                      )
                    }
                  />
                  <p>
                    {h.architecture.value ?? "Architecture not recorded"}
                    {h.unified_memory ? " · shared memory" : ""}
                  </p>
                  <Link prefetch={false} href={h.source}>
                    Manufacturer specification ↗
                  </Link>
                </article>
              ))}
            </div>
            <p className="notice">
              Initial reference coverage: <FlowNumber value={hardware.length} />{" "}
              components. Unlisted devices can be configured manually in the
              hardware finder.
            </p>
          </>
        )}
        {["methodology", "about", "contribute"].includes(view) && (
          <InfoPage view={view} />
        )}
        <footer className="footer">
          <div>
            <img
              src="/assets/abliterated-forge.svg"
              width="200"
              height="24"
              alt="Abliterated Forge"
            />
            <p>Discover. Compare. Run.</p>
          </div>
          <div>
            <Link prefetch={false} href="/methodology/">
              Methodology
            </Link>
            <Link prefetch={false} href="/about/">
              About
            </Link>
            <Link prefetch={false} href="/contribute/">
              Contribute
            </Link>
            <Link prefetch={false} href={repo}>
              GitHub ↗
            </Link>
          </div>
          <span>
            Created and maintained by Ayush Vij
            <br />
            <small>
              Snapshot {summary.snapshot_at.slice(0, 10)} · MIT-licensed code
            </small>
          </span>
        </footer>
      </main>
      {compare.length > 0 && view !== "compare" && (
        <div className="compare-dock">
          <span>
            <Icon name="compare" />
            <FlowNumber value={compare.length} /> selected
          </span>
          <button
            disabled={!filtersReady}
            className="button primary"
            onClick={() => setCompareOpen(true)}
          >
            Compare models →
          </button>
          <button
            disabled={!filtersReady}
            className="icon-button"
            aria-label="Clear comparison"
            onClick={() => setCompare([])}
          >
            <Icon name="close" />
          </button>
        </div>
      )}
      <Dialog.Root open={compareOpen} onOpenChange={setCompareOpen}>
        <Dialog.Portal>
          <Dialog.Overlay className="dialog-overlay" />
          <Dialog.Content className="dialog-content">
            <Dialog.Title>Compare checkpoints</Dialog.Title>
            <Dialog.Description>
              Published metadata side by side. Unknown performance values have
              not been measured.
            </Dialog.Description>
            <Dialog.Close
              className="dialog-close icon-button"
              aria-label="Close comparison"
            >
              <Icon name="close" />
            </Dialog.Close>
            {comparison()}
            <Link
              prefetch={false}
              href={
                "/compare/?compare=" + encodeURIComponent(compare.join(","))
              }
            >
              Open full comparison →
            </Link>
          </Dialog.Content>
        </Dialog.Portal>
      </Dialog.Root>
    </>
  );
}

function VariantTable({ items }: { items: Variant[] }) {
  const [format, setFormat] = useState("");
  const [variantSearch, setVariantSearch] = useState("");
  const [limit, setLimit] = useState(20);
  const list = items
    .filter(
      (v) =>
        !variantSearch.trim() ||
        [v.repository, v.checkpoint_id, ...v.files.map((f) => f.path)]
          .join(" ")
          .toLowerCase()
          .includes(variantSearch.trim().toLowerCase()),
    )
    .filter((v) => !format || v.format === format)
    .sort(
      (a, b) =>
        (a.weight_size_bytes.value ?? Infinity) -
        (b.weight_size_bytes.value ?? Infinity),
    );
  return (
    <>
      <div className="variant-toolbar">
        <input
          type="search"
          aria-label="Search weight files"
          placeholder="Repository or file name"
          value={variantSearch}
          onChange={(e) => {
            setVariantSearch(e.target.value);
            setLimit(20);
          }}
        />
        <span>
          <FlowNumber value={list.length} /> published configurations
        </span>
        <select
          aria-label="Filter weight format"
          value={format}
          onChange={(e) => {
            setFormat(e.target.value);
            setLimit(20);
          }}
        >
          <option value="">Every format</option>
          {[...new Set(items.map((v) => v.format))].map((f) => (
            <option key={f}>{f}</option>
          ))}
        </select>
      </div>
      <div className="table-scroll">
        <table className="variant-table">
          <thead>
            <tr>
              <th>FORMAT / PRECISION</th>
              <th>WEIGHT SIZE</th>
              <th>REPOSITORY / FILES</th>
              <th>ACCESS</th>
            </tr>
          </thead>
          <tbody>
            {list.slice(0, limit).map((v) => (
              <tr key={v.id}>
                <td>
                  <strong>{v.precision.value ?? "Unknown precision"}</strong>
                  <small>{v.format}</small>
                </td>
                <td className="mono">
                  <FlowMemory
                    value={
                      v.weight_size_bytes.value === null
                        ? null
                        : v.weight_size_bytes.value / GiB
                    }
                  />
                </td>
                <td>
                  <Link
                    prefetch={false}
                    href={
                      "https://huggingface.co/" +
                      v.repository +
                      "/tree/" +
                      v.revision
                    }
                  >
                    {v.repository} ↗
                  </Link>
                  {v.files.length === 0 && v.file_count ? (
                    <small>
                      <FlowNumber value={v.file_count} /> weight file
                      {v.file_count === 1 ? "" : "s"} ·{" "}
                      <Link
                        prefetch={false}
                        href={"/models/" + v.checkpoint_id + "/"}
                      >
                        exact links on the checkpoint page
                      </Link>
                    </small>
                  ) : (
                    <details>
                      <summary>
                        <FlowNumber value={v.files.length} /> weight file
                        {v.files.length === 1 ? "" : "s"} · exact links
                      </summary>
                      <ul>
                        {v.files.map((f) => (
                          <li key={f.url}>
                            <Link prefetch={false} href={f.url}>
                              {f.path}
                            </Link>
                            <small>
                              <FlowMemory
                                value={
                                  f.size_bytes === null
                                    ? null
                                    : f.size_bytes / GiB
                                }
                              />
                            </small>
                          </li>
                        ))}
                      </ul>
                      {v.companion_files.length > 0 && (
                        <p>
                          <FlowNumber value={v.companion_files.length} />{" "}
                          companion files are listed in the pinned repository.
                        </p>
                      )}
                      {v.optional_projector_files.length > 0 && (
                        <p>
                          Projector files also exist; choose the image-input
                          workload in the hardware finder to include them.
                        </p>
                      )}
                    </details>
                  )}
                </td>
                <td>
                  {v.gated ? "Gated access" : "Public inventory"}
                  <small>{v.license ?? "License: check source"}</small>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
      {list.length > limit && (
        <button
          className="button load-more"
          onClick={() => setLimit((n) => n + 20)}
        >
          Show 20 more configurations ↓
        </button>
      )}
      {!list.length && (
        <p className="empty">
          No published configuration matches this selection.
        </p>
      )}
    </>
  );
}

function InfoPage({ view }: { view: string }) {
  return (
    <article className="info-page typeset typeset-forge">
      {view === "methodology" && (
        <div data-not-typeset>
          <ProximitySidebar sections={methodologySections} />
        </div>
      )}
      <p className="eyebrow">
        {view === "methodology"
          ? "HOW THE FORGE WORKS"
          : view === "about"
            ? "THE PROJECT"
            : "OPEN RESEARCH, BETTER TOGETHER"}
      </p>
      <h1>
        {view === "methodology"
          ? "Evidence is the foundation."
          : view === "about"
            ? "A clearer map of open models."
            : "Help make the catalogue better."}
      </h1>
      {view === "methodology" ? (
        <>
          <p className="lede">
            A useful recommendation starts with knowing what is documented, what
            is estimated, and what nobody has measured.
          </p>
          <h2 id="discovery">Discovery is not acceptance.</h2>
          <p>
            Paginated public searches found{" "}
            <FlowNumber value={summary.candidates} /> candidates. The initial
            review accepted <FlowNumber value={summary.checkpoints} />{" "}
            checkpoints with publisher documentation of weight-space
            abliteration. Names, tags and uncensored marketing alone are
            insufficient.
          </p>
          <h2 id="evidence-levels">Three levels of evidence.</h2>
          <p>
            <strong>Verified</strong> needs independent checkpoint-specific
            evidence. <strong>Publisher-claimed</strong> means the publisher
            describes modifying weights, but independent verification is
            unavailable. <strong>Unverified</strong> candidates are excluded
            from public recommendations. Currently no checkpoint is
            independently verified.
          </p>
          <h2 id="memory-estimates">Memory is a calculation, not a promise.</h2>
          <p>
            Weights use actual published file sizes. Decoder KV cache uses
            checkpoint-specific layer count, KV heads, head dimension and
            context. Estimates assume one sequence and F16 cache, plus explicit
            runtime and OS reserves. MoE keeps total expert weights resident.
            Unified memory is counted once; multi-GPU memory is checked per
            device.
          </p>
          <p>
            Only supported decoder-only GGUF architectures in llama.cpp have an
            initial estimator. Other formats, multimodal workloads and unknown
            devices return Unknown. Quality and speed preferences use
            transparent precision, memory and accelerator-residency heuristics.
            No tokens-per-second or intelligence score is fabricated.
          </p>
          <h2 id="statistics">Statistics with their scope intact.</h2>
          <p>
            Downloads are rolling 30-day repository observations, not unique
            users or per-file counts. File inventories were checked at pinned
            revisions; full weight payloads were not downloaded or executed.
            Base-model benchmark scores are not attributed to derivatives.
          </p>
          <h2 id="privacy">Your setup stays with you.</h2>
          <p>
            Hardware analysis runs in your browser. No accounts, paid AI APIs,
            analytics or hardware uploads are used. Saving a setup is an
            explicit action and stores it only on this device.
          </p>
        </>
      ) : view === "about" ? (
        <>
          <p className="lede">
            Abliterated Forge is an open-source, hardware-aware discovery
            catalogue created and maintained by Ayush Vij (@notcoderhuman).
          </p>
          <h2>Developer access</h2>
          <p>
            Install the{" "}
            <a href="https://www.npmjs.com/package/abliterated-forge">
              CLI from npm
            </a>{" "}
            with <code>npm install -g abliterated-forge</code>, then run{" "}
            <code>abliterated-forge update</code>.
          </p>
          <p>
            Explore the <a href="/api/v1/index.json">read-only API v1</a>,{" "}
            <a href="/api/v1/compatibility/schema.json">compatibility schema</a>{" "}
            and{" "}
            <a href={repo + "/blob/main/docs/developers.md"}>
              offline CLI guide
            </a>
            . Check individual model licenses before reuse.
          </p>
          <p>
            The project connects documented abliterated checkpoints to real
            weight configurations and conservative hardware estimates. The
            website and GitHub catalogue use the same validated JSON dataset.
          </p>
          <h2 id="principles">Built to be questioned.</h2>
          <p>
            Every entry points back to evidence. Unknowns stay visible. Empty
            categories are not filled with unrelated models. This is an initial
            research collection with substantial remaining review work, not an
            exhaustive inventory or a safety certification.
          </p>
          <Link prefetch={false} className="button primary" href={repo}>
            Explore the source →
          </Link>
          <SiteFaq />
        </>
      ) : (
        <>
          <p className="lede">
            Bring a source, a reproducible measurement, or a careful correction.
          </p>
          <h2 id="submit-checkpoint">Submit a checkpoint</h2>
          <p>
            Include its canonical repository, immutable revision, base
            checkpoint, documented weight-space modification, license and
            capability evidence. Quantizations need a direct source relationship
            and complete file groups.
          </p>
          <h2 id="add-hardware">Add hardware or benchmarks</h2>
          <p>
            Use manufacturer specifications for exact components. Benchmarks
            must identify the tested checkpoint, quantization, hardware,
            runtime, context, date and evaluation method. Mark unavailable
            details as unknown.
          </p>
          <h2 id="review">Review before publishing</h2>
          <p>
            Discovery creates candidates. Evidence review determines acceptance.
            Automated refreshes propose draft pull requests; they do not approve
            candidates or merge themselves.
          </p>
          <Link
            prefetch={false}
            className="button primary"
            href={repo + "/issues/new/choose"}
          >
            Open a contribution →
          </Link>
        </>
      )}
      <div className="source-links">
        <Link prefetch={false} href={repo + "/blob/main/docs/methodology.md"}>
          Full methodology ↗
        </Link>
        <Link prefetch={false} href={repo + "/blob/main/docs/coverage.md"}>
          Coverage and limitations ↗
        </Link>
        <Link prefetch={false} href={repo + "/blob/main/CONTRIBUTING.md"}>
          Contribution guide ↗
        </Link>
        <Link
          prefetch={false}
          href={repo + "/blob/main/docs/hardware/memory-methodology.md"}
        >
          Memory formulas and assumptions ↗
        </Link>
      </div>
    </article>
  );
}

export function Workspace({ children }: { children: React.ReactNode }) {
  const path = usePathname() || "/";
  const segments = path.split("/").filter(Boolean);
  const view = segments[0] ?? "home";
  const selectedModel = view === "models" && segments.length === 3;
  useEffect(() => {
    if (window.matchMedia("(max-width:640px)").matches) {
      const nav = document.querySelector<HTMLElement>(".sidebar nav");
      const active = nav?.querySelector<HTMLElement>('a[aria-current="page"]');
      if (nav && active) nav.scrollLeft = active.offsetLeft - nav.offsetLeft;
    }
  }, [view]);
  const [theme, setTheme] = useState("light");
  useEffect(() => {
    try {
      const saved = localStorage.getItem("forge-theme");
      const t =
        saved ??
        (window.matchMedia("(prefers-color-scheme: dark)").matches
          ? "dark"
          : "light");
      setTheme(t);
      document.documentElement.dataset.theme = t;
    } catch {}
  }, []);
  function toggleTheme() {
    const t = theme === "light" ? "dark" : "light";
    setTheme(t);
    document.documentElement.dataset.theme = t;
    try {
      localStorage.setItem("forge-theme", t);
    } catch {}
  }

  const previous = useRef(path);
  useEffect(() => {
    if (previous.current !== path) {
      previous.current = path;
      document.getElementById("main")?.focus({ preventScroll: true });
    }
  }, [path]);
  return (
    <div className="app-shell">
      <Link prefetch={false} className="skip-link" href="#main">
        Skip to content
      </Link>
      <aside className="sidebar">
        <Link
          prefetch={false}
          href="/"
          className="brand"
          aria-label="Abliterated Forge home"
        >
          <img
            src="/assets/abliterated-forge.svg"
            width="244"
            height="29"
            alt="Abliterated Forge"
          />
        </Link>
        <div className="brand-caption">DISCOVER. COMPARE. RUN.</div>
        <nav aria-label="Main navigation">
          <span className="nav-label">WORKSPACE</span>
          {[
            ["home", "/", "grid", "Overview"],
            ["models", "/models/", "search", "Model catalogue"],
            ["hardware", "/hardware/", "chip", "Hardware finder"],
            ["categories", "/categories/", "grid", "Categories"],
            ["compare", "/compare/", "compare", "Compare models"],
          ].map(([id, url, icon, label]) => (
            <Link
              prefetch={false}
              className={view === id ? "active" : ""}
              aria-current={view === id ? "page" : undefined}
              href={url}
              key={id}
            >
              <Icon name={icon} />
              {label}
              {id === "models" && (
                <span className="nav-count">
                  <FlowNumber value={models.length} />
                </span>
              )}
            </Link>
          ))}
          <span className="nav-label">RESEARCH</span>
          {[
            [
              "most-downloaded",
              "/most-downloaded/",
              "download",
              "Most downloaded",
            ],
            ["recent", "/recent/", "clock", "Recently reviewed"],
            ["quantizations", "/quantizations/", "layers", "Quantizations"],
            ["trending", "/trending/", "trend", "Trending"],
            [
              "hardware-reference",
              "/hardware-reference/",
              "server",
              "Hardware references",
            ],
            ["methodology", "/methodology/", "book", "Methodology"],
          ].map(([id, url, icon, label]) => (
            <Link
              prefetch={false}
              className={view === id ? "active" : ""}
              aria-current={view === id ? "page" : undefined}
              href={url}
              key={id}
            >
              <Icon name={icon} />
              {label}
            </Link>
          ))}
        </nav>
        <div className="sidebar-bottom">
          <div className="evidence-note">
            <span className="small-dot" />
            Evidence, not marketing.
            <p>
              Every accepted checkpoint has a source. Every unknown stays
              unknown.
            </p>
          </div>
          <Link prefetch={false} href={repo}>
            View on GitHub ↗
          </Link>
          <Link prefetch={false} href="/contribute/">
            Contribute to the catalogue
          </Link>
          <span className="owner">Built by Ayush Vij</span>
        </div>
      </aside>
      <div className="workspace">
        <header className="topbar">
          <div className="breadcrumb">
            <span className="copper-dot" />
            OPEN MODEL RESEARCH <span>/</span>
            <span>
              {selectedModel
                ? "Model record"
                : view === "home"
                  ? "Overview"
                  : view.replaceAll("-", " ")}
            </span>
          </div>
          <div className="topbar-actions">
            <Link
              prefetch={false}
              href="/search/"
              aria-label="Open catalogue search"
            >
              <Icon name="search" />
            </Link>
            <AnimatedThemeToggler
              aria-label="Toggle light and dark theme"
              className="icon-button"
              theme={theme === "dark" ? "dark" : "light"}
              onThemeChange={toggleTheme}
            />
            <Link prefetch={false} className="github-link" href={repo}>
              GitHub ↗
            </Link>
          </div>
        </header>
        {children}
      </div>
    </div>
  );
}
