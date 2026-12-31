import type { Variant } from "./index.ts";

type Row = [
  number,
  string,
  Variant["precision"],
  Variant["weight_size_bytes"],
  number,
];
type Group = Omit<
  Variant,
  "id" | "precision" | "weight_size_bytes" | "file_count"
>;

export function expandInventory({
  groups,
  rows,
}: {
  groups: Group[];
  rows: Row[];
}): Variant[] {
  return rows.map(([key, id, precision, weight_size_bytes, file_count]) => {
    const shared = groups[key];
    if (!shared) throw new Error("Missing inventory group");
    return { ...shared, id, precision, weight_size_bytes, file_count };
  });
}
