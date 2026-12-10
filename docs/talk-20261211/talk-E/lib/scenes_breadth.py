"""Breadth first, then the compute follows the best: three slower variants (owner feedback 6 Dec: state changes too fast).

breadth-slow    loss curves; time pauses at every checkpoint while the losers fade and the GPU bar re-splits
breadth-tiles   one GPU as an area: 219 tiles, the survivors fly and grow to fill it (16, 2, 1)
breadth-rounds  four rows, one per round, each a full GPU split among the runs; survivors connect down, the winner's path lights up
Counts and checkpoints from slides/funnel.html; runs, rankings and the screening span are schematic.
"""
W, H = 1040, 620
SVG = f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}"></svg>'
COMMON = """
const F = 'Inter, Arial, sans-serif';
const T = (x, y, s, o = {}) => { const e = ns('text', Object.assign({x, y, 'font-size': 28, fill: '#4B5563', 'font-family': F}, o));
  e.textContent = s; svg.appendChild(e); return e; };
let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
const N = 219, KEEP = [219, 16, 2, 1], COL = ['#D1D5DB', '#6B7280', '#111827', '#A51E37'];
const SHARE = ['219 runs, 1/219 of the GPU each', '16 runs, 1/16 each', '2 runs, half the GPU each', 'the best run gets all of it'];
const lerp = (a, b, p) => a + (b - a) * p;
"""

