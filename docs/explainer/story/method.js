// Act IV: our method on the film's schematic landscape. Counts are the method's real settings (report Sec. 2);
// the motion is illustrative. Ports of studio/ex_curve.py audition() and split().
import { stage, view, ground, ball, worseBetter, L, roll, at, rng, gauss, T, alpha, DEEP } from './core.js';

const $ = (root, s) => root.querySelector(s);
const H = w => Math.max(220, Math.min(320, w * 0.34));
const DEEP_CUT = -0.6;                                    // valley tinted SIGNAL (both deep basins)
const DEEPEST = -1.0;                                     // the narrow, deepest valley only

// ---------------------------------------------------------------- library: random starts vs transplanted starts
export function library(root) {
  const R = rng(237); let mode = 'random', balls = [];
  const out = $(root, '.readout');
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.1] }); ground(ctx, v, h); worseBetter(ctx, h);
    for (const b of balls) {
      const k = (t - b.t0) * 50, fall = Math.min(1, k / 18);
      if (fall < 1) { ctx.beginPath(); ctx.arc(v.sx(b.path[0]), 8 + (v.sy(L(b.path[0])) - 14) * fall * fall, 4, 0, 7); ctx.fillStyle = c.ours; ctx.fill(); continue; }
      const x = at(b.path, k - 18); ball(ctx, v, x, { r: 4, color: k > 140 && L(x) < DEEP_CUT ? c.signal : alpha(c.ours, 0.85) });
    }
  }, { height: H });
  const drop = () => {
    const t0 = s.now();
    balls = Array.from({ length: 40 }, (_, i) => {
      const x = mode === 'random' || R() < 0.35 ? 0.15 + 7.7 * R() : Math.min(7.85, Math.max(0.15, DEEP + gauss(R) * 0.25));
      return { path: roll(x, 160, { lr: 0.006, mu: 0.6 }), t0: t0 + i * 0.03 };
    });
    const deep = balls.filter(b => L(b.path[b.path.length - 1]) < DEEPEST).length;
    setTimeout(() => { out.innerHTML = `${mode === 'random' ? 'random' : 'library'} starts: <b>${deep} of 40</b> end in the deepest valley`; }, 3200);
    out.textContent = 'rolling…';
  };
  for (const b of root.querySelectorAll('[data-mode]')) b.addEventListener('click', () => {
    mode = b.dataset.mode; root.querySelectorAll('[data-mode]').forEach(x => x.classList.toggle('ghost', x !== b)); drop();
  });
  drop();
}

// ---------------------------------------------------------------- audition: 219 → 96 → 32 → 16
const N_START = 219, KEEP = [96, 32, 16], ROUND_STEP = [14, 28, 42];
function auditionModel() {
  const R = rng(2026), x0 = Array.from({ length: N_START }, () => 0.15 + 7.7 * R());
  const paths = x0.map(x => roll(x, 60, { lr: 0.005, mu: 0.55 })), cut = new Array(N_START).fill(3);
  let alive = paths.map((_, i) => i);
  KEEP.forEach((keep, r) => {
    alive.sort((a, b) => L(paths[a][ROUND_STEP[r]]) - L(paths[b][ROUND_STEP[r]]));
    alive.slice(keep).forEach(i => (cut[i] = r)); alive = alive.slice(0, keep);
  });
  const seen = {}, off = paths.map((p, i) => { if (cut[i] < 3) return 0; const b = Math.round(p[60] * 10), n = (seen[b] = (seen[b] || 0) + 1) - 1;
    return 0.022 * ((n + 1) >> 1) * (n % 2 ? -1 : 1); });
  return { paths, cut, off };
}
export function audition(root) {
  const { paths, cut, off } = auditionModel(); let t0 = null, step = 0;
  const count = $(root, '.count'), bar = $(root, '.meter-fill');
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.1] }); ground(ctx, v, h); worseBetter(ctx, h);
    if (t0 != null) step = Math.min(60, (t - t0) * 9);
    const round = ROUND_STEP.filter(r => step >= r).length;
    paths.forEach((p, i) => {
      const out = cut[i] < round;
      if (out && step > ROUND_STEP[cut[i]] + 4) return;                 // gone after a short fade
      ball(ctx, v, at(p, Math.min(step, out ? ROUND_STEP[cut[i]] : 60)) + off[i] * Math.max(0, (step - 42) / 18), { r: 3.6, color: out ? alpha(c.stone, 0.35) : round === 3 && L(at(p, step)) < DEEP_CUT ? c.signal : c.ours });
    });
    const n = [N_START, ...KEEP];
    count.innerHTML = n.map((k, i) => `<span style="color:${i === round ? 'var(--ours)' : i < round ? 'var(--stone)' : 'var(--hair)'}">${k}</span>`).join(' → ');
    bar.style.width = (step / 60 * 9) + '%';                             // the audition is a small slice of the budget
  }, { height: H });
  $(root, 'button').addEventListener('click', () => { t0 = s.now(); });
  new IntersectionObserver(([e]) => { if (e.isIntersecting && t0 == null) t0 = s.now() + 0.6; }, { threshold: 0.6 }).observe(root);
}

