import modelData from "./models.generated.json";
import categories from "../../data/categories/taxonomy.json";
import hardware from "./hardware.generated.json";
import summary from "../../data/statistics/summary.json";
import modelSummaries from "./summaries.generated.json";
import type { Model } from "../engine/index";
export const models = modelData as unknown as Model[];
export { categories, hardware, summary };
export const summaries = modelSummaries as Record<
  string,
  {
    formats: string[];
    count: number;
    minWeight: number | null;
    precisions: string[];
  }
>;
export const repo = "https://github.com/notcoderhuman/abliterated";
export const modelHref = (m: Model) => "/models/" + m.id + "/";
export const formatNumber = (n: number | null | undefined) =>
  n == null ? "Unknown" : n.toLocaleString("en-US");
export const memory = (n: number | null | undefined) =>
  n == null ? "Unknown" : n.toFixed(n < 10 ? 2 : 1) + " GiB";
export const parameters = (m: Model) =>
  m.parameter_count.value == null
    ? "Unknown"
    : (m.parameter_count.value / 1e9).toFixed(1) + "B";
