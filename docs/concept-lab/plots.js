const POWER_BASES = [0.28, 0.36, 0.43, 0.51, 0.59, 0.67, 0.31, 0.39, 0.46, 0.54, 0.62, 0.71, 0.38];

export function sigmoidMap(z, lower = 0, upper = 1) {
  if (!(lower < upper)) throw new Error("lower bound must be smaller than upper bound");
  const sigma = z >= 0 ? 1 / (1 + Math.exp(-z)) : Math.exp(z) / (1 + Math.exp(z));
  return lower + (upper - lower) * sigma;
}

export function powerDiagnostics(ratios, penaltyKind = "squashed") {
  if (!["squashed", "relu", "quadratic", "zero"].includes(penaltyKind)) {
    throw new Error(`unknown penalty kind: ${penaltyKind}`);
  }
  const excesses = ratios.map((ratio) => Math.max(ratio - 1, 0));
  const penalties = excesses.map((excess) => {
    if (penaltyKind === "relu") return excess;
    if (penaltyKind === "quadratic") return excess * excess;
    if (penaltyKind === "zero") return 0;
    return excess / (1 + excess);
  });
  return {
    penalty: penalties.reduce((sum, value) => sum + value, 0),
    feasible: ratios.every((ratio) => ratio <= 1),
  };
}

function bandWeight(frequency, center, width) {
  const coordinate = Math.log10(frequency / center) / width;
  return Math.exp(-0.5 * coordinate * coordinate);
}

function referenceSensitivity(frequency) {
  const x = Math.log10(frequency / 100);
  const lowWall = 2.4e-23 * (40 / frequency) ** 2.25;
  const midFloor = 1.35e-24 * (1 + 0.12 * x ** 2);
  const highRise = 7.5e-25 * (frequency / 1200) ** 1.18;
  return Math.sqrt(lowWall ** 2 + midFloor ** 2 + highRise ** 2);
}

export function buildSensitivityExample({
  overall = -0.1,
  low = 0.08,
  mid = -0.04,
  high = 0.06,
  violationCount = 0,
  violationSeverity = 0.25,
  penaltyKind = "squashed",
} = {}) {
  const frequencies = Array.from({ length: 64 }, (_, index) => 20 * (5000 / 20) ** (index / 63));
  const reference = frequencies.map(referenceSensitivity);
  const contributions = frequencies.map((frequency) => (
    overall
    + low * bandWeight(frequency, 35, 0.28)
    + mid * bandWeight(frequency, 180, 0.32)
    + high * bandWeight(frequency, 1800, 0.34)
  ));
  const candidate = reference.map((value, index) => value * 10 ** contributions[index]);
  const sensitivityLoss = contributions.reduce((sum, value) => sum + value, 0) / contributions.length;
  const ranked = POWER_BASES.map((value, index) => ({ value, index })).sort((a, b) => b.value - a.value);
  const powerRatios = [...POWER_BASES];
  ranked.slice(0, violationCount).forEach(({ index }, rank) => {
    powerRatios[index] = 1 + violationSeverity * Math.max(1 - 0.025 * rank, 0.65);
  });
  const { penalty, feasible } = powerDiagnostics(powerRatios, penaltyKind);
  return {
    frequencies,
    reference,
    candidate,
    contributions,
    powerRatios,
    sensitivityLoss,
    penalty,
    totalLoss: sensitivityLoss + penalty,
    feasible,
  };
}

export function linePath(xValues, yValues, bounds) {
  const points = xValues.map((x, index) => {
    const px = ((x - bounds.xMin) / (bounds.xMax - bounds.xMin)) * bounds.width;
    const py = bounds.height - ((yValues[index] - bounds.yMin) / (bounds.yMax - bounds.yMin)) * bounds.height;
    return `${index ? "L" : "M"} ${px.toFixed(2)} ${py.toFixed(2)}`;
  });
  return points.join(" ");
}

export function svgElement(tag, attributes = {}) {
  const node = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attributes).forEach(([name, value]) => node.setAttribute(name, String(value)));
  return node;
}
