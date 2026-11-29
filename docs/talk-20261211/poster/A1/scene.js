// Low-poly landscape for Figure 5 (A1 poster). window.renderPanel(cfg) -> {img, anchors}
// Derived from the recovered figs3d/src/scene.js; the swarm (start / stop / restart) is rebuilt here.
import * as THREE from 'three';

const FINE = 240, SY = 1.1, BASE = -0.45;
// wells: [cx, cz, depth, width]; A = wide deepest basin, N = narrow needle inside it (true minimum)
const WELLS = {
  A: [0.40, -0.26, 0.60, 0.26], N: [0.425, -0.258, 0.62, 0.05],
  B: [-0.52, 0.42, 0.50, 0.20], C: [-0.22, -0.62, 0.40, 0.17],
  D: [0.62, 0.58, 0.46, 0.16], E: [-0.72, -0.18, 0.33, 0.15], F: [0.05, 0.25, 0.30, 0.14],
};
function truth(x, z) {
  let y = 0.18 * Math.sin(2.6 * x + 0.5) * Math.cos(2.2 * z) + 0.05 * Math.sin(9 * x) * Math.sin(8 * z)
        + 0.025 * Math.sin(23 * x + 1) * Math.cos(21 * z);
  for (const [cx, cz, d, w] of Object.values(WELLS)) y -= d * Math.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (w * w));
  return y;
}
const nodeCache = {};
function nodes(n) {
  if (nodeCache[n]) return nodeCache[n];
  const g = new Float64Array((n + 1) * (n + 1));
  for (let i = 0; i <= n; i++) for (let j = 0; j <= n; j++) g[i * (n + 1) + j] = truth(-1 + 2 * j / n, -1 + 2 * i / n);
  return (nodeCache[n] = g);
}
function interp(x, z, n) {
  const g = nodes(n), m = n + 1, u = (x + 1) / 2 * n, v = (z + 1) / 2 * n;
  const j = Math.min(n - 1, Math.max(0, Math.floor(u))), i = Math.min(n - 1, Math.max(0, Math.floor(v)));
  const fu = u - j, fv = v - i, h00 = g[i * m + j], h10 = g[i * m + j + 1], h01 = g[(i + 1) * m + j], h11 = g[(i + 1) * m + j + 1];
  return fu >= fv ? h00 + fu * (h10 - h00) + fv * (h11 - h10) : h00 + fv * (h01 - h00) + fu * (h11 - h01);
}
// level-of-detail map: per fine cell an index into LEVELS
let LEVELS = [12], lvl = new Uint8Array(FINE * FINE);
function setLod(lod) {
  LEVELS = lod.levels; lvl.fill(0);
  const per = FINE / LEVELS[0];
  for (const p of lod.patches || [])
    for (let i = p.i0 * per; i < (p.i1 + 1) * per; i++) for (let j = p.j0 * per; j < (p.j1 + 1) * per; j++) lvl[i * FINE + j] = p.l;
}
const cellLvl = (i, j) => lvl[Math.min(FINE - 1, Math.max(0, i)) * FINE + Math.min(FINE - 1, Math.max(0, j))];
function display(x, z) {
  const j = Math.floor((x + 1) / 2 * FINE), i = Math.floor((z + 1) / 2 * FINE);
  return interp(x, z, LEVELS[cellLvl(i, j)]);
}
function nodeH(i, j) { // stitch: a node takes the coarsest level among its cells
  const l = Math.min(cellLvl(i, j), cellLvl(i - 1, j), cellLvl(i, j - 1), cellLvl(i - 1, j - 1));
  return interp(-1 + 2 * j / FINE, -1 + 2 * i / FINE, LEVELS[l]);
}
const C = (h) => new THREE.Color(h);
const grey = (t) => C('#8f8e8e').lerp(C('#e6e5e5'), Math.min(1, Math.max(0, t)));

