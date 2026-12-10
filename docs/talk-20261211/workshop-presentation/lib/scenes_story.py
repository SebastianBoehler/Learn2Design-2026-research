"""Story explainers (owner's framing, 6 Dec): coarse = low-poly / level of detail; budget = breadth first, compute follows the best.

search-lowpoly  a wireframe sphere and our real noise curve are decimated together (50 -> 10 vertices); cost per evaluation drops to a fifth
search-breadth  one GPU over four hours as stacked slices: 219 starts share it, each checkpoint hands the losers' share to the survivors
Counts from slides/funnel.html, rain.html; curve from slides/task.html.
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
_s = (HERE.parent / "src/task.html").read_text()
_O = [[float(v) for v in p.split(",")] for p in re.findall(r'<polyline points="([^"]+)"', _s)[1].split()]
W, H = 1040, 620
SVG = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'
COMMON = """
const F = 'Inter, Arial, sans-serif';
const T = (x, y, s, o = {}) => { const e = ns('text', Object.assign({x, y, 'font-size': 28, fill: '#4B5563', 'font-family': F}, o));
  e.textContent = s; svg.appendChild(e); return e; };
"""

LOWPOLY = COMMON + """
const O = %s;
// sphere wireframe, orthographic, tilted; front edges ink, back edges light
const cx = 175, cy = 190, r = 135, tilt = 0.38;
const back = ns('path', {fill: 'none', stroke: '#D1D5DB', 'stroke-width': 2}); svg.appendChild(back);
const front = ns('path', {fill: 'none', stroke: '#111827', 'stroke-width': 2.5, 'stroke-linejoin': 'round'}); svg.appendChild(front);
const P = (lat, lon, rot) => { const x = Math.cos(lat) * Math.sin(lon + rot), y = Math.sin(lat), z = Math.cos(lat) * Math.cos(lon + rot);
  return [cx + r * x, cy - r * (y * Math.cos(tilt) - z * Math.sin(tilt)), y * Math.sin(tilt) + z * Math.cos(tilt)]; };
const faces = T(cx, cy + r + 62, '', {'text-anchor': 'middle', fill: '#111827', 'font-weight': 600, 'font-size': 32});
T(cx, cy + r + 100, 'a game model', {'text-anchor': 'middle', fill: '#9CA3AF'});
// noise curve panel
const x0 = 390, x1 = 1010, y0 = 50, y1 = 330;
const ox = O.map(p => p[0]), oy = O.map(p => p[1]), mnx = Math.min(...ox), mxx = Math.max(...ox), mny = Math.min(...oy), mxy = Math.max(...oy);
const MX = px => x0 + (px - mnx) / (mxx - mnx) * (x1 - x0), MY = py => y0 + 20 + (py - mny) / (mxy - mny) * (y1 - y0 - 40);
const at = u => { const px = mnx + u * (mxx - mnx); for (let i = 1; i < O.length; i++) if (O[i][0] >= px) { const [a, b] = [O[i - 1], O[i]];
  return [MX(px), MY(a[1] + (b[1] - a[1]) * (px - a[0]) / (b[0] - a[0] || 1))]; } return [MX(O[O.length - 1][0]), MY(O[O.length - 1][1])]; };
