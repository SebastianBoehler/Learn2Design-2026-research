// Act II: how a detector works. Textbook toy models (SCHEMATIC): they show the trade-offs, not the benchmark simulator.
import { stage, T, alpha, el, lin, rng, gauss } from './core.js';

const $ = (root, s) => root.querySelector(s);
const bind = (root, name, fn) => { const i = $(root, `[name=${name}]`), o = $(root, `output[for=${name}]`);
  const go = () => { const r = fn(+i.value); if (o && r != null) o.textContent = r; }; i.addEventListener('input', go); go(); return i; };

// ---------------------------------------------------------------- interference
export function interference(root) {
  let d = 0.25, ripple = false;
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), dd = d + (ripple ? 0.035 * Math.sin(t * 5) : 0);
    const I = Math.sin(2 * Math.PI * dd) ** 2;                       // round trip: phase 4πΔ/λ → intensity sin²(2πΔ/λ)
    // Michelson glyph (left third)
    const gx = w * 0.04, gw = Math.min(w * 0.3, 260), cy = h * 0.45, bs = gx + gw * 0.45, arm = gw * 0.48;
    const ext = dd * arm * 0.35;
    ctx.strokeStyle = alpha(c.signal, 0.75); ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.moveTo(gx + 10, cy); ctx.lineTo(bs + arm + ext, cy); ctx.moveTo(bs, cy); ctx.lineTo(bs, cy - arm); ctx.moveTo(bs, cy); ctx.lineTo(bs, cy + arm * 0.55); ctx.stroke();
    ctx.fillStyle = c.ink; ctx.fillRect(gx, cy - 8, 18, 16);
    ctx.lineWidth = 3; ctx.strokeStyle = c.ink;
    ctx.beginPath(); ctx.moveTo(bs + arm + ext, cy - 12); ctx.lineTo(bs + arm + ext, cy + 12); ctx.moveTo(bs - 12, cy - arm); ctx.lineTo(bs + 12, cy - arm);
    ctx.moveTo(bs - 8, cy + 8); ctx.lineTo(bs + 8, cy - 8); ctx.stroke();
    ctx.beginPath(); ctx.arc(bs, cy + arm * 0.55 + 9, 9, 0, 7); ctx.fillStyle = alpha(c.signal, 0.08 + 0.9 * I); ctx.fill();
    ctx.lineWidth = 1; ctx.strokeStyle = c.ink; ctx.stroke();
    ctx.font = '10px "IBM Plex Mono"'; ctx.fillStyle = c.stone;
    ctx.fillText('laser', gx, cy + 24); ctx.fillText('detector', bs + 14, cy + arm * 0.55 + 13); ctx.fillText('mirror', bs + 16, cy - arm + 4);
    // waves (right)
    const x0 = gx + gw + 30, ww = w - x0 - 10, rows = [cy - 70, cy - 25, cy + 40], k = 2 * Math.PI / (ww / 3.2);
    const wave = (y, ph, amp, col) => { ctx.beginPath(); for (let x = 0; x <= ww; x += 2) { const v = y - amp * Math.sin(k * x - t * 2.2 + ph); x ? ctx.lineTo(x0 + x, v) : ctx.moveTo(x0, v); } ctx.strokeStyle = col; ctx.lineWidth = 1.6; ctx.stroke(); };
    wave(rows[0], 0, 14, c.ours); wave(rows[1], Math.PI + 4 * Math.PI * dd, 14, c.signal);
    ctx.beginPath(); for (let x = 0; x <= ww; x += 2) { const v = rows[2] - 14 * (Math.sin(k * x - t * 2.2) + Math.sin(k * x - t * 2.2 + Math.PI + 4 * Math.PI * dd)); x ? ctx.lineTo(x0 + x, v) : ctx.moveTo(x0, v); }
    ctx.strokeStyle = c.ink; ctx.lineWidth = 2; ctx.stroke();
    ctx.fillStyle = c.stone; ctx.fillText('short arm', x0, rows[0] - 20); ctx.fillText('long arm, back a little late', x0, rows[1] - 20);
    ctx.fillText(`at the detector: brightness ${(I * 100).toFixed(0)} %`, x0, rows[2] - 34);
  }, { height: w => Math.max(240, Math.min(300, w * 0.36)) });
  bind(root, 'delta', v => { d = v; s.redraw(); return v.toFixed(3) + ' λ'; });
  $(root, '[name=ripple]').addEventListener('change', e => { ripple = e.target.checked; });
}

