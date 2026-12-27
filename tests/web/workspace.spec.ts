import { test, expect } from "@playwright/test";
test("workspace survives client navigation and history", async ({ page }) => {
  await page.goto("/models/?q=Codestral");
  const box = page.getByRole("textbox", { name: "Search models" });
  await expect(box).toHaveValue("Codestral");
  await page
    .locator(".sidebar")
    .evaluate((el) => el.setAttribute("data-original", "true"));
  await page.locator('.sidebar a[href="/hardware/"]').click();
  await expect(page.locator("#setup")).toBeVisible();
  await expect(page.locator(".sidebar")).toHaveAttribute(
    "data-original",
    "true",
  );
  await page.goBack();
  await expect(box).toHaveValue("Codestral");
  await page.goForward();
  await expect(page.locator("#setup")).toBeVisible();
  await expect(page.locator(".sidebar")).toHaveAttribute(
    "data-original",
    "true",
  );
});
test("pipeline remains readable across widths and respects motion", async ({
  page,
}) => {
  await page.goto("/");
  const flow = page.getByRole("region", { name: "Forge pipeline" });
  await expect(flow.getByRole("link")).toHaveCount(5);
  for (const width of [
    320, 360, 390, 428, 768, 1024, 1280, 1366, 1440, 1920, 2560,
  ]) {
    await page.setViewportSize({ width, height: 900 });
    await expect(flow).toBeVisible();
    expect(
      await page.evaluate(
        () => document.documentElement.scrollWidth <= innerWidth,
      ),
    ).toBeTruthy();
  }
  await expect(flow.locator("a>span").first()).toHaveCSS(
    "animation-name",
    "none",
  );
  await page.emulateMedia({ reducedMotion: "no-preference" });
  await flow.scrollIntoViewIfNeeded();
  await expect(flow).toHaveAttribute("data-running", "");
  await expect(flow.locator("a>span").first()).toHaveCSS(
    "animation-name",
    "forge-pulse",
  );
});
