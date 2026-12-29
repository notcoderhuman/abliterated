const { chromium } = require("playwright");
(async () => {
  const browser = await chromium.launch();
  const results = { cold: [], warm: [] };
  try {
    for (let i = 0; i < 7; i++) {
      const p = await browser.newPage({
        viewport: { width: 1440, height: 920 },
      });
      await p.addInitScript(() =>
        new PerformanceObserver((l) => {
          const e = l.getEntries().at(-1);
          window.lastLcp = [e.startTime, e.element?.tagName];
        }).observe({ type: "largest-contentful-paint", buffered: true }),
      );
      for (const state of ["cold", "warm"]) {
        await p.goto(
          process.argv[2] || "https://abliterated-forge.vercel.app/",
        );
        await p.waitForFunction(() =>
          document.querySelector(".pipeline[data-running]"),
        );
        await p.evaluate(() => document.fonts.ready);
        await p.waitForTimeout(800);
        const data = await p.evaluate(() => ({
          lcp: window.lastLcp[0],
          element: window.lastLcp[1],
          ttfb: performance.getEntriesByType("navigation")[0].responseStart,
          fontEnd: Math.max(
            ...performance
              .getEntriesByType("resource")
              .filter((r) => r.name.includes("/fonts/"))
              .map((r) => r.responseEnd),
          ),
        }));
        console.log(state, JSON.stringify(data));
        results[state].push(data);
      }
      await p.close();
    }
    for (const [s, arr] of Object.entries(results))
      for (const key of ["lcp", "ttfb", "fontEnd"]) {
        const a = arr.map((x) => x[key]).sort((x, y) => x - y);
        console.log(
          s,
          key,
          "p50 and nearest-rank p95 (ms)",
          Math.round(a[3]),
          Math.round(a[6]),
        );
      }
  } finally {
    await browser.close();
  }
})();
