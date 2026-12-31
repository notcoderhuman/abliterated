import {
  assess,
  rank,
  type Model,
  type Variant,
  type Profile,
} from "../../src/engine/index.js";
export * from "../../src/engine/index.js";
export { selectComponent } from "../../src/engine/profile.js";
export type Catalogue = { models: Model[]; variants: Variant[] };
export type Filters = {
  architecture?: string;
  evidence?: string;
  min?: number;
  max?: number;
  format?: string;
  quant?: string;
};
export function catalogue(data: Catalogue) {
  const byId = new Map(data.models.map((m) => [m.id, m]));
  if (
    byId.size !== data.models.length ||
    data.variants.some((v) => !byId.has(v.checkpoint_id))
  )
    throw Error("Inconsistent checkpoint identities");
  const getModel = (id: string) => {
    const m = byId.get(id);
    if (!m) throw Error("Unknown model " + id);
    return m;
  };
  const matching = ({ format, quant }: Filters) =>
    data.variants.filter(
      (v) =>
        (!format || format.toLowerCase() === v.format.toLowerCase()) &&
        (!quant || quant.toLowerCase() === v.precision.value?.toLowerCase()),
    );
  function searchModels(query = "", f: Filters = {}) {
    if (
      [f.min, f.max].some(
        (n) => n !== undefined && (!Number.isFinite(n) || n < 0),
      ) ||
      (f.min ?? 0) > (f.max ?? Infinity)
    )
      throw Error("Invalid parameter range");
    const ids =
      f.format || f.quant
        ? new Set(matching(f).map((v) => v.checkpoint_id))
        : null;
    return data.models.filter((m) => {
      const n = m.parameter_count.value;
      return (
        (!ids || ids.has(m.id)) &&
        (!f.architecture || m.architecture.value?.includes(f.architecture)) &&
        (!f.evidence || m.abliteration.status === f.evidence) &&
        (f.min === undefined || (n !== null && n >= f.min)) &&
        (f.max === undefined || (n !== null && n <= f.max)) &&
        [
          m.id,
          m.name,
          m.publisher,
          m.family.value,
          m.base_model,
          ...(m.architecture.value ?? []),
        ]
          .join(" ")
          .toLowerCase()
          .includes(query.toLowerCase())
      );
    });
  }
  return {
    getModel,
    searchModels,
    compareModels: (ids: string[]) => ids.map(getModel),
    estimateMemory: (id: string, p: Profile) => {
      const v = data.variants.find((v) => v.id === id);
      if (!v) throw Error("Unknown variant");
      return assess(getModel(v.checkpoint_id), v, p);
    },
    recommendModels: (p: Profile, f: Filters = {}) =>
      rank(searchModels("", f), matching(f), p),
  };
}
