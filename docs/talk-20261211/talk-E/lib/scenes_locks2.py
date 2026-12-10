"""Resonance-lock variants (8 Dec): slower, never an empty first frame, a pause on every state.

locks-steps  the real lock scan, zoomed in three held steps: full turn, x100, x41,000
locks-dial   a tuning dial; a magnifier on its rim zooms in two held steps onto the lock window
locks-odds   random tunings rain onto a full turn; none lands in the lock (0.002 of 360 degrees = 1 in 180,000)
locks-golf   scale: 0.002 degrees opens to 3.5 cm at 1 km, about a golf ball
Lock scan from slides/lock.html (scenes_locks.LOCK); outside +-0.004 degrees schematic.
"""
import json

from scenes_locks import LOCK, ZOOM_JS

W, H = 1040, 620
SVG = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'
_side = dict(claim="Better than Voyager only within 0.002° of the lock",
             big="≈ 80 %", biglabel="of tunings in our deep designs sit within 0.01° of a lock, before and after completion")
COMMON = """
const F = 'Inter, Arial, sans-serif';
const T = (x, y, s, o = {}) => { const e = ns('text', Object.assign({x, y, 'font-size': 28, fill: '#4B5563', 'font-family': F}, o));
  e.textContent = s; svg.appendChild(e); return e; };
const lerp = (a, b, p) => a + (b - a) * p;
let seed = 5; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
"""
LOSS = """
const L = %s;
const eL = L[0][1], eR = L[L.length - 1][1];
const f = u => { if (u <= L[0][0]) return 2.7 - (2.7 - eL) * Math.exp((u - L[0][0]) / 8);
  if (u >= L[L.length - 1][0]) return 2.7 - (2.7 - eR) * Math.exp(-(u - L[L.length - 1][0]) / 8);
  for (let i = 1; i < L.length; i++) if (L[i][0] >= u) { const [a, b] = [L[i - 1], L[i]]; return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]); } };
""" % json.dumps(LOCK)

# 1 staged zoom: patch the zoom schedule of locks-zoom into three holds
STEPS = ZOOM_JS.replace(
    "const z = ease((t - 1200) / 3600), h = Math.exp(Math.log(H0) + z * (Math.log(H1) - Math.log(H0)));",
    "const L0 = Math.log(H0), L1 = Math.log(1800), L2 = Math.log(H1);"
    " const lh = t < 1600 ? L0 : t < 3000 ? L0 + (L1 - L0) * ease((t - 1600) / 1400) : t < 4600 ? L1 : L1 + (L2 - L1) * ease((t - 4600) / 1800);"
    " const h = Math.exp(lh), z = (L0 - lh) / (L0 - L2);").replace(
    "clamp((t - 5000) / 500)", "clamp((t - 6800) / 500)").replace(
    "clamp((t - 5600) / 1600)", "clamp((t - 7600) / 1600)").replace(
    "t > 5600 && t < 7300", "t > 7600 && t < 9300")
assert "L0 - lh" in STEPS and "t - 6800" in STEPS