function terrainMesh() {
  const H = new Float64Array((FINE + 1) * (FINE + 1));
  for (let i = 0; i <= FINE; i++) for (let j = 0; j <= FINE; j++) H[i * (FINE + 1) + j] = nodeH(i, j);
  const h = (i, j) => H[Math.min(FINE, Math.max(0, i)) * (FINE + 1) + Math.min(FINE, Math.max(0, j))];
  const P = [], N = [], Col = [], top = LEVELS.length - 1, X = j => -1 + 2 * j / FINE;
  const vn = (i, j) => { const d = 2 / FINE; return new THREE.Vector3(-(h(i, j + 1) - h(i, j - 1)) * SY / (2 * d), 1, -(h(i + 1, j) - h(i - 1, j)) * SY / (2 * d)).normalize(); };
  const push = (i, j, n) => { const y = h(i, j); P.push(X(j), y * SY, X(i)); N.push(n.x, n.y, n.z); const c = grey((y + 0.95) / 1.2); Col.push(c.r, c.g, c.b); };
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  const tri = (v, smooth) => {
    if (smooth) { for (const [i, j] of v) push(i, j, vn(i, j)); return; }
    a.set(X(v[0][1]), h(...v[0]) * SY, X(v[0][0])); b.set(X(v[1][1]), h(...v[1]) * SY, X(v[1][0])); c.set(X(v[2][1]), h(...v[2]) * SY, X(v[2][0]));
    const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(); if (n.y < 0) n.negate();
    for (const [i, j] of v) push(i, j, n);
  };
  for (let i = 0; i < FINE; i++) for (let j = 0; j < FINE; j++) {
    const sm = cellLvl(i, j) === top && LEVELS[top] >= 120;
    tri([[i, j], [i + 1, j + 1], [i, j + 1]], sm); tri([[i, j], [i + 1, j], [i + 1, j + 1]], sm);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3));
  g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(Col, 3));
  const S = [], wall = (pts) => { for (let k = 0; k < pts.length - 1; k++) { const [x0, y0, z0] = pts[k], [x1, y1, z1] = pts[k + 1];
    S.push(x0, y0, z0, x0, BASE, z0, x1, BASE, z1, x0, y0, z0, x1, BASE, z1, x1, y1, z1); } };
  const e1 = [], e2 = [], e3 = [], e4 = [];
  for (let k = 0; k <= FINE; k++) { e1.push([X(k), h(0, k) * SY, -1]); e2.push([X(k), h(FINE, k) * SY, 1]); e3.push([-1, h(k, 0) * SY, X(k)]); e4.push([1, h(k, FINE) * SY, X(k)]); }
  wall(e1); wall(e2); wall(e3); wall(e4);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(S, 3)); sg.computeVertexNormals();
  return { g, sg };
}
function terrainMaterial(L) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.92, metalness: 0, side: THREE.DoubleSide });
  const tex = new THREE.DataTexture(lvl, FINE, FINE, THREE.RedFormat, THREE.UnsignedByteType);
  tex.magFilter = tex.minFilter = THREE.NearestFilter; tex.needsUpdate = true;
  const lv = LEVELS.concat([1, 1, 1]).slice(0, 4), al = (L.alpha || [0.42, 0, 0, 0]).concat([0, 0, 0]).slice(0, 4);
  m.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, { lvTex: { value: tex }, uN: { value: new THREE.Vector4(...lv) }, uA: { value: new THREE.Vector4(...al) },
      uW: { value: L.width ?? 1.6 }, uLC: { value: C('#5e5d5d') }, uBC: { value: C('#A51E37') }, uB: { value: L.borderWidth ?? 0 }, uBL: { value: L.borderLevel ?? 99 } });
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvW = (modelMatrix*vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', `#include <common>
varying vec3 vW; uniform sampler2D lvTex; uniform vec4 uN; uniform vec4 uA; uniform float uW; uniform vec3 uLC; uniform vec3 uBC; uniform float uB; uniform float uBL;
float lvAt(vec2 p){ return floor(texture2D(lvTex, clamp(p,0.0005,0.9995)).r*255.0+0.5); }
float pick(vec4 v, float k){ return k<0.5? v.x : (k<1.5? v.y : (k<2.5? v.z : v.w)); }`)
      .replace('#include <color_fragment>', `#include <color_fragment>
{ vec2 p = (vW.xz+1.0)*0.5; float k = lvAt(p); float n = pick(uN,k);
  vec2 g = p*n; vec2 fw = max(fwidth(g), vec2(1e-5)); vec2 f = abs(fract(g-0.5)-0.5)/fw;
  float dg = abs(fract(g.x-g.y-0.5)-0.5)/max(fw.x+fw.y,1e-5);
  float a = (1.0-smoothstep(uW-0.6, uW+0.6, min(min(f.x,f.y), dg*1.6)))*pick(uA,k);
  diffuseColor.rgb = mix(diffuseColor.rgb, uLC, a);
  if (uB > 0.0 && k >= uBL) { vec2 e = fwidth(p)*uB; float kk = min(min(lvAt(p+vec2(e.x,0.0)),lvAt(p-vec2(e.x,0.0))),min(lvAt(p+vec2(0.0,e.y)),lvAt(p-vec2(0.0,e.y))));
    if (kk < uBL) diffuseColor.rgb = uBC; } }`);
  };
  return m;
}
// heavy-ball descent on the displayed surface; returns the path
function descend(x, z, steps, path = []) {
  let vx = 0, vz = 0; const e = 0.004;
  for (let k = 0; k < steps; k++) {
    const gx = (display(x + e, z) - display(x - e, z)) / (2 * e), gz = (display(x, z + e) - display(x, z - e)) / (2 * e);
    vx = 0.85 * vx - 0.0012 * gx; vz = 0.85 * vz - 0.0012 * gz; x = Math.max(-0.97, Math.min(0.97, x + vx)); z = Math.max(-0.97, Math.min(0.97, z + vz));
    path.push([x, z]);
  }
  return path;
}
// phase 1: starts; 2: highest half stopped, worst restart next to the best; 3: best gets the full grid
function swarm(cfg, scene, proj, anchors) {
  const S = cfg.swarm, balls = S.starts.map(([x, z]) => ({ path: [[x, z]], st: 'run' }));
  const run = (b, n) => { const [x, z] = b.path[b.path.length - 1]; descend(x, z, n, b.path); };
  balls.forEach(b => run(b, S.steps1));
  const at = b => b.path[b.path.length - 1], hgt = b => display(...at(b));
  anchors.balls = []; anchors.restarts = [];
  if (S.phase >= 2) {
    const order = balls.slice().sort((a, b) => hgt(a) - hgt(b));
    const near = S.bestNear ? order.filter(b => Math.hypot(at(b)[0] - S.bestNear[0], at(b)[1] - S.bestNear[1]) < 0.3) : [];
    const best = near[0] || order[0];
    order.filter(b => b !== best).slice(Math.round(order.length * (1 - S.stopFrac))).forEach(b => b.st = 'stop');
    const worst = order.filter(b => b.st === 'stop').slice(-S.restart), r = rng(5);
    for (const w of worst) {
      const [bx, bz] = at(best), nb = { path: [[bx + (r() - 0.5) * 0.16, bz + (r() - 0.5) * 0.16]], st: 'run' };
      anchors.restarts.push({ from: at(w), to: nb.path[0] }); balls.push(nb);
    }
    balls.filter(b => b.st === 'run').forEach(b => run(b, S.steps2));
  }
  if (S.phase >= 3) {
    const live = balls.filter(b => b.st === 'run').sort((a, b) => hgt(a) - hgt(b));
    if (S.bestNear) live.sort((a, b) => Math.hypot(at(a)[0] - S.bestNear[0], at(a)[1] - S.bestNear[1]) - Math.hypot(at(b)[0] - S.bestNear[0], at(b)[1] - S.bestNear[1]));
    live[0].st = 'best'; run(live[0], S.steps3);
  }
  const ballMat = C(S.color || '#3a3a3a');
  for (const b of balls) {
    const p = at(b), y = display(...p) * SY, R = b.st === 'best' ? S.r * 1.7 : S.r;
    const pts = b.path.slice(-S.follow).map(([x, z]) => new THREE.Vector3(x, display(x, z) * SY + 0.01, z));
    if (pts.length > 3) scene.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 120, S.tube, 6),
      new THREE.MeshStandardMaterial({ color: C(b.st === 'best' ? '#A51E37' : '#6f6e6e'), roughness: 0.6 })));
    if (b.st !== 'stop') {
      const m = new THREE.Mesh(new THREE.SphereGeometry(R, 32, 20), new THREE.MeshStandardMaterial({ color: b.st === 'best' ? C('#A51E37') : ballMat, roughness: 0.35 }));
      const lift = b.st === 'best' ? (S.pin || 0) : 0;   // best: red pin standing out of the full-grid patch
      if (lift) { const st = new THREE.Mesh(new THREE.CylinderGeometry(0.006, 0.006, lift, 8), new THREE.MeshStandardMaterial({ color: C('#A51E37') }));
        st.position.set(p[0], y + lift / 2, p[1]); scene.add(st); }
      if (b.st === 'best') { m.material.depthTest = false; m.renderOrder = 10; }   // best: stays visible inside its basin
      m.position.set(p[0], y + lift + R * 0.8, p[1]); m.castShadow = true; scene.add(m);
    }
    anchors.balls.push({ st: b.st, p: proj(p[0], y + 0.01, p[1]) });
  }
  anchors.restarts = anchors.restarts.map(({ from, to }) => ({ from: proj(from[0], display(...from) * SY, from[1]), to: proj(to[0], display(...to) * SY, to[1]) }));
}
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
// scale/shift the projection so the terrain box fills the frame with the given margins
function fit(cam, f) {
  const box = []; for (const x of [-1, 1]) for (const z of [-1, 1]) for (const y of [BASE, 0.15]) box.push(new THREE.Vector3(x, y, z).project(cam));
  const x0 = Math.min(...box.map(v => v.x)), x1 = Math.max(...box.map(v => v.x)), y0 = Math.min(...box.map(v => v.y)), y1 = Math.max(...box.map(v => v.y));
  const s = Math.min((2 - 4 * f.mx) / (x1 - x0), (2 - 2 * f.my - 2 * f.top) / (y1 - y0));
  const tx = -s * (x0 + x1) / 2, ty = (1 - 2 * f.top) - s * y1;
  const M = new THREE.Matrix4().set(s, 0, 0, tx, 0, s, 0, ty, 0, 0, 1, 0, 0, 0, 0, 1);
  cam.projectionMatrix.premultiply(M); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert();
}
const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, preserveDrawingBuffer: true });
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap; renderer.outputColorSpace = THREE.SRGBColorSpace;
document.body.appendChild(renderer.domElement);

window.renderPanel = (cfg) => {
  setLod(cfg.lod);
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(24, cfg.w / cfg.h, 0.1, 60);
  cam.position.set(...cfg.cam); cam.lookAt(new THREE.Vector3(...cfg.target)); cam.updateMatrixWorld(); cam.updateProjectionMatrix();
  if (cfg.fit) fit(cam, cfg.fit);
  scene.add(new THREE.HemisphereLight(0xffffff, 0x8a8a8a, 1.5));
  const sun = new THREE.DirectionalLight(0xffffff, 1.7); sun.position.set(-2.5, 4.5, 1.2);
  sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); sun.shadow.radius = 6; sun.shadow.bias = -0.0008; sun.shadow.normalBias = 0.01;
  Object.assign(sun.shadow.camera, { left: -2, right: 2, top: 2, bottom: -2, near: 0.1, far: 12 }); scene.add(sun);
  const { g, sg } = terrainMesh();
  const terr = new THREE.Mesh(g, terrainMaterial(cfg.lines)); terr.castShadow = terr.receiveShadow = true; scene.add(terr);
  scene.add(new THREE.Mesh(sg, new THREE.MeshStandardMaterial({ color: C('#e4e3e3'), roughness: 1, side: THREE.DoubleSide })));
  const anchors = {}, proj = (x, y, z) => { const v = new THREE.Vector3(x, y, z).project(cam); return [(v.x + 1) / 2 * cfg.w, (1 - v.y) / 2 * cfg.h]; };
  if (cfg.swarm) swarm(cfg, scene, proj, anchors);
  renderer.setPixelRatio(cfg.ss || 2); renderer.setSize(cfg.w, cfg.h, false); renderer.setClearColor(0xffffff, 0);
  renderer.render(scene, cam);
  const img = renderer.domElement.toDataURL('image/png');
  scene.traverse(o => { if (o.geometry) o.geometry.dispose(); });
  return { img, anchors };
};
window.ready = true;
