export const value = x => x == null ? 'Not observed' : x.toFixed(5);
export const minutes = x => `${(x / 60).toFixed(1)} min`;
export function atTime(run, seconds) {
  return run.curve.findLast(p => p.seconds <= seconds);
}
export function hittingTime(run, target) {
  return run.curve.find(p => p.best != null && p.best <= target)?.seconds ?? null;
}
export function validate(data) {
  if (data.schema_version !== 1 || data.runs?.length !== 6 || !data.projections) throw Error('Unsupported evidence export');
  for (const r of data.runs) {
    if (!r.id || r.budget !== 14400 || !r.curve?.length || !r.points?.length || r.trajectory_available !== false) throw Error('Incomplete run evidence');
    let previous = -1, best = Infinity;
    for (const p of r.curve) {
      if (!Number.isFinite(p.seconds) || p.seconds < previous || p.seconds > r.budget ||
          (p.best !== null && (!Number.isFinite(p.best) || p.best > best))) throw Error('Invalid scored progress');
      previous = p.seconds;
      if (p.best !== null) best = p.best;
    }
    if (r.points.some(p => !p.xy?.every(Number.isFinite) || p.xy.length !== 2 || !Number.isFinite(p.seconds) ||
      (p.loss !== null && !Number.isFinite(p.loss)))) throw Error('Invalid measured geometry');
  }
  return data;
}
