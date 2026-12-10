"""Global-search explainers (layout E): where you start decides the valley; breadth then depth; coarse first.

Landscapes are schematic; counts come from slides/funnel.html and slides/rain.html.
"""
W, H = 1040, 600
SVG = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'

# shared JS: a schematic rugged landscape on x in [0, 1] with one deep, narrow well at 0.71
LAND = """
const X0 = 70, X1 = 1010, YT = 60, YB = 520;
const f = x => 0.32 * Math.sin(2 * Math.PI * 5.3 * x + 0.4) + 0.07 * Math.sin(2 * Math.PI * 11.7 * x + 1)
  + 0.9 * (x - 0.45) ** 2 - 2.3 * Math.exp(-(((x - 0.71) / 0.016) ** 2));
const fc = x => 0.30 * Math.sin(2 * Math.PI * 5.3 * x + 0.4) + 0.9 * (x - 0.45) ** 2 - 1.9 * Math.exp(-(((x - 0.71) / 0.03) ** 2));
const PX = x => X0 + x * (X1 - X0), PY = v => YT + (0.9 - v) / 3.4 * (YB - YT);
const curve = (g, n = 700) => [...Array(n + 1).keys()].map(i => { const x = i / n; return PX(x).toFixed(1) + ',' + PY(g(x)).toFixed(1); }).join(' ');
const roll = (g, x, steps = 1500) => { const out = [x]; for (let k = 0; k < steps; k++) {
  const d = (g(x + 1e-5) - g(x - 1e-5)) / 2e-5; x -= Math.max(-0.003, Math.min(0.003, 9e-5 * d)); x = Math.min(1, Math.max(0, x)); out.push(x); } return out; };
const T = (x, y, s, o = {}) => { const e = ns('text', Object.assign({x, y, 'font-size': 30, fill: '#4B5563', 'font-family': 'Inter, Arial, sans-serif'}, o));
  e.textContent = s; svg.appendChild(e); return e; };
const axis = () => { svg.appendChild(ns('line', {x1: X0, y1: YB + 20, x2: X1, y2: YB + 20, stroke: '#9CA3AF', 'stroke-width': 2}));
  T((X0 + X1) / 2, YB + 66, 'one design setting', {'text-anchor': 'middle', fill: '#9CA3AF'});
  T(X0 - 14, YT + 10, 'loss', {'text-anchor': 'end', fill: '#9CA3AF'}); T(X0 - 14, YB + 10, 'deeper', {'text-anchor': 'end', fill: '#9CA3AF'}); };
"""

BALLS = LAND + """
axis();
const land = ns('polyline', {points: curve(f), fill: 'none', stroke: '#111827', 'stroke-width': 4, 'stroke-linejoin': 'round'});
svg.appendChild(land); draw(land, 0, 900);
const starts = [0.03, 0.11, 0.19, 0.27, 0.35, 0.43, 0.51, 0.59, 0.705, 0.79, 0.86, 0.93];
const paths = starts.map(x => roll(f, x));
const balls = starts.map(() => { const c = ns('circle', {r: 14, fill: '#111827', stroke: '#fff', 'stroke-width': 3}); svg.appendChild(c); return c; });
const deep = paths.map(p => f(p[p.length - 1]) < -1.5);
const lStuck = T(PX(0.30), PY(0.62) - 30, 'stuck in shallow valleys', {'text-anchor': 'middle', fill: '#4B5563'});
const lDeep = T(PX(0.71) - 34, PY(-2.2), 'the deepest valley is the narrowest', {fill: '#A51E37', 'font-weight': 600, 'text-anchor': 'end'});
S(t => {
  balls.forEach((c, i) => {
    const td = 1000 + i * 80, drop = clamp((t - td) / 600);
    const k = Math.round(ease((t - 2200) / 2800) * (paths[i].length - 1));
    const x = paths[i][k], yb = PY(f(x)) - 16;
    c.setAttribute('cx', PX(x)); c.setAttribute('cy', (YT - 80) + (yb - YT + 80) * drop * drop);
    c.style.opacity = t < td ? 0 : 1;
    const end = t > 5200;
    c.setAttribute('fill', end ? (deep[i] ? '#A51E37' : '#9CA3AF') : '#111827');
  });
  lStuck.style.opacity = clamp((t - 5300) / 400); lDeep.style.opacity = clamp((t - 5600) / 400);
});
"""

