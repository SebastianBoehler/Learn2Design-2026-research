// Hero and Act III (the search): knobs, one score, the landscape, the trap. SCHEMATIC unless a caption says otherwise.
import { stage, view, ground, ball, worseBetter, L, roll, at, rng, gauss, T, alpha, X0, X1, TRAP, el, lin } from './core.js';

const $ = (root, s) => root.querySelector(s);
const H = w => Math.max(220, Math.min(320, w * 0.34));

// ---------------------------------------------------------------- hero: drop wide, keep the deep ones, go to the bottom
export function hero(canvas) {
  const R = rng(11), drops = Array.from({ length: 24 }, (_, i) => 0.25 + 7.5 * (i + R() * 0.8) / 24);
  const paths = drops.map(x => roll(x, 120, { lr: 0.006, mu: 0.6 })), CYCLE = 9;
  stage(canvas, (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.15], pad: [40, 24, 18, 24] }), k = (t % CYCLE) / CYCLE;
    ground(ctx, v, h);
    paths.forEach((p, i) => {
      const fall = Math.min(1, Math.max(0, (k - i * 0.006) / 0.12)), x = at(p, Math.max(0, (k - 0.12) / 0.6) * 120);
      const end = L(p[p.length - 1]), deep = end < -0.6, fade = k > 0.72 && !deep ? Math.max(0.12, 1 - (k - 0.72) * 6) : 1;
      if (fall < 1) { ctx.beginPath(); ctx.arc(v.sx(p[0]), 10 + (v.sy(L(p[0])) - 16) * fall * fall, 5, 0, 7); ctx.fillStyle = alpha(c.ours, 0.9); ctx.fill(); return; }
      ctx.globalAlpha = fade; ball(ctx, v, x, { r: 5, color: deep && k > 0.72 ? c.signal : c.ours }); ctx.globalAlpha = 1;
    });
  }, { height: 300 });
}

// ---------------------------------------------------------------- knobs: one design is one setting of ~190 dials
export function knobs(root) {
  const N = 190, R = rng(3); let val = Array.from({ length: N }, R), from = val.slice(), t0 = -9;
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), cols = Math.max(10, Math.floor(w / 30)), rows = Math.ceil(N / cols), cw = w / cols, ch = Math.min(30, (h - 8) / rows), r = Math.min(cw, ch) * 0.36;
    const k = Math.min(1, (t - t0) / 0.9);
    for (let i = 0; i < N; i++) {
      const cx = (i % cols + 0.5) * cw, cy = 4 + (Math.floor(i / cols) + 0.5) * ch, a = from[i] + (val[i] - from[i]) * (1 - (1 - k) ** 3);
      ctx.beginPath(); ctx.arc(cx, cy, r, 0, 7); ctx.strokeStyle = c.ours; ctx.lineWidth = 1; ctx.stroke();
      const th = -Math.PI * 1.25 + a * Math.PI * 1.5; ctx.beginPath(); ctx.moveTo(cx, cy); ctx.lineTo(cx + Math.cos(th) * r * 0.85, cy + Math.sin(th) * r * 0.85); ctx.strokeStyle = c.ink; ctx.stroke();
    }
  }, { height: w => Math.ceil(190 / Math.max(10, Math.floor(w / 30))) * 30 + 8 });
  let designs = 1;
  $(root, 'button').addEventListener('click', () => {
    from = val.slice(); val = val.map(() => R()); t0 = s.now(); designs++;
    $(root, '.readout').innerHTML = `design <b>#${designs}</b> · every dial moved · still one point in a 190-dimensional space`;
  });
}

