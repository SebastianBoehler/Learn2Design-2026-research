const ink = '#233b36', accent = '#096e59', muted = '#75877f';
const bounds = values => [Math.min(...values), Math.max(...values)];
const normalize = (v, [lo, hi]) => (v - lo) / (hi - lo || 1);

export function cloud(canvas, run, peers, seconds, camera, flat, selected) {
  const width = canvas.clientWidth, height = canvas.clientHeight, ratio = devicePixelRatio || 1;
  canvas.width = width * ratio; canvas.height = height * ratio;
  const ctx = canvas.getContext('2d');
  if (!ctx) throw Error('Canvas is unavailable');
  ctx.scale(ratio, ratio);
  const all = peers.flatMap(r => r.points).filter(p => p.loss !== null);
  const bx = bounds(all.map(p => p.xy[0])), by = bounds(all.map(p => p.xy[1]));
  const bz = bounds(all.map(p => Math.asinh(p.loss)));
  const project=projector(width,height,camera,flat);
  function line(a, b, color = '#d4dbd1') {
    ctx.strokeStyle = color; ctx.beginPath(); ctx.moveTo(...a); ctx.lineTo(...b); ctx.stroke();
  }
  for (let n = -1; n <= 1.001; n += .25) {
    line(project(n, -1, 0), project(n, 1, 0));
    line(project(-1, n, 0), project(1, n, 0));
  }
  ctx.font = '11px ui-monospace, monospace'; ctx.fillStyle = muted;
  const labels = [[1.05, -1, 0, 'PC1'], [-1, 1.05, 0, 'PC2']];
  for (const [x,y,z,text] of labels) { const p = project(x,y,z); ctx.fillText(text,p[0],p[1]); }
  if (!flat) {
    line(project(-1, -1, 0), project(-1, -1, 1), '#8fa299');
    for (const fraction of [0, .5, 1]) {
      const p = project(-1, -1, fraction);
      ctx.fillText(Math.sinh(bz[0] + fraction * (bz[1] - bz[0])).toFixed(1), p[0] + 5, p[1]);
    }
  }
  const projected = run.points.filter(p => p.seconds <= seconds && p.loss !== null).map(p => {
    const z = normalize(Math.asinh(p.loss), bz);
    return { p, z, position: project(normalize(p.xy[0], bx) * 2 - 1, normalize(p.xy[1], by) * 2 - 1, z) };
  }).sort((a,b) => a.position[2] - b.position[2]);
  for (const {p, z, position: [x,y]} of projected) {
    ctx.beginPath(); ctx.arc(x,y, p.index === selected ? 5 : 2.8,0,2 * Math.PI);
    ctx.strokeStyle = p.feasible ? accent : muted;
    ctx.fillStyle = `hsl(164 55% ${25 + z * 42}%)`;
    if (p.feasible) ctx.fill(); else ctx.stroke();
    if (p.index === selected) {
      line([x - 8,y], [x + 8,y], ink); line([x,y-8], [x,y+8], ink);
    }
  }
  ctx.fillStyle = muted;
  ctx.fillText(flat ? 'Color: loss · darker is lower' : 'Height: loss, asinh scale', 12, 20);
  return projected.map(({p,position}) => ({index:p.index,x:position[0],y:position[1]}));
}

export function curvePlot(runs, seconds, selectedId) {
  const width = 1100, height = 235, left = 55, right = 1070, top = 25, bottom = 200;
  const ys = runs.flatMap(r => r.curve.filter(p => p.best !== null).map(p => Math.asinh(p.best)));
  const range = bounds(ys);
  const x = t => left + t / 14400 * (right - left);
  const y = loss => bottom - normalize(Math.asinh(loss), range) * (bottom - top);
  const parts = [];
  for (const t of [0,3600,7200,10800,14400]) {
    parts.push(`<line x1="${x(t)}" y1="${top}" x2="${x(t)}" y2="${bottom}" stroke="#d4dbd1"/><text x="${x(t)}" y="225" text-anchor="middle">${t/3600}h</text>`);
  }
  for (const f of [0,.5,1]) {
    const v = Math.sinh(range[0]+f*(range[1]-range[0]));
    parts.push(`<text x="45" y="${y(v)+4}" text-anchor="end">${v.toFixed(2)}</text>`);
  }
  for (const run of runs) {
    const pts = run.curve.filter(p => p.best !== null && p.seconds <= seconds);
    if (!pts.length) continue;
    let path = `M${x(pts[0].seconds)},${y(pts[0].best)}`;
    for (const p of pts.slice(1)) path += `H${x(p.seconds)}V${y(p.best)}`;
    path += `H${x(Math.min(seconds,run.curve.at(-1).seconds))}`;
    parts.push(`<path d="${path}" fill="none" stroke="${run.id===selectedId ? accent : muted}" stroke-width="${run.id===selectedId ? 2.5 : 1.5}" ${run.id===selectedId ? '' : 'stroke-dasharray="5 4"'}/>`);
  }
  parts.push(`<line x1="${x(seconds)}" x2="${x(seconds)}" y1="10" y2="${bottom}" stroke="#ba740c"/>`);
  return `<svg viewBox="0 0 ${width} ${height}" role="img" aria-label="Recorded best feasible loss by scored time; vertical scale is asinh loss" style="font:11px ui-monospace,monospace;fill:${muted}">${parts.join('')}</svg>`;
}
import {projector} from './camera.mjs';
