"""Animated explainers for the deck export: one concept per GIF, laid over its figure on the slide's first step.

Each entry: slide id -> dict(sel, dur, js, native). `sel` picks the figure inside <section>; `dur` is seconds.
native=True replays the slide's own CSS/SMIL animations inside the figure (rain, gap); otherwise those are cancelled and
`js` drives the figure. `js` runs once with: svg (figure root), A(el, keyframes, delay, dur, easing) for Web Animations,
draw(el, delay, dur) for line drawing, S(fn) to register a per-frame scene fn(t_ms), ns(tag, attrs) to create SVG nodes,
ease(u) (smoothstep) and clamp(u). Frames are captured by seeking, so every frame is deterministic.
"""

LOCK = """
const pl = svg.querySelector('polyline.draw');
const P = pl.getAttribute('points').trim().split(/\\s+/).map(p => p.split(',').map(Number));
const rest = [...svg.querySelectorAll('polyline.draw ~ *')];
const cp = ns('clipPath', {id: 'lockclip'}), cr = ns('rect', {x: 0, y: 0, width: 0, height: 600});
cp.appendChild(cr); svg.appendChild(cp); pl.setAttribute('clip-path', 'url(#lockclip)');
const dot = ns('circle', {r: 14, fill: '#A51E37'}); svg.appendChild(dot);
const read = ns('text', {x: 480, y: 120, 'text-anchor': 'middle', 'font-size': 48, 'font-weight': 600,
  'font-family': 'Inter, Arial, sans-serif'}); svg.appendChild(read);
const yAt = x => { for (let i = 1; i < P.length; i++) if (P[i][0] >= x) {
  const [a, b] = [P[i - 1], P[i]]; return a[1] + (b[1] - a[1]) * (x - a[0]) / ((b[0] - a[0]) || 1); } return P[P.length - 1][1]; };
S(t => {
  const x = t < 3600 ? 90 + ease(t / 3600) * 780 : 870 - ease((t - 3800) / 1400) * 390;
  cr.setAttribute('width', t < 3600 ? x : 900);
  const y = yAt(x), v = 3 - (y - 30) / 110;
  dot.setAttribute('cx', x); dot.setAttribute('cy', y);
  read.textContent = 'loss ' + (v < 0 ? '−' : '+') + Math.abs(v).toFixed(2);
  read.setAttribute('fill', v < 0 ? '#A51E37' : '#111827');
  const f = clamp((t - 5400) / 500);
  rest.forEach(e => e.style.opacity = f); read.style.opacity = 1 - f; dot.style.opacity = 1 - f;
});"""

TASK = """
const [vp, op] = svg.querySelectorAll('polyline'), poly = svg.querySelector('polygon');
const parse = e => e.getAttribute('points').trim().split(/\\s+/).map(p => p.split(',').map(Number));
const V = parse(vp), O = parse(op), fmt = a => a.map(p => p[0].toFixed(1) + ',' + p[1].toFixed(1)).join(' ');
const lab = [...svg.querySelectorAll('text')].find(e => e.textContent.startsWith('ours'));
const idx = [...Array(50).keys()].map(i => Math.round(i * (V.length - 1) / 49));
const gap = i => -(O[i][1] - V[i][1]) / 188.45;  // decades between the curves: log10(ours / Voyager)
const sticks = idx.map(i => { const l = ns('line', {x1: V[i][0], x2: V[i][0], y1: V[i][1], y2: O[i][1], stroke: '#A51E37',
  'stroke-width': 3}); svg.insertBefore(l, vp); return l; });
const cap = ns('text', {x: 665.8, y: 505, 'text-anchor': 'middle', 'font-size': 28, fill: '#4B5563',
  'font-family': 'Inter, Arial, sans-serif'}); svg.appendChild(cap);
draw(vp, 0, 1000);
const fmtv = v => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(2);
S(t => {
  const s = ease((t - 1300) / 2200), cur = V.map((p, i) => [p[0], p[1] + s * (O[i][1] - p[1])]);
  op.setAttribute('points', fmt(cur)); op.style.opacity = t > 1300 ? '' : 0;
  poly.setAttribute('points', fmt(V.concat(cur.slice().reverse()))); poly.style.opacity = t > 1300 ? '' : 0;
  const k = Math.floor(clamp((t - 3900) / 2400) * 50);
  sticks.forEach((l, j) => l.style.opacity = j < k ? 0.9 : 0);
  if (k > 0) { const m = idx.slice(0, k).reduce((a, i) => a + gap(i), 0) / k;
    lab.textContent = 'mean of ' + k + ' gaps: ' + fmtv(m); cap.textContent = k < 50 ? 'one gap per frequency' : ''; }
  else { lab.textContent = 'ours'; cap.textContent = ''; }
  if (t > 6500) { lab.textContent = 'ours, loss ' + fmtv(idx.reduce((a, i) => a + gap(i), 0) / 50); }
  lab.style.opacity = t > 1300 ? 1 : 0;
});"""

