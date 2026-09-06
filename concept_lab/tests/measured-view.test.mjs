import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { validateMeasured } from '../../docs/concept-lab/measured-view.js';
const source = JSON.parse(fs.readFileSync(new URL('../../docs/concept-lab/data/measured.json', import.meta.url)));
test('real measured bundle passes and cannot fabricate a trajectory', () => {
  assert.equal(validateMeasured(source).replay.topology, 376);
  const corrupt = structuredClone(source);
  corrupt.replay.projection.trajectory_available = true;
  assert.throws(() => validateMeasured(corrupt), /trajectory/);
});
test('reject nonmonotonic clock and worsening feasible archive', () => {
  const corrupt = structuredClone(source);
  corrupt.replay.phases.local.curve[1].seconds = -1;
  assert.throws(() => validateMeasured(corrupt), /clock/);
  corrupt.replay.phases.local.curve[1].seconds = 2;
  corrupt.replay.phases.local.curve[1].archive = 999;
  assert.throws(() => validateMeasured(corrupt), /archive/);
});
