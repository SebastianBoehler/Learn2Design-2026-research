// Acts V–VI: measured results from story.json (built by build_data.py from the report's own inputs) and report Table 1.
import { el, lin, fmt, mean, median, onView, tween } from './core.js';

const $ = (root, s) => root.querySelector(s);
const svgBox = (root, W, H) => { const s = $(root, 'svg'); s.setAttribute('viewBox', `0 0 ${W} ${H}`); s.innerHTML = ''; return s; };
const yAxis = (svg, sy, vals, x0, x1) => vals.forEach(v => { el('line', { x1: x0, x2: x1, y1: sy(v), y2: sy(v), class: v === 0 ? 'zero' : 'ax' }, svg);
  el('text', { x: x0 - 6, y: sy(v) + 4, 'text-anchor': 'end', text: v === 0 ? '0' : fmt(v, 1) }, svg); });

// ---------------------------------------------------------------- the gap opens early: final method, 10 Round 3 topologies
export function curves(root, D) {
  const W = 640, H = 300, m = { l: 44, r: 20, t: 16, b: 32 }, svg = svgBox(root, W, H), { t_min, cases } = D.r3;
  const sx = lin(0, 240, m.l, W - m.r), sy = lin(-0.75, 1.0, H - m.b, m.t), cl = y => Math.min(1.0, y);
  el('rect', { x: sx(0), y: m.t, width: sx(15) - sx(0), height: H - m.t - m.b, fill: 'var(--ours-soft)' }, svg);
  el('text', { x: sx(15) + 4, y: m.t + 10, fill: 'var(--ours)', text: 'first 15 min' }, svg);
  yAxis(svg, sy, [-0.5, 0, 0.5, 1.0], m.l, W - m.r);
  for (const [f, lab] of [[0.33, 'commit'], [0.75, 'annealing']]) { el('line', { x1: sx(240 * f), x2: sx(240 * f), y1: m.t, y2: H - m.b, stroke: 'var(--stone)', 'stroke-dasharray': '1 3' }, svg); el('text', { x: sx(240 * f) + 4, y: H - m.b - 6, text: lab }, svg); }
  [0, 60, 120, 180, 240].forEach(t => el('text', { x: sx(t), y: H - 10, 'text-anchor': 'middle', text: t / 60 + ' h' }, svg));
  const ys = Object.values(cases).map(c => c.y), med = t_min.map((_, i) => { const v = ys.map(y => y[i]).filter(v => v != null); return v.length ? median(v) : null; });
  const path = (y, n) => y.slice(0, n).map((v, i) => v == null ? '' : `${i && y[i - 1] != null ? 'L' : 'M'}${sx(t_min[i]).toFixed(1)},${sy(cl(v)).toFixed(1)}`).join('');
  const lines = ys.map(() => el('path', { fill: 'none', stroke: 'var(--ours)', 'stroke-width': 0.9, opacity: 0.4 }, svg));
  const ml = el('path', { fill: 'none', stroke: 'var(--ours)', 'stroke-width': 2.6 }, svg);
  const cur = el('line', { y1: m.t, y2: H - m.b, stroke: 'var(--ink)', 'stroke-width': 0.8 }, svg), out = $(root, '.readout');
  const draw = n => { lines.forEach((l, i) => l.setAttribute('d', path(ys[i], n))); ml.setAttribute('d', path(med, n));
    const i = Math.max(0, n - 1); cur.setAttribute('x1', sx(t_min[i])); cur.setAttribute('x2', sx(t_min[i]));
    out.innerHTML = `${Math.round(t_min[i])} min · median best loss <b>${med[i] == null ? '—' : fmt(med[i])}</b> · final median <b>${fmt(med[med.length - 1])}</b>`; };
  const sl = $(root, '[name=tmin]'); sl.max = t_min.length; sl.addEventListener('input', () => draw(+sl.value));
  onView(root, () => tween(4200, k => { const n = Math.round(1 + k * (t_min.length - 1)); sl.value = n; draw(n); }));
  draw(1);
}

