"use strict";
const $ = (id) => document.getElementById(id);
const data = JSON.parse($("snapshot").textContent);
$("snapshot").remove();
const items = new Map(data.items.map((x) => [x.id, x]));
const staged = new Map();
const fields = [
  "reviewer",
  "action",
  "parent",
  "confidence",
  "evidence",
  "notes",
];
const storageKey = "forge.review.v1";
let page = 0,
  selected,
  dirty = false,
  groupLimit = 12;
const text = (id, value) => {
  $(id).textContent = value;
};
const status = (message) => text("status", message);
function node(tag, value, container) {
  const el = document.createElement(tag);
  el.textContent = value;
  container.append(el);
  return el;
}
function option(id, key, label) {
  $(id).add(new Option(label, key));
}
function arch(x) {
  return [x.architecture].flat().filter(Boolean).length
    ? [x.architecture].flat().filter(Boolean)
    : ["Unknown"];
}
const facets = {
  publisher: (x) => [x.id.split("/")[0]],
  architecture: arch,
  missing: (x) =>
    [
      "license",
      "parameter_count",
      "architecture",
      "base_model",
      "revision",
      "weight_files",
    ].filter((key) => !x[key] || !String(x[key]).trim()),
  classification: (x) => [x.classification],
};
let currentQueue;
let currentRows = [];
function loadQueue(queue) {
  currentRows = data.items.filter((x) => {
    switch (queue) {
      case "pending":
        return x.pending;
      case "saved":
        return staged.has(x.id);
      case "restricted":
        return x.restricted;
      case "all":
        return true;
      default:
        return queue === x.classification;
    }
  });
  for (const [field, get] of Object.entries(facets)) {
    const el = $(field),
      value = el.value;
    el.replaceChildren();
    option(field, "", "All");
    const values = new Set(currentRows.flatMap(get));
    for (const v of Array.from(values).sort()) option(field, v, v);
    if (values.has(value)) el.value = value;
  }
  currentQueue = queue;
}
option("action", "", "Select a decision");
for (const [key, label] of Object.entries(data.actions))
  option("action", key, label);
function render() {
  const queue = $("queue").value;
  if (currentQueue !== queue) loadQueue(queue);
  const search = $("search").value.toLowerCase().trim();
  const filters = Object.entries(facets).filter(([name]) => $(name).value);
  const rows = currentRows.filter(
    (x) =>
      (!search || x.id.toLowerCase().includes(search)) &&
      filters.every(([k, get]) => get(x).includes($(k).value)),
  );
  page = Math.max(0, Math.min(page, Math.ceil(rows.length / 20) - 1));
  const first = page * 20;
  $("prev").disabled = !page;
  $("next").disabled = first + 20 >= rows.length;
  text(
    "count",
    rows.length
      ? first +
          1 +
          "–" +
          Math.min(rows.length, first + 20) +
          " of " +
          rows.length
      : "No matches",
  );
  $("list").replaceChildren();
  for (const x of rows.slice(first, first + 20)) {
    const button = node(
      "button",
      (staged.has(x.id) ? "✓ " : "") + x.id,
      $("list"),
    );
    if (x === selected) button.setAttribute("aria-current", "true");
    button.onclick = () => select(x);
  }
  text(
    "summary",
    data.items.filter((x) => x.pending).length.toLocaleString("en-US") +
      " pending · " +
      staged.size +
      " staged",
  );
  $("export").disabled = !staged.size;
}
for (const k of ["queue", "search", ...Object.keys(facets)])
  $(k).oninput = () => {
    page = 0;
    render();
    $("list").scrollTop = 0;
  };
for (const k of ["prev", "next"])
  $(k).onclick = () => {
    page += k === "prev" ? -1 : 1;
    render();
    $("list").scrollTop = 0;
  };