// ---------------------------------------------------------------- one score: noise curve vs reference → one number
export function score(root) {
  const svg = $(root, 'svg'), W = 640, Hh = 260, m = { l: 40, r: 120, t: 14, b: 30 };
  svg.setAttribute('viewBox', `0 0 ${W} ${Hh}`);
  const FS = Array.from({ length: 81 }, (_, i) => 5 * 1000 ** (i / 80));
  const sx = lin(Math.log10(5), Math.log10(5000), m.l, W - m.r), sy = lin(-0.9, 1.6, Hh - m.b, m.t);
  const ref = f => Math.hypot(Math.sqrt(1 + (f / 400) ** 2), (40 / f) ** 2);
  const des = (f, k) => Math.hypot(Math.sqrt(k.bw / 400) * Math.sqrt(1 + (f / k.bw) ** 2) / Math.sqrt(k.p), Math.sqrt(k.p) * (40 / f) ** 2);
  const P = fn => FS.map((f, i) => (i ? 'L' : 'M') + sx(Math.log10(f)).toFixed(1) + ',' + sy(Math.log10(fn(f))).toFixed(1)).join('');
  for (const f of [10, 100, 1000]) el('text', { x: sx(Math.log10(f)), y: Hh - 10, 'text-anchor': 'middle', text: f >= 1000 ? '1 kHz' : f + ' Hz' }, svg);
  const area = el('path', { fill: 'var(--ours-soft)' }, svg);
  el('path', { d: P(ref), fill: 'none', stroke: 'var(--stone)', 'stroke-dasharray': '5 4' }, svg);
  const cur = el('path', { fill: 'none', stroke: 'var(--ink)', 'stroke-width': 2.2 }, svg);
  el('text', { x: m.l + 4, y: m.t + 8, text: 'noise (log), lower is quieter' }, svg);
  // the loss axis on the right: worse at top, better at bottom
  const ax = W - 50, ly = lin(-0.25, 0.25, Hh - m.b, m.t);
  el('line', { x1: ax, x2: ax, y1: m.t, y2: Hh - m.b, stroke: 'var(--hair)' }, svg);
  el('text', { x: ax + 8, y: m.t + 8, text: 'worse' }, svg); el('text', { x: ax + 8, y: Hh - m.b, text: 'better' }, svg);
  el('line', { x1: ax - 5, x2: ax + 5, y1: ly(0), y2: ly(0), stroke: 'var(--stone)' }, svg); el('text', { x: ax + 9, y: ly(0) + 4, text: '0' }, svg);
  const dot = el('circle', { cx: ax, r: 6, fill: 'var(--ours)' }, svg), dl = el('text', { x: ax - 10, 'text-anchor': 'end', class: 'lbl' }, svg);
  const k = { p: 1, bw: 400 };
  const draw = () => {
    cur.setAttribute('d', P(f => des(f, k)));
    area.setAttribute('d', P(f => des(f, k)) + FS.slice().reverse().map(f => 'L' + sx(Math.log10(f)).toFixed(1) + ',' + sy(Math.log10(ref(f))).toFixed(1)).join('') + 'Z');
    const loss = FS.reduce((s, f) => s + Math.log10(des(f, k) / ref(f)), 0) / FS.length, y = ly(Math.max(-0.25, Math.min(0.25, loss)));
    dot.setAttribute('cy', y); dl.setAttribute('y', y + 4); dl.textContent = 'loss ' + (loss >= 0 ? '+' : '−') + Math.abs(loss).toFixed(3);
    dot.setAttribute('fill', loss < 0 ? 'var(--signal)' : 'var(--ours)');
  };
  for (const [n, fn, fmt] of [['sp', v => (k.p = 10 ** v), v => (10 ** v).toFixed(2) + '×'], ['sb', v => (k.bw = 10 ** v), v => (10 ** v).toFixed(0) + ' Hz']]) {
    const i = $(root, `[name=${n}]`), o = $(root, `output[for=${n}]`); const go = () => { fn(+i.value); o.textContent = fmt(+i.value); draw(); }; i.addEventListener('input', go); go();
  }
}

// ---------------------------------------------------------------- landscape: one knob → a curve; two knobs → a map
const F2 = (x, y) => 0.45 * Math.sin(1.3 * x) * Math.cos(0.9 * y) + 0.3 * Math.sin(1.2 * y + 0.5) + 0.22 * Math.sin(0.9 * x + 1.4 * y)
  + 0.12 * Math.sin(2.3 * y - 0.7 * x) - 1.3 * Math.exp(-((x - 5.55) ** 2) / 0.04 - ((y - 2.6) ** 2) / 0.12);   // one narrow deep hole