// ---------------------------------------------------------------- the official Round 3 leaderboard, other teams by rank only
export function board(root, D) {
  const W = 640, H = 140, m = { l: 20, r: 20 }, svg = svgBox(root, W, H), rows = D.leaderboard;
  const lo = -0.6, hi = 1.2, sx = lin(lo, hi, m.l, W - m.r), y = 58;
  el('line', { x1: sx(lo), x2: sx(hi), y1: y, y2: y, class: 'ax' }, svg);
  [-0.5, 0, 0.5, 1.0].forEach(v => el('text', { x: sx(v), y: y + 48, 'text-anchor': 'middle', text: v ? fmt(v, 1) : '0' }, svg));
  el('text', { x: sx(lo), y: H - 4, text: '← better' }, svg); el('text', { x: sx(hi), y: H - 4, 'text-anchor': 'end', text: 'mean feasible loss, Round 3 (official)' }, svg);
  for (const r of rows) { const v = Math.min(hi, r.loss);
    el('line', { x1: sx(v), x2: sx(v), y1: y - (r.ours ? 22 : 9), y2: y + (r.ours ? 0 : 9), stroke: r.ours ? 'var(--ours)' : r.rank <= 3 ? 'var(--signal)' : 'var(--stone)', 'stroke-width': r.ours ? 2.5 : 1.2, opacity: r.ours ? 1 : 0.6 }, svg); }
  const ours = rows.find(r => r.ours);
  el('text', { x: sx(ours.loss), y: y - 28, 'text-anchor': 'middle', fill: 'var(--ours)', class: 'lbl', text: `our Round 3 entry: rank ${ours.rank} of ${rows.length}, ${fmt(ours.loss)}` }, svg);
  el('text', { x: sx(rows[0].loss), y: y - 16, fill: 'var(--signal)', text: `rank 1: ${fmt(rows[0].loss, 2)}` }, svg);
  const loc = mean(Object.values(D.r3.cases).map(c => c.best));
  el('line', { x1: sx(loc), x2: sx(loc), y1: y + 4, y2: y + 20, stroke: 'var(--ours)', 'stroke-width': 2, 'stroke-dasharray': '2 2' }, svg);
  el('text', { x: sx(loc) + 6, y: y + 20, fill: 'var(--ours)', text: `final method, our H100 rerun: ${fmt(loc)} (not an official score)` }, svg);
}

// ---------------------------------------------------------------- does it work: incumbent vs library + audition on 8 fresh layouts
export function panel(root, D) {
  const W = 420, H = 280, m = { l: 44, r: 70, t: 18, b: 36 }, svg = svgBox(root, W, H), P = D.panel7;
  const sx = [m.l + 50, W - m.r - 20], sy = lin(-0.3, 0.4, H - m.b, m.t);
  yAxis(svg, sy, [-0.2, 0, 0.2, 0.4], m.l, W - m.r);
  ['refine one\nincumbent', 'library\n+ audition'].forEach((t, i) => t.split('\n').forEach((s, j) => el('text', { x: sx[i], y: H - 20 + j * 12, 'text-anchor': 'middle', text: s }, svg)));
  const segs = P.map(p => ({ p, l: el('line', { stroke: p.library < p.incumbent ? 'var(--ours)' : 'var(--hair)', 'stroke-width': 1.3 }, svg),
    a: el('circle', { r: 4, fill: 'var(--base)' }, svg), b: el('circle', { r: 4, fill: 'var(--ours)' }, svg) }));
  const mi = mean(P.map(p => p.incumbent)), ml = mean(P.map(p => p.library));
  const bars = [[0, mi], [1, ml]].map(([i, v]) => { el('line', { x1: sx[i] - 18, x2: sx[i] + 18, y1: sy(v), y2: sy(v), stroke: 'var(--ink)', 'stroke-width': 2.4 }, svg);
    return el('text', { x: sx[i] + (i ? 24 : -24), y: sy(v) + 4, 'text-anchor': i ? 'start' : 'end', class: 'lbl', text: fmt(v) }, svg); });
  void bars;
  const draw = k => segs.forEach(({ p, l, a, b }) => { const y1 = p.incumbent + (p.library - p.incumbent) * k;
    l.setAttribute('x1', sx[0]); l.setAttribute('y1', sy(p.incumbent)); l.setAttribute('x2', sx[0] + (sx[1] - sx[0]) * k); l.setAttribute('y2', sy(y1));
    a.setAttribute('cx', sx[0]); a.setAttribute('cy', sy(p.incumbent)); b.setAttribute('cx', sx[0] + (sx[1] - sx[0]) * k); b.setAttribute('cy', sy(y1)); });
  draw(0); onView(root, () => tween(1600, draw));
  const better = P.filter(p => p.library < p.incumbent).length;
  $(root, '.readout').innerHTML = `better on <b>${better} of ${P.length}</b> · paired Δ <b>${fmt(ml - mi)}</b> (SE 0.080, report Fig. 2b)`;
}

