"""Explainers: resonance locks. locks-zoom (real lock scan inside a zoom from 360°), locks-cavity (why: waves in step)."""
import json
import re
from pathlib import Path

_s = (Path(__file__).resolve().parents[1] / "src/lock.html").read_text()
_pts = re.search(r'<polyline points="([^"]+)"', _s).group(1).split()
LOCK = [[round((float(x) - 480) / 97.5, 3), round(3 - (float(y) - 30) / 110, 3)] for x, y in (p.split(",") for p in _pts)]

FONT = "Inter, Arial, sans-serif"
W, H = 1040, 620
AX = dict(x0=100, x1=1000, y0=40, y1=480)

ZOOM_MAIN = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'
ZOOM_JS = """
const L = %s, F = '%s', x0 = 100, x1 = 1000, y0 = 40, y1 = 480;
const Y = v => y0 + (3 - v) / 4.2 * (y1 - y0);
// loss along one mirror tuning, u in thousandths of a degree from the lock; outside the scan: schematic plateau
const edgeL = L[0][1], edgeR = L[L.length - 1][1];
const f = u => { if (u <= L[0][0]) return 2.7 - (2.7 - edgeL) * Math.exp((u - L[0][0]) / 8);
  if (u >= L[L.length - 1][0]) return 2.7 - (2.7 - edgeR) * Math.exp(-(u - L[L.length - 1][0]) / 8);
  for (let i = 1; i < L.length; i++) if (L[i][0] >= u) { const [a, b] = [L[i - 1], L[i]]; return a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0]); } };
for (const v of [3, 2, 1, 0, -1]) {
  svg.appendChild(ns('line', {x1: x0, x2: x1, y1: Y(v), y2: Y(v), stroke: v ? '#E5E7EB' : '#C4C8CF', 'stroke-width': 2}));
  const t = ns('text', {x: x0 - 18, y: Y(v) + 10, 'font-size': 28, fill: '#9CA3AF', 'text-anchor': 'end', 'font-family': F}); t.textContent = v > 0 ? '+' + v : v < 0 ? '−1' : '0'; svg.appendChild(t); }
const band = ns('rect', {y: y0, height: y1 - y0, fill: '#A51E37', opacity: 0}); svg.appendChild(band);
const line = ns('polyline', {fill: 'none', stroke: '#111827', 'stroke-width': 5, 'stroke-linejoin': 'round'}); svg.appendChild(line);
const red = ns('polyline', {fill: 'none', stroke: '#A51E37', 'stroke-width': 7, 'stroke-linejoin': 'round'}); svg.appendChild(red);
const mk = (x, a) => { const t = ns('text', {x, y: y1 + 46, 'font-size': 28, fill: '#9CA3AF', 'text-anchor': a, 'font-family': F}); svg.appendChild(t); return t; };
const tl = mk(x0, 'start'), tc = mk((x0 + x1) / 2, 'middle'), tr = mk(x1, 'end');
const ylab = ns('text', {x: x0, y: y0 - 12, 'font-size': 28, fill: '#4B5563', 'font-family': F}); ylab.textContent = 'loss'; svg.appendChild(ylab);
const zoom = ns('text', {x: x1, y: y0 - 12, 'font-size': 36, 'font-weight': 700, fill: '#111827', 'text-anchor': 'end', 'font-family': F}); svg.appendChild(zoom);
const xl = ns('text', {x: (x0 + x1) / 2, y: y1 + 92, 'font-size': 28, fill: '#4B5563', 'text-anchor': 'middle', 'font-family': F}); svg.appendChild(xl);
const wl = ns('text', {x: (x0 + x1) / 2, y: Y(2.55), 'font-size': 32, 'font-weight': 600, fill: '#A51E37', 'text-anchor': 'middle', 'font-family': F}); svg.appendChild(wl);
const dot = ns('circle', {r: 12, fill: '#A51E37', opacity: 0}); svg.appendChild(dot);
const fmt = d => d >= 1 ? d.toFixed(0) + '°' : d >= 0.1 ? d.toFixed(1) + '°' : d >= 0.01 ? d.toFixed(2) + '°' : d.toFixed(3) + '°';
const H0 = 180000, H1 = 4.4;  // half window, thousandths of a degree: 180° -> 0.0044°
S(t => {
  const z = ease((t - 1200) / 3600), h = Math.exp(Math.log(H0) + z * (Math.log(H1) - Math.log(H0)));
  const X = u => (x0 + x1) / 2 + u / h * (x1 - x0) / 2;
  const us = []; for (let i = 0; i <= 600; i++) us.push(-h + 2 * h * i / 600); us.push(0); us.sort((a, b) => a - b);
  const pts = us.map(u => [X(u), Y(f(u))]);
  line.setAttribute('points', pts.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' '));
  const neg = us.filter(u => f(u) < 0).map(u => X(u).toFixed(1) + ',' + Y(f(u)).toFixed(1));
  red.setAttribute('points', neg.join(' '));
  tl.textContent = z < 0.02 ? '0°' : '−' + fmt(h / 1000); tc.textContent = z < 0.02 ? '180°' : 'lock'; tr.textContent = z < 0.02 ? '360°' : '+' + fmt(h / 1000);
  xl.textContent = 'one mirror tuning';
  zoom.textContent = z < 0.01 ? 'full turn' : 'zoom ×' + Number((H0 / h).toPrecision(2)).toLocaleString('en-US');
  const sh = clamp((t - 5000) / 500);
  band.setAttribute('x', X(-1)); band.setAttribute('width', X(1) - X(-1)); band.setAttribute('opacity', 0.08 * sh);
  wl.textContent = '0.002°: better than Voyager'; wl.style.opacity = sh;
  const s = clamp((t - 5600) / 1600), u = -h + 2 * h * s, um = s < 0.5 ? u : u;
  dot.setAttribute('cx', X(um)); dot.setAttribute('cy', Y(f(um))); dot.setAttribute('opacity', t > 5600 && t < 7300 ? 1 : 0);
});""" % (json.dumps(LOCK), FONT)

