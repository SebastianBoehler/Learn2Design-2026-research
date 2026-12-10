"""Challenge explainers: what the Learn2Design task asks (layout E, harness.py).

challenge-curve   the loss is the mean noise gap to Voyager over 50 frequencies (real curves of slides/task.html)
challenge-knobs   ~200 settings -> one noise curve -> one number (schematic layout and search, real final curve)
challenge-unseen  ten hidden topologies, four hours each, scored by the mean (official runs, kit.data())
"""
import json
import random
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
TASK = HERE.parent / "src/task.html"
INK, MID, LIGHT, GRID, ZERO, ACC = "#111827", "#6B7280", "#9CA3AF", "#E5E7EB", "#C4C8CF", "#A51E37"
F = "Inter, Arial, sans-serif"


def _t(x, y, s, size=28, fill=LIGHT, anchor="start", weight=400, extra=""):
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{F}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


def _l(x1, y1, x2, y2, c, w=2, extra=""):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {extra}/>'


def _curves():
    s = TASK.read_text()
    V, O = [[[float(v) for v in p.split(",")] for p in q.split()] for q in re.findall(r'<polyline points="([^"]+)"', s)[:2]]
    return V, O


V, O = _curves()
IDX = [round(i * (len(V) - 1) / 49) for i in range(50)]
DATA = json.dumps(dict(V=V, O=O, idx=IDX))

# ------------------------------------------------------------------ 1: the loss as a mean gap
xm = lambda px: 140 + (px - 120) / 736 * 870  # noqa: E731  task.html x -> this svg
yt = lambda lh: 30 + (-23.4 - lh) / 2.2 * 360  # noqa: E731  log10 strain -> top panel
b = [_l(140, yt(lh), 1010, yt(lh), GRID) for lh in (-24, -25)]
b.append(_t(140, 4, "strain noise, log scale"))
b.append('<g id="bot" opacity="0">' + _l(140, 480, 1010, 480, ZERO) + _l(140, 630, 1010, 630, GRID)
         + _t(126, 490, "0", anchor="end") + _t(126, 640, "−1", anchor="end") + _t(140, 442, "gap to Voyager, log scale") + "</g>")
for px, s in ((120, "20 Hz"), (334.5, "100 Hz"), (641.5, "1 kHz"), (856, "5 kHz")):
    b.append(_t(xm(px), 690, s, anchor="middle"))
b.append('<polygon id="area" fill="#A51E37" opacity="0.12" points=""/>')
b.append(f'<polyline id="vp" fill="none" stroke="{MID}" stroke-width="4" stroke-linejoin="round" points=""/>')
b.append(f'<polyline id="op" fill="none" stroke="{ACC}" stroke-width="6" stroke-linejoin="round" points=""/>')
b.append(_t(xm(388), 0, "Voyager", 30, "#374151", "middle", 600, 'id="vlab"'))
b.append(_t(xm(700), 0, "ours", 30, ACC, "middle", 600, 'id="olab" opacity="0"'))
b.append(f'<line id="mean" x1="140" x2="1010" y1="480" y2="480" stroke="{ACC}" stroke-width="5" opacity="0"/>')
b.append(_t(1010, 442, "mean of 50 gaps = loss −0.78", 30, ACC, "end", 600, 'id="mlab" opacity="0" stroke="#fff" stroke-width="8" paint-order="stroke"'))
CURVE_SVG = f'<svg width="1040" height="700" viewBox="0 0 1040 700">{"".join(b)}</svg>'