export function landscape(root) {
  let x = 2.0, xy = [2.0, 4.0];
  const one = stage($(root, '.one'), (ctx, w, h) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.1] }); ground(ctx, v, h); worseBetter(ctx, h);
    ctx.strokeStyle = alpha(c.ours, 0.5); ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(v.sx(x), h - 6); ctx.lineTo(v.sx(x), v.sy(L(x))); ctx.stroke(); ctx.setLineDash([]);
    ball(ctx, v, x, { r: 7, color: L(x) < -0.6 ? c.signal : c.ours, ring: true });
  }, { height: H });
  const cv = $(root, '.two'); let img = null, imgW = 0;
  const two = stage(cv, (ctx, w, h) => {
    const c = T(), n = 90;
    if (!img || imgW !== w + c.panel) {                                  // cache the shaded map per width and theme
      const off = new OffscreenCanvas(n, n), o = off.getContext('2d'), d = o.createImageData(n, n);
      const rgb = hx => [1, 3, 5].map(i => parseInt(hx.slice(i, i + 2), 16)), lo = rgb(c.panel), dk = rgb(c.ours);
      for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) {
        const z = F2(X0 + (X1 - X0) * i / n, 8 * (1 - j / n)), q = Math.round(Math.min(1, Math.max(0, (0.9 - z) / 2.1)) * 10) / 10, p = 4 * (j * n + i);
        for (let ch = 0; ch < 3; ch++) d.data[p + ch] = lo[ch] + (dk[ch] - lo[ch]) * q; d.data[p + 3] = 255;
      }
      o.putImageData(d, 0, 0); img = off; imgW = w + c.panel;
    }
    ctx.imageSmoothingEnabled = true; ctx.drawImage(img, 0, 0, w, h);
    const px = (xy[0] - X0) / (X1 - X0) * w, py = (1 - xy[1] / 8) * h;
    ctx.beginPath(); ctx.arc(px, py, 7, 0, 7); ctx.fillStyle = F2(...xy) < -0.6 ? c.signal : c.ink; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 1.5; ctx.stroke();
    ctx.font = '10px "IBM Plex Mono"'; ctx.fillStyle = c.ink; ctx.fillText('darker = lower loss', 8, h - 8);
  }, { height: H });
  const out = $(root, '.readout');
  const where = z => z < -0.6 ? '<b class="deep">a deep valley</b>' : z < 0 ? '<b>low ground</b>' : '<b>high ground</b>';
  const upd = () => { out.innerHTML = `one knob: ${where(L(x))} · two knobs: ${where(F2(...xy))}`; one.redraw(); two.redraw(); };
  $(root, '[name=k1]').addEventListener('input', e => { x = +e.target.value; upd(); });
  $(root, '[name=k2a]').addEventListener('input', e => { xy[0] = +e.target.value; upd(); });
  $(root, '[name=k2b]').addEventListener('input', e => { xy[1] = +e.target.value; upd(); });
  const drag = (canvas, fn) => { const go = e => { if (e.buttons !== 1 && e.type !== 'pointerdown') return; const r = canvas.getBoundingClientRect(); fn((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); upd(); };
    canvas.addEventListener('pointerdown', go); canvas.addEventListener('pointermove', go); canvas.style.cursor = 'crosshair'; canvas.style.touchAction = 'none'; };
  drag($(root, '.one'), u => { x = Math.min(7.9, Math.max(0.1, X0 + u * (X1 - X0))); $(root, '[name=k1]').value = x; });
  drag(cv, (u, w) => { xy = [Math.min(7.9, Math.max(0.1, u * 8)), Math.min(7.9, Math.max(0.1, 8 * (1 - w)))]; $(root, '[name=k2a]').value = xy[0]; $(root, '[name=k2b]').value = xy[1]; });
  upd();
}