svg.appendChild(ns('line', {x1: x0, x2: x1, y1: y1, y2: y1, stroke: '#C4C8CF', 'stroke-width': 2}));
const mesh = ns('path', {fill: 'none', stroke: '#E5E7EB', 'stroke-width': 2}); svg.appendChild(mesh);
const line = ns('polyline', {fill: 'none', stroke: '#111827', 'stroke-width': 4, 'stroke-linejoin': 'round'}); svg.appendChild(line);
const dots = ns('g', {}); svg.appendChild(dots);
T(x0, y0 - 14, 'our noise curve', {fill: '#4B5563'});
const nlab = T(x1, y0 - 14, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 600, 'font-size': 32});
T((x0 + x1) / 2, y1 + 40, 'frequency', {'text-anchor': 'middle', fill: '#9CA3AF'});
// cost per evaluation
const by = 500, bx0 = 390, bw = 620;
T(bx0 - 24, by + 12, 'cost per evaluation', {'text-anchor': 'end', fill: '#4B5563'});
svg.appendChild(ns('rect', {x: bx0, y: by - 26, width: bw, height: 52, fill: '#F3F4F6'}));
const bar = ns('rect', {x: bx0, y: by - 26, height: 52, fill: '#111827'}); svg.appendChild(bar);
const blab = T(0, by + 12, '', {'font-weight': 700, 'font-size': 32});
const say = T((bx0 + bw / 2), by + 82, 'same ranking of designs', {'text-anchor': 'middle', fill: '#A51E37', 'font-weight': 600, 'font-size': 32});
S(t => {
  const e = ease((t - 1700) / 2600), hot = t > 4500;
  const nlon = Math.round(24 - 18 * e), nlat = Math.round(16 - 12 * e), rot = t / 1000 * 0.45;
  let df = '', db = '';
  const seg = (a, b) => { const s = 'M' + a[0].toFixed(1) + ',' + a[1].toFixed(1) + 'L' + b[0].toFixed(1) + ',' + b[1].toFixed(1);
    if (a[2] + b[2] > 0) df += s; else db += s; };
  for (let k = 0; k < nlon; k++) for (let j = 0; j < nlat; j++) {
    const lon = 2 * Math.PI * k / nlon, la = -Math.PI / 2 + Math.PI * j / nlat, lb = -Math.PI / 2 + Math.PI * (j + 1) / nlat;
    seg(P(la, lon, rot), P(lb, lon, rot));
    if (j > 0) seg(P(la, lon, rot), P(la, 2 * Math.PI * (k + 1) / nlon, rot)); }
  front.setAttribute('d', df); back.setAttribute('d', db);
  front.setAttribute('stroke', hot ? '#A51E37' : '#111827');
  faces.textContent = (nlon * nlat).toLocaleString('en-US') + ' faces';
  const n = Math.round(50 - 40 * e), V = [...Array(n).keys()].map(i => at(i / (n - 1)));
  const draw0 = clamp(t / 1200), m = Math.max(2, Math.round(draw0 * n));
  const vis = V.slice(0, m);
  line.setAttribute('points', vis.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '));
  line.setAttribute('stroke', hot ? '#A51E37' : '#111827');
  let dm = ''; vis.forEach((p, i) => { dm += 'M' + p[0].toFixed(1) + ',' + p[1].toFixed(1) + 'V' + y1;
    if (i) dm += 'M' + vis[i - 1][0].toFixed(1) + ',' + vis[i - 1][1].toFixed(1) + 'L' + p[0].toFixed(1) + ',' + y1; });
  mesh.setAttribute('d', dm);
  while (dots.firstChild) dots.removeChild(dots.firstChild);
  vis.forEach(p => dots.appendChild(ns('circle', {cx: p[0], cy: p[1], r: n > 30 ? 4 : 7, fill: hot ? '#A51E37' : '#111827'})));
  nlab.textContent = n + ' frequencies';
  const c = n / 50; bar.setAttribute('width', bw * c); bar.setAttribute('fill', hot ? '#A51E37' : '#111827');
  blab.setAttribute('x', bx0 + bw * c + 18); blab.setAttribute('y', by + 12);
  blab.textContent = c > 0.99 ? '1×' : c < 0.21 ? '⅕' : c.toFixed(1) + '×'; blab.setAttribute('fill', hot ? '#A51E37' : '#111827');
  say.style.opacity = clamp((t - 4900) / 500);
});""" % json.dumps(_O)

BREADTH = COMMON + """
// loss curves of all starts (schematic) + a GPU bar on top that is re-split among the survivors at every checkpoint
const X0 = 90, X1 = 1000, YT = 210, YB = 510, TT = u => X0 + u * (X1 - X0), Y = v => YB - v * (YB - YT);
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const N = 219, G = 80, CK = [0.15, 0.33, 0.75], KEEP = [16, 2, 1], DL = 0.02;
const runs = [...Array(N).keys()].map(() => { const a = 0.62 + 0.36 * rnd(), b = 0.04 + 0.6 * rnd(), tau = 0.12 + 0.6 * rnd(), ph = 9 * rnd();
  return [...Array(G + 1).keys()].map(j => { const s = j / G; return b + (a - b) * Math.exp(-s / tau) + 0.006 * Math.sin(23 * s + ph); }); });
const at = (r, s) => r[Math.round(s * G)];
let alive = [...Array(N).keys()]; const stop = Array(N).fill(2), level = Array(N).fill(0);
CK.forEach((c, i) => { alive.sort((p, q) => at(runs[p], c) - at(runs[q], c)); alive.slice(KEEP[i]).forEach(r => stop[r] = c);
  alive = alive.slice(0, KEEP[i]); alive.forEach(r => level[r] = i + 1); });
const COL = ['#9CA3AF', '#4B5563', '#111827', '#A51E37'], WID = [1.5, 4, 9, 14];
// GPU bar
const gy = 52, gh = 46, rank = [...Array(N).keys()].sort((p, q) => level[q] - level[p] || stop[q] - stop[p]);
T(X0, gy - 16, 'one GPU, split across the runs', {fill: '#9CA3AF'});
const share = T(X1, gy - 16, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 600, 'font-size': 32});
const segs = rank.map(() => { const r = ns('rect', {y: gy, height: gh}); svg.appendChild(r); return r; });
// chart
svg.appendChild(ns('line', {x1: X0, y1: YB + 20, x2: X1, y2: YB + 20, stroke: '#9CA3AF', 'stroke-width': 2}));
['0 h', '1 h', '2 h', '3 h', '4 h'].forEach((s, i) => T(TT(i / 4), YB + 62, s, {'text-anchor': 'middle', fill: '#9CA3AF'}));
T(X0 - 14, YT + 10, 'loss', {'text-anchor': 'end', fill: '#9CA3AF'}); T(X0 - 14, YB + 10, 'deeper', {'text-anchor': 'end', fill: '#9CA3AF'});
const cks = CK.map(c => { const l = ns('line', {x1: TT(c), x2: TT(c), y1: YT - 60, y2: YB + 20, stroke: '#D1D5DB', 'stroke-width': 2, 'stroke-dasharray': '8 8'}); svg.appendChild(l); return l; });
const cnt = ['219', '16', '2', '1'].map((s, i) => T(TT([0, ...CK][i]) + (i ? 12 : 0), YT - 22, s, {fill: i === 3 ? '#A51E37' : '#111827', 'font-weight': 700, 'font-size': 36}));
const order = [...Array(N).keys()].sort((p, q) => level[p] - level[q]);
const lines = [], dots = []; order.forEach(r => { const l = ns('polyline', {fill: 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}); svg.appendChild(l); lines[r] = l; });
order.forEach(r => { const d = ns('circle', {cx: X0, cy: Y(runs[r][0]), r: 4, fill: '#9CA3AF', opacity: 0.6}); svg.appendChild(d); dots[r] = d; });
const ROLL = 6200;
S(t => {
  const cur = clamp((t - 600) / ROLL), passed = CK.filter(c => cur > c).length;
  runs.forEach((r, i) => {
    const n = Math.round(Math.min(cur, stop[i]) * G), dead = cur > stop[i], lv = Math.min(level[i], passed);
    lines[i].setAttribute('points', r.slice(0, n + 1).map((v, j) => TT(j / G).toFixed(1) + ',' + Y(v).toFixed(1)).join(' '));
    lines[i].setAttribute('stroke', dead ? '#E5E7EB' : COL[lv]); lines[i].setAttribute('stroke-width', dead ? 1.5 : WID[lv]);
    lines[i].style.opacity = dead ? 0.9 : lv ? 1 : 0.45; dots[i].style.opacity = 0.6 * (1 - clamp(cur * 30));
  });
  // GPU shares: survivors' weight ramps in as the losers' ramps out
  const w = rank.map(i => clamp(1 - (cur - stop[i]) / DL)), sw = w.reduce((a, b) => a + b, 0); let x = X0;
  rank.forEach((i, k) => { const ww = (X1 - X0) * w[k] / sw, lv = Math.min(level[i], passed);
    segs[k].setAttribute('x', x); segs[k].setAttribute('width', Math.max(0, ww - (ww > 3 ? 2 : 0.4))); segs[k].setAttribute('fill', COL[lv]); x += ww; });
  share.textContent = ['219 runs, 1/219 each', '16 runs, 1/16 each', '2 runs, half each', 'the best run gets all of it'][passed];
  share.setAttribute('fill', passed === 3 ? '#A51E37' : '#111827');
  cnt.forEach((e, i) => e.style.opacity = i === 0 ? 1 : clamp((cur - [0, ...CK][i]) * 40)); cks.forEach((e, i) => e.style.opacity = clamp((cur - CK[i]) * 40));
});"""

EXPLAINERS = [
    dict(id="search-lowpoly", dur=6.6, main=SVG, js=LOWPOLY, big_at=5400,
         claim="Search in low poly, check the best in full detail",
         context="Like a distant model in a game: ten of fifty frequencies, same shape, a fifth of the cost.",
         big="≥ 0.99", biglabel="rank correlation between low-poly and full-detail loss",
         caption="Noise curve of one of our designs; coarse-first method, found after the deadline. Sphere: the 3-D analogy."),
    dict(id="search-breadth", dur=7.6, main=SVG, js=BREADTH, big_at=6900,
         claim="Breadth first, then the compute follows the best runs",
         context="All starts share one GPU; at each checkpoint the weakest stop and their share goes to the rest.",
         big="219 → 1", biglabel="starts to one final result in four hours",
         caption="Schematic runs; counts and checkpoints from our submitted method (commit at 33 %, final at 75 % of the budget)."),
]
