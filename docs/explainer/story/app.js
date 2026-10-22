// Wires the page: theme, clips, act navigation and every interactive scene (data-viz="name").
import { readTokens } from './core.js';
import * as physics from './physics.js';
import * as search from './search.js';
import * as method from './method.js';
import * as evidence from './evidence.js';

const SCENES = { ...physics, ...search, ...method };
const PLOTS = evidence;                                         // these need story.json

// ---------------------------------------------------------------- theme
const root = document.documentElement, btn = document.querySelector('.theme');
const setTheme = th => { th ? root.dataset.theme = th : delete root.dataset.theme; readTokens();
  btn.textContent = (th || (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')) === 'dark' ? '☀ light' : '☾ dark';
  try { th ? localStorage.setItem('l2d-theme', th) : localStorage.removeItem('l2d-theme'); } catch {} };
let saved = null; try { saved = localStorage.getItem('l2d-theme'); } catch {}
setTheme(saved);
btn.addEventListener('click', () => setTheme(getComputedStyle(root).getPropertyValue('--paper').trim().toLowerCase() === '#0e0e0c' ? 'light' : 'dark'));
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', () => setTheme(root.dataset.theme));

// ---------------------------------------------------------------- clips: play muted while on screen, captions are burned in
for (const fig of document.querySelectorAll('.clip')) {
  const name = fig.dataset.clip, v = document.createElement('video');
  Object.assign(v, { muted: true, loop: true, playsInline: true, preload: 'none', poster: `media/${name}.jpg` });
  fig.prepend(v);                                               // the source is attached only when the clip comes near
  new IntersectionObserver(([e], io) => { if (e.isIntersecting) { v.src = `media/${name}.mp4`; io.disconnect(); } }, { rootMargin: '600px 0px' }).observe(fig);
  const b = document.createElement('button'); b.className = 'snd'; b.textContent = '♪ sound on'; fig.append(b);
  b.addEventListener('click', () => { const on = v.muted; document.querySelectorAll('.clip video').forEach(o => { o.muted = true; });
    document.querySelectorAll('.clip .snd').forEach(o => { o.textContent = '♪ sound on'; });
    if (on) { v.muted = false; v.currentTime = 0; v.play(); b.textContent = '♪ mute'; } });
  new IntersectionObserver(([e]) => { if (!v.src) return; e.isIntersecting ? v.play().catch(() => {}) : v.pause(); }, { threshold: 0.55 }).observe(fig);
}

// ---------------------------------------------------------------- act nav and reading progress
const links = [...document.querySelectorAll('.acts a')], acts = links.map(a => document.querySelector(a.getAttribute('href')));
const bar = document.querySelector('.progress');
addEventListener('scroll', () => {
  const y = scrollY + innerHeight * 0.35; let on = -1; acts.forEach((s, i) => { if (s && s.offsetTop <= y) on = i; });
  links.forEach((a, i) => a.classList.toggle('on', i === on));
  bar.style.width = (scrollY / (document.body.scrollHeight - innerHeight) * 100) + '%';
}, { passive: true });

// ---------------------------------------------------------------- scenes
for (const n of document.querySelectorAll('[data-viz]')) {
  const fn = SCENES[n.dataset.viz]; if (fn) try { fn(n); } catch (e) { console.error(n.dataset.viz, e); }
}
search.hero(document.querySelector('#hero-canvas'));
fetch('story.json').then(r => r.json()).then(D => {
  for (const n of document.querySelectorAll('[data-plot]')) { const fn = PLOTS[n.dataset.plot]; if (fn) try { fn(n, D); } catch (e) { console.error(n.dataset.plot, e); } }
});