// ---------------------------------------------------------------- noise budget: shot noise vs radiation pressure
const FS = Array.from({ length: 121 }, (_, i) => 5 * 1000 ** (i / 120));   // 5 Hz – 5 kHz, log-spaced
const shot = (f, p) => Math.sqrt(1 + (f / 400) ** 2) / Math.sqrt(p);
const press = (f, p) => Math.sqrt(p) * (40 / f) ** 2;
const total = (f, p, sq = 0) => Math.hypot(shot(f, p) * Math.exp(-sq), press(f, p) * Math.exp(sq));
export const LIMIT_MW = 3.5;                                        // hard-optic limit (RESEARCH.md C13)

export function noise(root) {
  const svg = $(root, 'svg'), W = 640, H = 300, m = { l: 46, r: 16, t: 14, b: 34 };
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const sx = lin(Math.log10(5), Math.log10(5000), m.l, W - m.r), sy = lin(Math.log10(0.05), Math.log10(400), H - m.b, m.t);
  const X = f => sx(Math.log10(f)), Y = v => sy(Math.log10(Math.max(v, 1e-4)));
  const clip = el('clipPath', { id: 'noise-clip' }, el('defs', {}, svg));
  el('rect', { x: m.l, y: m.t, width: W - m.l - m.r, height: H - m.t - m.b }, clip);
  const plot = el('g', { 'clip-path': 'url(#noise-clip)' }, svg);
  const line = (fn, attrs) => el('path', { fill: 'none', d: FS.map((f, i) => (i ? 'L' : 'M') + X(f).toFixed(1) + ',' + Y(fn(f)).toFixed(1)).join(''), ...attrs }, plot);
  for (const f of [10, 100, 1000]) { el('line', { x1: X(f), x2: X(f), y1: m.t, y2: H - m.b, class: 'ax' }, svg); el('text', { x: X(f), y: H - m.b + 16, 'text-anchor': 'middle', text: f >= 1000 ? '1 kHz' : f + ' Hz' }, svg); }
  el('line', { x1: m.l, x2: m.l, y1: m.t, y2: H - m.b, class: 'ax' }, svg);
  el('text', { x: m.l - 6, y: m.t + 8, 'text-anchor': 'end', text: '↑' }, svg);
  el('text', { x: m.l - 6, y: m.t + 22, 'text-anchor': 'end', text: 'noise' }, svg);
  el('text', { x: W - m.r, y: H - 4, 'text-anchor': 'end', text: 'frequency →' }, svg);
  const sql = f => Math.SQRT2 * Math.sqrt(Math.sqrt(1 + (f / 400) ** 2)) * 40 / f;   // envelope over all powers
  line(sql, { stroke: 'var(--stone)', 'stroke-dasharray': '1 4', 'stroke-width': 1.6 });
  line(f => total(f, 1), { stroke: 'var(--stone)', 'stroke-dasharray': '5 4', 'stroke-width': 1.2 });
  const sh = line(() => 1, { stroke: 'var(--ours)', 'stroke-width': 1.3, opacity: 0.7 });
  const pr = line(() => 1, { stroke: 'var(--signal)', 'stroke-width': 1.3, opacity: 0.7 });
  const tot = line(() => 1, { stroke: 'var(--ink)', 'stroke-width': 2.4 });
  const lab = (x, y, t, col) => el('text', { x, y, fill: col, text: t }, svg);
  lab(X(150), Y(sql(150)) + 16, 'limit for plain light', 'var(--stone)'); lab(X(9), Y(total(9, 1)) + 18, 'reference', 'var(--stone)');
  const lsh = lab(0, 0, 'shot noise', 'var(--ours)'), lpr = lab(0, 0, 'radiation pressure', 'var(--signal)');
  const meter = $(root, '.meter-fill'), read = $(root, '.readout');
  let p = 1;
  const draw = () => {
    const P = p, over = P > LIMIT_MW, q = (fn, path) => path.setAttribute('d', FS.map((f, i) => (i ? 'L' : 'M') + X(f).toFixed(1) + ',' + Y(fn(f)).toFixed(1)).join(''));
    q(f => shot(f, p), sh); q(f => press(f, p), pr); q(f => total(f, p), tot);
    tot.setAttribute('stroke-dasharray', over ? '3 3' : ''); tot.setAttribute('stroke', over ? 'var(--warn)' : 'var(--ink)');
    lsh.setAttribute('x', X(2200)); lsh.setAttribute('y', Y(shot(2200, p)) - 8);
    lpr.setAttribute('x', X(5.5)); lpr.setAttribute('y', Math.max(m.t + 10, Y(press(5.5, p)) - 8));
    const loss = FS.reduce((s, f) => s + Math.log10(total(f, p) / total(f, 1)), 0) / FS.length;
    meter.style.width = Math.min(100, P / 5 * 100) + '%'; meter.style.background = over ? 'var(--warn)' : 'var(--ours)';
    read.innerHTML = `circulating power <b>${P < 1 ? (P * 1000).toFixed(0) + ' kW' : P.toFixed(2) + ' MW'}</b> · toy loss <b>${loss >= 0 ? '+' : '−'}${Math.abs(loss).toFixed(3)}</b>` +
      (over ? ` · <b style="color:var(--warn)">over the ${LIMIT_MW} MW limit: infeasible, penalised</b>` : '');
  };
  bind(root, 'power', v => { p = 10 ** v; draw(); return null; });
}

