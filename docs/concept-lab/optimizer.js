function cloneSnapshot(snapshot) {
  return {
    ...snapshot,
    current: [...snapshot.current],
    archive: [...snapshot.archive],
    firstMoment: [...snapshot.firstMoment],
    secondMoment: [...snapshot.secondMoment],
  };
}

export function analyticSurface(x, y) {
  const basin = 0.18 * (x + 0.65) ** 2 + 0.24 * (y - 0.45) ** 2;
  const coupling = 0.09 * (x - y) ** 2;
  const ridge = 0.34 * Math.sin(1.45 * x + 0.2) * Math.cos(1.2 * y - 0.1);
  const localDip = -0.72 * Math.exp(-((x + 0.75) ** 2 + (y - 0.55) ** 2) / 0.32);
  return basin + coupling + ridge + localDip;
}

export function feasiblePoint(x, y) {
  const insideBox = Math.abs(x) <= 2.4 && Math.abs(y) <= 2.4;
  const normalizedPower = ((x + 0.5) / 1.7) ** 2 + ((y - 0.1) / 1.25) ** 2;
  return insideBox && normalizedPower <= 1;
}

export function forkReset(snapshot, action) {
  const result = cloneSnapshot(snapshot);
  if (action === "continue") return result;
  if (action === "reset-current") {
    return { ...result, firstMoment: [0, 0], secondMoment: [0, 0], step: 0 };
  }
  if (action === "reanchor-archive") {
    return { ...result, current: [...result.archive], firstMoment: [0, 0], secondMoment: [0, 0], step: 0 };
  }
  throw new Error(`unknown reset action: ${action}`);
}

export function adamStep(snapshot, rawGradient, options = {}) {
  const {
    learningRate = 0.2,
    beta1 = 0.9,
    beta2 = 0.999,
    epsilon = 1e-8,
    clipNorm = 1,
  } = options;
  const before = cloneSnapshot(snapshot);
  const norm = Math.hypot(...rawGradient);
  const scale = norm > clipNorm ? clipNorm / norm : 1;
  const clippedGradient = rawGradient.map((value) => value * scale);
  const firstMoment = clippedGradient.map((value, index) => beta1 * before.firstMoment[index] + (1 - beta1) * value);
  const secondMoment = clippedGradient.map((value, index) => beta2 * before.secondMoment[index] + (1 - beta2) * value ** 2);
  const step = before.step + 1;
  const correctedFirst = firstMoment.map((value) => value / (1 - beta1 ** step));
  const correctedSecond = secondMoment.map((value) => value / (1 - beta2 ** step));
  const update = correctedFirst.map((value, index) => learningRate * value / (Math.sqrt(correctedSecond[index]) + epsilon));
  const after = {
    ...before,
    current: before.current.map((value, index) => value - update[index]),
    firstMoment,
    secondMoment,
    step,
  };
  return { before, rawGradient: [...rawGradient], clippedGradient, correctedFirst, correctedSecond, update, after };
}
