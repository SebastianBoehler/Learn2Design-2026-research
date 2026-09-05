import assert from 'node:assert/strict';
import test from 'node:test';
import { archiveAtProgress, topologyIds, trajectoryPoint, REPLAY_STEPS,
  RESET_PROGRESS, isFeasible } from '../../docs/concept-lab/landscape-model.js';
import { buildSurfaceMesh, projectPoint } from '../../docs/concept-lab/landscape-renderer.js';
import { coordinateStep } from '../../docs/concept-lab/coordinate-geometry.js';

test('archive never forgets a better feasible observation at any scrub position', () => {
  for (const id of topologyIds) {
    let best = Infinity;
    for (let step = 0; step <= REPLAY_STEPS * 3; step++) {
      const progress = step / (REPLAY_STEPS * 3);
      const archive = archiveAtProgress(id, progress);
      assert.ok(isFeasible(id, archive.x, archive.y));
      assert.ok(archive.loss <= best, `${id} regressed at ${progress}`);
      best = archive.loss;
    }
    const original = archiveAtProgress(id, 0.37);
    archiveAtProgress(id, 0.05);
    archiveAtProgress(id, 0.95);
    assert.deepEqual(archiveAtProgress(id, 0.37), original);
  }
});

test('a reanchor lands on the best feasible observation available before the jump', () => {
  for (const id of topologyIds) {
    const before = archiveAtProgress(id, RESET_PROGRESS - 1 / REPLAY_STEPS);
    const jump = trajectoryPoint(id, 3, RESET_PROGRESS);
    assert.equal(jump.x, before.x);
    assert.equal(jump.y, before.y);
    assert.equal(jump.loss, before.loss);
    assert.ok(jump.feasible);
  }
});

test('terrain fits desktop and narrow canvases throughout the rotation range', () => {
  for (const id of topologyIds) for (const [width, height] of [[920, 460], [358, 350], [288, 350]]) {
    for (const degrees of [-120, -90, -39, 0, 30]) {
      const yaw = degrees * Math.PI / 180;
      const points = buildSurfaceMesh(id, width, height, yaw).flatMap(c => c.points);
      for (const p of points) {
        assert.ok(p.x >= 0 && p.x <= width && p.y >= 0 && p.y <= height,
          `clipped ${id} at ${width}px, ${degrees}°: ${p.x},${p.y}`);
        const map = projectPoint({x:p.worldX,y:p.worldY,z:p.z},width,height,yaw,true);
        assert.ok(map.x >= 0 && map.x <= width && map.y >= 0 && map.y <= height);
      }
    }
  }
});

test('equal optimizer steps compress in physical coordinates near either bound', () => {
  const center = coordinateStep(0);
  for (const z of [-8, 8]) {
    const edge = coordinateStep(z);
    assert.ok(edge.next > edge.theta);
    assert.ok(edge.next - edge.theta < (center.next - center.theta) / 100);
    assert.ok(edge.derivative < center.derivative / 100);
    assert.ok(edge.theta > 0 && edge.next < 1);
  }
});