CURVE_JS = """
const D = __DATA__, q = id => svg.querySelector('#' + id);
const xm = px => 140 + (px - 120) / 736 * 870, yt = py => 30 + (-23.4 - (-26 + (510 - py) / 188.45)) / 2.2 * 360;
const fmt = a => a.map(p => xm(p[0]).toFixed(1) + ',' + yt(p[1]).toFixed(1)).join(' ');
q('vp').setAttribute('points', fmt(D.V)); draw(q('vp'), 0, 1000);
const at = (A, x) => A.reduce((b, p) => Math.abs(p[0] - x) < Math.abs(b[0] - x) ? p : b);
q('vlab').setAttribute('y', yt(at(D.V, 388)[1]) - 18);
q('olab').setAttribute('y', yt(at(D.O, 700)[1]) + 48);
const bot = q('bot'), mean = q('mean');
const gap = i => -(D.O[i][1] - D.V[i][1]) / 188.45;
const sticks = D.idx.map(i => { const l = ns('line', {x1: xm(D.V[i][0]), x2: xm(D.V[i][0]), stroke: '#A51E37', 'stroke-width': 3});
  svg.insertBefore(l, q('vp')); return l; });
const bars = D.idx.map(i => { const r = ns('rect', {x: xm(D.V[i][0]) - 5.5, width: 11, y: 480, height: 0}); svg.insertBefore(r, mean); return r; });
const m = D.idx.reduce((a, i) => a + gap(i), 0) / 50;
S(t => {
  const s = ease((t - 1200) / 2000), cur = D.V.map((p, i) => [p[0], p[1] + s * (D.O[i][1] - p[1])]);
  q('op').setAttribute('points', fmt(cur)); q('op').style.opacity = t > 1200 ? 1 : 0;
  q('area').setAttribute('points', fmt(D.V.concat(cur.slice().reverse()))); q('area').style.opacity = t > 1200 ? '' : 0;
  q('olab').style.opacity = clamp((t - 2600) / 500); q('vlab').style.opacity = clamp((t - 700) / 300);
  bot.style.opacity = clamp((t - 3200) / 400);
  const grey = clamp((t - 6100) / 400);
  D.idx.forEach((i, j) => { const p = ease((t - 3500 - j * 50) / 220), g = gap(i);
    sticks[j].setAttribute('y1', yt(D.V[i][1])); sticks[j].setAttribute('y2', yt(D.V[i][1]) + p * (yt(cur[i][1]) - yt(D.V[i][1])));
    sticks[j].style.opacity = p > 0 ? 0.9 - 0.6 * grey : 0;
    bars[j].setAttribute('height', -g * 150 * p); bars[j].setAttribute('fill', grey > 0.5 ? '#C4C8CF' : '#A51E37'); });
  const u = ease((t - 6200) / 700), y = 480 - m * 150 * u;
  mean.setAttribute('y1', y); mean.setAttribute('y2', y); mean.style.opacity = t > 6150 ? 1 : 0;
  q('mlab').style.opacity = clamp((t - 6700) / 300);
});""".replace("__DATA__", DATA)

# ------------------------------------------------------------------ 2: many knobs, one curve, one number
# The layout is the real topology of our held-out design (slide 10), drawn with the organisers' glyphs (poster
# fig_uifo / common.glyph); beams are uniform because nothing is tuned yet. Dials sit on the nine centre cells.
import sys as _sys  # noqa: E402
_sys.path.insert(0, str(HERE.parents[1] / "poster/A1"))
import fig_uifo as _fu  # noqa: E402
from common import BEAM as _BEAM, glyph as _glyph, line as _line  # noqa: E402
_P = 13.2
_m = 0.42 * _P
_, _PL, _X, _Y = _fu.fig_uifo(_P, _m, _m)
_G = 4 * _P + 2 * _m
_SC, _TX, _TY = 330 / _G, 225, 12  # 330 px square grid
g = []
for r in range(5):
    for c in range(5):
        if r in (0, 4) and c in (0, 4):
            continue
        edge = r in (0, 4) or c in (0, 4)
        side = "LR" if c in (0, 4) else "TB"
        w, h = ((0.62 * _P, 0.42 * _P) if side == "LR" else (0.42 * _P, 0.62 * _P)) if edge else (0.84 * _P, 0.84 * _P)
        g.append(f'<rect x="{_X(c) - w / 2:.2f}" y="{_Y(r) - h / 2:.2f}" width="{w:.2f}" height="{h:.2f}" fill="#f1f1f1" '
                 f'stroke="{"#7a7a7a" if edge else "#d2d2d2"}" stroke-width="0.2"/>')
