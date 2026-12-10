"""Low-poly variants (owner feedback 8 Dec): the coarse grid must not read as a changed curve or as different GW frequencies.

lowpoly-points  our real noise curve stays fixed; only the points where we measure it thin out, 50 -> 10 (with the decimating model beside it)
lowpoly-mesh    pure analogy: one big model decimates, cost per evaluation drops to a fifth, the ranking stays
"""
import json

from scenes_story import _O, COMMON, SVG

SPHERE = """
let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647; const lerp = (a, b, p) => a + (b - a) * p;
const sph = (cx, cy, r, sw) => { const tilt = 0.38;
  const back = ns('path', {fill: 'none', stroke: '#D1D5DB', 'stroke-width': sw * 0.8}); svg.appendChild(back);
  const front = ns('path', {fill: 'none', stroke: '#111827', 'stroke-width': sw, 'stroke-linejoin': 'round'}); svg.appendChild(front);
  const P = (lat, lon, rot) => { const x = Math.cos(lat) * Math.sin(lon + rot), y = Math.sin(lat), z = Math.cos(lat) * Math.cos(lon + rot);
    return [cx + r * x, cy - r * (y * Math.cos(tilt) - z * Math.sin(tilt)), y * Math.sin(tilt) + z * Math.cos(tilt)]; };
  return (nlon, nlat, rot, col) => { let df = '', db = '';
    const seg = (a, b) => { const s = 'M' + a[0].toFixed(1) + ',' + a[1].toFixed(1) + 'L' + b[0].toFixed(1) + ',' + b[1].toFixed(1); if (a[2] + b[2] > 0) df += s; else db += s; };
    for (let k = 0; k < nlon; k++) for (let j = 0; j < nlat; j++) {
      const lon = 2 * Math.PI * k / nlon, la = -Math.PI / 2 + Math.PI * j / nlat, lb = -Math.PI / 2 + Math.PI * (j + 1) / nlat;
      seg(P(la, lon, rot), P(lb, lon, rot)); if (j > 0) seg(P(la, lon, rot), P(la, 2 * Math.PI * (k + 1) / nlon, rot)); }
    front.setAttribute('d', df); back.setAttribute('d', db); front.setAttribute('stroke', col); }; };
const COST = (bx0, by, bw) => { T(bx0 - 24, by + 12, 'cost per evaluation', {'text-anchor': 'end', fill: '#4B5563'});
  svg.appendChild(ns('rect', {x: bx0, y: by - 26, width: bw, height: 52, fill: '#F3F4F6'}));
  const bar = ns('rect', {x: bx0, y: by - 26, height: 52}); svg.appendChild(bar); const lab = T(0, by + 12, '', {'font-weight': 700, 'font-size': 32});
  return (c, col) => { bar.setAttribute('width', bw * c); bar.setAttribute('fill', col); lab.setAttribute('x', bx0 + bw * c + 18); lab.setAttribute('fill', col);
    lab.textContent = c > 0.99 ? '1×' : c < 0.21 ? '⅕' : c.toFixed(1) + '×'; }; };
"""