$("clear").onclick = () => {
  for (const k of ["search", ...Object.keys(facets)]) $(k).value = "";
  page = 0;
  render();
  $("list").scrollTop = 0;
};
function section(title, body) {
  const block = node("details", "", $("details"));
  node("summary", title, block);
  node("pre", JSON.stringify(body, null, 2), block);
}
function select(x, force = false) {
  if (!force && dirty && !confirm("Discard unstaged edits?")) return;
  selected = x;
  const details = $("details");
  details.replaceChildren();
  text("name", x.id);
  text("target", x.id);
  if (
    [x.previous, x.lineage, x.manifest].some(
      (v) => v?.revision && v.revision !== x.revision,
    )
  )
    node(
      "p",
      "Earlier evidence references another revision. Recheck before proposing a decision.",
      details,
    );
  const link = node(
    "a",
    x.revision
      ? "Open pinned model card ↗"
      : "Repository only · no verified revision",
    details,
  );
  link.id = "source";
  if (!x.restricted) {
    link.href = x.source;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
  }
  const dl = node("dl", "", details);
  for (const [name, value] of Object.entries({
    Classification: x.classification,
    Inspection: x.lane,
    Revision: x.revision,
    "Base model": x.base_model,
    "Declared relation": x.base_model_relation,
    "Indexed parent": x.lineage?.parent,
    Confidence: x.lineage?.confidence,
    Architecture: x.architecture,
    Parameters: x.parameter_count,
    License: x.license,
    Formats: x.formats,
    "Weight files": x.weight_files,
    "Access error": x.error,
  })) {
    if (name === "Access error" && !value) continue;
    node("dt", name, dl);
    node(
      "dd",
      (Array.isArray(value) ? value.join(", ") : value) || "Unknown",
      dl,
    );
  }
  if (x.parents.length) {
    node("h3", "Parent references", details);
    for (const parent of x.parents) {
      const row = node(
        "p",
        parent.accepted ? "Catalogued · " : "Unconfirmed · ",
        details,
      );
      if (parent.revision) {
        const a = node(
          "a",
          parent.id + " @ " + parent.revision.slice(0, 10),
          row,
        );
        a.href =
          "https://huggingface.co/" + parent.id + "/tree/" + parent.revision;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
      } else node("span", parent.id + " · no local pin", row);
    }
    node("small", "Inventory revisions do not prove ancestry.", details);
  }
  node("h3", "Evidence signals", details);
  node(
    "p",
    x.previous.reason || x.error || "No previous decision recorded.",
    details,
  );
  if (x.evidence_signals?.length)
    node("pre", x.evidence_signals.join("\n\n"), details);
  section("Previous decision", x.previous);
  section("Lineage checks", x.lineage || "No indexed attempt");
  section("Publisher manifest", x.manifest || "No manifest review");
  section("External references", x.references);
  section(
    "Shared payloads · " + x.duplicates.length,
    x.duplicates.map((i) => data.groups[i]),
  );
  const saved = staged.get(x.id);
  $("decision").hidden = false;
  for (const field of fields)
    $(field).value =
      saved?.[field] ??
      (field === "reviewer"
        ? $("reviewer").value
        : field === "confidence"
          ? "low"
          : "");
  for (const opt of $("action").options)
    opt.disabled = Boolean(
      opt.value &&
      ((opt.value === "restricted" && !x.restricted) ||
        (!x.revision &&
          !["restricted", "request", "defer"].includes(opt.value)) ||
        (["mirror", "conversion", "original"].includes(opt.value) &&
          !x.weight_files) ||
        (opt.value === "mirror" && !x.duplicates.length)),
    );
  $("remove").hidden = !saved;
  dirty = false;
  render();
  $("name").focus();
}
function check(row) {
  if (
    !row ||
    Object.keys(row).sort().join(",") !==
      [...fields, "id", "revision", "receipt", "source", "reviewed_at"]
        .sort()
        .join(",")
  )
    throw Error("Malformed proposal.");
  const x = items.get(row?.id);
  if (!x || ["receipt", "source", "revision"].some((k) => row[k] !== x[k]))
    throw Error("Unknown or stale proposal. Rebuild and review its source.");
  if (
    !fields.every(
      (k) => typeof row[k] === "string" && (k === "parent" || row[k].trim()),
    ) ||
    !Object.hasOwn(data.actions, row.action) ||
    !["low", "medium", "high"].includes(row.confidence) ||
    typeof row.reviewed_at !== "string" ||
    !/(Z|[+-][0-9]{2}:[0-9]{2})$/.test(row.reviewed_at) ||
    !Number.isFinite(Date.parse(row.reviewed_at))
  )
    throw Error("Enter the reviewer, evidence, decision and notes.");
  if (!x.revision && !["request", "defer", "restricted"].includes(row.action))
    throw Error("No pinned revision.");
  if (row.action === "restricted" && !x.restricted)
    throw Error("No access restriction receipt.");
  if (
    row.parent &&
    (!/^[\w.-]+\/[\w.-]+$/.test(row.parent) ||
      row.parent.split("/").some((v) => [".", ".."].includes(v)) ||
      row.parent.toLowerCase() === x.id.toLowerCase())
  )
    throw Error("Enter a distinct owner/repository.");
  if (
    ["original", "mirror", "conversion"].includes(row.action) &&
    (!row.parent || !x.weight_files || row.confidence !== "high")
  )
    throw Error("A parent, weight inventory and high confidence are required.");
  if (
    row.action === "mirror" &&
    !x.duplicates.some((i) => {
      const members = data.groups[i].members;
      return (
        members.some(
          (m) => m.repository === x.id && m.revision === x.revision,
        ) && members.some((m) => m.repository === row.parent)
      );
    })
  )
    throw Error("No matching complete payload group at this revision.");
}
const batch = () =>
  JSON.stringify(
    { schema: data.schema, decisions: [...staged.values()] },
    null,
    2,
  );