DONORS = """
const R = [...svg.querySelectorAll('rect')], T = [...svg.querySelectorAll('text')];
const at = (x, y) => T.find(e => Math.abs(+e.getAttribute('x') - (x + 56)) < 3 && +e.getAttribute('y') > y && +e.getAttribute('y') < y + 112);
const moves = R.filter(r => r.getAttribute('fill') === '#A51E37').map(r => {
  const x = +r.getAttribute('x'), y = +r.getAttribute('y');
  const src = R.find(q => +q.getAttribute('x') === x - 1110 && +q.getAttribute('y') === y);
  const g = ns('g', {}); g.appendChild(src.cloneNode()); g.appendChild(at(x - 1110, y).cloneNode(true));
  g.firstChild.setAttribute('fill', '#A51E37'); g.lastChild.setAttribute('fill', '#FFFFFF'); svg.appendChild(g);
  return {r, src, txt: at(x, y), g}; });
A(svg.querySelector('g.draw'), [{opacity: 0}, {opacity: 1}], 200, 500);
S(t => moves.forEach((m, i) => {
  const t0 = 900 + i * 850, p = ease((t - t0) / 650), on = t >= t0 && t < t0 + 650, done = t >= t0 + 650;
  m.src.setAttribute('stroke', t >= t0 - 250 && t < t0 + 800 ? '#A51E37' : '#111827');
  m.src.setAttribute('stroke-width', t >= t0 - 250 && t < t0 + 800 ? 5 : 2);
  m.g.setAttribute('transform', 'translate(' + (1110 * p).toFixed(1) + ',0)'); m.g.style.opacity = on ? 0.9 : 0;
  m.r.setAttribute('fill', done ? '#A51E37' : '#F3F4F6'); m.txt.setAttribute('fill', done ? '#FFFFFF' : '#111827');
}));"""