SLOW = COMMON + """
const X0 = 90, X1 = 1000, YT = 210, YB = 510, TT = u => X0 + u * (X1 - X0), Y = v => YB - v * (YB - YT), G = 80, CK = [0.15, 0.33, 0.75];
const runs = [...Array(N).keys()].map(() => { const a = 0.62 + 0.36 * rnd(), b = 0.04 + 0.6 * rnd(), tau = 0.12 + 0.6 * rnd(), ph = 9 * rnd();
  return [...Array(G + 1).keys()].map(j => { const s = j / G; return b + (a - b) * Math.exp(-s / tau) + 0.006 * Math.sin(23 * s + ph); }); });
const at = (r, s) => r[Math.round(s * G)];
let alive = [...Array(N).keys()]; const level = Array(N).fill(0);
CK.forEach((c, i) => { alive.sort((p, q) => at(runs[p], c) - at(runs[q], c)); alive = alive.slice(0, KEEP[i + 1]); alive.forEach(r => level[r] = i + 1); });
// time: move, pause at each checkpoint (the cut happens during the pause), move on
const TQ = [400, 2200, 3800, 5000, 6600, 8600, 10200, 11200], CQ = [0, 0.15, 0.15, 0.33, 0.33, 0.75, 0.75, 1], ST = [0, 2200, 5000, 8600], TR = 1400;
const cur = t => { if (t <= TQ[0]) return 0; for (let i = 1; i < TQ.length; i++) if (t <= TQ[i]) return lerp(CQ[i - 1], CQ[i], (t - TQ[i - 1]) / (TQ[i] - TQ[i - 1])); return 1; };
const stopAt = i => level[i] >= 3 ? 1 : CK[level[i]];
const gy = 52, gh = 46, rank = [...Array(N).keys()].sort((p, q) => level[q] - level[p]);
T(X0, gy - 16, 'one GPU, split across the runs', {fill: '#9CA3AF'});
const share = T(X1, gy - 16, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 600, 'font-size': 32});
const segs = rank.map(() => { const r = ns('rect', {y: gy, height: gh}); svg.appendChild(r); return r; });
svg.appendChild(ns('line', {x1: X0, y1: YB + 20, x2: X1, y2: YB + 20, stroke: '#9CA3AF', 'stroke-width': 2}));
['0 h', '1 h', '2 h', '3 h', '4 h'].forEach((s, i) => T(TT(i / 4), YB + 62, s, {'text-anchor': 'middle', fill: '#9CA3AF'}));
T(X0 - 14, YT + 10, 'loss', {'text-anchor': 'end', fill: '#9CA3AF'}); T(X0 - 14, YB + 10, 'deeper', {'text-anchor': 'end', fill: '#9CA3AF'});
const cks = CK.map(c => { const l = ns('line', {x1: TT(c), x2: TT(c), y1: YT - 60, y2: YB + 20, stroke: '#D1D5DB', 'stroke-width': 2, 'stroke-dasharray': '8 8'}); svg.appendChild(l); return l; });
const cnt = ['219', '16', '2', '1'].map((s, i) => T(TT([0, ...CK][i]) + (i ? 12 : 0), YT - 22, s, {fill: i === 3 ? '#A51E37' : '#111827', 'font-weight': 700, 'font-size': 36}));
const order = [...Array(N).keys()].sort((p, q) => level[p] - level[q]);
const lines = []; order.forEach(r => { const l = ns('polyline', {fill: 'none', 'stroke-linejoin': 'round', 'stroke-linecap': 'round'}); svg.appendChild(l); lines[r] = l; });
const dots = order.map(r => { const d = ns('circle', {cx: X0, cy: Y(runs[r][0]), r: 4, fill: '#9CA3AF'}); svg.appendChild(d); return d; });
const WID = [1.5, 4, 9, 14];
S(t => {
  const c = cur(t), P = [1, ...[1, 2, 3].map(k => ease((t - ST[k]) / TR))];
  runs.forEach((r, i) => {
    const n = Math.round(Math.min(c, stopAt(i)) * G);
    let f = 0; for (let k = 1; k <= Math.min(level[i], 3); k++) f += P[k];
    const cutP = level[i] < 3 ? P[level[i] + 1] : 0;
    lines[i].setAttribute('points', r.slice(0, n + 1).map((v, j) => TT(j / G).toFixed(1) + ',' + Y(v).toFixed(1)).join(' '));
    const lo = Math.floor(f), w = lerp(WID[lo], WID[Math.min(3, lo + 1)], f - lo);
    lines[i].setAttribute('stroke', cutP > 0.5 ? '#E5E7EB' : COL[Math.min(3, Math.round(f))] === '#D1D5DB' ? '#9CA3AF' : COL[Math.min(3, Math.round(f))]);
    lines[i].setAttribute('stroke-width', lerp(w, 1.5, cutP)); lines[i].style.opacity = lerp(f > 0.5 ? 1 : 0.45, 0.9, cutP);
  });
  dots.forEach(d => d.style.opacity = 0.6 * (1 - clamp((t - 400) / 300)));
  const w = rank.map(i => level[i] >= 3 ? 1 : 1 - P[level[i] + 1]), sw = w.reduce((a, b) => a + b, 0); let x = X0;
  rank.forEach((i, k) => { const ww = (X1 - X0) * w[k] / sw; let f = 0; for (let q = 1; q <= Math.min(level[i], 3); q++) f += P[q];
    segs[k].setAttribute('x', x); segs[k].setAttribute('width', Math.max(0, ww - (ww > 3 ? 2 : 0.4))); segs[k].setAttribute('fill', COL[Math.min(3, Math.round(f))]); x += ww; });
  const st = [1, 2, 3].filter(k => P[k] > 0.5).length;
  share.textContent = SHARE[st]; share.setAttribute('fill', st === 3 ? '#A51E37' : '#111827');
  cnt.forEach((e, i) => e.style.opacity = i === 0 ? 1 : clamp((t - ST[i]) / 400)); cks.forEach((e, i) => e.style.opacity = clamp((t - ST[i + 1] + 200) / 300));
});"""