CAV_MAIN = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'
CAV_JS = """
const F = '%s';
// top: a cavity between two mirrors with the circulating field; bottom: build-up vs mirror position (Airy, high finesse)
const m1 = 120, m2 = 900, cy = 130, Fin = 3000, R = 0.5;
const amp = ph => 1 / Math.sqrt(1 + Fin * Math.sin(ph) ** 2);
svg.appendChild(ns('rect', {x: m1 - 18, y: cy - 90, width: 18, height: 180, fill: '#111827'}));
const mr = ns('rect', {y: cy - 90, width: 18, height: 180, fill: '#111827'}); svg.appendChild(mr);
const wave = ns('path', {fill: 'none', stroke: '#A51E37', 'stroke-width': 5}); svg.appendChild(wave);
const ghost = ns('path', {fill: 'none', stroke: '#9CA3AF', 'stroke-width': 3, opacity: 0.6}); svg.appendChild(ghost);
const say = ns('text', {x: (m1 + m2) / 2, y: cy + 150, 'font-size': 34, 'font-weight': 600, 'text-anchor': 'middle', 'font-family': F}); svg.appendChild(say);
const gx0 = 120, gx1 = 1000, gy0 = 380, gy1 = 560, X = p => (gx0 + gx1) / 2 + p / R * (gx1 - gx0) / 2, Yg = a => gy1 - a * (gy1 - gy0);
svg.appendChild(ns('line', {x1: gx0, x2: gx1, y1: gy1, y2: gy1, stroke: '#C4C8CF', 'stroke-width': 2}));
const lab = (x, y, s, a, c) => { const t = ns('text', {x, y, 'font-size': 28, fill: c || '#9CA3AF', 'text-anchor': a, 'font-family': F}); t.textContent = s; svg.appendChild(t); return t; };
lab(gx0, gy0 - 14, 'light stored in the cavity', 'start', '#4B5563');
lab((gx0 + gx1) / 2, gy1 + 42, 'mirror position', 'middle', '#4B5563');
const curve = ns('polyline', {fill: 'none', stroke: '#111827', 'stroke-width': 5}); svg.appendChild(curve);
const dot = ns('circle', {r: 12, fill: '#A51E37'}); svg.appendChild(dot);
const P = []; for (let i = 0; i <= 1500; i++) { const p = -R + 2 * R * i / 1500; P.push([p, amp(p)]); }
S(t => {
  // mirror sweeps from off-resonance through the lock and settles in it
  const ph = t < 4200 ? -R + 2 * R * ease(t / 4200) : R - R * ease((t - 4400) / 1600);
  const a = amp(ph), x2 = m2 + ph * 80;
  mr.setAttribute('x', x2);
  let d = '', g = ''; const k = 2 * Math.PI / 78;
  for (let x = m1; x <= x2; x += 4) { d += (x === m1 ? 'M' : 'L') + x + ',' + (cy - 80 * a * Math.sin(k * (x - m1))).toFixed(1); g += (x === m1 ? 'M' : 'L') + x + ',' + (cy - 80 * 0.06 * Math.sin(k * (x - m1))).toFixed(1); }
  wave.setAttribute('d', d); wave.style.opacity = 0.25 + 0.75 * a; ghost.setAttribute('d', g); ghost.style.opacity = a < 0.3 ? 0.6 : 0;
  say.textContent = a > 0.6 ? 'in step: every round trip adds up' : 'a hair off: round trips cancel';
  say.setAttribute('fill', a > 0.6 ? '#A51E37' : '#4B5563');
  const shown = P.filter(q => q[0] <= Math.max(ph, t > 4200 ? R : ph));
  curve.setAttribute('points', shown.map(q => X(q[0]).toFixed(1) + ',' + Yg(q[1]).toFixed(1)).join(' '));
  dot.setAttribute('cx', X(ph)); dot.setAttribute('cy', Yg(a));
});""" % FONT

EXPLAINERS = [
    dict(id="locks-zoom", dur=7.6, main=ZOOM_MAIN, js=ZOOM_JS, big_at=6400,
         claim="A resonance lock is two thousandths of a degree wide",
         context="One mirror tuning of a deep design, zoomed in from a full turn.",
         big="83 %", biglabel="of 6,636 tunings in 125 deep designs sit within 0.01° of a lock",
         caption="Our deepest 4-h run, official Round-4 case 1; one tuning moved, all else fixed. Outside ±0.004°: schematic."),
    dict(id="locks-cavity", dur=6.4, main=CAV_MAIN, js=CAV_JS,
         claim="Light only builds up when every round trip is in step",
         context="Between two mirrors the light bounces thousands of times; a tiny shift of one mirror breaks the step.",
         caption="Schematic: stored light against mirror position for a high-finesse cavity."),
]
