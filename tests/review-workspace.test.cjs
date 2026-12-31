const { chromium } = require("playwright");
const { test } = require("node:test");
const assert = require("node:assert/strict");
const { pathToFileURL } = require("node:url");
const fs = require("node:fs");
const path = require("node:path");

test("offline evidence review, receipts, restrictions and export round trip", async () => {
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 900 },
    });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    page.on("request", (r) => {
      if (/^https?:/.test(r.url())) errors.push(r.url());
    });
    await page.goto(
      pathToFileURL(path.resolve(".cache/review/index.html")).href,
    );
    const $ = (id) => page.locator("#" + id);
    const progress = JSON.parse(
      fs.readFileSync("data/statistics/progress.json"),
    );
    assert.match(
      await $("count").innerText(),
      new RegExp("of " + progress.remaining_acceptance_decisions + "$"),
    );
    await $("next").click();
    assert.match(await $("count").innerText(), /^21/);
    await $("prev").click();
    const first = page.locator("#list button").first();
    await first.press("Enter");
    const name = await $("name").innerText();
    const publisher = name.split("/")[0];

    const option = await $("architecture")
      .locator("option")
      .nth(1)
      .getAttribute("value");
    await $("architecture").selectOption(option);
    assert.match(await $("count").innerText(), /of [1-9]/);
    await $("clear").click();
    await $("classification").selectOption("needs-lineage-review");
    assert.match(
      await $("count").innerText(),
      new RegExp(
        "of " + progress.decision_outcomes["needs-lineage-review"] + "$",
      ),
    );
    await $("clear").click();
    await $("publisher").selectOption(publisher);
    await $("search").fill(name);
    assert.equal(await first.innerText(), name);
    const source = await $("source").getAttribute("href");
    assert.match(source, /\/blob\/[a-f0-9]{40}\/README.md$/);
    for (const [field, v] of Object.entries({
      reviewer: "local-test",
      notes: "Pending manual inspection",
      evidence: "Review pinned source before publication.",
    }))
      await $(field).fill(v);
    await $("action").selectOption("conversion");
    await page.locator("[type=submit]").click();
    assert.match(await $("status").innerText(), /parent/);
    await $("action").selectOption("defer");
    await page.locator("[type=submit]").click();
    const download = page.waitForEvent("download");
    await $("export").click();
    const file = await download;
    const target = ".cache/review/test-proposals.json";
    await file.saveAs(target);
    const draft = JSON.parse(fs.readFileSync(target));
    assert.equal(draft.decisions.length, 1);
    assert.equal(draft.decisions[0].source, source);
    await page.reload();
    assert.match(await $("summary").innerText(), /1 staged/);
    await $("queue").selectOption("saved");
    await first.click();
    assert.equal(await $("notes").inputValue(), "Pending manual inspection");
    page.once("dialog", (d) => d.accept());
    await $("remove").click();
    assert.equal(await $("export").isDisabled(), true);
    draft.decisions[0].receipt = "stale";
    await $("file").setInputFiles({
      name: "bad.json",
      mimeType: "application/json",
      buffer: Buffer.from(JSON.stringify(draft)),
    });
    await page.getByText(/stale proposal/).waitFor();
    await $("file").setInputFiles(target);
    await page.getByText("Imported 1 proposals.").waitFor();
    await $("queue").selectOption("restricted");
    await first.click();
    assert.equal(await $("source").getAttribute("href"), null);
    assert.equal(
      await page.locator("#action option[value=original]").isDisabled(),
      true,
    );
    await $("queue").selectOption("conflicting-evidence");
    assert.match(
      await $("count").innerText(),
      new RegExp("of " + progress.conflicting_evidence + "$"),
    );
    await $("search").fill("no matching repository here");
    assert.equal(await $("count").innerText(), "No matches");
    await page.locator("#groupTitle").click();
    await $("hash").fill("not-a-real-digest");
    assert.equal(await page.locator("#groups details").count(), 0);
    for (const width of [390, 768, 1024, 1440]) {
      await page.setViewportSize({ width, height: 840 });
      assert.ok(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
        "overflow at " + width,
      );
    }
    assert.deepEqual(errors, []);
  } finally {
    await browser.close();
  }
});