// ---------------------------------------------------------------- cavity build-up
export function cavity(root) {
  const svg = $(root, 'svg'), W = 640, H = 240, m = { l: 46, r: 16, t: 16, b: 34 }, SPAN = 0.02;
  svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  const sx = lin(-SPAN, SPAN, m.l, W - m.r), sy = lin(0, 6, H - m.b, m.t);    // y: log10 power gain
  const gain = (Tm, deg) => { const r = Math.sqrt(1 - Tm), ph = deg * Math.PI / 180; return Tm / (1 - 2 * r * Math.cos(ph) + r * r); };
  for (let k = 0; k <= 6; k += 2) { el('line', { x1: m.l, x2: W - m.r, y1: sy(k), y2: sy(k), class: 'ax' }, svg); el('text', { x: m.l - 6, y: sy(k) + 4, 'text-anchor': 'end', text: '×' + (k ? '10' + '⁰¹²³⁴⁵⁶'[k] : '1') }, svg); }
  for (const d of [-SPAN, 0, SPAN]) el('text', { x: sx(d), y: H - m.b + 16, 'text-anchor': 'middle', text: (d > 0 ? '+' : '') + d + '°' }, svg);
  el('text', { x: W - m.r, y: H - 4, 'text-anchor': 'end', text: 'mirror tuning (detuning) →' }, svg);
  const curve = el('path', { fill: 'var(--ours-soft)', stroke: 'var(--ours)', 'stroke-width': 1.8 }, svg);
  const wallY = el('line', { x1: m.l, x2: W - m.r, stroke: 'var(--warn)', 'stroke-dasharray': '4 3' }, svg);
  const wallT = el('text', { x: W - m.r, 'text-anchor': 'end', fill: 'var(--warn)', text: '3.5 MW limit' }, svg);
  const dot = el('circle', { r: 5, fill: 'var(--signal)' }, svg);
  const read = $(root, '.readout'); let Tm = 1e-4, det = 0, Pin = 100;
  const draw = () => {
    const N = 400, pts = Array.from({ length: N + 1 }, (_, i) => -SPAN + 2 * SPAN * i / N);
    curve.setAttribute('d', `M${sx(-SPAN)},${sy(0)}` + pts.map(d => `L${sx(d).toFixed(1)},${sy(Math.max(0, Math.log10(gain(Tm, d)))).toFixed(1)}`).join('') + `L${sx(SPAN)},${sy(0)}Z`);
    const wall = Math.log10(LIMIT_MW * 1e6 / Pin); wallY.setAttribute('y1', sy(wall)); wallY.setAttribute('y2', sy(wall)); wallT.setAttribute('y', sy(wall) - 5);
    wallY.style.display = wallT.style.display = wall <= 6 ? '' : 'none';
    const g = gain(Tm, det), P = g * Pin; dot.setAttribute('cx', sx(det)); dot.setAttribute('cy', sy(Math.max(0, Math.log10(g))));
    read.innerHTML = `${Pin.toFixed(0)} W in → <b>${P >= 1e6 ? (P / 1e6).toFixed(2) + ' MW' : P >= 1e3 ? (P / 1e3).toFixed(1) + ' kW' : P.toFixed(0) + ' W'}</b> stored (×${g < 10 ? g.toFixed(1) : Math.round(g).toLocaleString('en')})` +
      (P > LIMIT_MW * 1e6 ? ' · <b style="color:var(--warn)">over the limit</b>' : '');
  };
  bind(root, 'trans', v => { Tm = 10 ** v; draw(); return Tm.toExponential(0).replace('e', '·10^'); });
  bind(root, 'detune', v => { det = v; draw(); return (v >= 0 ? '+' : '') + v.toFixed(4) + '°'; });
  bind(root, 'pin', v => { Pin = 10 ** v; draw(); return Pin.toFixed(0) + ' W'; });
}