ANIM = {
    "task": dict(sel="div.pop svg", dur=7.2, js=TASK),
    "lock": dict(sel="div.pop svg", dur=6.2, js=LOCK),
    "picture": dict(sel="svg", dur=4.4, js="""
      const c = [...svg.querySelectorAll('circle')], d = [0,250,500,750,1000,1600,1800,2000,2600];
      c.forEach((e, i) => A(e, [{transform:'translateY(-300px)', opacity:0},{transform:'none', opacity:1}], d[i], 700, 'cubic-bezier(.4,0,.6,1)'));
      [...svg.querySelectorAll('path')].slice(1).forEach(e => A(e, [{opacity:0},{opacity:1}], 3400, 400));"""),
    "donors": dict(sel="svg", dur=4.8, js=DONORS),
    "gap": dict(sel="div.chartbox svg", dur=2.2, native=True),
    "rain": dict(sel="svg", dur=4.2, native=True),
    "rescomp": dict(sel="svg", dur=2.8, js="""
      [...svg.querySelectorAll('path')].forEach(e => draw(e, 400, 1400));
      [...svg.querySelectorAll('circle[fill="#C4C8CF"]')].forEach(e => A(e, [{opacity:1},{opacity:.3}], 1600, 500));
      [...svg.querySelectorAll('circle[fill="#A51E37"]')].forEach(e => A(e, [{opacity:0, transform:'scale(.2)'},{opacity:1, transform:'none'}], 1800, 450));"""),
    "library": dict(sel="div.pop svg", dur=2.8, js="""
      [...svg.querySelectorAll('rect.grow')].forEach((e, i) => { e.style.transformBox = 'fill-box'; e.style.transformOrigin = '50% 100%';
        A(e, [{transform:'scaleY(0)'},{transform:'scaleY(1)'}], 100 + 450*i, 700, 'ease-out'); });
      const vals = [...svg.querySelectorAll('text')].filter(e => e.getAttribute('font-size') === '32');
      vals.forEach((e, i) => A(e, [{opacity:0},{opacity:1}], 750 + 450*i, 250));"""),
    "after": dict(sel="div.chartbox svg", dur=4.4, js="""
      const top = [...svg.children].filter(e => e.tagName === 'polyline');
      top.forEach((e, i) => e.getAttribute('stroke-dasharray') ? A(e, [{opacity:0},{opacity:e.getAttribute('opacity')}], 1400, 500) : draw(e, [100,100,400,800][i] ?? 800, 1200));
      [...svg.children].filter(e => e.tagName === 'circle').forEach(e => A(e, [{opacity:0},{opacity:e.getAttribute('opacity') ?? 1}], 1900, 300));
      const g = svg.querySelector(':scope > g');
      draw(g.querySelector('polyline'), 2300, 1500);
      [...g.querySelectorAll('circle')].forEach((e, i) => A(e, [{opacity:0},{opacity:1}], 2300 + 700*i + (i ? 100 : 0), 250));"""),
}

# Set up a figure for capture: finish every animation outside it, then either keep its own (native) or drive it by js.
JS_SETUP = """([sel, body, native]) => {
  const svg = document.querySelector('section ' + sel);
  document.getAnimations().forEach(a => { const tg = a.effect && a.effect.target;
    if (!tg || !svg.contains(tg)) { try { a.finish(); } catch (e) {} } else if (!native) a.cancel(); });
  document.querySelectorAll('svg').forEach(s => { try { s.pauseAnimations(); s.setCurrentTime(svg.contains(s) || s === svg ? 0 : 1e4); } catch (e) {} });
  const A = (el, kf, delay, dur, easing = 'ease-in-out') => el && el.animate(kf, {delay, duration: dur, easing, fill: 'both'});
  const draw = (el, delay, dur) => { if (!el) return; el.setAttribute('pathLength', '1'); el.style.strokeDasharray = '1';
    A(el, [{strokeDashoffset: 1}, {strokeDashoffset: 0}], delay, dur); };
  const ns = (tag, at) => { const e = document.createElementNS('http://www.w3.org/2000/svg', tag);
    Object.entries(at).forEach(([k, v]) => e.setAttribute(k, v)); return e; };
  const clamp = u => Math.min(1, Math.max(0, u)), ease = u => { u = clamp(u); return u * u * (3 - 2 * u); };
  window.__scene = null; const S = fn => { window.__scene = fn; };
  if (body) new Function('svg', 'A', 'draw', 'S', 'ns', 'ease', 'clamp', body)(svg, A, draw, S, ns, ease, clamp);
  window.__fig = svg;
  document.getAnimations().forEach(a => a.pause());
}"""
JS_SEEK = """(t) => {
  document.getAnimations().forEach(a => { const tg = a.effect && a.effect.target; if (tg && window.__fig.contains(tg)) a.currentTime = t; });
  [window.__fig, ...window.__fig.querySelectorAll('svg')].forEach(s => { try { s.setCurrentTime(t / 1000); } catch (e) {} });
  if (window.__scene) window.__scene(t);
}"""
# Static renders: every animation at its end state.
JS_FINISH = """() => {
  document.getAnimations().forEach(a => { try { a.finish(); } catch (e) {} });
  document.querySelectorAll('svg').forEach(s => { try { s.pauseAnimations(); s.setCurrentTime(1e4); } catch (e) {} });
}"""
