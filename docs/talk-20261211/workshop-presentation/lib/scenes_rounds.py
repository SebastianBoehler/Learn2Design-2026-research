"""Variants of breadth-rounds (owner picked C, 6 Dec): one GPU per round, split among the runs; survivors connect to the next round.

rounds-ribbons  connectors are ribbons as wide as the run's share, so the compute visibly widens as it flows to the survivors
rounds-shaded   segments shaded by loss (darker = deeper): the survivors are always the darkest, which is why they survive
rounds-columns  the same, left to right like a bracket (rounds as columns)
Counts and checkpoints from slides/funnel.html; rankings schematic.
"""
from scenes_breadth import COMMON, SVG

CORE = COMMON + """
const ST = [0, 2000, 4400, 6800], TR = 1600, NAME = ['starts', 'screening', 'best two at 80 min', 'best one at 3 h'], SH = ['1/219 each', '1/16 each', 'half each', 'all of it'];
const perm = [...Array(N).keys()]; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
const rows = [perm]; [1, 2, 3].forEach(k => rows.push(rows[k - 1].filter(r => r < KEEP[k])));  // r = rank, 0 = final result
// geometry: along = position along the split axis, A0..A1; round k sits at band position B(k) with thickness BT
const COLS = @cols@, RIB = @rib@, SHADE = @shade@;
const A0 = COLS ? 70 : 230, A1 = COLS ? 540 : 850, BT = COLS ? 96 : 66, B = k => COLS ? 120 + k * 250 : 40 + k * 140;
const seg = (k, r) => { const n = rows[k].length, w = (A1 - A0) / n; return [A0 + rows[k].indexOf(r) * w, w]; };
const rect = (e, k, a, w) => COLS ? (e.setAttribute('x', B(k)), e.setAttribute('width', BT), e.setAttribute('y', a), e.setAttribute('height', Math.max(0, w)))
  : (e.setAttribute('y', B(k)), e.setAttribute('height', BT), e.setAttribute('x', a), e.setAttribute('width', Math.max(0, w)));
const pt = (b, a) => COLS ? [b, a] : [a, b];
const shade = (k, r) => { if (!SHADE) return COL[k] === '#D1D5DB' ? '#9CA3AF' : COL[k];
  const q = Math.pow(r / Math.max(1, KEEP[k] - 1), 0.6), c = Math.round(lerp(40, 225, q)); return `rgb(${c},${c + 3},${c + 8})`; };
const links = [1, 2, 3].map(k => rows[k].map(r => { const e = ns(RIB ? 'path' : 'line', RIB ? {stroke: 'none'} : {'stroke-width': 2}); svg.appendChild(e); return [r, e]; }));
const gEl = rows.map((row, k) => row.map(r => { const e = ns('rect', {}); svg.appendChild(e); return e; }));
const lab = (k, s, dy, o) => COLS ? T(B(k) + BT / 2, dy < 0 ? A0 - 24 + dy * 0 : A1 + dy, s, Object.assign({'text-anchor': 'middle'}, o))
  : T(A0 - 28, B(k) + BT / 2 + (dy < 0 ? 4 : dy), s, Object.assign({'text-anchor': 'end'}, o));
const cnt = rows.map((row, k) => lab(k, String(row.length), -1, {fill: k === 3 ? '#A51E37' : '#111827', 'font-weight': 700, 'font-size': 40}));
const nm = NAME.map((s, k) => lab(k, s, COLS ? 44 : 40, {fill: '#9CA3AF'}));
const shr = SH.map((s, k) => COLS ? T(B(k) + BT / 2, A1 + 84, s, {'text-anchor': 'middle', fill: k === 3 ? '#A51E37' : '#4B5563', 'font-size': 30, 'font-weight': 600})
  : T(A1 + 24, B(k) + BT / 2 + 10, s, {fill: k === 3 ? '#A51E37' : '#4B5563', 'font-size': 30, 'font-weight': 600}));
if (!COLS) T(A0, B(0) - 10, SHADE ? 'one GPU per round · darker = deeper loss' : 'one GPU per round', {fill: '#9CA3AF'});

S(t => {
  const P = [COLS ? 1 : clamp(t / 900), ...[1, 2, 3].map(k => ease((t - ST[k]) / TR))], win = clamp((t - ST[3] - TR) / 600);
  rows.forEach((row, k) => row.forEach((r, i) => {
    const [a, w] = seg(k, r), e = gEl[k][i], grow = k === 0 ? 1 : clamp((P[k] - 0.45) / 0.55), gap = w > 6 ? 3 : 0.8;
    const cut = k < 3 && r >= KEEP[k + 1] ? P[k + 1] : 0;
    rect(e, k, a + (k === 0 ? 0 : w / 2 * (1 - grow)), (w - gap) * grow);
    e.setAttribute('fill', r === 0 && win > 0 ? '#A51E37' : cut > 0.3 && !SHADE ? '#EEF0F2' : shade(k, r));
    e.style.opacity = (k === 0 ? clamp(P[0] * 2 - i / N) : 1) * (SHADE ? 1 - 0.75 * cut : 1);
  }));
  links.forEach((ls, j) => { const k = j + 1, p = clamp(P[k] / 0.5); ls.forEach(([r, e]) => {
    const [aa, wa] = seg(k - 1, r), [ab, wb] = seg(k, r), b0 = B(k - 1) + BT, b1 = B(k), bm = lerp(b0, b1, p), hot = r === 0 && win > 0;
    e.style.opacity = P[k] > 0 ? 1 : 0;
    if (RIB) { const a2 = lerp(aa, ab, p), w2 = lerp(wa, wb, p) - (wb > 6 ? 3 : 0.8) * p, c = (b0 + bm) / 2;
      const [p1, q1, q2, p2, p3, q3, q4, p4] = [pt(b0, aa), pt(c, aa), pt(c, a2), pt(bm, a2), pt(bm, a2 + w2), pt(c, a2 + w2), pt(c, aa + wa - 0.8), pt(b0, aa + wa - 0.8)];
      e.setAttribute('d', `M${p1}C${q1} ${q2} ${p2}L${p3}C${q3} ${q4} ${p4}Z`); e.setAttribute('fill', hot ? '#A51E37' : '#E5E7EB'); e.style.opacity = P[k] > 0 ? (hot ? 0.9 : 1) : 0; }
    else { const [x1, y1] = pt(b0, aa + wa / 2), [x2, y2] = pt(bm, lerp(aa + wa / 2, ab + wb / 2, p));
      e.setAttribute('x1', x1); e.setAttribute('y1', y1); e.setAttribute('x2', x2); e.setAttribute('y2', y2);
      e.setAttribute('stroke', hot ? '#A51E37' : '#9CA3AF'); e.setAttribute('stroke-width', hot ? 4 : 2); } }); });
  [cnt, nm].forEach(L => L.forEach((e, k) => e.style.opacity = k === 0 ? 1 : clamp((P[k] - 0.45) / 0.3)));
  shr.forEach((e, k) => e.style.opacity = k === 0 ? 1 : clamp((P[k] - 0.6) / 0.3));
});"""

_side = dict(claim="Breadth first, then the compute follows the best runs",
             context="All starts share one GPU; at each checkpoint the weakest stop and their share goes to the rest.",
             big="219 → 1", biglabel="starts to one final result in four hours", big_at=8800, dur=9.4, main=SVG)
_cap = "Schematic ranking; counts and checkpoints from our submitted method. Red: the path of the final result."


def js(cols=False, rib=False, shade=False):
    return CORE.replace('@cols@', str(cols).lower()).replace('@rib@', str(rib).lower()).replace('@shade@', str(shade).lower())


EXPLAINERS = [
    dict(id="rounds-ribbons", js=js(rib=True), caption=_cap, **_side),
    dict(id="rounds-shaded", js=js(shade=True), caption=_cap, **_side),
    dict(id="rounds-shaded-ribbons", js=js(rib=True, shade=True), caption=_cap, **_side),
    dict(id="rounds-columns", js=js(cols=True, rib=True), **dict(_side, caption="Each column is one GPU split among the runs. Schematic ranking; counts and checkpoints from our submitted method.")),
]
