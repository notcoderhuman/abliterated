const { chromium } = require("playwright");
async function sample() {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({
      viewport: { width: 390, height: 844 },
      reducedMotion: "reduce",
    });
    const cdp = await page.context().newCDPSession(page);
    const heap = async () =>
      Math.round((await cdp.send("Runtime.getHeapUsage")).usedSize / 1048576);
    await page.goto("http://127.0.0.1:4173/models/");
    const box = page.getByRole("textbox", { name: "Search models" });
    await page.waitForFunction(
      () =>
        document.querySelector(".model-table tbody tr") &&
        !document.querySelector("input").disabled,
    );
    await page.evaluate(() => {
      document.addEventListener(
        "input",
        () => {
          const start = performance.now();
          const observer = new MutationObserver(() => {
            const rows = document.querySelectorAll(".model-table tbody tr");
            if (
              rows.length === 1 &&
              rows[0].textContent.includes("Codestral")
            ) {
              window.inputToRowsMs = performance.now() - start;
              observer.disconnect();
            }
          });
          observer.observe(document.querySelector(".model-table"), {
            subtree: true,
            childList: true,
            characterData: true,
          });
        },
        { capture: true, once: true },
      );
    });
    const search = Date.now();
    await box.fill("Codestral");
    await page.waitForFunction(
      () =>
        document.querySelectorAll(".model-table tbody tr").length === 1 &&
        document
          .querySelector(".model-table tbody tr")
          .innerText.includes("Codestral"),
    );
    const searchMs = Date.now() - search;
    const inputToRowsMs = await page.evaluate(() => window.inputToRowsMs);
    if (!Number.isFinite(inputToRowsMs))
      throw new Error("No search result mutation captured");
    await page.goto("http://127.0.0.1:4173/hardware/");
    const submit = page.getByRole("button", {
      name: "Find models for your hardware",
    });
    await submit.waitFor();
    await page
      .getByRole("button", { name: "Basic · CPU estimate", exact: true })
      .click();
    const start = Date.now();
    await submit.click();
    await page.getByText("Analysis complete", { exact: false }).waitFor();
    const analysisMs = Date.now() - start;
    const heapMiB = await heap();
    const inventoryTransferMs = await page.evaluate(() => {
      const entry = performance
        .getEntriesByType("resource")
        .find((e) => e.name.endsWith("/data/analysis.json"));
      if (!entry) throw new Error("Missing inventory timing");
      return entry.duration;
    });
    return {
      searchMs,
      inputToRowsMs,
      analysisMs,
      inventoryTransferMs,
      heapMiB,
    };
  } finally {
    await browser.close();
  }
}
(async () => {
  const rows = [];
  for (let i = 0; i < 5; i++) rows.push(await sample());
  console.log("### Mobile Chromium, five fresh browsers, reduced motion");
  for (const key of Object.keys(rows[0])) {
    const values = rows.map((row) => row[key]).sort((a, b) => a - b);
    console.log(
      "- " +
        key +
        " median " +
        values[2] +
        ", nearest-rank P95 " +
        values[4] +
        " (samples " +
        values.join(", ") +
        ")",
    );
  }
})().catch((error) => {
  console.error(error);
  process.exitCode = 1;
});
