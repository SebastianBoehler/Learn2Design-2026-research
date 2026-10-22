// Shared model and drawing helpers. The landscape and ball motion are ports of the film's
// research_artifact/explainer_video/studio/ex_curve.py (report Fig. 1): SCHEMATIC, illustrative, not measured.
export const X0 = 0, X1 = 8, DEEP = 5.55, TRAP = 1.22;

export const L = x => 0.45 * Math.sin(1.3 * x) + 0.28 * Math.sin(3.1 * x + 1) + 0.12 * Math.sin(7.3 * x + 2)
  - 1.35 * Math.exp(-((x - 5.55) ** 2) / 0.018) - 0.15 * Math.exp(-((x - 3.1) ** 2) / 0.05);
export const dL = (x, e = 1e-4) => (L(x + e) - L(x - e)) / (2 * e);

/** Heavy-ball descent along the curve; lr decays linearly to lrEnd if given. Returns the x per step. */
export function roll(x0, steps, { lr = 0.012, mu = 0.86, lrEnd = null } = {}) {
  let x = x0, v = 0; const out = [x0];
  for (let k = 0; k < steps; k++) {
    const a = lrEnd == null ? lr : lr + (lrEnd - lr) * k / Math.max(steps - 1, 1);
    v = mu * v - a * dL(x); x = Math.min(Math.max(x + v, X0 + 0.02), X1 - 0.02); out.push(x);
  }
  return out;
}
export const at = (path, s) => {
  s = Math.min(Math.max(s, 0), path.length - 1); const i = Math.min(Math.floor(s), path.length - 2), k = s - i;
  return path[i] * (1 - k) + path[i + 1] * k;
};

/** Seeded PRNG (mulberry32) so every visitor sees the same scenes. */
export function rng(seed) {
  return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
}
export const gauss = r => Math.sqrt(-2 * Math.log(r() + 1e-12)) * Math.cos(2 * Math.PI * r());

// ---------------------------------------------------------------- theme
let tok = {};
export const T = () => tok;
export function readTokens() {
  const s = getComputedStyle(document.documentElement);
  for (const k of ['paper', 'panel', 'ink', 'stone', 'hair', 'grid', 'signal', 'ours', 'base', 'warn'])
    tok[k] = s.getPropertyValue('--' + k).trim();
}
export const alpha = (hex, a) => hex + Math.round(a * 255).toString(16).padStart(2, '0');

// ---------------------------------------------------------------- canvas
/** HiDPI canvas that keeps its CSS size; draw(ctx, w, h, t) runs every frame while visible. */
export function stage(canvas, draw, { height } = {}) {
  const ctx = canvas.getContext('2d'); let w = 0, h = 0, visible = false, t0 = performance.now(), raf = 0;
  const size = () => {
    const r = canvas.getBoundingClientRect(), d = devicePixelRatio || 1;
    w = r.width; h = height ? (typeof height === 'function' ? height(w) : height) : r.height;
    canvas.style.height = h + 'px'; canvas.width = w * d; canvas.height = h * d; ctx.setTransform(d, 0, 0, d, 0, 0);
  };
  const frame = now => { ctx.clearRect(0, 0, w, h); draw(ctx, w, h, (now - t0) / 1000); if (visible) raf = requestAnimationFrame(frame); };
  new ResizeObserver(size).observe(canvas); size();
  new IntersectionObserver(([e]) => {
    visible = e.isIntersecting; cancelAnimationFrame(raf); if (visible) raf = requestAnimationFrame(frame);
  }).observe(canvas);
  return { redraw: () => { if (!visible) { ctx.clearRect(0, 0, w, h); draw(ctx, w, h, (performance.now() - t0) / 1000); } },
    restart: () => { t0 = performance.now(); }, now: () => (performance.now() - t0) / 1000 };
}

/** Maps landscape coordinates to a canvas box. lo/hi pick an x window (zoom), yr the loss range. */
export function view(w, h, { lo = X0, hi = X1, yr = [-1.4, 1.1], pad = [28, 16, 26, 16] } = {}) {
  const [pt, pr, pb, pl] = pad;
  const sx = x => pl + (x - lo) / (hi - lo) * (w - pl - pr);
  const sy = y => pt + (yr[1] - y) / (yr[1] - yr[0]) * (h - pt - pb);
  const ix = px => lo + (px - pl) / (w - pl - pr) * (hi - lo);
  return { sx, sy, ix, lo, hi };
}