DIAL = COMMON + LOSS + """
const cx = 250, cy = 300, R = 210, LA = -50 * Math.PI / 180;  // lock angle on the dial (schematic)
svg.appendChild(ns('circle', {cx, cy, r: R, fill: '#F9FAFB', stroke: '#111827', 'stroke-width': 4}));
for (let d = 0; d < 360; d += 10) { const a = d * Math.PI / 180, l = d % 90 ? 14 : 28;
  svg.appendChild(ns('line', {x1: cx + (R - l) * Math.cos(a), y1: cy + (R - l) * Math.sin(a), x2: cx + R * Math.cos(a), y2: cy + R * Math.sin(a), stroke: '#9CA3AF', 'stroke-width': d % 90 ? 2 : 3})); }
const needle = ns('line', {x1: cx, y1: cy, stroke: '#111827', 'stroke-width': 6, 'stroke-linecap': 'round'}); svg.appendChild(needle);
svg.appendChild(ns('circle', {cx, cy, r: 14, fill: '#111827'}));
T(cx, cy + R + 50, 'one mirror tuning, a full turn', {'text-anchor': 'middle', fill: '#4B5563'});
const sx = cx + R * Math.cos(LA), sy = cy + R * Math.sin(LA);
// magnifier
const mx = 780, my = 300, mr = 210;
const spot = ns('circle', {cx: sx, cy: sy, r: 16, fill: 'none', stroke: '#A51E37', 'stroke-width': 3}); svg.appendChild(spot);
const l1 = ns('line', {x1: sx, y1: sy - 16, x2: mx - mr * 0.5, y2: my - mr * 0.87, stroke: '#D1D5DB', 'stroke-width': 2}); svg.appendChild(l1);
const l2 = ns('line', {x1: sx, y1: sy + 16, x2: mx - mr * 0.5, y2: my + mr * 0.87, stroke: '#D1D5DB', 'stroke-width': 2}); svg.appendChild(l2);
const cp = ns('clipPath', {id: 'mg'}); cp.appendChild(ns('circle', {cx: mx, cy: my, r: mr})); svg.appendChild(cp);
const lens = ns('g', {'clip-path': 'url(#mg)'}); svg.appendChild(lens);
lens.appendChild(ns('rect', {x: mx - mr, y: my - mr, width: 2 * mr, height: 2 * mr, fill: '#fff'}));
const Y = v => my - 60 + (2.7 - v) / 3.8 * 230;
const zero = ns('line', {x1: mx - mr, x2: mx + mr, y1: Y(0), y2: Y(0), stroke: '#C4C8CF', 'stroke-width': 2}); lens.appendChild(zero);
const band = ns('rect', {y: my - mr, height: 2 * mr, fill: '#A51E37', opacity: 0}); lens.appendChild(band);
const crv = ns('polyline', {fill: 'none', stroke: '#111827', 'stroke-width': 5, 'stroke-linejoin': 'round'}); lens.appendChild(crv);
const red = ns('polyline', {fill: 'none', stroke: '#A51E37', 'stroke-width': 7}); lens.appendChild(red);
svg.appendChild(ns('circle', {cx: mx, cy: my, r: mr, fill: 'none', stroke: '#111827', 'stroke-width': 5}));
const zl = T(mx, my + mr + 50, '', {'text-anchor': 'middle', fill: '#111827', 'font-weight': 700, 'font-size': 34});
const wl = T(mx, my - 100, '0.002°', {'text-anchor': 'middle', fill: '#A51E37', 'font-weight': 700, 'font-size': 40});
const zt = T(mx, Y(0) - 10, 'zero', {'text-anchor': 'start', fill: '#9CA3AF'});
S(t => {
  const L0 = Math.log(3000), L1 = Math.log(60), L2 = Math.log(4.4);  // half window, thousandths of a degree
  const lh = t < 1800 ? L0 : t < 3200 ? lerp(L0, L1, ease((t - 1800) / 1400)) : t < 4800 ? L1 : lerp(L1, L2, ease((t - 4800) / 1800)), h = Math.exp(lh);
  const X = u => mx + u / h * mr * 0.95;
  const us = []; for (let i = 0; i <= 500; i++) us.push(-h + 2 * h * i / 500); us.push(0); us.sort((a, b) => a - b);
  crv.setAttribute('points', us.map(u => X(u).toFixed(1) + ',' + Y(f(u)).toFixed(1)).join(' '));
  red.setAttribute('points', us.filter(u => f(u) < 0).map(u => X(u).toFixed(1) + ',' + Y(f(u)).toFixed(1)).join(' '));
  zl.textContent = 'magnified ×' + Number((180000 / h).toPrecision(2)).toLocaleString('en-US');
  const sh = clamp((t - 6900) / 500); band.setAttribute('x', X(-1)); band.setAttribute('width', X(1) - X(-1)); band.setAttribute('opacity', 0.1 * sh); wl.style.opacity = sh;
  zt.setAttribute('x', mx - mr * 0.75); zt.style.opacity = 1;
  // needle: idles off the lock, then turns onto it once the window is shown
  const a = lerp(LA + 1.9, LA, ease((t - 7500) / 1200));
  needle.setAttribute('x2', cx + (R - 30) * Math.cos(a)); needle.setAttribute('y2', cy + (R - 30) * Math.sin(a));
  needle.setAttribute('stroke', t > 8700 ? '#A51E37' : '#111827');
});"""

