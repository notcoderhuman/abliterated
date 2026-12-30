import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";
import { readFileSync } from "node:fs";

const checkpointCount = JSON.parse(
  readFileSync("data/models/catalogue.json", "utf8"),
).length;

test("local fonts and real statistics render without JavaScript", async ({
  browser,
  baseURL,
}) => {
  const context = await browser.newContext({
    javaScriptEnabled: false,
    baseURL,
  });
  const page = await context.newPage();
  const externalFonts: string[] = [];
  page.on("request", (request) => {
    if (/fonts\.(googleapis|gstatic)\.com/.test(request.url()))
      externalFonts.push(request.url());
  });
  try {
    await page.goto("/");
    await expect(
      page
        .locator(".stats-strip .sr-only")
        .filter({ hasText: new RegExp(`^${checkpointCount}$`) }),
    ).toHaveCount(1);
    await page.getByRole("link", { name: /Model catalogue/ }).click();
    await expect(
      page.getByRole("textbox", { name: "Search models" }),
    ).toBeDisabled();
    await expect(page.locator(".model-table tbody tr")).toHaveCount(
      Math.min(12, checkpointCount),
    );
    expect(externalFonts).toEqual([]);
  } finally {
    await context.close();
  }
});

test("search, empty evidence filter, comparison keyboard and themes", async ({
  page,
}) => {
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  await page.goto("/models/");
  await page.getByRole("textbox", { name: "Search models" }).fill("Codestral");
  await expect(page.locator(".model-table tbody tr")).toHaveCount(1);
  await page.getByRole("checkbox", { name: /Compare Codestral/ }).check();
  await page
    .getByRole("button", { name: "Compare models →", exact: true })
    .click();
  await expect(page.getByRole("dialog")).toBeVisible();
  await expect(
    page.getByRole("dialog").getByText("No validated measurement"),
  ).toBeVisible();
  await page.keyboard.press("Escape");
  await expect(page.getByRole("dialog")).toBeHidden();
  await page.getByLabel("Evidence status").selectOption("verified");
  await expect(
    page.getByRole("heading", { name: "No matching reviewed models." }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  expect(errors).toEqual([]);
});

test("CPU recommendations run locally and unsupported runtime is honest", async ({
  page,
}) => {
  const outgoing: string[] = [];
  page.on("request", (r) => {
    if (r.method() === "POST") outgoing.push(r.url());
  });
  await page.goto("/hardware/");
  await page
    .getByRole("button", { name: "Basic · CPU estimate", exact: true })
    .click();
  await page.getByLabel("System RAM · GiB", { exact: true }).fill("16");
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await expect(
    page.getByRole("heading", { name: /Matched to your setup/ }),
  ).toBeVisible();
  await expect(page.locator(".model-table tbody tr").first()).toBeVisible();
  await expect(page.locator(".model-table .status").first()).toHaveText(
    "Workable",
  );
  await page
    .getByRole("button", { name: "Detailed setup", exact: true })
    .click();
  await page.getByLabel("Inference runtime").selectOption("mlx");
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await expect(
    page.getByRole("heading", { name: "No supported fit found." }),
  ).toBeVisible();
  expect(outgoing).toEqual([]);
});

test("documented GPU analysis explains fit classes and runtime limits", async ({
  page,
}) => {
  let requests = 0;
  page.on("request", (request) => {
    if (request.url().endsWith("/data/analysis.json")) requests++;
  });
  await page.goto("/hardware/");
  const component = page.getByLabel("Find a documented component");
  await expect(component).toBeEnabled();
  await component.fill("GeForce RTX 4060 · 8 GB");
  await expect(page.getByLabel("GPU 1 VRAM · GiB")).toHaveValue("8");
  await expect(page.getByLabel("KV cache precision")).toBeVisible();
  await expect(page.getByLabel("Concurrent sequences")).toHaveValue("1");
  await page
    .getByRole("checkbox", { name: /My runtime lists this backend/ })
    .check();
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await expect(
    page.getByText("Analysis complete", { exact: false }),
  ).toBeVisible();
  await expect(
    page
      .locator(".model-table td small", {
        hasText:
          /Fits entirely on GPU|Fits with CPU offloading|Memory constrained/,
      })
      .first(),
  ).toBeVisible();
  await page.getByLabel("GPU offloading").selectOption("never");
  await page.getByLabel("Inference runtime").selectOption("vllm");
  await page
    .getByRole("checkbox", { name: /My runtime lists this backend/ })
    .check();
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await expect(
    page.locator(".model-table td small", { hasText: /GGUF ·/ }),
  ).toHaveCount(0);
  await expect(
    page.getByText("Analysis complete", { exact: false }),
  ).toBeVisible();
  expect(requests).toBe(1);
});

test("detail loads canonical inventory and revision pinned download links", async ({
  page,
}) => {
  await page.goto("/models/mlabonne/Qwen3-0.6B-abliterated/");
  await expect(page.locator(".variant-table tbody tr").first()).toBeVisible();
  await page.locator(".variant-table details summary").first().click();
  const download = page.locator(".variant-table details a").first();
  await expect(download).toHaveAttribute(
    "href",
    /https:\/\/huggingface.co\/.+\/resolve\/[a-f0-9]{40}\//,
  );
  await expect(page.locator('.error[role="alert"]')).toHaveCount(0);
});

test("mobile, reduced motion, saved setup and errors", async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText(
    "Your hardware.",
  );
  const overflow = await page.evaluate(() =>
    Array.from(document.querySelectorAll("body *"))
      .filter((e) => e.getBoundingClientRect().right > innerWidth + 1)
      .map((e) => ({
        tag: e.tagName,
        cls: e.className,
        right: e.getBoundingClientRect().right,
      })),
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
    JSON.stringify({ overflow }),
  ).toBe(true);
  await page
    .getByRole("button", { name: "Basic · CPU estimate", exact: true })
    .click();
  await page.getByLabel("System RAM · GiB", { exact: true }).fill("24");
  await page
    .getByText("Memory reserves & saved setup", { exact: true })
    .click();
  await page.getByRole("button", { name: "Save on this device" }).click();
  await page.getByLabel("System RAM · GiB", { exact: true }).fill("8");
  await page.getByRole("button", { name: "Restore saved setup" }).click();
  await expect(
    page.getByLabel("System RAM · GiB", { exact: true }),
  ).toHaveValue("24");
  await page.route("**/data/analysis.json", (r) =>
    r.fulfill({ status: 503, body: "unavailable" }),
  );
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await expect(page.locator('.error[role="alert"]')).toContainText(
    "Unable to load",
  );
  await page.screenshot({ path: "test-results/mobile.png", fullPage: true });
});

test("all main pages and model routes render without errors", async ({
  page,
}) => {
  const routes = [
    "/",
    "/categories/",
    "/compare/",
    "/quantizations/",
    "/hardware-reference/",
    "/most-downloaded/",
    "/recent/",
    "/trending/",
    "/search/",
    "/methodology/",
    "/about/",
    "/contribute/",
  ];
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  for (const route of routes) {
    const response = await page.goto(route);
    expect(response?.status()).toBe(200);
    await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  }
  expect(errors).toEqual([]);
});

test("home accessibility in both themes and mobile layout", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto("/");
  for (const theme of ["light", "dark"]) {
    if (theme === "dark")
      await page
        .getByRole("button", { name: "Toggle light and dark theme" })
        .click();
    const result = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    expect(
      result.violations.map((v) => ({
        id: v.id,
        nodes: v.nodes.map((n) => ({
          target: n.target,
          reason: n.failureSummary,
        })),
      })),
    ).toEqual([]);
    await page.screenshot({
      path: `test-results/desktop-${theme}.png`,
      fullPage: true,
    });
  }
  await page.setViewportSize({ width: 390, height: 844 });
  const mobile = await new AxeBuilder({ page })
    .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
    .analyze();
  expect(
    mobile.violations.map((v) => ({
      id: v.id,
      targets: v.nodes.map((n) => n.target),
    })),
  ).toEqual([]);
});
test("theme toggle works with keyboard and reduced motion", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  await page.goto("/");
  const root = page.locator("html");
  const toggle = page.getByRole("button", {
    name: "Toggle light and dark theme",
  });
  await expect(root).toHaveAttribute("data-theme", "light");
  await expect(toggle).toHaveAttribute("aria-pressed", "false");
  await toggle.focus();
  await page.keyboard.press("Enter");
  await expect(root).toHaveAttribute("data-theme", "dark");
  await expect(toggle).toHaveAttribute("aria-pressed", "true");
  await expect(root).not.toHaveAttribute("data-magicui-theme-vt", "active");
  await page.reload();
  await expect(root).toHaveAttribute("data-theme", "dark");
  await toggle.focus();
  await page.keyboard.press("Space");
  await expect(root).toHaveAttribute("data-theme", "light");
});

