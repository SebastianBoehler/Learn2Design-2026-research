"""Explainers for our approach: donor transfer (cell by cell) and why it pays (transferred starts land in the lock)."""

INK, MID, LIGHT, RULE, PANEL, ACC = "#111827", "#4B5563", "#9CA3AF", "#E5E7EB", "#F3F4F6", "#A51E37"
F = "Inter, Arial, sans-serif"


def _t(x, y, s, size=30, fill=INK, anchor="middle", weight=400, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{F}" font-size="{size}" fill="{fill}" text-anchor="{anchor}" font-weight="{weight}" {extra}>{s}</text>'


# ---------------------------------------------------------------- 1: transfer, cell by cell
SOLVED = ["circ", "BS", "BS", "circ", "BS", "BS", "circ", "circ", "BS"]
TARGET = ["circ", "BS", "circ", "BS", "BS", "BS", "circ", "circ", "circ"]
C, G = 120, 14  # cell size, gap


def _grid(x0, y0, parts, cls):
    out = []
    for i, p in enumerate(parts):
        x, y = x0 + (i % 3) * (C + G), y0 + (i // 3) * (C + G)
        out.append(f'<g class="{cls}" data-i="{i}" data-x="{x}" data-y="{y}"><rect x="{x}" y="{y}" width="{C}" height="{C}" rx="8" fill="{PANEL}" '
                   f'stroke="{INK}" stroke-width="2"/>{_t(x + C / 2, y + 54, p, 30)}'
                   f'<circle cx="{x + C / 2}" cy="{y + 88}" r="13" fill="{"#FFFFFF"}" stroke="{LIGHT}" stroke-width="3"/></g>')
    return "".join(out)


GX0, GX1, GY = 20, 652, 110
TRANSFER_SVG = (f'<svg width="1040" height="640" viewBox="0 0 1040 640">'
                + _t(GX0 + 1.5 * C + G, 50, "solved design", 32, INK, weight=600)
                + _t(GX1 + 1.5 * C + G, 50, "unseen topology", 32, INK, weight=600, extra='class="tlab"')
                + _grid(GX0, GY, SOLVED, "src") + _grid(GX1, GY, TARGET, "dst")
                + f'<g class="arrow">{_t(530, 300, "same part,", 30, MID)}{_t(530, 338, "same place", 30, MID)}'
                f'<path d="M470 372 H590 M572 358 L592 372 L572 386" stroke="{MID}" stroke-width="3" fill="none"/></g>'
                + _t(GX1 + 1.5 * C + G, 600, "", 34, ACC, weight=600, extra='class="tally"')
                + _t(GX0 + 1.5 * C + G, 600, "every setting tuned", 30, MID, extra='class="slab"')
                + "</svg>")

TRANSFER_JS = """
const src = [...svg.querySelectorAll('g.src')], dst = [...svg.querySelectorAll('g.dst')];
const tally = svg.querySelector('.tally'), arrow = svg.querySelector('.arrow');
src.forEach(g => { const c = g.querySelector('circle'); c.setAttribute('fill', '#A51E37'); c.setAttribute('stroke', '#A51E37'); });
const SP = %s, TP = %s;
const fly = src.map((g, i) => { const c = ns('circle', {r: 13, fill: '#A51E37'}); svg.appendChild(c); return c; });
const T0 = 1000, DT = 560;
S(t => {
  dst.forEach(g => g.style.opacity = clamp(t / 500));
  arrow.style.opacity = clamp((t - 500) / 400);
  let n = 0;
  src.forEach((g, i) => {
    const t0 = T0 + i * DT, match = SP[i] === TP[i];
    const sr = g.querySelector('rect'), d = dst[i], dr = d.querySelector('rect'), dc = d.querySelector('circle');
    const on = t >= t0 - 150 && t < t0 + DT;
    sr.setAttribute('stroke', on ? '#A51E37' : '#111827'); sr.setAttribute('stroke-width', on ? 5 : 2);
    dr.setAttribute('stroke', on ? (match ? '#A51E37' : '#9CA3AF') : '#111827'); dr.setAttribute('stroke-width', on ? 5 : 2);
    const p = ease((t - t0) / 420), done = t >= t0 + 420;
    const sx = +g.dataset.x + 60, sy = +g.dataset.y + 88, tx = +d.dataset.x + 60, ty = +d.dataset.y + 88;
    const f = fly[i];
    if (match && t >= t0 && !done) { f.style.opacity = 1; f.setAttribute('cx', sx + (tx - sx) * p); f.setAttribute('cy', sy + (ty - sy) * p - Math.sin(Math.PI * p) * 90); }
    else f.style.opacity = 0;
    if (match && done) { n++; dc.setAttribute('fill', '#A51E37'); dc.setAttribute('stroke', '#A51E37'); dr.setAttribute('fill', '#FBF3F4'); }
    else { dc.setAttribute('fill', '#FFFFFF'); dc.setAttribute('stroke', '#9CA3AF'); dr.setAttribute('fill', '#F3F4F6'); }
  });
  tally.textContent = t > T0 ? n + ' of 9 settings copied' : '';
});""" % (SOLVED, TARGET)

# ---------------------------------------------------------------- 2: starts land in the lock
STARTS_SVG = (f'<svg width="1040" height="640" viewBox="0 0 1040 640">'
              f'<line x1="60" y1="300" x2="1000" y2="300" stroke="#C4C8CF" stroke-width="2" stroke-dasharray="10 8"/>'
              + _t(1000, 340, "Voyager", 28, LIGHT, "end") + _t(60, 340, "better ↓", 28, ACC, "start")
              + f'<path class="land" fill="none" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
              + _t(300, 52, "random starts", 32, MID, weight=600, extra='class="rlab"')
              + _t(300, 90, "settle in shallow valleys", 30, MID, extra='class="rlab2"')
              + _t(800, 600, "transferred starts", 32, ACC, "end", 600, extra='class="tlab"')
              + _t(800, 638, "begin inside the lock", 30, ACC, "end", extra='class="tlab2"')
              + "</svg>")

STARTS_JS = """
const L = x => 0.36 + 0.17 * Math.sin(2 * Math.PI * 7 * x) + 0.04 * Math.sin(2 * Math.PI * 17 * x + 1) - 1.25 * Math.exp(-(((x - 0.62) / 0.011) ** 2));
const X = x => 60 + x * 940, Y = v => 300 - v * 260;  // 0 = Voyager at y 300
const land = svg.querySelector('path.land');
let d = ''; for (let i = 0; i <= 2400; i++) { const x = i / 2400; d += (i ? 'L' : 'M') + X(x).toFixed(1) + ' ' + Y(L(x)).toFixed(1); }
land.setAttribute('d', d);
const dL = x => (L(x + 1e-5) - L(x - 1e-5)) / 2e-5;
const path = x0 => { const P = [x0]; let x = x0; for (let k = 0; k < 700; k++) { x -= Math.max(-0.003, Math.min(0.003, 1.2e-3 * dL(x))); P.push(x); } return P; };
const mk = (x0, col, tDrop) => { const c = ns('circle', {r: 13, fill: col, stroke: '#FFFFFF', 'stroke-width': 3}); svg.appendChild(c); return {c, P: path(x0), tDrop}; };
const R = [0.06, 0.12, 0.2, 0.27, 0.35, 0.43, 0.5, 0.71, 0.78, 0.85, 0.92, 0.97].map((x, i) => mk(x, '#9CA3AF', 300 + i * 90));
const Tr = [0.604, 0.611, 0.616, 0.624, 0.629, 0.635].map((x, i) => mk(x, '#A51E37', 3600 + i * 90));
const lab = [...svg.querySelectorAll('.rlab,.rlab2')], tlab = [...svg.querySelectorAll('.tlab,.tlab2')];
S(t => {
  [...R, ...Tr].forEach(b => {
    const u = (t - b.tDrop) / 500;
    if (u < 0) { b.c.style.opacity = 0; return; }
    b.c.style.opacity = 1;
    if (u < 1) { const x = b.P[0]; b.c.setAttribute('cx', X(x)); b.c.setAttribute('cy', 30 + (Y(L(x)) - 13 - 30) * u * u); return; }
    const k = Math.min(b.P.length - 1, Math.floor(ease((t - b.tDrop - 500) / 1400) * (b.P.length - 1)));
    const x = b.P[k]; b.c.setAttribute('cx', X(x)); b.c.setAttribute('cy', Y(L(x)) - 13);
  });
  lab.forEach(e => e.style.opacity = clamp((t - 1800) / 400));
  tlab.forEach(e => e.style.opacity = clamp((t - 5200) / 400));
});"""

EXPLAINERS = [
    dict(id="approach-transfer", dur=7.2, sel=".M svg", main=TRANSFER_SVG, js=TRANSFER_JS, big_at=6400,
         claim="Solved designs transfer to unseen grids, cell by cell",
         context="Same part at the same place: copy its setting. Tunings do not depend on arm length.",
         big="278", biglabel="solved designs in the library, 800 with rotations",
         caption="Schematic, one 3 × 3 grid. Donors from the target’s own layout family are skipped."),
    dict(id="approach-starts", dur=7.6, sel=".M svg", main=STARTS_SVG, js=STARTS_JS, big_at=6600,
         claim="Transferred starts begin inside the lock",
         context="Random starts roll into the nearest shallow valley; copied tunings start next to the needle.",
         big="68 %", biglabel="of the gap to transferred starts closes when random starts are snapped onto resonance",
         caption="Schematic: loss along one of about 200 settings; the needle is a resonance lock."),
]
