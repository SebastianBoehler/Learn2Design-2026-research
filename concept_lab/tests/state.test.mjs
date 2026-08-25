import test from "node:test";
import assert from "node:assert/strict";

import {
  createLearnerState,
  getState,
  resetState,
  subscribe,
  updateState,
  validateEvidenceBundle,
} from "../../docs/concept-lab/state.js";


test("creates one complete canonical learner state", () => {
  const state = createLearnerState(147);

  assert.equal(state.selectedTopology, 147);
  assert.deepEqual(state.currentPoint, [1.1, -0.4]);
  assert.deepEqual(state.archivePoint, [-0.8, 0.6]);
  assert.equal(state.adamStep, 37);
  assert.equal(state.resetAction, "continue");
});


test("updates state immutably and notifies subscribers", () => {
  resetState();
  const before = getState();
  const notifications = [];
  const unsubscribe = subscribe((state) => notifications.push(state));

  updateState({ coordinateZ: 2, physicalTheta: 0.881 });
  unsubscribe();

  assert.notEqual(getState(), before);
  assert.equal(before.coordinateZ, 0);
  assert.equal(getState().coordinateZ, 2);
  assert.equal(notifications.length, 1);
});


test("rejects unknown state fields", () => {
  assert.throws(() => updateState({ inventedField: true }), /unknown learner state field/);
});


test("validates the measured evidence schema", () => {
  const bundle = {
    schema_version: 2,
    datasets: { exp051: {}, exp052_053: {}, exp055: {}, exp065: {} },
  };
  assert.equal(validateEvidenceBundle(bundle), bundle);
  assert.throws(() => validateEvidenceBundle({ schema_version: 1, datasets: bundle.datasets }), /schema version/);
  assert.throws(() => validateEvidenceBundle({
    schema_version: 2,
    datasets: { exp051: {}, exp052_053: {}, exp055: {} },
  }), /missing dataset: exp065/);
});
