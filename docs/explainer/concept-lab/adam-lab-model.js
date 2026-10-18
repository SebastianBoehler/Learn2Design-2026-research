import { adamStep, forkReset } from "./optimizer.js";
import { surfaceGradient } from "./reset-model.js";
import { getTopology, surfaceHeight, isFeasible } from "./landscape-model.js";

export const LAB_START = Object.freeze([1.85, -1.65]);
export const LAB_DEFAULTS = Object.freeze({
  learningRate: 0.085, beta1: 0.9, beta2: 0.999, clipNorm: 1, steps: 90, resetAt: 0, resetKind: "clear",
});

function record(id, state) {
  const loss = surfaceHeight(id, ...state.current);
  return isFeasible(id, ...state.current) && loss < state.archiveLoss
    ? { ...state, archive: [...state.current], archiveLoss: loss }
    : state;
}

/**
 * Run Adam on the analytic teaching surface. resetAt = 0 means never reset;
 * otherwise the chosen intervention is applied once, before that step's update.
 */
export function runAdamLab(topologyId, overrides = {}) {
  const p = { ...LAB_DEFAULTS, ...overrides };
  const archive = [...getTopology(topologyId).initialArchive];
  let state = record(topologyId, {
    current: [...LAB_START], archive, archiveLoss: surfaceHeight(topologyId, ...archive),
    firstMoment: [0, 0], secondMoment: [0, 0], step: 0,
  });
  const frames = [snapshot(topologyId, state, false)];
  for (let i = 1; i <= p.steps; i += 1) {
    const reset = p.resetAt > 0 && i === p.resetAt;
    if (reset) {
      state = record(topologyId, forkReset(state, p.resetKind === "reanchor" ? "reanchor-archive" : "reset-current"));
    }
    const { after } = adamStep(state, surfaceGradient(topologyId, state.current), {
      learningRate: p.learningRate, beta1: p.beta1, beta2: p.beta2, clipNorm: p.clipNorm,
    });
    state = record(topologyId, after);
    frames.push(snapshot(topologyId, state, reset));
  }
  const last = frames[frames.length - 1];
  return {
    frames,
    bestLoss: last.archiveLoss,
    infeasibleSteps: frames.filter((f) => !f.feasible).length,
    pathLength: frames.slice(1).reduce((sum, f, i) => sum + Math.hypot(f.point[0] - frames[i].point[0], f.point[1] - frames[i].point[1]), 0),
  };
}

function snapshot(id, state, reset) {
  return {
    point: [...state.current], loss: surfaceHeight(id, ...state.current), feasible: isFeasible(id, ...state.current),
    archive: [...state.archive], archiveLoss: state.archiveLoss, reset,
  };
}

/** First step whose best-feasible-so-far is within `target`; null if never reached. */
export function stepsToTarget(result, target) {
  const index = result.frames.findIndex((f) => f.archiveLoss <= target);
  return index < 0 ? null : index;
}
