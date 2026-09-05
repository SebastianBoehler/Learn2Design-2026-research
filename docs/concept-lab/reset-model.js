import { adamStep, forkReset } from "./optimizer.js";
import { getTopology, surfaceHeight, isFeasible } from "./landscape-model.js";

export const RESET_STEPS = 45;
export const RESET_ACTIONS = [
  { id: "continue", title: "Continue", color: "#ffcc80", detail: "Keep the current point and Adam’s memory. The existing direction and scale estimates carry into the next step." },
  { id: "reset-current", title: "Clear memory", color: "#79d8cf", detail: "Stay at the current point. Clear the first moment, second moment, and step counter. The next direction is rebuilt from the local gradient." },
  { id: "reanchor-archive", title: "Return to best + clear", color: "#dbb6ff", detail: "Jump to the saved best feasible point, then clear Adam’s memory. The dashed segment is a reset, not a downhill step." },
  { id: "fresh-start", title: "Fresh start + clear", color: "#f5a4a4", detail: "Move to a new starting point and clear Adam’s memory. Here the draw is fixed for repeatability; a random restart would sample a new point." },
];

export function surfaceGradient(id, point) {
  const h = 1e-5;
  const [x, y] = point;
  return [(surfaceHeight(id, x + h, y) - surfaceHeight(id, x - h, y)) / (2 * h),
    (surfaceHeight(id, x, y + h) - surfaceHeight(id, x, y - h)) / (2 * h)];
}

function record(id, snapshot) {
  const loss = surfaceHeight(id, ...snapshot.current);
  if (isFeasible(id, ...snapshot.current) && loss < snapshot.archiveLoss) {
    return { ...snapshot, archive: [...snapshot.current], archiveLoss: loss };
  }
  return snapshot;
}

function advance(id, snapshot) {
  return record(id, adamStep(snapshot, surfaceGradient(id, snapshot.current), { learningRate: 0.085 }).after);
}

export function resetComparison(id) {
  const archive = [...getTopology(id).initialArchive];
  let checkpoint = { current: [1.85, -1.65], archive, archiveLoss: surfaceHeight(id, ...archive),
    firstMoment: [0, 0], secondMoment: [0, 0], step: 0 };
  checkpoint = record(id, checkpoint);
  // Build real moment history, then fork all actions from this exact checkpoint.
  for (let i = 0; i < 22; i += 1) checkpoint = advance(id, checkpoint);
  const arms = RESET_ACTIONS.map((action) => {
    let state = forkReset(checkpoint, action.id === "fresh-start" ? "reset-current" : action.id);
    if (action.id === "fresh-start") state.current = [-1.9, -1.6];
    state = record(id, state);
    const frames = [state];
    for (let i = 0; i < RESET_STEPS; i += 1) { state = advance(id, state); frames.push(state); }
    return { ...action, frames };
  });
  return { checkpoint, arms };
}