_chains = []
for r in (1, 2, 3):
    _chains.append([f"boundary{r}0", f"m{r}0"] + sum([[f"ml{r}{c}", f"center{r}{c}", f"mr{r}{c}"] for c in (1, 2, 3)], [])
                   + [f"m{r}4", f"boundary{r}4"])
for c in (1, 2, 3):
    _chains.append([f"boundary0{c}", f"m0{c}"] + sum([[f"mt{r}{c}", f"center{r}{c}", f"mb{r}{c}"] for r in (1, 2, 3)], [])
                   + [f"m4{c}", f"boundary4{c}"])
for ch in _chains:
    for a, z in zip(ch, ch[1:]):
        (xa, ya, *_), (xz, yz, *_) = _PL[a], _PL[z]
        g.append(_line(xa, ya, xz, yz, _BEAM, 0.35, 'opacity="0.55"'))
for n, (x, y, kind, rot, diag) in _PL.items():
    g.append(_glyph(kind, x, y, "#222", 0.36, diag=diag or "/", rot=rot))
k = [f'<defs><radialGradient id="detg" cx="0.25" cy="0.35" r="0.9"><stop offset="0" stop-color="#F6B93B"/>'
     f'<stop offset="1" stop-color="#D2321C"/></radialGradient></defs>'
     f'<g transform="translate({_TX} {_TY}) scale({_SC:.4f})">{"".join(g)}</g>']
for r in (1, 2, 3):
    for c in (1, 2, 3):
        cx, cy = _TX + (_X(c) + 0.3 * _P) * _SC, _TY + (_Y(r) - 0.3 * _P) * _SC
        k.append(f'<g class="knob"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="12" fill="#fff" stroke="{MID}" stroke-width="2.5"/>'
                 f'<line class="tick" x1="{cx:.1f}" y1="{cy:.1f}" x2="{cx:.1f}" y2="{cy - 10:.1f}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/></g>')
k.append(_t(800, 150, "≈200 settings", 30, INK, "start", 600) + _t(800, 188, "per design"))
k.append(_l(390, 346, 390, 374, MID, 3) + f'<path d="M380 368 L390 384 L400 368 Z" fill="{MID}"/>' + _t(372, 370, "one noise curve", anchor="end"))
k.append(_l(712, 540, 762, 540, MID, 3) + f'<path d="M756 530 L772 540 L756 550 Z" fill="{MID}"/>')
k.append(_t(800, 462, "one number: the loss") + _t(800, 560, "+0.00", 92, INK, "start", 700, 'id="loss"') + _t(800, 612, "0 = Voyager"))
k.append('<clipPath id="kc"><rect x="40" y="392" width="680" height="300"/></clipPath><g clip-path="url(#kc)">'
         '<polygon id="area" opacity="0.14" points=""/>'
         f'<polyline id="vp" fill="none" stroke="{MID}" stroke-width="4" stroke-linejoin="round" points=""/>'
         f'<polyline id="cp" fill="none" stroke="{INK}" stroke-width="5" stroke-linejoin="round" points=""/></g>')
k.append(_t(700, 0, "Voyager", 28, "#374151", "end", 600, 'id="vlab"'))
KNOBS_SVG = f'<svg width="1040" height="700" viewBox="0 0 1040 700">{"".join(k)}</svg>'