ODDS = COMMON + """
const X0 = 80, X1 = 1000, AY = 300, LU = 0.62;  // lock position on the turn (schematic)
const PX = u => X0 + u * (X1 - X0);
svg.appendChild(ns('line', {x1: X0, x2: X1, y1: AY, y2: AY, stroke: '#111827', 'stroke-width': 4}));
['0°', '90°', '180°', '270°', '360°'].forEach((s, i) => { svg.appendChild(ns('line', {x1: PX(i / 4), x2: PX(i / 4), y1: AY, y2: AY + 14, stroke: '#111827', 'stroke-width': 3}));
  T(PX(i / 4), AY + 50, s, {'text-anchor': 'middle', fill: '#9CA3AF'}); });
T(X0, AY + 96, 'one mirror tuning, a full turn', {fill: '#4B5563'});
svg.appendChild(ns('line', {x1: PX(LU), x2: PX(LU), y1: AY - 70, y2: AY, stroke: '#A51E37', 'stroke-width': 2}));
T(PX(LU), AY - 82, 'the lock (drawn 2,000× too wide)', {'text-anchor': 'middle', fill: '#A51E37', 'font-weight': 600});
const NV = 900, drops = [...Array(NV).keys()].map(() => { let u = rnd(); if (Math.abs(u - LU) < 0.004) u += 0.01; return u; });
const g = ns('g', {}); svg.appendChild(g);
const dots = drops.map(u => { const c = ns('circle', {cx: PX(u), r: 5, fill: '#9CA3AF', opacity: 0}); g.appendChild(c); return c; });
const tries = T(X0, 90, '', {fill: '#111827', 'font-weight': 700, 'font-size': 44});
const hits = T(X1, 90, '', {'text-anchor': 'end', fill: '#A51E37', 'font-weight': 700, 'font-size': 44});
T(X0, 128, 'random tunings', {fill: '#9CA3AF'}); T(X1, 128, 'in the lock', {'text-anchor': 'end', fill: '#9CA3AF'});
const say = T((X0 + X1) / 2, 520, 'on average one hit in 180,000 tries', {'text-anchor': 'middle', fill: '#A51E37', 'font-weight': 600, 'font-size': 34});
S(t => {
  const p = clamp((t - 500) / 6000), n = Math.round(10000 * (Math.exp(4 * p) - 1) / (Math.exp(4) - 1));
  dots.forEach((c, i) => { const ti = 500 + 6000 * Math.log(1 + (Math.exp(4) - 1) * (i + 1) / NV * 0.999) / 4, q = clamp((t - ti) / 350);
    c.setAttribute('cy', lerp(AY - 130, AY - 8, q * q)); c.setAttribute('opacity', q > 0 ? 0.25 + 0.5 * (1 - q) : 0); });
  tries.textContent = Math.max(n, 0).toLocaleString('en-US'); hits.textContent = '0';
  say.style.opacity = clamp((t - 7000) / 500);
});"""

