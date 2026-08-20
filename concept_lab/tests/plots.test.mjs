import test from "node:test";
import assert from "node:assert/strict";

import {
  buildSensitivityExample,
  linePath,
  powerDiagnostics,
  sigmoidMap,
} from "../../docs/concept-lab/plots.js";


test("sigmoid mapping reaches the midpoint and compresses near bounds", () => {
  assert.equal(sigmoidMap(0, 10, 20), 15);
  assert.ok(sigmoidMap(-8, 10, 20) > 10);
  assert.ok(sigmoidMap(-8, 10, 20) < 10.01);
  assert.ok(sigmoidMap(8, 10, 20) > 19.99);
  assert.ok(sigmoidMap(8, 10, 20) < 20);
});


test("zero numeric penalty does not change physical infeasibility", () => {
  assert.deepEqual(powerDiagnostics([0.5, 1.5], "zero"), { penalty: 0, feasible: false });
});


test("sensitivity example exposes loss decomposition", () => {
  const example = buildSensitivityExample({
    overall: -0.2,
    low: 0,
    mid: 0,
    high: 0,
    violationCount: 1,
    violationSeverity: 0.5,
    penaltyKind: "squashed",
  });

  assert.equal(example.frequencies.length, 64);
  assert.ok(example.candidate.every((value, index) => value < example.reference[index]));
  assert.ok(Math.abs(example.sensitivityLoss + 0.2) < 1e-12);
  assert.ok(Math.abs(example.penalty - 1 / 3) < 1e-12);
  assert.ok(Math.abs(example.totalLoss - (1 / 3 - 0.2)) < 1e-12);
  assert.equal(example.feasible, false);
});


test("line path maps data into a finite SVG viewport", () => {
  const path = linePath([1, 2], [10, 20], { xMin: 1, xMax: 2, yMin: 10, yMax: 20, width: 100, height: 50 });
  assert.equal(path, "M 0.00 50.00 L 100.00 0.00");
});