POINTS = COMMON + SPHERE + """
const O = %s;
const ball = sph(175, 190, 135, 2.5);
const faces = T(175, 387, '', {'text-anchor': 'middle', fill: '#111827', 'font-weight': 600, 'font-size': 32});
T(175, 425, 'a game model', {'text-anchor': 'middle', fill: '#9CA3AF'});
const x0 = 390, x1 = 1010, y0 = 50, y1 = 330;
const ox = O.map(p => p[0]), oy = O.map(p => p[1]), mnx = Math.min(...ox), mxx = Math.max(...ox), mny = Math.min(...oy), mxy = Math.max(...oy);
const MX = px => x0 + (px - mnx) / (mxx - mnx) * (x1 - x0), MY = py => y0 + 20 + (py - mny) / (mxy - mny) * (y1 - y0 - 40);
const at = u => { const px = mnx + u * (mxx - mnx); for (let i = 1; i < O.length; i++) if (O[i][0] >= px) { const [a, b] = [O[i - 1], O[i]];
  return [MX(px), MY(a[1] + (b[1] - a[1]) * (px - a[0]) / (b[0] - a[0] || 1))]; } return [MX(O[O.length - 1][0]), MY(O[O.length - 1][1])]; };
svg.appendChild(ns('line', {x1: x0, x2: x1, y1: y1, y2: y1, stroke: '#C4C8CF', 'stroke-width': 2}));
const curve = ns('polyline', {points: O.map(p => MX(p[0]).toFixed(1) + ',' + MY(p[1]).toFixed(1)).join(' '), fill: 'none', stroke: '#111827', 'stroke-width': 4, 'stroke-linejoin': 'round'});
svg.appendChild(curve);
T(x0, y0 - 14, 'our noise curve', {fill: '#4B5563'});
const nlab = T(x1, y1 + 44, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 600, 'font-size': 32});
T(x0, y1 + 40, 'frequency (Hz)', {fill: '#9CA3AF'});
const KEEP = new Set([...Array(10).keys()].map(i => Math.round(i * 49 / 9)));
const pts = [...Array(50).keys()].map(i => { const [x, y] = at(i / 49); const g = ns('g', {});
  g.appendChild(ns('line', {x1: x, x2: x, y1: y, y2: y1, stroke: '#9CA3AF', 'stroke-width': 1.5}));
  const c = ns('circle', {cx: x, cy: y, r: 6, fill: '#111827', stroke: '#fff', 'stroke-width': 2}); g.appendChild(c); svg.appendChild(g); return [g, c, KEEP.has(i), rnd()]; });
const cost = COST(390, 500, 620);
const say = T(700, 582, 'same ranking of designs', {'text-anchor': 'middle', fill: '#A51E37', 'font-weight': 600, 'font-size': 32});
S(t => {
  const e = ease((t - 2000) / 3200), hot = t > 5600, col = hot ? '#A51E37' : '#111827';
  ball(Math.round(24 - 18 * e), Math.round(16 - 12 * e), t / 1000 * 0.45, col);
  faces.textContent = (Math.round(24 - 18 * e) * Math.round(16 - 12 * e)) + ' faces';
  let n = 0, shown = 0;
  pts.forEach(([g, c, keep, r], i) => { const show = 1, gone = keep ? 0 : clamp((e - r * 0.85) / 0.15);
    g.style.opacity = show * (1 - gone); c.setAttribute('r', keep && e > 0.5 ? 8 : 6); c.setAttribute('fill', keep && hot ? '#A51E37' : '#111827'); if (show * (1 - gone) > 0.5) n++; if (show > 0.5) shown++; });
  if (shown < 50) n = 50;
  nlab.textContent = 'measured at ' + Math.max(10, n) + ' points';
  cost(Math.max(10, n) / 50, col);
  say.style.opacity = clamp((t - 6000) / 500);
});""" % json.dumps(_O)

MESH = COMMON + SPHERE + """
const ball = sph(250, 270, 210, 3);
const faces = T(250, 540, '', {'text-anchor': 'middle', fill: '#111827', 'font-weight': 700, 'font-size': 40});
const cost = COST(760, 230, 240);
const rk = T(736, 360, 'ranking of designs', {fill: '#4B5563', 'text-anchor': 'end'});
const same = T(760, 360, 'the same', {fill: '#A51E37', 'font-weight': 700, 'font-size': 32});
S(t => {
  const e = ease((t - 1400) / 3400), hot = t > 5100, col = hot ? '#A51E37' : '#111827';
  const a = Math.round(24 - 18 * e), b = Math.round(16 - 12 * e);
  ball(a, b, t / 1000 * 0.45, col); faces.textContent = (a * b) + ' faces';
  cost(lerp(1, 0.2, e), col);
  rk.style.opacity = clamp((t - 5400) / 400); same.style.opacity = clamp((t - 5700) / 400);
});"""

EXPLAINERS = [
    dict(id="lowpoly-points", dur=7.2, main=SVG, js=POINTS, big_at=6300,
         claim="Search in low poly, check the best in full detail",
         context="We measure each design's noise at 10 instead of 50 points: a fifth of the cost.",
         big="≥ 0.99", biglabel="rank agreement between 10-point and 50-point loss",
         caption="Noise curve of one of our designs; coarse-first method, found after the deadline. Sphere: the 3-D analogy."),
    dict(id="lowpoly-mesh", dur=6.6, main=SVG, js=MESH, big_at=6000,
         claim="Search in low poly, check the best in full detail",
         context="Like a distant model in a game: we measure each design at 10 instead of 50 points.",
         big="≥ 0.99", biglabel="rank agreement between the coarse and the full loss",
         caption="Analogy: the coarse-first method measures the noise curve at a fifth of the points; found after the deadline."),
]