// ---------------------------------------------------------------- commit: from 33 % only the two best lineages continue
export function commit(root) {
  const { paths, cut } = auditionModel();
  const chains = paths.map((p, i) => i).filter(i => cut[i] === 3).map(i => roll(paths[i][60], 200, { lr: 0.004, mu: 0.8 }));
  const order = chains.map((p, i) => i).sort((a, b) => L(chains[a][80]) - L(chains[b][80])), keep = new Set(order.slice(0, 2));
  let u = 0.2; const out = $(root, '.readout');
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.1], pad: [40, 16, 26, 16] }); ground(ctx, v, h); worseBetter(ctx, h);
    // budget bar
    const bx = 24, bw = w - 48, y = 14; ctx.fillStyle = c.grid; ctx.fillRect(bx, y, bw, 6); ctx.fillStyle = c.ours; ctx.fillRect(bx, y, bw * u, 6);
    ctx.font = '10px "IBM Plex Mono"'; ctx.fillStyle = c.stone;
    for (const [f, lab] of [[0.33, 'commit 33 %'], [0.75, 'split 75 %']]) { ctx.fillRect(bx + bw * f, y - 3, 1, 12); ctx.fillText(lab, bx + bw * f + 4, y + 18); }
    const committed = u >= 0.33, k = Math.min(200, u * 240);
    chains.forEach((p, i) => {
      const live = !committed || keep.has(i);
      const x = at(p, live ? k : 0.33 * 240);
      ball(ctx, v, x, { r: live && committed ? 6 : 4.5, color: live ? (committed ? c.ours : alpha(c.ours, 0.8)) : alpha(c.stone, 0.3), ring: live && committed });
      if (live && committed && u < 0.4) { const px = v.sx(x), py = v.sy(L(x)) - 6, r = 6 + (u - 0.33) * 300;
        ctx.beginPath(); ctx.arc(px, py, r, 0, 7); ctx.strokeStyle = alpha(c.ours, Math.max(0, 1 - (u - 0.33) * 14)); ctx.lineWidth = 1.5; ctx.stroke(); }
    });
    out.innerHTML = !committed ? `<b>16 chains</b> explore in parallel · ${(u * 100).toFixed(0)} % of the budget`
      : u < 0.75 ? `committed: <b>2 lineages</b> continue with fresh optimizer momentum · ${(u * 100).toFixed(0)} %`
      : `<b>leader + annealing copy</b> (next scene) · ${(u * 100).toFixed(0)} %`;
  }, { height: H });
  const i = $(root, '[name=budget]'); i.addEventListener('input', () => { u = +i.value; s.redraw(); });
  $(root, 'button').addEventListener('click', async () => { for (let k = 0; k <= 100; k++) { u = k / 100; i.value = u; await new Promise(r => setTimeout(r, 40)); } });
}