test("theme palette uses pure black and logo copper", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/");
  await expect(page.locator("body")).toHaveCSS(
    "background-color",
    "rgb(255, 255, 255)",
  );
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator("body")).toHaveCSS(
    "background-color",
    "rgb(0, 0, 0)",
  );
  expect(
    await page
      .locator("html")
      .evaluate((el) =>
        getComputedStyle(el).getPropertyValue("--accent").trim(),
      ),
  ).toBe("#b56542");
});
test("search input group focuses and filters", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/models/");
  const input = page.getByLabel("Search models");
  const group = page
    .locator('[data-slot="input-group"]')
    .filter({ has: input });
  await expect(input).toBeEnabled();
  await expect(
    group.locator('[data-slot="input-group-addon"][data-align="inline-end"]'),
  ).toContainText("results");
  await group.locator('[data-slot="input-group-addon"]').first().click();
  await expect(input).toBeFocused();
  await input.fill("codestral");
  await expect(page.locator(".model-table tbody tr")).toHaveCount(1);
  await expect(
    group.locator('[data-slot="input-group-addon"][data-align="inline-end"]'),
  ).toContainText("1");
});
test("both themes have responsive editorial surfaces", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(page.locator(".hero")).toHaveCSS("border-radius", "22px");
  await expect(page.locator(".stats-strip")).toHaveCSS(
    "background-color",
    "rgb(255, 255, 255)",
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await expect(page.locator(".hero")).toHaveCSS("border-radius", "22px");
  await expect(page.locator(".stats-strip")).toHaveCSS(
    "background-color",
    "rgb(16, 16, 16)",
  );
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= window.innerWidth,
    ),
  ).toBe(true);
});
test("theme is applied before hydration", async ({ page }) => {
  await page.emulateMedia({ colorScheme: "dark" });
  await page.route("**/_next/static/**/*.js", (route) => route.abort());
  await page.goto("/");
  await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  await page.evaluate(() => localStorage.setItem("forge-theme", "light"));
  await page.reload();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
});
test("hero shiny text keeps its link and respects motion preferences", async ({
  page,
}) => {
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await page.addInitScript(() => localStorage.setItem("forge-theme", "dark"));
  await page.goto("/");
  const link = page.getByRole("link", { name: "Find my model" });
  const shine = link.locator(".animated-shiny-text");
  await expect(link).toHaveAttribute("href", "#hardware-finder");
  await expect(shine).toHaveCSS("animation-name", "forge-shiny-text");
  await expect(shine).toHaveCSS("--shiny-glint", "#8a5039");
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(page.locator("html")).toHaveAttribute("data-theme", "light");
  await expect(shine).toHaveCSS("--shiny-glint", "#ddb69f");
  await page.emulateMedia({ reducedMotion: "reduce" });
  await expect(shine).toHaveCSS("animation-name", "none");
  await expect(shine).toHaveCSS("background-image", "none");
  await link.focus();
  await expect(link).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#hardware-finder$/);
});
test("badges label fit and evidence in both themes", async ({ page }) => {
  await page.goto("/hardware/");
  const labels = page.locator('.status-explainer [data-slot="badge"]');
  await expect(labels).toHaveText([
    "Good",
    "Workable",
    "Incompatible",
    "Unknown",
  ]);
  await expect(labels.first()).toHaveCSS("border-radius", "9999px");
  await page
    .getByRole("button", { name: "Toggle light and dark theme" })
    .click();
  await expect(labels.first()).toHaveCSS("border-radius", "9999px");
  await page.goto("/models/");
  const evidence = page.locator('.evidence-label[data-slot="badge"]').first();
  await expect(evidence).toHaveText("Publisher-claimed");
  await expect(evidence).toHaveCSS("border-radius", "9999px");
  await expect(
    page.locator('.format-tags [data-slot="badge"]').first(),
  ).toBeVisible();
});
test("model breadcrumb identifies the current page and links back on mobile", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/models/failspy/Codestral-22B-v0.1-abliterated-v3/");
  const crumb = page.getByRole("navigation", { name: "Breadcrumb" });
  await expect(crumb).toBeVisible();
  await expect(crumb.locator('[aria-current="page"]')).toHaveText(
    await page.locator("h1").innerText(),
  );
  const back = crumb.getByRole("link", { name: "All models" });
  await expect(back).toHaveAttribute("href", "/models/");
  await back.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/\/models\/$/);
});
test("methodology proximity navigation works on desktop and mobile", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await page.emulateMedia({ reducedMotion: "reduce" });
  await page.goto("/methodology/");
  const nav = page.getByRole("navigation", { name: "On this page" });
  await expect(nav.getByRole("link")).toHaveCount(5);
  const memory = nav.getByRole("link", { name: "Memory estimates" });
  await memory.focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/#memory-estimates$/);
  await expect(page.locator("#memory-estimates")).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  const privacy = nav.getByRole("link", { name: "Your setup" });
  await expect(privacy).toBeVisible();
  await privacy.click();
  await expect(page).toHaveURL(/#privacy$/);
  await expect(page.locator("#privacy")).toBeVisible();
  await expect(privacy).toHaveAttribute("aria-current", "location");
  const statistics = nav.getByRole("link", { name: "Statistics" });
  await statistics.click();
  await expect(page).toHaveURL(/#statistics$/);
  await expect(statistics).toHaveAttribute("aria-current", "location");
});

test("comparison chooser works by keyboard on mobile", async ({ page }) => {
  await page.setViewportSize({ width: 400, height: 800 });
  await page.goto("/compare/");
  const trigger = page.getByRole("button", { name: /Choose checkpoints/ });
  await expect(trigger).toHaveAttribute("aria-expanded", "true");
  const choices = page.locator('.comparison-picker input[type="checkbox"]');
  await expect(choices).toHaveCount(checkpointCount);
  await choices.nth(0).check();
  await choices.nth(1).check();
  await expect(trigger).toContainText("2 / 4 selected");
  await expect(choices.nth(1)).toBeVisible();
  await trigger.focus();
  await page.keyboard.press("Space");
  await expect(trigger).toHaveAttribute("aria-expanded", "false");
  const comparison = page.getByRole("region", {
    name: /Checkpoint comparison/,
  });
  await expect(comparison).toBeVisible();
  await expect(
    page.getByText("Scroll horizontally to compare checkpoints"),
  ).toBeVisible();
  await comparison.focus();
  await page.keyboard.press("ArrowRight");
  await expect
    .poll(() => comparison.evaluate((el) => el.scrollLeft))
    .toBeGreaterThan(0);
  await trigger.focus();
  await page.keyboard.press("Enter");
  await choices.nth(2).check();
  await choices.nth(3).check();
  await expect(choices.nth(4)).toBeDisabled();
  await choices.nth(0).uncheck();
  await expect(choices.nth(4)).toBeEnabled();
});

test("slow hydration preserves URL initialization before accepting filter input", async ({
  page,
}) => {
  await page.emulateMedia({ colorScheme: "light", reducedMotion: "reduce" });
  let releaseScripts!: () => void;
  const scriptsHeld = new Promise<void>((resolve) => {
    releaseScripts = resolve;
  });
  await page.route("**/_next/static/**/*.js", async (route) => {
    await scriptsHeld;
    await route.continue();
  });
  try {
    await page.goto("/models/?q=Phi", { waitUntil: "commit" });
    // Inspect parsed SSR controls, not a navigation commit with only the head received.
    await page.locator("body").waitFor({ state: "attached" });
    const search = page.getByRole("textbox", { name: "Search models" });
    await expect(search).toBeVisible();
    const sidebar = page.locator(".sidebar");
    await expect(sidebar).toBeVisible();
    await sidebar.evaluate((node) => node.setAttribute("data-cold", "yes"));
    await expect(search).toBeDisabled();
    await expect(page.getByLabel("Evidence status")).toBeDisabled();
    await expect(page.getByLabel("Sort models")).toBeDisabled();
    // Static explanatory text must retain contrast while controls are disabled.
    const accessibility = await new AxeBuilder({ page })
      .withTags(["wcag2a", "wcag2aa", "wcag21aa"])
      .analyze();
    expect(accessibility.violations).toEqual([]);
    releaseScripts();
    await expect(search).toBeEnabled();
    await expect(sidebar).toHaveAttribute("data-cold", "yes");
    await expect(sidebar).toBeVisible();
    await expect(search).toHaveValue("Phi");
    await search.fill("Codestral");
    await expect(page.locator(".model-table tbody tr")).toHaveCount(1);
    await expect(search).toHaveValue("Codestral");
  } finally {
    releaseScripts();
  }
});

test("changing hardware invalidates confirmation and CPU selection preserves the GPU", async ({
  page,
}) => {
  await page.goto("/hardware/");
  const confirmation = page.getByRole("checkbox", {
    name: /My runtime lists this backend/,
  });
  await confirmation.check();
  await page
    .getByRole("combobox", { name: "Operating system", exact: true })
    .selectOption("windows");
  await expect(confirmation).not.toBeChecked();
  const component = page.getByLabel("Find a documented component");
  await component.fill("GeForce RTX 4090 Laptop · 16 GB");
  await component.fill("Intel Core i7-13700H");
  await expect(
    page.getByRole("combobox", { name: "Compute path", exact: true }),
  ).toHaveValue("dedicated");
  await expect(
    page.getByLabel("GPU 1 VRAM · GiB", { exact: true }),
  ).toHaveValue("16");
  await expect(confirmation).not.toBeChecked();
});
test("sidebar footer links remain reachable and generously sized", async ({
  page,
}) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  await page.goto("/compare/");
  const footer = page.locator(".sidebar-bottom");
  const github = footer.getByRole("link", { name: /View on GitHub/ });
  const contribute = footer.getByRole("link", {
    name: /Contribute to the catalogue/,
  });
  await expect(footer.getByText("Evidence, not marketing.")).toBeVisible();
  await expect(contribute).toHaveAttribute("href", "/contribute/");
  for (const link of [github, contribute]) {
    await expect(link).toBeVisible();
    expect((await link.boundingBox())!.height).toBeGreaterThanOrEqual(44);
  }
  await github.focus();
  await page.keyboard.press("Tab");
  await expect(contribute).toBeFocused();
});