// ---------------------------------------------------------------- squeezing: the fuzzy circle
export function squeeze(root) {
  const R = rng(7), pts = Array.from({ length: 900 }, () => [gauss(R), gauss(R)]);
  let db = 0, ang = 0; const read = $(root, '.readout');
  const s = stage($(root, 'canvas'), (ctx, w, h) => {
    const c = T(), cx = w / 2, cy = h / 2, u = Math.min(w, h) * 0.13, r = db / 20 * Math.log(10), th = ang * Math.PI / 180;
    ctx.strokeStyle = c.hair; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(cx - w * 0.45, cy); ctx.lineTo(cx + w * 0.45, cy); ctx.moveTo(cx, 10); ctx.lineTo(cx, h - 10); ctx.stroke();
    ctx.fillStyle = alpha(c.signal, 0.55);
    for (const [a, b] of pts) { const x = a * Math.exp(-r), y = b * Math.exp(r), X = x * Math.cos(th) - y * Math.sin(th), Y = x * Math.sin(th) + y * Math.cos(th); ctx.fillRect(cx + X * u - 1, cy - Y * u - 1, 2, 2); }
    ctx.strokeStyle = c.stone; ctx.setLineDash([3, 3]); ctx.beginPath(); ctx.arc(cx, cy, u * 2, 0, 7); ctx.stroke(); ctx.setLineDash([]);
    const v = Math.exp(-2 * r) * Math.cos(th) ** 2 + Math.exp(2 * r) * Math.sin(th) ** 2, sd = Math.sqrt(v);
    ctx.fillStyle = alpha(c.ours, 0.25); ctx.fillRect(cx - 2 * u * sd, cy - 5, 4 * u * sd, 10);
    ctx.strokeStyle = c.ours; ctx.lineWidth = 2; ctx.strokeRect(cx - 2 * u * sd, cy - 5, 4 * u * sd, 10);
    ctx.font = '10px "IBM Plex Mono"'; ctx.fillStyle = c.ours; ctx.fillText('noise where we measure', cx + 2 * u * sd + 8, cy + 4);
    ctx.fillStyle = c.stone; ctx.fillText('dashed: plain light (vacuum)', 12, h - 12);
    read.innerHTML = `measured noise <b>${v < 1 ? '−' : '+'}${Math.abs(10 * Math.log10(v)).toFixed(1)} dB</b> vs plain light`;
  }, { height: w => Math.max(240, Math.min(320, w * 0.42)) });
  bind(root, 'sqdb', v => { db = v; s.redraw(); return v.toFixed(0) + ' dB'; });
  bind(root, 'sqang', v => { ang = v; s.redraw(); return v.toFixed(1) + '°'; });
}
