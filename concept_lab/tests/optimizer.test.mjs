import test from "node:test";
import assert from "node:assert/strict";

import {
  adamStep,
  analyticSurface,
  feasiblePoint,
  forkReset,
} from "../../docs/concept-lab/optimizer.js";


const snapshot = {
  current: [1.1, -0.4],
  archive: [-0.8, 0.6],
  archiveLoss: -0.42,
  firstMoment: [0.3, -0.2],
  secondMoment: [0.09, 0.04],
  step: 37,
};


test("browser teaching surface matches Python golden values", () => {
  assert.ok(Math.abs(analyticSurface(-0.8, 0.6) - (-0.7496730402126184)) < 1e-12);
  assert.ok(Math.abs(analyticSurface(1.1, -0.4) - 1.2044282809699096) < 1e-12);
  assert.ok(Math.abs(analyticSurface(0, 0) - 0.14362312316997422) < 1e-12);
  assert.equal(feasiblePoint(-0.8, 0.6), true);
  assert.equal(feasiblePoint(1.8, 1.6), false);
});


test("same point has a different Adam update after state reset", () => {
  const full = adamStep(snapshot, [0.4, -0.1]);
  const reset = adamStep(forkReset(snapshot, "reset-current"), [0.4, -0.1]);

  assert.deepEqual(full.before.current, reset.before.current);
  assert.notDeepEqual(full.update, reset.update);
  assert.equal(full.after.step, 38);
  assert.equal(reset.after.step, 1);
});


test("gradient clipping preserves direction and caps norm", () => {
  const result = adamStep(snapshot, [30, 40], { clipNorm: 1 });
  assert.ok(Math.abs(Math.hypot(...result.clippedGradient) - 1) < 1e-12);
  assert.ok(Math.abs(result.clippedGradient[0] / result.clippedGradient[1] - 0.75) < 1e-12);
});


test("three reset actions preserve the feasible archive", () => {
  const continued = forkReset(snapshot, "continue");
  const currentReset = forkReset(snapshot, "reset-current");
  const archiveReset = forkReset(snapshot, "reanchor-archive");

  assert.deepEqual(continued, snapshot);
  assert.deepEqual(currentReset.current, snapshot.current);
  assert.deepEqual(archiveReset.current, snapshot.archive);
  assert.deepEqual([currentReset.firstMoment, currentReset.secondMoment, currentReset.step], [[0, 0], [0, 0], 0]);
  assert.deepEqual([archiveReset.firstMoment, archiveReset.secondMoment, archiveReset.step], [[0, 0], [0, 0], 0]);
  for (const result of [continued, currentReset, archiveReset]) {
    assert.deepEqual(result.archive, snapshot.archive);
    assert.equal(result.archiveLoss, snapshot.archiveLoss);
  }
});