// ---------------------------------------------------------------- what we tried (report Table 1)
const TRIED = [['public-dataset donors vs random starts', -1.08, 6, 1], ['own endpoint library vs incumbent', -0.28, 16, 1],
  ['grid rotations, 16 library chains', -0.051, 22, 1], ['commit at 33 %', -0.039, 20, 1], ['annealing copy (within run)', -0.007, 13, 1],
  ['one-hour audition', 0.004, 12, 0], ['secant steps vs Adam', -0.006, 8, 0], ['periodic tuning chart', -0.016, 14, 0],
  ['commit later (42 %)', 0.010, 21, 0], ['later learning-rate decay', 0.035, 24, 0], ['CMA-ES', 0.040, 2, 0], ['L-BFGS vs Adam (stalls)', 0.10, 8, 0]];
export function tried(root) {
  const W = 640, row = 21, m = { l: 250, r: 70, t: 20 }, H = m.t + TRIED.length * row + 10, svg = svgBox(root, W, H);
  // signed square-root scale so −1.08 and −0.007 are both visible
  const ss = v => Math.sign(v) * Math.sqrt(Math.abs(v)), sx = lin(ss(-1.1), ss(0.15), m.l, W - m.r);
  el('line', { x1: sx(0), x2: sx(0), y1: 6, y2: H - 4, stroke: 'var(--stone)' }, svg);
  el('text', { x: sx(0) - 6, y: 12, 'text-anchor': 'end', text: '← helps' }, svg); el('text', { x: sx(0) + 6, y: 12, text: 'hurts →' }, svg);
  const rects = TRIED.map(([lab, d, n, adopted], i) => { const y = m.t + i * row;
    el('text', { x: m.l - 10, y: y + 14, 'text-anchor': 'end', class: 'lbl', text: lab, opacity: adopted ? 1 : 0.65 }, svg);
    const r = el('rect', { y: y + 4, height: 13, rx: 2, fill: adopted ? 'var(--ours)' : 'var(--base)' }, svg);
    el('text', { x: d < 0 ? sx(0) + 6 : sx(ss(d)) + 6, y: y + 14, text: `${fmt(d, Math.abs(d) < 0.1 ? 3 : 2)}  n=${n}` }, svg);
    return [r, d]; });
  const draw = k => rects.forEach(([r, d]) => { const x = sx(ss(d) * k); r.setAttribute('x', Math.min(x, sx(0))); r.setAttribute('width', Math.abs(x - sx(0))); });
  draw(0); onView(root, () => tween(1400, draw));
}

// ---------------------------------------------------------------- after the deadline: same method, faster exact solver
export function solver(root, D) {
  const W = 420, H = 280, m = { l: 44, r: 60, t: 16, b: 40 }, svg = svgBox(root, W, H), S = D.after.solver;
  const cols = [['reference', 'reference\nsimulator', 'var(--base)'], ['fast', 'our exact\nfast solver', 'var(--ours)'], ['fused', '+ fused\nloop', 'var(--signal)']];
  const sx = i => m.l + 40 + i * (W - m.l - m.r - 60) / 2, sy = lin(-0.75, -0.25, H - m.b, m.t);
  yAxis(svg, sy, [-0.7, -0.5, -0.3], m.l, W - m.r);
  cols.forEach(([, t], i) => t.split('\n').forEach((s, j) => el('text', { x: sx(i), y: H - 24 + j * 12, 'text-anchor': 'middle', text: s }, svg)));
  const ln = S.map(() => el('path', { fill: 'none', stroke: 'var(--hair)' }, svg));
  const dots = S.map(() => cols.map(([, , col]) => el('circle', { r: 3.5, fill: col }, svg)));
  const draw = k => S.forEach((s, j) => { const v = cols.map(([key]) => s.reference + (s[key] - s.reference) * k);
    ln[j].setAttribute('d', v.map((y, i) => `${i ? 'L' : 'M'}${sx(i)},${sy(y)}`).join('')); dots[j].forEach((d, i) => { d.setAttribute('cx', sx(i)); d.setAttribute('cy', sy(v[i])); }); });
  cols.forEach(([key], i) => { const v = mean(S.map(s => s[key])); el('line', { x1: sx(i) - 16, x2: sx(i) + 16, y1: sy(v), y2: sy(v), stroke: 'var(--ink)', 'stroke-width': 2.2 }, svg);
    el('text', { x: sx(i) + 20, y: sy(v) + 4, class: 'lbl', text: fmt(v) }, svg); });
  draw(0); onView(root, () => tween(1600, draw));
}