// ---------------------------------------------------------------- leader and annealing copy (zoom on the deepest valley)
const SPLIT_X = 5.40;
function splitPaths(n, decay) {
  const lead = [SPLIT_X], copy = [SPLIT_X];
  for (let k = 0; k < n; k++) {
    const side = k % 2 ? -1 : 1;
    lead.push(DEEP + side * (0.075 + 0.015 * Math.sin(k * 1.7)));
    copy.push(DEEP + side * (decay ? 0.14 * (1 - (k + 1) / n) ** 1.6 : 0.075 + 0.015 * Math.sin(k * 1.7 + 0.8)));
  }
  return { lead, copy };
}
export function split(root) {
  let decay = true, P = splitPaths(26, true), t0 = 0; const out = $(root, '.readout');
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { lo: 4.95, hi: 6.15, yr: [-1.4, 0.2], pad: [20, 16, 20, 16] }); ground(ctx, v, h); worseBetter(ctx, h);
    const k = Math.min(26, (t - t0) * 3), i = Math.floor(k), f = k - i;
    for (const [p, col, lift] of [[P.lead, c.ours, 0], [P.copy, c.signal, 0]]) {
      ctx.strokeStyle = alpha(col, 0.35); ctx.lineWidth = 1; ctx.setLineDash([2, 3]); ctx.beginPath();
      for (let j = 1; j <= Math.min(i, 25); j++) { const a = p[j - 1], b = p[j], ya = v.sy(L(a)) - 6, yb = v.sy(L(b)) - 6, hop = 18 + Math.abs(b - a) * 140;
        ctx.moveTo(v.sx(a), ya); ctx.quadraticCurveTo((v.sx(a) + v.sx(b)) / 2, Math.min(ya, yb) - hop, v.sx(b), yb); }
      ctx.stroke(); ctx.setLineDash([]);
      const a = p[Math.min(i, 26)], b = p[Math.min(i + 1, 26)], x = a + (b - a) * f, hop = i < 26 ? Math.sin(Math.PI * f) * (18 + Math.abs(b - a) * 140) : 0;
      ctx.save(); ctx.translate(0, -hop - lift); ball(ctx, v, x, { r: 7, color: col, ring: true }); ctx.restore();
    }
    ctx.font = '11px Inter'; ctx.fillStyle = c.ours; ctx.fillText('● leader: keeps its stride', 24, 20); ctx.fillStyle = c.signal;
    ctx.fillText(decay ? '● annealing copy: stride shrinks to zero' : '● copy without annealing', 24, 36);
    if (k >= 26) out.innerHTML = decay ? 'the copy settles at the bottom; the leader keeps hopping across it' : 'without annealing, the copy hops just like the leader';
    else out.textContent = `step ${i} of 26`;
  }, { height: H });
  $(root, '.replay').addEventListener('click', () => { t0 = s.now(); });
  $(root, '[name=anneal]').addEventListener('change', e => { decay = e.target.checked; P = splitPaths(26, decay); t0 = s.now(); });
}

// ---------------------------------------------------------------- recap: three moves
export function recap(root) {
  const [a, b, c3] = root.querySelectorAll('canvas'), R = rng(5);
  const drops = Array.from({ length: 22 }, () => 0.2 + 7.6 * R()), paths = drops.map(x => roll(x, 80, { lr: 0.006, mu: 0.6 }));
  const loop = 5, mini = (cv, fn) => stage(cv, (ctx, w, h, t) => { const v = view(w, h, { yr: [-1.4, 1.1], pad: [12, 6, 6, 6] }); ground(ctx, v, h); fn(ctx, v, (t % loop) / loop); }, { height: 120 });
  mini(a, (ctx, v, k) => paths.forEach(p => ball(ctx, v, at(p, k * 60), { r: 3 })));
  mini(b, (ctx, v, k) => paths.forEach(p => { const deep = L(p[80]) < DEEP_CUT; ball(ctx, v, p[80], { r: 3, color: deep ? T().signal : alpha(T().stone, Math.max(0.15, 1 - k * 2)) }); }));
  const { copy } = splitPaths(26, true);
  stage(c3, (ctx, w, h, t) => { const v = view(w, h, { lo: 5.0, hi: 6.1, yr: [-1.4, 0.2], pad: [12, 6, 6, 6] }); ground(ctx, v, h); ball(ctx, v, at(copy, (t % loop) / loop * 30), { r: 5, color: T().signal }); }, { height: 120 });
}