/** The landscape: filled ground, the curve, the deep valley tinted SIGNAL. */
export function ground(ctx, v, h, { deep = true } = {}) {
  const c = T(), N = 360; ctx.beginPath();
  for (let i = 0; i <= N; i++) { const x = v.lo + (v.hi - v.lo) * i / N; i ? ctx.lineTo(v.sx(x), v.sy(L(x))) : ctx.moveTo(v.sx(x), v.sy(L(x))); }
  ctx.save(); ctx.lineTo(v.sx(v.hi), h); ctx.lineTo(v.sx(v.lo), h); ctx.closePath();
  const g = ctx.createLinearGradient(0, 0, 0, h); g.addColorStop(0, alpha(c.hair, 0.55)); g.addColorStop(1, alpha(c.hair, 0.05));
  ctx.fillStyle = g; ctx.fill(); ctx.restore();
  if (deep) {                                   // the inside of the deep valley: above the curve, below the level
    ctx.save(); ctx.beginPath();
    for (let i = 0; i <= N; i++) { const x = v.lo + (v.hi - v.lo) * i / N; i ? ctx.lineTo(v.sx(x), v.sy(L(x))) : ctx.moveTo(v.sx(x), v.sy(L(x))); }
    ctx.lineTo(v.sx(v.hi), 0); ctx.lineTo(v.sx(v.lo), 0); ctx.closePath(); ctx.clip();
    const top = v.sy(-0.62); ctx.fillStyle = alpha(c.signal, 0.3); ctx.fillRect(0, top, v.sx(v.hi) + 50, h - top); ctx.restore();
  }
  ctx.beginPath();
  for (let i = 0; i <= N; i++) { const x = v.lo + (v.hi - v.lo) * i / N; i ? ctx.lineTo(v.sx(x), v.sy(L(x))) : ctx.moveTo(v.sx(x), v.sy(L(x))); }
  ctx.strokeStyle = c.ink; ctx.lineWidth = 1.6; ctx.stroke();
}

/** A ball resting on the curve at x (offset up by its radius along the normal). */
export function ball(ctx, v, x, { r = 5, color, ring = false } = {}) {
  const px = v.sx(x), py = v.sy(L(x)), s = (v.sy(L(x + 0.01)) - py) / (v.sx(x + 0.01) - px), n = Math.hypot(1, s);
  const cx = px + r * s / n, cy = py - r / n;
  ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.fillStyle = color || T().ours; ctx.fill();
  if (ring) { ctx.lineWidth = 1.5; ctx.strokeStyle = T().paper; ctx.stroke(); }
}

/** The worse/better arrow the film keeps on the left edge. */
export function worseBetter(ctx, h) {
  const c = T(); ctx.save(); ctx.strokeStyle = c.hair; ctx.fillStyle = c.stone; ctx.lineWidth = 1;
  ctx.beginPath(); ctx.moveTo(8, 18); ctx.lineTo(8, h - 18); ctx.stroke();
  ctx.font = '500 9px "IBM Plex Mono"'; ctx.translate(4, 0);
  ctx.fillText('worse', 0, 12); ctx.fillText('better', 0, h - 6); ctx.restore();
}

// ---------------------------------------------------------------- svg
const NS = 'http://www.w3.org/2000/svg';
export function el(tag, attrs = {}, parent) {
  const e = document.createElementNS(NS, tag);
  for (const [k, v] of Object.entries(attrs)) k === 'text' ? (e.textContent = v) : e.setAttribute(k, v);
  if (parent) parent.appendChild(e); return e;
}
export const lin = (d0, d1, r0, r1) => x => r0 + (x - d0) / (d1 - d0) * (r1 - r0);
export const ticks = (a, b, n) => { const s = (b - a) / n; return Array.from({ length: n + 1 }, (_, i) => +(a + i * s).toFixed(3)); };
export const fmt = (x, d = 3) => (x > 0 ? '+' : x < 0 ? '−' : '') + Math.abs(x).toFixed(d);
export const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
export const median = a => { const s = [...a].sort((p, q) => p - q), m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

/** Runs fn once when the element first scrolls into view (for entrance animations of plots). */
export function onView(elm, fn, threshold = 0.35) {
  const io = new IntersectionObserver(([e]) => { if (e.isIntersecting) { io.disconnect(); fn(); } }, { threshold });
  io.observe(elm);
}
export const ease = t => t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2;
export function tween(ms, step) {
  const t0 = performance.now();
  return new Promise(res => { const f = now => { const k = Math.min((now - t0) / ms, 1); step(ease(k)); k < 1 ? requestAnimationFrame(f) : res(); }; requestAnimationFrame(f); });
}
