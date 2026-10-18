// Best feasible loss reached by `minutes` of scored time, from a monotone step curve
// of [minutes, loss] points. Returns null before the first logged feasible point.
export function lossAtBudget(curve, minutes) {
  let best = null;
  for (const [t, loss] of curve) {
    if (t > minutes) break;
    best = loss;
  }
  return best;
}

export function rankAtBudget(panel, minutes) {
  return Object.entries(panel)
    .map(([method, curve]) => [method, lossAtBudget(curve, minutes)])
    .filter(([, loss]) => loss !== null)
    .sort((a, b) => a[1] - b[1]);
}