test("model identity aligns with its status on catalogue records", async ({
  page,
}) => {
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    for (const model of [
      "huihui-ai/DeepSeek-R1-Distill-Qwen-7B-abliterated-v2",
      "failspy/Codestral-22B-v0.1-abliterated-v3",
    ]) {
      await page.goto("/models/" + model);
      const items = page.locator(".detail-actions > *");
      await expect(items.nth(0)).toBeVisible();
      await expect(items.nth(1)).toBeVisible();
      const status = await items.nth(0).boundingBox();
      const meta = await items.nth(1).boundingBox();
      expect(status).not.toBeNull();
      expect(meta).not.toBeNull();
      expect(status!.height).toBeGreaterThanOrEqual(26);
      expect(
        Math.abs(status!.y + status!.height / 2 - (meta!.y + meta!.height / 2)),
      ).toBeLessThanOrEqual(1);
    }
  }
});

test("model facts have readable proportions on desktop and mobile", async ({
  page,
}) => {
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/models/huihui-ai/Huihui-Qwen3-4B-abliterated-v2");
    const facts = page.locator(".detail-header + .fact-grid > .fact");
    await expect(facts).toHaveCount(4);
    for (const fact of await facts.all()) {
      await expect(fact.locator(":scope > span")).toBeVisible();
      await expect(fact.locator(":scope > strong")).toBeVisible();
      const sizes = await fact.evaluate((el) => ({
        label: parseFloat(getComputedStyle(el.querySelector("span")!).fontSize),
        value: parseFloat(
          getComputedStyle(el.querySelector("strong")!).fontSize,
        ),
        fits: el.scrollWidth <= el.clientWidth,
      }));
      expect(sizes.label).toBeGreaterThanOrEqual(13);
      expect(sizes.value).toBeGreaterThan(sizes.label);
      expect(sizes.fits).toBe(true);
    }
  }
});