BUDGET = """
const X0 = 90, X1 = 1000, YT = 120, YB = 500, TT = X => X0 + X * (X1 - X0);
const T = (x, y, s, o = {}) => { const e = ns('text', Object.assign({x, y, 'font-size': 30, fill: '#4B5563', 'font-family': 'Inter, Arial, sans-serif'}, o));
  e.textContent = s; svg.appendChild(e); return e; };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const N = 219, G = 80, CK = [0.15, 0.33, 0.75], KEEP = [16, 2, 1];
const runs = [...Array(N).keys()].map(() => { const a = 0.62 + 0.36 * rnd(), b = 0.04 + 0.6 * rnd(), tau = 0.12 + 0.6 * rnd(), ph = 9 * rnd();
  return [...Array(G + 1).keys()].map(j => { const s = j / G; return b + (a - b) * Math.exp(-s / tau) + 0.006 * Math.sin(23 * s + ph); }); });
const at = (r, s) => r[Math.round(s * G)];
let alive = [...Array(N).keys()]; const stop = Array(N).fill(1), level = Array(N).fill(0);
CK.forEach((c, i) => { alive.sort((p, q) => at(runs[p], c) - at(runs[q], c)); alive.slice(KEEP[i]).forEach(r => stop[r] = c);
  alive = alive.slice(0, KEEP[i]); alive.forEach(r => level[r] = i + 1); });
const Y = v => YB - v * (YB - YT);
svg.appendChild(ns('line', {x1: X0, y1: YB + 20, x2: X1, y2: YB + 20, stroke: '#9CA3AF', 'stroke-width': 2}));
['0 h', '1 h', '2 h', '3 h', '4 h'].forEach((s, i) => T(TT(i / 4), YB + 62, s, {'text-anchor': 'middle', fill: '#9CA3AF'}));
T(X0 - 14, YT + 10, 'loss', {'text-anchor': 'end', fill: '#9CA3AF'}); T(X0 - 14, YB + 10, 'deeper', {'text-anchor': 'end', fill: '#9CA3AF'});
const cks = CK.map((c, i) => { const g = ns('g', {}); g.appendChild(ns('line', {x1: TT(c), x2: TT(c), y1: YT - 40, y2: YB + 20, stroke: '#D1D5DB', 'stroke-width': 2, 'stroke-dasharray': '8 8'}));
  svg.appendChild(g); return g; });
const order = [...Array(N).keys()].sort((p, q) => level[p] - level[q]);
const lines = []; order.forEach(r => { const l = ns('polyline', {fill: 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}); svg.appendChild(l); lines[r] = l; });
const cnt = [['219', 0.0], ['16', CK[0]], ['2', CK[1]], ['1', CK[2]]].map(([s, c], i) =>
  T(TT(c) + (i ? 14 : 0), YT - 56, s, {fill: i === 3 ? '#A51E37' : '#111827', 'font-weight': 600, 'font-size': 36}));
const nm = ['starts', 'screening', 'commit', 'final'].map((s, i) => T(TT([0, ...CK][i]) + (i ? 14 : 0), YT - 18, s, {fill: '#9CA3AF', 'font-size': 28}));
const ROLL = 6400;
S(t => {
  const cur = clamp((t - 300) / ROLL);
  runs.forEach((r, i) => {
    const end = Math.min(cur, stop[i]), n = Math.round(end * G);
    lines[i].setAttribute('points', r.slice(0, n + 1).map((v, j) => TT(j / G).toFixed(1) + ',' + Y(v).toFixed(1)).join(' '));
    const passed = CK.filter(c => cur > c).length, lv = Math.min(level[i], passed), dead = cur > stop[i];
    const w = [1.5, 3.5, 6, 8][lv], col = dead ? '#E5E7EB' : (lv === 3 ? '#A51E37' : lv === 2 ? '#111827' : lv === 1 ? '#4B5563' : '#9CA3AF');
    lines[i].setAttribute('stroke', col); lines[i].setAttribute('stroke-width', dead ? 1.5 : w);
    lines[i].style.opacity = dead ? 0.8 : (lv === 0 ? 0.35 : 1);
  });
  cnt.forEach((e, i) => e.style.opacity = i === 0 ? 1 : clamp((cur - [0, ...CK][i]) * 40));
  nm.forEach((e, i) => e.style.opacity = i === 0 ? 1 : clamp((cur - CK[i - 1]) * 40)); cks.forEach((e, i) => e.style.opacity = clamp((cur - CK[i]) * 40));
});
"""

