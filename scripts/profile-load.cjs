const fs = require("node:fs");

function summary(values) {
  const sorted = values.filter(Number.isFinite).sort((a, b) => a - b);
  const quantile = (p) =>
    sorted.length ? sorted[Math.ceil(sorted.length * p) - 1] : null;
  const middle = Math.floor(sorted.length / 2);
  const median = !sorted.length
    ? null
    : sorted.length % 2
      ? sorted[middle]
      : (sorted[middle - 1] + sorted[middle]) / 2;
  return { samples: sorted.length, median, p95: quantile(0.95) };
}

async function capture(page, url, state) {
  const report = { state, resources: [], failures: [], errors: [] };
  const pending = new Set();
  const onRequest = (r) => pending.add(r.url());
  const onDone = (r) => pending.delete(r.url());
  const onFailed = (r) => {
    report.failures.push({ url: r.url(), error: r.failure()?.errorText });
    onDone(r);
  };
  const onResponse = (r) => {
    const headers = r.headers();
    report.resources.push({
      url: r.url(),
      status: r.status(),
      cache: headers["cache-control"],
      edge: headers["x-vercel-id"],
      hit: headers["x-vercel-cache"],
      etag: headers.etag,
      age: headers.age,
      worker: r.fromServiceWorker(),
    });
  };
  const onError = (e) => report.errors.push(e.message);
  const listeners = {
    request: onRequest,
    requestfinished: onDone,
    requestfailed: onFailed,
    response: onResponse,
    pageerror: onError,
  };
  for (const [name, fn] of Object.entries(listeners)) page.on(name, fn);
  try {
    await page.goto(url);
    await page.waitForFunction(() =>
      document.querySelector(".pipeline[data-running]"),
    );
    await page.evaluate(() => document.fonts.ready);
    await page.waitForTimeout(800);
  } catch (e) {
    report.error = e.message;
  }
  report.pending = [...pending];
  try {
    report.timing = await page.evaluate(() => {
      const nav = performance.getEntriesByType("navigation")[0];
      const res = performance.getEntriesByType("resource");
      return {
        lcp: window.lastLcp?.[0],
        element: window.lastLcp?.[1],
        ttfb: nav.responseStart,
        dns: nav.domainLookupEnd - nav.domainLookupStart,
        connect: nav.connectEnd - nav.connectStart,
        protocol: nav.nextHopProtocol,
        worker: !!navigator.serviceWorker?.controller,
        fontEnd: Math.max(
          0,
          ...res
            .filter((r) => r.name.includes("/fonts/"))
            .map((r) => r.responseEnd),
        ),
        files: res.map((r) => ({
          url: r.name,
          protocol: r.nextHopProtocol,
          duration: r.duration,
          bytes: r.transferSize,
        })),
      };
    });
  } catch (e) {
    report.error ||= e.message;
  }
  for (const [name, fn] of Object.entries(listeners)) page.off(name, fn);
  report.ok =
    !report.error &&
    !report.failures.length &&
    !report.errors.length &&
    !report.resources.some((r) => r.status >= 400) &&
    Number.isFinite(report.timing?.lcp);
  return report;
}

async function main() {
  const { chromium } = require("playwright");
  const url = process.argv[2] || "https://abliterated-forge.vercel.app/";
  const file = process.argv[3] || ".cache/transport-" + Date.now() + ".jsonl";
  fs.mkdirSync(".cache", { recursive: true });
  const browser = await chromium.launch();
  const results = [];
  try {
    for (let i = 0; i < 7; i++) {
      const page = await browser.newPage({
        viewport: { width: 1440, height: 920 },
      });
      await page.addInitScript(() =>
        new PerformanceObserver((l) => {
          const e = l.getEntries().at(-1);
          window.lastLcp = [e.startTime, e.element?.tagName];
        }).observe({ type: "largest-contentful-paint", buffered: true }),
      );
      for (const state of ["cold", "warm"]) {
        const result = await capture(page, url, state);
        fs.appendFileSync(
          file,
          JSON.stringify({ pair: i, at: new Date().toISOString(), ...result }) +
            "\n",
        );
        results.push(result);
        console.log(
          i,
          state,
          result.ok,
          result.timing?.lcp,
          result.error?.split("\n")[0] || "",
        );
        if (!result.ok) {
          process.exitCode = 1;
          break;
        }
      }
      await page.close();
    }
  } finally {
    await browser.close();
  }
  for (const state of ["cold", "warm"]) {
    const samples = results.filter((r) => r.state === state && r.ok);
    console.log(
      state,
      "failed",
      results.filter((r) => r.state === state && !r.ok).length,
    );
    for (const key of ["lcp", "ttfb", "fontEnd", "connect", "dns"])
      console.log(state, key, summary(samples.map((x) => x.timing[key])));
  }
  console.log(file);
}
module.exports = { summary };
if (require.main === module) main();