test("Typeset editorial pages stay readable", async ({ page }) => {
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of ["/methodology/", "/about/", "/contribute/"]) {
      await page.goto(route);
      const p = page
        .locator("article.typeset-forge > p:not(.eyebrow):not(.lede)")
        .first();
      await expect(p).toBeVisible();
      const css = await p.evaluate((el) => ({
        size: parseFloat(getComputedStyle(el).fontSize),
        line: parseFloat(getComputedStyle(el).lineHeight),
        fits: document.documentElement.scrollWidth <= innerWidth,
      }));
      expect(css.size).toBeGreaterThanOrEqual(16);
      expect(css.line / css.size).toBeGreaterThanOrEqual(1.5);
      expect(css.fits).toBe(true);
      const dark = await p.evaluate((el) => {
        document.documentElement.dataset.theme = "dark";
        return getComputedStyle(el).color;
      });
      const light = await p.evaluate((el) => {
        document.documentElement.dataset.theme = "light";
        return getComputedStyle(el).color;
      });
      expect(dark).not.toBe(light);
    }
  }
  await page.goto("/search/");
  await expect(page.locator("article.typeset-forge")).toHaveCount(0);
});

test("Typeset baseline spans the site without breaking responsive UI", async ({
  page,
}) => {
  test.setTimeout(60000);
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of [
      "/",
      "/models/",
      "/search/",
      "/hardware/",
      "/categories/",
      "/compare/",
      "/most-downloaded/",
      "/recent/",
      "/quantizations/",
      "/trending/",
      "/hardware-reference/",
      "/methodology/",
      "/about/",
      "/contribute/",
      "/models/huihui-ai/Huihui-Qwen3-4B-abliterated-v2/",
    ]) {
      await page.goto(route);
      const main = page.locator("main#main.typeset.typeset-forge");
      await expect(main).toBeVisible();
      await expect(main.locator("h1").first()).toBeVisible();
      const css = await main.evaluate((el) => {
        const s = getComputedStyle(el);
        return {
          size: parseFloat(s.fontSize),
          line: parseFloat(s.lineHeight),
          family: s.fontFamily,
          scroll: document.documentElement.scrollWidth,
          viewport: innerWidth,
        };
      });
      expect(css.size).toBe(width < 768 ? 18 : 16);
      expect(css.line / css.size).toBeGreaterThanOrEqual(1.65);
      expect(css.family).toContain("DM Sans");
      expect(css.scroll).toBeLessThanOrEqual(css.viewport + 1);
    }
    await page.goto("/");
    await expect(page.locator(".hero-links a.button").first()).toHaveCSS(
      "text-decoration-line",
      "none",
    );
    await expect(page.locator(".site-proximity")).toHaveAttribute(
      "data-not-typeset",
      "true",
    );
  }
});