// ---------------------------------------------------------------- the trap: gradient descent finds the nearest valley
export function trap(root) {
  const R = rng(120), G = 2400; let drops = [], reruns = [], rut = 0, runs = 0;   // G: fall acceleration, px/s²
  const out = $(root, '.readout');
  const s = stage($(root, 'canvas'), (ctx, w, h, t) => {
    const c = T(), v = view(w, h, { yr: [-1.4, 1.1] }); ground(ctx, v, h); worseBetter(ctx, h);
    if (rut) { ctx.strokeStyle = alpha(c.ours, Math.min(0.85, 0.1 + rut / 140)); ctx.lineWidth = 2 + Math.min(5, rut / 25); ctx.beginPath();
      for (let x = TRAP - 0.28; x <= TRAP + 0.28; x += 0.01) ctx.lineTo(v.sx(x), v.sy(L(x)) + 1); ctx.stroke(); }
    for (const b of reruns) ball(ctx, v, at(b.path, (t - b.t0) * 40), { r: 4, color: alpha(c.ours, 0.35) });
    drops.forEach((b, i) => {
      const old = i < drops.length - 3, col = old ? alpha(c.ours, 0.45) : c.ours;
      const x0 = v.sx(b.path[0]), y0 = b.yf * h, land = v.sy(L(b.path[0])) - 6, fall = Math.max(0, land - y0), tf = Math.sqrt(2 * fall / G), dt = t - b.t0;
      ctx.beginPath(); ctx.arc(x0, y0, 3, 0, 7); ctx.strokeStyle = alpha(c.stone, 0.6); ctx.lineWidth = 1; ctx.stroke();   // where you clicked
      if (dt < tf) {                                                 // free fall from the click, then it lands on the curve
        ctx.setLineDash([2, 3]); ctx.beginPath(); ctx.moveTo(x0, y0); ctx.lineTo(x0, y0 + 0.5 * G * dt * dt); ctx.stroke(); ctx.setLineDash([]);
        ctx.beginPath(); ctx.arc(x0, y0 + 0.5 * G * dt * dt, 6, 0, 7); ctx.fillStyle = col; ctx.fill(); return;
      }
      const k = (dt - tf) * 40;                                      // then rolls downhill with momentum and stays where it settles
      ctx.strokeStyle = alpha(c.ours, old ? 0.15 : 0.35); ctx.lineWidth = 3; ctx.beginPath();
      for (let j = 0; j <= Math.min(k, b.path.length - 1); j++) ctx.lineTo(v.sx(b.path[j]), v.sy(L(b.path[j])) - 2);
      ctx.stroke();
      ball(ctx, v, at(b.path, k), { r: old ? 5 : 6, color: col, ring: !old });
    });
    if (runs) { ctx.font = '600 13px Inter'; ctx.fillStyle = c.ink; ctx.fillText(`Experiment ${runs}`, 30, 24); }
  }, { height: H });
  const cv = $(root, 'canvas'); cv.style.cursor = 'crosshair';
  cv.addEventListener('click', e => {
    const r = cv.getBoundingClientRect(), v = view(r.width, r.height), x = Math.min(7.9, Math.max(0.1, v.ix(e.clientX - r.left)));
    const path = roll(x, 160); drops.push({ path, yf: (e.clientY - r.top) / r.height, t0: s.now() }); if (drops.length > 24) drops.shift();
    const end = L(path[path.length - 1]), n = drops.length;
    out.textContent = 'rolling…';
    setTimeout(() => { if (drops.length !== n) return;
      out.innerHTML = end < -1.0 ? 'settled in <b class="deep">the deepest valley</b>. Lucky start.' : end < -0.6 ? 'settled in <b class="deep">a deep valley</b>, but not the deepest'
        : 'settled in <b>the nearest valley</b>, and it stays there'; }, 3200);
  });
  $(root, '.rerun').addEventListener('click', async e => {
    e.target.disabled = true; reruns = [];
    for (let i = 0; i < 120; i++) {                                   // re-runs from nearby starts, as in the film's scene 1
      let p; do { p = roll(TRAP + gauss(R) * 0.28, 90); } while (Math.abs(p[p.length - 1] - TRAP) > 0.05);
      reruns.push({ path: p, t0: s.now() - 3 }); if (reruns.length > 10) reruns.shift();
      runs = i + 1; rut = runs; await new Promise(r => setTimeout(r, 22));
    }
    out.innerHTML = '120 experiments, <b>the same shallow valley every time</b>. The <b class="deep">deep valley</b> was never visited.';
    e.target.disabled = false;
  });
}
