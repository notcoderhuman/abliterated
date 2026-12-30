const { test } = require("node:test");
const assert = require("node:assert/strict");
const { summary } = require("../scripts/profile-load.cjs");
test("percentiles use completed measurements only and handle empty sets", () => {
  assert.deepEqual(summary([3, 1, 4, 2, 5, 6, 7]), {
    samples: 7,
    median: 4,
    p95: 7,
  });
  assert.deepEqual(summary([null, undefined]), {
    samples: 0,
    median: null,
    p95: null,
  });
  assert.equal(summary(Array.from({ length: 20 }, (_, i) => i + 1)).p95, 19);
});

test("even sample median uses both middle readings", () =>
  assert.equal(summary([1, 4, 7, 9]).median, 5.5));