test("navigation icons and proportions stay consistent responsively", async ({
  page,
}) => {
  test.setTimeout(60000);
  for (const width of [1440, 800, 400]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/most-downloaded/");
    const nav = page.locator(".sidebar nav");
    const links = nav.locator("a");
    await expect(links).toHaveCount(11);
    await expect(nav.locator('a[href="/most-downloaded/"]')).toHaveAttribute(
      "aria-current",
      "page",
    );
    if (width <= 640)
      await expect
        .poll(async () =>
          nav.locator('a[aria-current="page"]').evaluate((el) => {
            const a = el.getBoundingClientRect();
            const n = el.parentElement!.getBoundingClientRect();
            return a.left >= n.left - 1 && a.right <= n.right + 1;
          }),
        )
        .toBe(true);
    for (const link of await links.all()) {
      await expect(link).toBeVisible();
      const box = await link.boundingBox();
      expect(box!.height).toBeGreaterThanOrEqual(width <= 640 ? 44 : 40);
      const icon = link.locator("svg");
      expect(
        await link.evaluate((el) => el.scrollWidth <= el.clientWidth),
      ).toBeTruthy();
      await expect(icon).toHaveCount(1);
      const size = await icon.evaluate((el) => ({
        width: el.getBoundingClientRect().width,
        height: el.getBoundingClientRect().height,
      }));
      expect(size).toEqual({ width: 18, height: 18 });
    }
    if (width <= 640) {
      await nav.locator('a[href="/methodology/"]').focus();
      await expect(nav.locator('a[href="/methodology/"]')).toBeFocused();
    }
    expect(
      await page.evaluate(() => document.documentElement.scrollWidth),
    ).toBeLessThanOrEqual(width + 1);
  }
  for (const route of [
    "/recent/",
    "/quantizations/",
    "/trending/",
    "/hardware-reference/",
    "/methodology/",
  ]) {
    await page.goto(route);
    await expect(
      page.locator(`.sidebar nav a[href="${route}"]`),
    ).toHaveAttribute("aria-current", "page");
  }
});
test("Christmas Matcha loads on eyebrow labels across routes and widths", async ({
  page,
}) => {
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of [
      "/",
      "/methodology/",
      "/about/",
      "/contribute/",
      "/compare/",
    ]) {
      await page.goto(route);
      await page.evaluate(() => document.fonts.ready);
      const labels = page.locator(".eyebrow");
      expect(await labels.count()).toBeGreaterThan(0);
      expect(
        await page.evaluate(() =>
          Array.from(document.fonts).some(
            (f) => f.family === "Christmas Matcha" && f.status === "loaded",
          ),
        ),
      ).toBe(true);
      for (const label of await labels.all()) {
        expect(
          await label.evaluate((el) => getComputedStyle(el).fontFamily),
        ).toContain("Christmas Matcha");
        expect(
          await label.evaluate((el) => getComputedStyle(el).fontSize),
        ).toBe("20px");
        expect(
          await label.evaluate((el) => el.scrollWidth <= el.clientWidth + 1),
        ).toBe(true);
      }
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth + 1,
        ),
      ).toBe(true);
    }
  }
});
test("Rare UI FAQ supports keyboard and narrow screens", async ({ page }) => {
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const width of [1440, 400]) {
    await page.setViewportSize({ width, height: 900 });
    await page.goto("/about/");
    const faq = page.locator(".site-faq");
    const first = faq.getByRole("button", {
      name: "What is Abliterated Forge?",
    });
    const second = faq.getByRole("button", {
      name: "How is evidence reviewed?",
    });
    await expect(first).toHaveAttribute("aria-expanded", "true");
    await first.focus();
    await page.keyboard.press("ArrowDown");
    await expect(second).toBeFocused();
    await page.keyboard.press("Enter");
    await expect(second).toHaveAttribute("aria-expanded", "true");
    await expect(first).toHaveAttribute("aria-expanded", "false");
    await expect(faq.getByRole("region")).toContainText(
      "Verified entries need independent checkpoint-specific evidence",
    );
    await page.keyboard.press("Enter");
    await expect(second).toHaveAttribute("aria-expanded", "false");
    await expect(faq.getByRole("link", { name: "Rare UI" })).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth + 1,
      ),
    ).toBe(true);
  }
});