COARSE = LAND + """
axis();
const full = ns('polyline', {points: curve(f), fill: 'none', stroke: '#C4C8CF', 'stroke-width': 3, 'stroke-linejoin': 'round'});
const coarse = ns('polyline', {points: curve(fc, 10), fill: 'none', stroke: '#111827', 'stroke-width': 4, 'stroke-linejoin': 'round'});
svg.appendChild(full); svg.appendChild(coarse); draw(full, 0, 800); draw(coarse, 900, 900);
const fcp = x => { const i = Math.min(9, Math.floor(x * 10)), u = x * 10 - i; return fc(i / 10) * (1 - u) + fc((i + 1) / 10) * u; };
const lf = T(PX(0.03), PY(0.95), 'full grid: 50 frequencies', {fill: '#9CA3AF'});
const lc = T(PX(0.03), PY(0.62), 'coarse: 10 of 50, a fifth of the cost', {fill: '#111827', 'font-weight': 600});
const starts = [0.05, 0.12, 0.2, 0.27, 0.36, 0.43, 0.5, 0.58, 0.66, 0.74, 0.82, 0.9, 0.97];
const ends = starts.map(x => { let y = x; for (let k = 0; k < 400; k++) { const d = (fcp(y + 1e-4) - fcp(y - 1e-4)) / 2e-4; y -= Math.max(-0.004, Math.min(0.004, 2e-3 * d)); y = Math.min(1, Math.max(0, y)); } return y; });
const best = ends.map((x, i) => [fcp(x), i]).sort((a, b) => a[0] - b[0])[0][1];
const balls = starts.map(() => { const c = ns('circle', {r: 13, fill: '#111827', stroke: '#fff', 'stroke-width': 3}); svg.appendChild(c); return c; });
const drop = ns('line', {stroke: '#A51E37', 'stroke-width': 3, 'stroke-dasharray': '6 6'}); svg.appendChild(drop);
const fin = ns('circle', {r: 16, fill: '#A51E37', stroke: '#fff', 'stroke-width': 3}); svg.appendChild(fin);
const lb = T(0, 0, 'best, checked on the full grid', {fill: '#A51E37', 'font-weight': 600, 'text-anchor': 'end'});
const fpath = roll(f, ends[best]);
S(t => {
  balls.forEach((c, i) => {
    const s = ease((t - 2000) / 2200), x = starts[i] + (ends[i] - starts[i]) * s;
    c.setAttribute('cx', PX(x)); c.setAttribute('cy', PY(fcp(x)) - 15); c.style.opacity = t < 1800 + i * 40 ? 0 : 1;
    c.setAttribute('fill', t > 4400 ? (i === best ? '#111827' : '#9CA3AF') : '#111827');
  });
  const xb = ends[best], xf = fpath[fpath.length - 1], y0 = PY(fcp(xb)) - 15, y1 = PY(f(xf)) - 18, p = ease((t - 4700) / 900);
  drop.setAttribute('x1', PX(xb)); drop.setAttribute('x2', PX(xf)); drop.setAttribute('y1', y0); drop.setAttribute('y2', y0 + (y1 - y0) * p);
  drop.style.opacity = t > 4700 ? 1 : 0;
  fin.setAttribute('cx', PX(xf)); fin.setAttribute('cy', y1); fin.style.opacity = clamp((t - 5500) / 300);
  lb.setAttribute('x', PX(xf) - 34); lb.setAttribute('y', y1 + 10); lb.style.opacity = clamp((t - 5700) / 400);
  lf.style.opacity = clamp(t / 600); lc.style.opacity = clamp((t - 1200) / 500);
});
"""

EXPLAINERS = [
    dict(id="search-balls", claim="Local search finds only the valley it starts in",
         context="Every run rolls downhill from its start. The deepest valley is also the narrowest.",
         main=SVG, js=BALLS, dur=6.6, caption="Schematic: loss along one of about 200 design settings."),
    dict(id="search-budget", claim="Breadth first, then depth: the budget follows the best runs",
         context="Many transplanted starts; at each checkpoint the worst stop and their compute goes to the rest.",
         big="219 → 1", biglabel="starts to one final result in four hours", big_at=6900,
         main=SVG, js=BUDGET, dur=7.6, caption="Schematic runs; counts from our submitted method (commit at 33 %, final at 75 % of the budget)."),
    dict(id="search-coarse", claim="Search on a cheap coarse grid, check the best on the full one",
         context="Ten of fifty frequencies cost a fifth and rank designs almost exactly like the full grid.",
         big="≥ 0.99", biglabel="rank correlation, coarse vs full grid", big_at=6000,
         main=SVG, js=COARSE, dur=6.8, caption="Schematic landscape; coarse-first method, found after the deadline."),
]