TILES = COMMON + """
const AX0 = 90, AX1 = 1000, AY0 = 70, AY1 = 530, ST = [0, 2000, 4600, 7200], TR = 1600;
// rank 0 = winner; stage-0 places are shuffled so nothing is decided up front
const pos0 = [...Array(N).keys()]; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [pos0[i], pos0[j]] = [pos0[j], pos0[i]]; }
const lvl = r => r === 0 ? 3 : r < 2 ? 2 : r < 16 ? 1 : 0;
const GRID = [[21, 11], [8, 2], [2, 1], [1, 1]];
const cell = (k, p, g) => { const [c, rw] = GRID[k], cw = (AX1 - AX0) / c, chh = (AY1 - AY0) / rw;
  return [AX0 + (p % c) * cw + g, AY0 + Math.floor(p / c) * chh + g, cw - 2 * g, chh - 2 * g]; };
const place = (r, k) => k === 0 ? pos0[r] : r;  // later stages: by rank, survivors only
const share = T(AX1, 40, '', {'text-anchor': 'end', fill: '#111827', 'font-weight': 600, 'font-size': 32});
T(AX0, 40, 'one GPU', {fill: '#9CA3AF'});
T((AX0 + AX1) / 2, AY1 + 52, 'tile area = share of the GPU', {'text-anchor': 'middle', fill: '#9CA3AF'});
const tiles = [...Array(N).keys()].map(() => { const e = ns('rect', {rx: 4}); svg.appendChild(e); return e; }).reverse().reverse();
const order = [...Array(N).keys()].reverse(); order.forEach(r => svg.appendChild(tiles[r]));
const lab = [0, 1].map(() => T(0, 0, '', {fill: '#fff', 'font-weight': 600, 'font-size': 34, 'text-anchor': 'middle'}));
S(t => {
  const P = [1, ...[1, 2, 3].map(k => ease((t - ST[k]) / TR))];
  for (let r = 0; r < N; r++) {
    const L = lvl(r); let k = 0; while (k < 3 && P[k + 1] >= 1) k++;
    const nk = Math.min(k + 1, 3), p = k === 3 ? 0 : P[nk], gap = [3, 6, 8, 8];
    const from = cell(k, place(r, k), gap[k]);
    let rect = from, op = 1, f = Math.min(L, k);
    if (k < 3 && p > 0) { if (L >= nk) { const to = cell(nk, place(r, nk), gap[nk]); rect = from.map((v, i) => lerp(v, to[i], p)); f = Math.min(L, k) + p; }
      else op = 1 - clamp(p * 1.6); }
    if (L < k) op = 0;
    tiles[r].setAttribute('x', rect[0]); tiles[r].setAttribute('y', rect[1]); tiles[r].setAttribute('width', Math.max(0, rect[2])); tiles[r].setAttribute('height', Math.max(0, rect[3]));
    tiles[r].setAttribute('fill', COL[Math.min(3, Math.round(f))]); tiles[r].style.opacity = op;
  }
  const st = [1, 2, 3].filter(k => P[k] > 0.5).length;
  share.textContent = SHARE[st]; share.setAttribute('fill', st === 3 ? '#A51E37' : '#111827');
  const half = clamp((t - ST[2] - TR) / 400) * (1 - clamp((t - ST[3]) / 300)), whole = clamp((t - ST[3] - TR) / 400);
  [0, 1].forEach(i => { const c = cell(2, i, 8); lab[i].setAttribute('x', c[0] + c[2] / 2); lab[i].setAttribute('y', c[1] + c[3] / 2 + 12); lab[i].textContent = 'half the GPU'; lab[i].style.opacity = half; });
  if (whole > 0) { lab[0].textContent = 'the whole GPU'; lab[0].setAttribute('x', (AX0 + AX1) / 2); lab[0].setAttribute('y', (AY0 + AY1) / 2 + 12); lab[0].style.opacity = whole; }
});"""