GOLF = COMMON + """
// two rays from a tuning knob, 0.002 degrees apart; at 1 km they are 3.5 cm apart (golf ball 4.3 cm)
const ox = 70, oy = 300, X1 = 960;
svg.appendChild(ns('circle', {cx: ox, cy: oy, r: 26, fill: '#111827'}));
T(ox, oy + 70, 'mirror', {'text-anchor': 'middle', fill: '#4B5563'});
const r1 = ns('line', {x1: ox, y1: oy, stroke: '#A51E37', 'stroke-width': 3}); svg.appendChild(r1);
const r2 = ns('line', {x1: ox, y1: oy, stroke: '#A51E37', 'stroke-width': 3}); svg.appendChild(r2);
const dist = ns('line', {x1: ox, x2: X1, y1: oy + 130, y2: oy + 130, stroke: '#9CA3AF', 'stroke-width': 2}); svg.appendChild(dist);
const dl = T(0, oy + 170, '', {'text-anchor': 'middle', fill: '#4B5563', 'font-size': 32});
const ball = ns('circle', {fill: '#fff', stroke: '#111827', 'stroke-width': 3}); svg.appendChild(ball);
const bl = T(X1, oy - 120, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 700, 'font-size': 36});
const bs = T(X1, oy - 80, '', {'text-anchor': 'end', fill: '#4B5563'});
const top = T(ox, 80, '', {fill: '#111827', 'font-weight': 600, 'font-size': 34});
S(t => {
  // stage 1: the angle opened wide enough to see (labelled 0.002 degrees), stage 2: walk out to 1 km, stage 3: golf ball for scale
  const p = ease((t - 1600) / 2600), D = lerp(260, X1 - ox, p), gap = lerp(70, 34, p), xe = ox + D;
  r1.setAttribute('x2', xe); r1.setAttribute('y2', oy - gap / 2); r2.setAttribute('x2', xe); r2.setAttribute('y2', oy + gap / 2);
  dist.setAttribute('x2', xe); dl.setAttribute('x', ox + D / 2);
  const m = Math.round(Math.exp(lerp(Math.log(1), Math.log(1000), p)));
  dl.textContent = m < 1000 ? m + ' m away' : '1 km away';
  const gcm = (m * 0.002 * Math.PI / 180 * 100);
  bl.setAttribute('x', xe - 10); bs.setAttribute('x', xe - 10);
  bl.textContent = gcm < 1 ? (gcm * 10).toFixed(gcm < 0.1 ? 2 : 1) + ' mm apart' : gcm.toFixed(1) + ' cm apart';
  const g = clamp((t - 4800) / 600); ball.setAttribute('cx', xe + 40); ball.setAttribute('cy', oy); ball.setAttribute('r', 21 * 43 / 35 * gap / 34 * g + 0.01);
  ball.style.opacity = g; bs.textContent = 'a golf ball is 4.3 cm'; bs.style.opacity = g;
  top.textContent = 'two tunings 0.002° apart'; top.style.opacity = 1;
});"""

EXPLAINERS = [
    dict(id="locks-steps", dur=10.4, main=SVG, js=STEPS, big_at=9500, **_side,
         context="The most sensitive mirror tuning of a deep design, zoomed in from a full turn in two steps.",
         caption="One of our deepest 4-h runs (loss −0.79), official Round-4 case 1; one tuning moved, all else fixed. Outside ±0.004°: schematic."),
    dict(id="locks-dial", dur=10.0, main=SVG, js=DIAL, big_at=9200, **_side,
         context="Every mirror has a tuning dial. The lock is a sliver of one turn.",
         caption="Real lock scan of our deepest 4-h run (official Round-4 case 1); dial position and outside ±0.004° schematic."),
    dict(id="locks-odds", dur=8.4, main=SVG, js=ODDS, big_at=7600,
         claim="A random tuning almost never lands in a lock",
         context="The lock is 0.002° of a 360° turn, and a deep design holds dozens of tunings locked at once.",
         big="1 in 180,000", biglabel="chance that one random tuning lands in the lock window",
         caption="0.002° / 360° from the lock scan of our deepest run; 10,000 random tunings shown schematically."),
    dict(id="locks-golf", dur=7.6, main=SVG, js=GOLF, big_at=6400, **_side,
         context="Two tunings that far apart, followed out to 1 km, are a golf ball apart.",
         caption="0.002° × 1 km = 3.5 cm. Rays drawn far wider than true."),
]
