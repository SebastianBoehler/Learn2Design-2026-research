import test from "node:test";
import assert from "node:assert/strict";
import { runAdamLab, stepsToTarget } from "../../docs/concept-lab/adam-lab-model.js";

test("runs are deterministic and archive loss never increases", () => {
  const a = runAdamLab("topology-a");
  const b = runAdamLab("topology-a");
  assert.deepEqual(a.frames, b.frames);
  a.frames.slice(1).forEach((f, i) => assert.ok(f.archiveLoss <= a.frames[i].archiveLoss + 1e-12));
});

test("no reset marks nothing; a reset marks exactly one frame", () => {
  assert.equal(runAdamLab("topology-a").frames.filter((f) => f.reset).length, 0);
  const marked = runAdamLab("topology-a", { resetAt: 30 }).frames.filter((f) => f.reset);
  assert.equal(marked.length, 1);
});

test("a reset leaves earlier frames unchanged", () => {
  const base = runAdamLab("topology-b");
  const reset = runAdamLab("topology-b", { resetAt: 30, resetKind: "reanchor" });
  assert.deepEqual(base.frames.slice(0, 30), reset.frames.slice(0, 30));
  assert.notDeepEqual(base.frames[31].point, reset.frames[31].point);
});

test("learning rate changes the path", () => {
  const slow = runAdamLab("topology-a", { learningRate: 0.02 });
  const fast = runAdamLab("topology-a", { learningRate: 0.3 });
  assert.ok(fast.pathLength > slow.pathLength);
});

test("a larger step reaches the default result sooner; a tiny one never does", () => {
  const target = runAdamLab("topology-a").bestLoss + 0.05;
  const base = stepsToTarget(runAdamLab("topology-a"), target);
  assert.ok(stepsToTarget(runAdamLab("topology-a", { learningRate: 0.4 }), target) < base);
  assert.equal(stepsToTarget(runAdamLab("topology-a", { learningRate: 0.02 }), target), null);
});
