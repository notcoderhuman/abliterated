"use client";
import ProximitySidebar, { type ProximitySection } from "./proximity-sidebar";

const top = { id: "main", label: "Top" };
const catalogue = [top, { id: "catalogue", label: "Catalogue" }];
const model = [
  top,
  { id: "model-evidence", label: "Evidence" },
  { id: "model-files", label: "Files" },
];
const categories = [top, { id: "category-grid", label: "Categories" }];
const pages: Record<string, ProximitySection[]> = {};
pages.home = [
  top,
  { id: "hardware-finder", label: "Hardware finder" },
  { id: "catalogue", label: "Catalogue" },
];
pages.hardware = [
  top,
  { id: "setup", label: "Your setup" },
  { id: "results-guide", label: "Results guide" },
  { id: "catalogue", label: "Catalogue" },
];
for (const view of [
  "models",
  "search",
  "most-downloaded",
  "recent",
  "trending",
])
  pages[view] = catalogue;
pages.compare = [
  top,
  { id: "select-models", label: "Select models" },
  { id: "comparison", label: "Comparison" },
];
pages.quantizations = [top, { id: "configurations", label: "Configurations" }];
pages["hardware-reference"] = [
  top,
  { id: "hardware-references", label: "References" },
];
pages.about = [top, { id: "principles", label: "Principles" }];
pages.contribute = [
  top,
  { id: "submit-checkpoint", label: "Checkpoint" },
  { id: "add-hardware", label: "Hardware" },
  { id: "review", label: "Review" },
];

export default function SiteProximitySidebar({
  view,
  selectedModel,
  currentCategory,
}: {
  view: string;
  selectedModel: boolean;
  currentCategory: boolean;
}) {
  const sections = selectedModel
    ? model
    : view === "categories"
      ? currentCategory
        ? catalogue
        : categories
      : pages[view];
  return sections ? (
    <div className="site-proximity" data-not-typeset>
      <ProximitySidebar sections={sections} />
    </div>
  ) : null;
}