KNOBS_JS = """
const D = __DATA__, q = id => svg.querySelector('#' + id);
const cx = px => 60 + (px - 120) / 736 * 640, cy = py => 404 + (py - 30) / 370 * 270;
const fmt = a => a.map(p => cx(p[0]).toFixed(1) + ',' + cy(p[1]).toFixed(1)).join(' ');
q('vp').setAttribute('points', fmt(D.V));
q('vlab').setAttribute('y', cy(D.V[D.V.length - 1][1]) - 16);
const rnd = i => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
const N = 9, T = 520, END = 4800;
const bump = (px, n) => { if (n < 0) return 0; let s = 0;
  for (let j = 0; j < 3; j++) { const a = -0.3 + 1.5 * rnd(n * 7 + j), c = 120 + 736 * rnd(n * 7 + j + 3), w = 60 + 160 * rnd(n * 7 + j + 5);
    s += a * Math.exp(-(((px - c) / w) ** 2)); } return s; };
const ticks = [...svg.querySelectorAll('.tick')], base = ticks.map((_, i) => 360 * rnd(i + 99)), fin = ticks.map((_, i) => -60 + 120 * rnd(i + 199));
const lossOf = cur => D.idx.reduce((a, i) => a - (cur[i][1] - D.V[i][1]) / 188.45, 0) / 50;
S(t => {
  let cur;
  const s = ease((t - END) / 1500);
  if (t < END) { const n = Math.min(N - 1, Math.floor(t / T)), u = ease((t - n * T) / 260);
    cur = D.V.map(p => [p[0], p[1] - 188.45 * ((1 - u) * bump(p[0], n - 1) + u * bump(p[0], n))]); }
  else { cur = D.V.map((p, i) => [p[0], (1 - s) * (p[1] - 188.45 * bump(p[0], N - 1)) + s * D.O[i][1]]); }
  q('cp').setAttribute('points', fmt(cur));
  q('area').setAttribute('points', fmt(D.V.concat(cur.slice().reverse())));
  const v = lossOf(cur), good = t >= END && v < 0;
  q('cp').setAttribute('stroke', t >= END + 200 ? '#A51E37' : '#111827');
  q('area').setAttribute('fill', t >= END + 200 ? '#A51E37' : '#9CA3AF');
  q('loss').textContent = (v < 0 ? '−' : '+') + Math.abs(v).toFixed(2);
  q('loss').setAttribute('fill', good ? '#A51E37' : '#111827');
  const amp = t < END ? 1 : 1 - s;
  ticks.forEach((e, i) => { const ang = (1 - amp) * fin[i] + amp * (base[i] + 150 * Math.sin(t / 1000 * (1.5 + 2 * rnd(i + 7)) + 6 * rnd(i)));
    const [x, y] = [+e.getAttribute('x1'), +e.getAttribute('y1')]; e.setAttribute('transform', `rotate(${ang.toFixed(1)} ${x} ${y})`); });
});""".replace("__DATA__", DATA)


# ------------------------------------------------------------------ 3: ten hidden topologies, four hours each
def _unseen():
    import kit
    D = kit.data()
    b = []
    for n in range(10):
        r, x0 = random.Random(n + 3), 20 + n * 101
        g = [f'<rect x="{x0}" y="0" width="88" height="66" rx="6" fill="#F3F4F6"/>']
        P = [(x0 + 16 + c * 28, 14 + rr * 38) for rr in range(2) for c in range(3)]
        for (a, c) in ((0, 1), (1, 2), (3, 4), (4, 5), (0, 3), (1, 4), (2, 5)):
            if r.random() < 0.8:
                g.append(_l(*P[a], *P[c], LIGHT, 2.5))
        for (px, py) in P:
            g.append(f'<rect x="{px - 6}" y="{py - 6}" width="12" height="12" fill="#fff" stroke="{INK}" stroke-width="2.5"/>' if r.random() < 0.45
                     else f'<rect x="{px - 2.5}" y="{py - 9}" width="5" height="18" fill="{INK}"/>')
        b.append(f'<g class="topo">{"".join(g)}</g>')
    b.append(_t(20, 110, "ten hidden topologies"))
    x0, x1, y0, y1 = 120, 1000, 170, 600
    X = lambda m: x0 + m / 240 * (x1 - x0)  # noqa: E731
    Y = lambda v: y0 + (0.6 - v) / 1.4 * (y1 - y0)  # noqa: E731
    b.append(f'<rect x="{x0}" y="{Y(0):.1f}" width="{x1 - x0}" height="{Y(-0.8) - Y(0):.1f}" fill="{ACC}" opacity="0.06"/>')
    for v in (0.4, 0.0, -0.4, -0.8):
        b.append(_l(x0, Y(v), x1, Y(v), ZERO if v == 0 else GRID) + _t(x0 - 18, Y(v) + 10, ("−" if v < 0 else "+") + f"{abs(v):.1f}" if v else "0", anchor="end"))
    for m in (0, 60, 120, 180, 240):
        b.append(_t(X(m), y1 + 46, f"{m // 60} h", anchor="middle"))
    b.append(_t(x0 + 16, Y(-0.8) - 18, "better than Voyager", fill=ACC))
    b.append(f'<clipPath id="uc"><rect id="ucr" x="{x0}" y="{y0}" width="0" height="{y1 - y0 + 20}"/></clipPath><g clip-path="url(#uc)">')
    for kk in sorted(D["runs"]):
        b.append(f'<polyline fill="none" stroke="{MID}" stroke-width="2.5" opacity="0.5" stroke-linejoin="round" points="'
                 + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in D["runs"][kk]) + '"/>')
    b.append("</g>")
    b.append(f'<line id="cur" x1="{x0}" x2="{x0}" y1="{y0 - 20}" y2="{y1}" stroke="{INK}" stroke-width="2" opacity="0"/>')
    b.append(_t(x1, 150, "", 32, INK, "end", 600, 'id="clock"'))
    b.append(f'<polyline id="mean" fill="none" stroke="{ACC}" stroke-width="7" stroke-linejoin="round" points="'
             + " ".join(f"{X(t):.1f},{Y(v):.1f}" for t, v in zip(D["grid"], D["mean"])) + '"/>')
    b += [f'<circle class="md" cx="{X(t):.1f}" cy="{Y(v):.1f}" r="8" fill="{ACC}"/>' for t, v in zip(D["grid"], D["mean"])]
    b.append(_t(X(240), Y(D["mean"][-1]) + 56, f"mean −{abs(D['mean'][-1]):.3f}", 34, ACC, "end", 600, 'id="mlab" stroke="#fff" stroke-width="8" paint-order="stroke"'))
    return f'<svg width="1040" height="660" viewBox="0 0 1040 660">{"".join(b)}</svg>'