ROUNDS = COMMON + """
const X0 = 230, X1 = 850, RH = 66, RY = k => 40 + k * 140, ST = [0, 2000, 4400, 6800], TR = 1600;
const NAME = ['starts', 'screening', 'commit at 33 %', 'final at 75 %'];
// survivors per round; each round's order follows the previous row, so connectors stay readable
const lvl = Array(N).fill(0); const perm = [...Array(N).keys()]; for (let i = N - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [perm[i], perm[j]] = [perm[j], perm[i]]; }
// rank r (0 = winner) -> runs; row 0 order = perm
const rows = [perm]; [1, 2, 3].forEach(k => rows.push(rows[k - 1].filter(r => r < KEEP[k])));
const seg = (k, r) => { const n = rows[k].length, w = (X1 - X0) / n, i = rows[k].indexOf(r); return [X0 + i * w, w]; };
const gEl = rows.map((row, k) => row.map(r => { const e = ns('rect', {y: RY(k), height: RH}); svg.appendChild(e); return e; }));
const conn = [1, 2, 3].map(k => rows[k].map(r => { const e = ns('line', {stroke: '#9CA3AF', 'stroke-width': 2}); svg.appendChild(e); return [r, e]; }));
const cnt = rows.map((row, k) => T(X0 - 28, RY(k) + RH / 2 + 4, String(row.length), {'text-anchor': 'end', fill: k === 3 ? '#A51E37' : '#111827', 'font-weight': 700, 'font-size': 40}));
const nm = NAME.map((s, k) => T(X0 - 28, RY(k) + RH / 2 + 40, s, {'text-anchor': 'end', fill: '#9CA3AF'}));
const shr = ['1/219 each', '1/16 each', 'half each', 'all of it'].map((s, k) => T(X1 + 24, RY(k) + RH / 2 + 10, s, {fill: k === 3 ? '#A51E37' : '#4B5563', 'font-size': 30, 'font-weight': 600}));
T(X0, RY(0) - 10, 'one GPU per round', {fill: '#9CA3AF'});
S(t => {
  const P = [clamp(t / 900), ...[1, 2, 3].map(k => ease((t - ST[k]) / TR))], win = clamp((t - ST[3] - TR) / 600);
  rows.forEach((row, k) => row.forEach((r, i) => {
    const [x, w] = seg(k, r), e = gEl[k][i], grow = k === 0 ? 1 : clamp((P[k] - 0.45) / 0.55);
    const cut = k < 3 && r >= KEEP[k + 1] ? P[k + 1] : 0, onPath = r === 0;
    e.setAttribute('x', x + (k === 0 ? 0 : w / 2 * (1 - grow))); e.setAttribute('width', Math.max(0, (w - (w > 6 ? 3 : 0.8)) * (k === 0 ? 1 : grow)));
    e.setAttribute('fill', onPath && win > 0 ? '#A51E37' : cut > 0.3 ? '#EEF0F2' : COL[k] === '#D1D5DB' ? '#9CA3AF' : COL[k]);
    e.style.opacity = k === 0 ? clamp(P[0] * 2 - i / N) : 1;
  }));
  conn.forEach((cs, j) => { const k = j + 1, p = clamp(P[k] / 0.5); cs.forEach(([r, e]) => {
    const [xa, wa] = seg(k - 1, r), [xb, wb] = seg(k, r), ax = xa + wa / 2, bx = xb + wb / 2, ay = RY(k - 1) + RH, by = RY(k);
    e.setAttribute('x1', ax); e.setAttribute('y1', ay); e.setAttribute('x2', lerp(ax, bx, p)); e.setAttribute('y2', lerp(ay, by, p));
    e.style.opacity = P[k] > 0 ? 1 : 0; e.setAttribute('stroke', r === 0 && win > 0 ? '#A51E37' : '#9CA3AF'); e.setAttribute('stroke-width', r === 0 && win > 0 ? 4 : 2); }); });
  cnt.forEach((e, k) => e.style.opacity = k === 0 ? 1 : clamp((P[k] - 0.45) / 0.3)); nm.forEach((e, k) => e.style.opacity = k === 0 ? 1 : clamp((P[k] - 0.45) / 0.3));
  shr.forEach((e, k) => e.style.opacity = k === 0 ? 1 : clamp((P[k] - 0.6) / 0.3));
});"""

_side = dict(claim="Breadth first, then the compute follows the best runs",
             context="All starts share one GPU; at each checkpoint the weakest stop and their share goes to the rest.",
             big="219 → 1", biglabel="starts to one final result in four hours")
EXPLAINERS = [
    dict(id="breadth-slow", dur=12.0, main=SVG, js=SLOW, big_at=11300, **_side,
         caption="Schematic runs; counts and checkpoints from our submitted method (commit at 33 %, final at 75 % of the budget)."),
    dict(id="breadth-tiles", dur=9.6, main=SVG, js=TILES, big_at=9000, **_side,
         caption="Schematic; counts from our submitted method: screening keeps 16, commit keeps 2, one final run."),
    dict(id="breadth-rounds", dur=9.4, main=SVG, js=ROUNDS, big_at=8800, **_side,
         caption="Schematic; counts and checkpoints from our submitted method. Red: the path of the final result."),
]