test("task evidence is distinct from checkpoint modification evidence", async ({
  page,
}) => {
  await page.goto("/models/?taskSource=publisher-reported");
  await page.getByText("More filters +", { exact: true }).click();
  const source = page.getByLabel("Task evidence", { exact: true });
  await expect(source).toHaveValue("publisher-reported");
  await page.getByRole("textbox", { name: "Search models" }).fill("7h3f4n");
  await expect(page.locator(".model-table tbody tr")).toHaveCount(1);
  await source.selectOption("base-model-inherited");
  await expect(page.locator(".model-table tbody tr")).toHaveCount(0);
  await expect(page.getByLabel("Evidence status")).toHaveValue("");
});

test("shared graphics selection disables dedicated capacity and clears confirmation", async ({
  page,
}) => {
  await page.goto("/hardware/");
  const confirm = page.getByRole("checkbox", {
    name: /My runtime lists this backend/,
  });
  await confirm.check();
  await page.getByLabel("GPU 1 uses shared system RAM").check();
  await expect(confirm).not.toBeChecked();
  await expect(page.getByLabel("GPU 1 VRAM · GiB")).toBeDisabled();
  await expect(page.getByText(/Shared RAM cannot count/)).toBeVisible();
});

test("hardware comparison explains alternative weights and exclusions on mobile", async ({
  page,
}) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/hardware/");
  await page
    .getByRole("button", { name: "Basic · CPU estimate", exact: true })
    .click();
  await page
    .getByRole("combobox", { name: "Weight precision", exact: true })
    .selectOption("4");
  await page.getByRole("radio", { name: "Memory", exact: true }).check();
  await page
    .getByRole("button", { name: "Find models for your hardware" })
    .click();
  await page.getByText("Compare weights and inspect exclusions").click();
  await page
    .getByRole("combobox", { name: "Inspect checkpoint", exact: true })
    .selectOption("failspy/Llama-3-8B-Instruct-abliterated");
  const area = page.locator(".allocation-explorer");
  await expect(area.locator("article")).toHaveCount(2);
  await expect(area.locator("article").first()).toContainText(
    "Runtime allowance",
  );
  await expect(area.locator("article").first()).toContainText("Unmeasured");
  const second = page.getByRole("combobox", {
    name: "Configuration 2",
    exact: true,
  });
  await second.selectOption({ index: 0 });
  await expect(area.locator("article").nth(1)).toContainText(
    "Storage incl. reserve",
  );
  await expect(area.getByText("Context", { exact: true })).toHaveCount(2);
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBeTruthy();
});
