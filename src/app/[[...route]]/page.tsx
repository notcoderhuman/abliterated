import Forge from "../../components/forge";
import { models, categories } from "../../lib/data";
const pages = [
  "models",
  "hardware",
  "categories",
  "compare",
  "quantizations",
  "hardware-reference",
  "most-downloaded",
  "trending",
  "recent",
  "search",
  "methodology",
  "about",
  "contribute",
];
export function generateStaticParams() {
  return [
    { route: [] },
    ...pages.map((p) => ({ route: [p] })),
    ...models.map((m) => ({ route: ["models", ...m.id.split("/")] })),
    ...categories.flatMap((c) => [
      { route: ["categories", c.id] },
      ...c.subcategories.map((s) => ({ route: ["categories", c.id, s.id] })),
    ]),
  ];
}
export const dynamicParams = false;
export async function generateMetadata({
  params,
}: {
  params: Promise<{ route?: string[] }>;
}) {
  const { route = [] } = await params;
  const model =
    route[0] === "models" && route.length === 3
      ? models.find((m) => m.id === route.slice(1).join("/"))
      : null;
  return {
    title:
      model?.name ??
      (route.length
        ? route[0].replaceAll("-", " ").replace(/^./, (c) => c.toUpperCase())
        : "Discover. Compare. Run."),
  };
}
export default async function Page({
  params,
}: {
  params: Promise<{ route?: string[] }>;
}) {
  const { route = [] } = await params;
  return <Forge route={route} />;
}
