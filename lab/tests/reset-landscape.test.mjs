import test from "node:test";
import assert from "node:assert/strict";
import { resetComparison, surfaceGradient, RESET_STEPS } from "../../docs/concept-lab/reset-model.js";
import { topologyIds, surfaceHeight, isFeasible } from "../../docs/concept-lab/landscape-model.js";
import { projectPoint, buildSurfaceMesh } from "../../docs/concept-lab/landscape-renderer.js";
import { loopProgress, attachLoop } from "../../docs/concept-lab/landscape-interaction.js";
import { adamStep } from "../../docs/concept-lab/optimizer.js";

test("reset arms use the same checkpoint and preserve independent feasible archives", () => {
  for (const id of topologyIds) {
    const { checkpoint, arms } = resetComparison(id);
    assert.equal(checkpoint.step, 22);
    assert.deepEqual(arms[0].frames[0].current, arms[1].frames[0].current);
    assert.deepEqual(arms[2].frames[0].current, checkpoint.archive);
    assert.deepEqual(arms[0].frames[0].firstMoment, checkpoint.firstMoment);
    assert.notDeepEqual(arms[0].frames[0].firstMoment, [0, 0]);
    for (const arm of arms) {
      assert.equal(arm.frames.length, RESET_STEPS + 1);
      if (arm.id !== "continue") {
        assert.equal(arm.frames[0].step, 0);
        assert.deepEqual(arm.frames[0].firstMoment, [0, 0]);
        assert.deepEqual(arm.frames[0].secondMoment, [0, 0]);
      }
      arm.frames.forEach((frame, i) => {
        assert.ok(isFeasible(id, ...frame.archive));
        assert.equal(frame.archiveLoss, surfaceHeight(id, ...frame.archive));
        assert.ok(frame.archiveLoss <= (i ? arm.frames[i - 1].archiveLoss : checkpoint.archiveLoss));
        if (!i) return;
        const previous = arm.frames[i - 1];
        const expected = adamStep(previous, surfaceGradient(id, previous.current), { learningRate: .085 }).after;
        assert.deepEqual(frame.current, expected.current);
        assert.notEqual(frame.archive, arms[(arms.indexOf(arm) + 1) % arms.length].frames[i].archive);
      });
    }
  }
});

test("direct camera rotation and tilt keep terrain inside narrow and wide canvases", () => {
  for (const id of topologyIds) for (const [width, height] of [[288, 350], [920, 460]]) {
    const mesh = buildSurfaceMesh(id, width, height, 0);
    for (const pitch of [.2, .49, .9]) for (let yaw = -Math.PI; yaw <= Math.PI; yaw += .3) {
      for (const cell of mesh) for (const vertex of cell.points) {
        const p = projectPoint({ x: vertex.worldX, y: vertex.worldY, z: vertex.z }, width, height, yaw, false, pitch);
        assert.ok(p.x > 0 && p.x < width && p.y > 0 && p.y < height, JSON.stringify({ p, width, height, pitch, yaw }));
      }
    }
  }
});

test("replay holds its completed archive before starting a new loop", () => {
  assert.equal(loopProgress(9000), .5);
  assert.equal(loopProgress(18000), 1);
  assert.equal(loopProgress(19999), 1);
  assert.equal(loopProgress(20000), 0);
  assert.equal(loopProgress(41000), 1 / 18);
});

test("autoplay pauses offscreen, preserves explicit pause, and respects reduced motion", () => {
  const originals = Object.fromEntries(["matchMedia", "requestAnimationFrame", "cancelAnimationFrame", "IntersectionObserver", "document"].map((key) => [key, globalThis[key]]));
  let observer, preferenceChange, visibilityChange;
  let pending = new Map(), token = 0, time = 0;
  const preference = { matches: false, addEventListener: (_, fn) => { preferenceChange = fn; } };
  globalThis.matchMedia = () => preference;
  globalThis.requestAnimationFrame = (fn) => { pending.set(++token, fn); return token; };
  globalThis.cancelAnimationFrame = (id) => pending.delete(id);
  globalThis.IntersectionObserver = class { constructor(fn) { observer = fn; } observe() {} };
  globalThis.document = { hidden: false, addEventListener: (_, fn) => { visibilityChange = fn; } };
  const play = { addEventListener: (_, fn) => { play.click = fn; } };
  const advance = (delta) => { time += delta; const callbacks = [...pending.values()]; pending.clear(); callbacks.forEach((fn) => fn(time)); };
  try {
    let progress;
    const controller = attachLoop({}, play, (p) => { progress = p; });
    assert.equal(pending.size, 0);
    observer([{ isIntersecting: true }]); advance(0); advance(9000);
    assert.equal(progress, .5);
    observer([{ isIntersecting: false }]); advance(5000); assert.equal(progress, .5);
    observer([{ isIntersecting: true }]); advance(0); advance(9000); assert.equal(progress, 1);
    advance(2000); assert.equal(progress, 0);
    controller.seek(.6); assert.equal(progress, .6); assert.equal(pending.size, 0);
    observer([{ isIntersecting: true }]); assert.equal(pending.size, 0);
    play.click(); assert.equal(pending.size, 1);
    document.hidden = true; visibilityChange(); assert.equal(pending.size, 0);
    document.hidden = false; visibilityChange(); assert.equal(pending.size, 1);
    preference.matches = true; preferenceChange(); assert.equal(pending.size, 0);
    play.click(); assert.equal(pending.size, 1); // Explicit playback remains available.
    pending.clear();
    attachLoop({}, { addEventListener() {} }, () => {});
    observer([{ isIntersecting: true }]); assert.equal(pending.size, 0);
  } finally {
    for (const [key, value] of Object.entries(originals)) {
      if (value === undefined) delete globalThis[key]; else globalThis[key] = value;
    }
  }
});