// ---------------------------------------------------------------- 26 GraviTune bands: ours vs GraviTune's best (re-scored)
export function bands(root, D) {
  const B = D.after.bands, W = 640, H = 270, m = { l: 44, r: 12, t: 16, b: 76 }, svg = svgBox(root, W, H);
  const lo = Math.floor(Math.min(...B.map(b => Math.min(b.ours, b.gt))) * 4) / 4, hi = Math.max(0.5, Math.ceil(Math.max(...B.map(b => b.gt)) * 4) / 4);
  const sx = i => m.l + (i + 0.5) * (W - m.l - m.r) / B.length, sy = lin(lo, hi, H - m.b, m.t);
  yAxis(svg, sy, [-1.5, -1, -0.5, 0, 0.5, 1, 1.5].filter(v => v >= lo && v <= hi), m.l, W - m.r);
  const lab = b => b.band.replace('continuous_', 'cw ').replace('narrow_post_merger', 'narrow PM').replace('post_merger', 'post-merger').replace('_', '–');
  const items = B.map((b, i) => { el('text', { x: sx(i), y: H - m.b + 10, transform: `rotate(55 ${sx(i)} ${H - m.b + 10})`, 'font-size': 9.5, text: lab(b) }, svg);
    return { b, l: el('line', { x1: sx(i), x2: sx(i), stroke: 'var(--hair)', 'stroke-width': 2 }, svg), g: el('rect', { x: sx(i) - 3.5, width: 7, height: 7, fill: 'var(--base)' }, svg), o: el('circle', { cx: sx(i), r: 4.2, fill: 'var(--ours)' }, svg) }; });
  const draw = k => items.forEach(({ b, l, g, o }) => { const y = b.gt + (b.ours - b.gt) * k; g.setAttribute('y', sy(b.gt) - 3.5);
    l.setAttribute('y1', sy(b.gt)); l.setAttribute('y2', sy(y)); o.setAttribute('cy', sy(y)); });
  draw(0); onView(root, () => tween(1800, draw));
  $(root, '.readout').innerHTML = `ours deeper in <b>${B.filter(b => b.ours < b.gt).length} of ${B.length}</b> bands · median gap <b>${fmt(median(B.map(b => b.ours - b.gt)))}</b>`;
}

// ---------------------------------------------------------------- transfer to new bands: donors, shuffled donors, no donors
export function transfer(root, D) {
  const W = 640, H = 250, m = { l: 44, r: 12, t: 26, b: 30 }, svg = svgBox(root, W, H), TR = D.after.transfer;
  const arms = [['broadband donors', 'var(--ours)'], ['shuffled donors', 'var(--signal)'], ['no donors', 'var(--base)']];
  const bands = [['29_166', '29–166 Hz'], ['supernova', 'supernova'], ['post_merger', 'post-merger']], sy = lin(-1.1, 0.8, H - m.b, m.t);
  yAxis(svg, sy, [-1, -0.5, 0, 0.5], m.l, W - m.r);
  arms.forEach(([a, col], j) => { el('circle', { cx: m.l + 10 + j * 150, cy: 10, r: 4, fill: col }, svg); el('text', { x: m.l + 18 + j * 150, y: 14, text: a }, svg); });
  const bw = (W - m.l - m.r) / 3, dots = [];
  bands.forEach(([key, lab], i) => { el('text', { x: m.l + bw * (i + 0.5), y: H - 8, 'text-anchor': 'middle', class: 'lbl', text: lab }, svg);
    arms.forEach(([a, col], j) => { const v = TR[key][a] || [], cx = m.l + bw * (i + 0.5) + (j - 1) * bw * 0.26;
      v.forEach((y, k) => dots.push([el('circle', { cx: cx + ((k * 7) % 11 - 5) * 1.6, r: 3, fill: col, opacity: 0.85 }, svg), y]));
      if (v.length) el('line', { x1: cx - 14, x2: cx + 14, y1: sy(median(v)), y2: sy(median(v)), stroke: 'var(--ink)', 'stroke-width': 2 }, svg); }); });
  const draw = k => dots.forEach(([d, y]) => d.setAttribute('cy', sy(0.8 + (y - 0.8) * k)));
  draw(0); onView(root, () => tween(1500, draw));
}
