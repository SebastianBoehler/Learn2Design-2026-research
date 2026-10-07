import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { lossAtBudget, rankAtBudget } from "../../docs/concept-lab/clock-lookup.js";

const curve = [[1, 3], [10, 2], [100, 0.5]];

test("budget lookup is a step function", () => {
  assert.equal(lossAtBudget(curve, 0.5), null);
  assert.equal(lossAtBudget(curve, 10), 2);
  assert.equal(lossAtBudget(curve, 99), 2);
  assert.equal(lossAtBudget(curve, 240), 0.5);
});

test("ranking omits methods with no feasible point yet", () => {
  assert.deepEqual(rankAtBudget({ a: curve, b: [[50, 1]] }, 20).map(([m]) => m), ["a"]);
});

test("shipped curves reproduce the paper's four-hour endpoints", () => {
  const data = JSON.parse(readFileSync(new URL("../../docs/concept-lab/data/anytime.json", import.meta.url)));
  assert.ok(Math.abs(lossAtBudget(data.panels["423"]["Fixed + Adam"], 240) - -0.20651) < 1e-4);
  assert.ok(Math.abs(lossAtBudget(data.panels["424"].Native, 240) - 0.15167) < 1e-4);
});
