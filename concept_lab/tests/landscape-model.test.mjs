import assert from "node:assert/strict";
import test from "node:test";

import { buildSurfaceMesh } from "../../docs/concept-lab/landscape-3d.js";
import {
  archiveAtProgress,
  getTopology,
  isFeasible,
  surfaceHeight,
  trajectoryPoint,
} from "../../docs/concept-lab/landscape-model.js";


test("topologies induce different teaching landscapes", () => {
  const point = [0.8, -0.6];

  assert.notEqual(
    surfaceHeight("topology-a", ...point),
    surfaceHeight("topology-b", ...point),
  );
  assert.notEqual(getTopology("topology-a").summary, getTopology("topology-b").summary);
});

test("physical infeasibility is separate from the surface height", () => {
  const topology = getTopology("topology-a");
  const { x, y } = topology.infeasiblePocket;

  assert.equal(isFeasible("topology-a", x, y), false);
  assert.ok(Number.isFinite(surfaceHeight("topology-a", x, y)));
});

test("the illustrated reanchor is a discontinuous state transition", () => {
  const before = trajectoryPoint("topology-a", 3, 0.579);
  const after = trajectoryPoint("topology-a", 3, 0.581);

  assert.equal(before.reset, false);
  assert.equal(after.reset, true);
  assert.ok(Math.hypot(after.x - before.x, after.y - before.y) > 0.8);
});

test("the feasible archive only improves as the animation advances", () => {
  const early = archiveAtProgress("topology-b", 0.25);
  const middle = archiveAtProgress("topology-b", 0.6);
  const late = archiveAtProgress("topology-b", 1);

  assert.ok(isFeasible("topology-b", early.x, early.y));
  assert.ok(isFeasible("topology-b", middle.x, middle.y));
  assert.ok(isFeasible("topology-b", late.x, late.y));
  assert.ok(middle.loss <= early.loss);
  assert.ok(late.loss <= middle.loss);
});

test("the terrain mesh keeps world and projected coordinates separate", () => {
  const cells = buildSurfaceMesh("topology-a", 920, 540, -0.68);
  const points = cells.flatMap(({ points: corners }) => corners);

  assert.equal(cells.length, 625);
  assert.ok(points.every(({ worldX, worldY }) => Math.abs(worldX) <= 2.45 && Math.abs(worldY) <= 2.45));
  assert.ok(points.some(({ x, y }) => x > 500 && y > 200));
});