let canPersist = true;
function persist(message) {
  if (currentQueue === "saved") currentQueue = null;
  if (!canPersist) {
    status(
      message +
        " Older local drafts protected. Export this session before closing.",
    );
    render();
    return;
  }
  try {
    localStorage.setItem(storageKey, batch());
    status(message);
  } catch {
    status(message + " Local storage unavailable. Export before closing.");
  }
  render();
}
function restore(raw) {
  const value = JSON.parse(raw);
  if (value.schema !== data.schema || !Array.isArray(value.decisions))
    throw Error("Wrong proposal format.");
  const incoming = new Map();
  for (const row of value.decisions) {
    check(row);
    if (
      incoming.has(row.id) ||
      (staged.has(row.id) &&
        JSON.stringify(staged.get(row.id)) !== JSON.stringify(row))
    )
      throw Error("Duplicate or conflicting proposal. Import cancelled.");
    incoming.set(row.id, row);
  }
  for (const [key, row] of incoming) staged.set(key, row);
  return incoming.size;
}
$("decision").oninput = () => {
  dirty = true;
};
$("decision").onsubmit = (e) => {
  e.preventDefault();
  const { id, source, receipt, revision } = selected;
  const row = {
    id,
    source,
    receipt,
    revision,
    reviewed_at: new Date().toISOString(),
  };
  for (const field of fields) row[field] = $(field).value.trim();
  try {
    check(row);
  } catch (error) {
    status(error.message);
    $("status").scrollIntoView();
    return;
  }
  staged.set(id, row);
  dirty = false;
  $("remove").hidden = false;
  persist("Staged " + id + ". Export JSON for validation.");
};
$("remove").onclick = () => {
  if (!confirm("Remove this proposal?")) return;
  staged.delete(selected.id);
  select(selected, true);
  persist("Removed proposal.");
};
$("restore").onclick = () => $("file").click();
$("file").onchange = async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  try {
    if (dirty) throw Error("Stage your edits before importing.");
    const count = restore(await file.text());
    if (selected) select(selected, true);
    persist("Imported " + count + " proposals.");
  } catch (error) {
    status(error.message);
  }
  e.target.value = "";
};
$("export").onclick = () => {
  if (dirty) {
    status("Stage or discard current edits before exporting.");
    return;
  }
  const anchor = document.createElement("a");
  anchor.href = URL.createObjectURL(
    new Blob([batch()], { type: "application/json" }),
  );
  anchor.download = "forge-proposals.json";
  anchor.click();
  setTimeout(() => URL.revokeObjectURL(anchor.href), 1000);
  status("Check with python -m scripts.review_workspace --check PATH_TO_JSON");
};
function showGroups() {
  const term = $("hash").value.trim().toLowerCase();
  const matches = data.groups.filter(
    (group) =>
      !term ||
      group.hashes.some((h) => h.includes(term)) ||
      group.members.some((m) => m.repository.toLowerCase().includes(term)),
  );
  $("groups").replaceChildren();
  for (const group of matches.slice(0, groupLimit)) {
    const el = node("details", "", $("groups"));
    node(
      "summary",
      group.members[0].repository +
        " · " +
        group.members.length +
        " distributions",
      el,
    );
    node("pre", JSON.stringify(group, null, 2), el);
  }
  $("more").hidden = matches.length <= groupLimit;
  text("groupTitle", "Duplicate payload groups · " + matches.length);
}
$("hash").oninput = () => {
  groupLimit = 12;
  showGroups();
};
$("more").onclick = () => {
  groupLimit += 12;
  showGroups();
};
window.onbeforeunload = (e) => {
  if (dirty) {
    e.preventDefault();
    e.returnValue = "";
  }
};
try {
  const raw = localStorage.getItem(storageKey);
  if (raw) restore(raw);
} catch (error) {
  canPersist = false;
  status("Saved proposals unavailable: " + error.message);
}
render();
showGroups();