UNSEEN_JS = """
const q = id => svg.querySelector('#' + id);
[...svg.querySelectorAll('.topo')].forEach((e, i) => A(e, [{opacity: 0, transform: 'translateY(-16px)'}, {opacity: 1, transform: 'none'}], 120 * i, 320));
draw(q('mean'), 5800, 1000);
const md = [...svg.querySelectorAll('.md')];
S(t => {
  const u = clamp((t - 1800) / 3800), w = 880 * u, m = Math.round(240 * u);
  q('ucr').setAttribute('width', w); q('cur').setAttribute('x1', 120 + w); q('cur').setAttribute('x2', 120 + w);
  q('cur').style.opacity = t > 1800 && t < 5700 ? 1 : 0;
  q('clock').textContent = t > 1800 ? Math.floor(m / 60) + ':' + String(m % 60).padStart(2, '0') + ' h' : '';
  q('clock').style.opacity = t < 5700 ? 1 : 0;
  md.forEach((e, i) => e.style.opacity = clamp((t - 5800 - i * 160) / 200));
  q('mlab').style.opacity = clamp((t - 6800) / 300);
});"""

EXPLAINERS = [
    dict(id="challenge-curve", claim="The loss averages our noise gap to Voyager over 50 frequencies",
         context="0 = Voyager, below 0 is better; −1 is ten times quieter.", big="−0.78", biglabel="our design on a held-out topology",
         big_at=7000, main=CURVE_SVG, js=CURVE_JS, dur=8,
         caption="Our design on a held-out topology, reference simulator."),
    dict(id="challenge-knobs", claim="About 200 settings shape one noise curve, scored by one number",
         context="Reflectivities, tunings, lengths, masses, powers and squeezing; at most 3.5 MW on any mirror.",
         main=KNOBS_SVG, js=KNOBS_JS, dur=7.2,
         caption="Layout: the topology of our held-out design (slide 10); search schematic. Final curve: that design, loss −0.78."),
    dict(id="challenge-unseen", claim="Ten unseen layouts, four hours each, one score: the mean loss",
         context="Each topology gets four hours on one H100; the mean decides the rank.", big="−0.418",
         biglabel="our mean over ten hidden topologies: 13th of 110", big_at=7000, main=_unseen(), js=UNSEEN_JS, dur=8,
         caption="Our ten official final-round runs, best feasible loss over time."),
]
