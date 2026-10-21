"""Ball-game trailer, part 1: the world. A SCHEMATIC loss landscape (illustrative, not measured) drawn in the studio's
house look (shaded surface, contour lines, SIGNAL tint where it is deep), plus deterministic heavy-ball descents on it."""
import math, functools, os
import numpy as np
import skia
from core import argb, mix, path_of, clamp, lerp, INK, PAPER, STONE, HAIR, SIGNAL, OURS
from g3d import Camera, Batch, grid_mesh, shade_normals, height_texture, img_of

W, H = 1920, 1080
# roles: BG paper, CYAN = our balls (OURS), ORANGE = deep / the winner (SIGNAL), TEXT = ink, WHITE = ball highlight
BG, CYAN, ORANGE, PINK, DIM, TEXT, WHITE = INK, OURS, SIGNAL, OURS, HAIR, PAPER, (255, 255, 255)

# ---------------------------------------------------------------- the landscape (schematic)
# x in [-1.6, 1.6], y in [-1, 1]; height in loss-like units (lower is better). Wells: (cx, cy, sx, sy, depth).
START = (-1.05, -0.55)                     # cold open: the incumbent's shallow valley is right here
WELLS = [(-1.05, -0.55, 0.26, 0.24, 0.42),  # incumbent valley (shallow)
         (0.70, 0.25, 0.30, 0.26, 0.95),   # B: broad and deep
         (0.15, -0.45, 0.16, 0.15, 1.25),  # D: narrow, deepest
         (-0.35, 0.45, 0.22, 0.22, 0.55), (1.25, -0.55, 0.22, 0.2, 0.5), (-1.25, 0.55, 0.2, 0.22, 0.48),
         (-0.55, -0.15, 0.18, 0.18, 0.40), (1.30, 0.65, 0.2, 0.18, 0.45), (0.35, 0.72, 0.18, 0.16, 0.40),
         (-0.85, 0.1, 0.16, 0.16, 0.35), (0.95, -0.15, 0.15, 0.15, 0.5)]
B, D = (0.70, 0.25), (0.15, -0.45)

def h(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    z = (0.22 * np.sin(2.3 * x + 0.5) * np.cos(2.0 * y - 0.3) + 0.10 * np.sin(4.7 * x - 3.1 * y + 1.0)
         + 0.05 * np.sin(9.0 * x + 7.0 * y) + 0.35 * (np.abs(x) / 1.6) ** 6 + 0.35 * np.abs(y) ** 6)
    for cx, cy, sx, sy, d in WELLS:
        z = z - d * np.exp(-((x - cx) / sx) ** 2 - ((y - cy) / sy) ** 2)
    r = np.hypot(x - D[0], y - D[1])        # small ridges on the deep valley's floor (the leader hops these)
    z = z + - 0.10 * np.cos(r * 70) * np.exp(-(r / 0.15) ** 2) + 0.30 * np.exp(-((r - 0.28) / 0.07) ** 2)   # + a rim: hard to find
    return z

def grad(x, y, e=1e-3):
    return ((h(x + e, y) - h(x - e, y)) / (2 * e), (h(x, y + e) - h(x, y - e)) / (2 * e))

ZS = 0.30                                   # world z per loss unit
def wz(x, y): return h(x, y) * ZS

# ---------------------------------------------------------------- camera
def cam(az, el, dist, tx=0.0, ty=0.0, tz=-0.05, fov=30.0):
    return Camera(az, el, dist, target=(tx, ty, tz), fov=fov)

def cam_lerp(a, b, k):
    return cam(*[lerp(p, q, k) for p, q in zip(a, b)])

# ---------------------------------------------------------------- descents (deterministic)
def roll(p0, steps, lr=0.0045, mu=0.72, noise=0.0, seed=0, lr_end=None):
    """Heavy-ball descent; lr decays linearly to lr_end when given (the annealing copy)."""
    rng = np.random.default_rng(seed)
    p = np.array(p0, float); v = np.zeros(2); out = [p.copy()]
    for k in range(steps):
        a = lr if lr_end is None else lerp(lr, lr_end, k / max(steps - 1, 1))
        g = np.array(grad(p[0], p[1]))
        v = mu * v - a * g / (np.linalg.norm(g) + 0.6) + noise * a * rng.normal(size=2)
        p = np.clip(p + v, [-1.55, -0.97], [1.55, 0.97]); out.append(p.copy())
    return np.array(out)

N_START = 219                               # report Fig. 1: 219 -> 96 -> 32 -> 16
ROUNDS = (96, 32, 16)
STEPS = 140

@functools.lru_cache(None)
def field():
    """219 starts: library transplants land everywhere (a few close to good basins, as library priors would), then roll."""
    rng = np.random.default_rng(2026)
    P = np.c_[rng.uniform(-1.5, 1.5, N_START), rng.uniform(-0.92, 0.92, N_START)]
    P[:2] = np.array(D) + rng.normal(0, 0.08, (2, 2)); P[3:9] = np.array(B) + rng.normal(0, 0.2, (6, 2))
    fn = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.cache', 'arcade-field-v7.npy')
    if os.path.exists(fn): paths = np.load(fn)
    else:
        paths = np.stack([roll(p, STEPS, seed=i) for i, p in enumerate(P)])      # (219, STEPS+1, 2)
        os.makedirs(os.path.dirname(fn), exist_ok=True); np.save(fn, paths)
    hz = h(paths[..., 0], paths[..., 1])
    alive = np.ones(N_START, bool); cut_step = np.full(N_START, 10 ** 6)
    for r, (keep, at) in enumerate(zip(ROUNDS, (35, 70, 105))):
        idx = np.where(alive)[0]; order = idx[np.argsort(hz[idx, at])]
        out = order[keep:]; alive[out] = False; cut_step[out] = r
    final = np.where(alive)[0]
    fin = sorted(final, key=lambda i: hz[i, -1])
    lead = [fin[0]]
    for i in fin[1:]:                       # the two survivors: deepest balls in two distinct basins
        if np.hypot(*(paths[i, -1] - paths[lead[0], -1])) > 0.3: lead.append(i); break
    return P, paths, cut_step, final, lead

# ---------------------------------------------------------------- drawing
def visible(c_, P):
    """1 where the ray from P to the eye clears the heightfield, else 0 (balls behind ridges are hidden)."""
    P = np.asarray(P, float)
    tau = np.linspace(0.02, 0.9, 36)
    Q = P[:, None, :] + (c_.eye[None, None, :] - P[:, None, :]) * tau[None, :, None]
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    inside = (np.abs(x) <= 1.6) & (np.abs(y) <= 1.0)
    return np.where((inside & (wz(np.clip(x, -1.6, 1.6), np.clip(y, -1, 1)) > z + 0.01)).any(1), 0.0, 1.0)

_TEX = {}
def texture(key, hfun, ext, off, tw=1400):
    """Contour-shaded texture of hfun over [-ext, ext] (+off); SIGNAL tint only on the deepest ground."""
    if key not in _TEX:
        th = int(tw * ext[1] / ext[0])
        UU, VV = np.meshgrid(np.linspace(-ext[0], ext[0], tw), np.linspace(ext[1], -ext[1], th))
        tex = height_texture(hfun(UU, VV) + 0.72, -0.6, 1.3, 0.1, 0.5, line_w=1.4, tint_full=0.45, tint_max=0.7)
        tex = np.concatenate([tex, np.full((8, tw, 4), 255, np.uint8)], 0)          # white strip for the skirts
        _TEX[key] = (img_of(tex), tw, th)
    return _TEX[key]

def wire(c, c_, nx=104, ny=66, lit=None, alpha=1.0, hfun=None, ext=(1.6, 1.0), off=(0.0, 0.0), zs=ZS, rise=1.0, key='main'):
    """Shaded, contour-textured surface with skirts (painter-sorted triangles). lit(x, y) -> 0..1 greys areas out."""
    hfun = hfun or h
    img, tw, th = texture(key, hfun, ext, off)
    X = np.linspace(-ext[0], ext[0], nx); Y = np.linspace(-ext[1], ext[1], ny)
    XX, YY = np.meshgrid(X, Y); Z = (hfun(XX, YY) * rise + 0.25 * (1 - rise)) * zs
    V, T, N = grid_mesh(X + off[0], Y + off[1], Z)
    UV = np.c_[(V[:, 0] - off[0] + ext[0]) / (2 * ext[0]) * (tw - 1), (ext[1] - (V[:, 1] - off[1])) / (2 * ext[1]) * (th - 1)]
    sh = shade_normals(N)
    L = lit(XX.ravel(), YY.ravel()) if lit else np.ones(len(V))
    g = sh * (0.70 + 0.30 * L)
    b = Batch(); b.add(V, T, UV, np.c_[g, g, g * (0.97 + 0.03 * L), np.full_like(g, alpha)])
    zf = Z.min() - 0.12; white = (tw / 2, th + 4)
    for ix, iy in ((slice(None), 0), (0, slice(None)), (-1, slice(None)), (slice(None), -1)):
        xs, ys, zt = XX[iy, ix] + off[0], YY[iy, ix] + off[1], Z[iy, ix]; n = len(xs)
        Vs = np.r_[np.c_[xs, ys, zt], np.c_[xs, ys, np.full(n, zf)]]; i = np.arange(n - 1)
        Ts = np.r_[np.c_[i, i + 1, i + 1 + n], np.c_[i, i + 1 + n, i + n]]
        b.add(Vs, Ts, np.tile(white, (2 * n, 1)), np.tile([0.84, 0.82, 0.78, alpha], (2 * n, 1)))
    b.draw(c, c_, img, 0, 0, 1)

def bloom(surf, strength=1.0):
    """No glow in the house look (kept as a hook)."""
    return

def ball(c, x, y, rgb, a=1.0, r=7.0, core=True):
    if a <= 0.01: return
    c.drawCircle(x + r * 0.25, y + r * 0.35, r * 1.05, skia.Paint(AntiAlias=True, Color=argb(PAPER, 0.18 * a)))   # contact shadow
    c.drawCircle(x, y, r, skia.Paint(AntiAlias=True, Color=argb(rgb, a)))
    if core: c.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.32, skia.Paint(AntiAlias=True, Color=argb(WHITE, 0.75 * a)))

def trail(c, pts, rgb, a=1.0, w=3.0):
    """Light trail: segments fade from tail (transparent, thin) to head."""
    n = len(pts)
    if n < 2 or a <= 0.01: return
    p = skia.Paint(AntiAlias=True); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeCap(skia.Paint.kRound_Cap)
    for k in range(1, n):
        f = k / (n - 1)
        p.setStrokeWidth(w * (0.3 + 0.7 * f)); p.setColor(argb(rgb, 0.8 * a * f ** 1.2))
        c.drawLine(pts[k - 1][0], pts[k - 1][1], pts[k][0], pts[k][1], p)

def screen(c_, xy, lift=0.022, zs=ZS, hfun=None):
    xy = np.atleast_2d(np.asarray(xy, float))
    z = (hfun or h)(xy[:, 0], xy[:, 1]) * zs + lift
    sx, sy, _ = c_.project(np.c_[xy, z])
    return np.c_[sx, sy], np.c_[xy, z]

def at(path, s):
    """Position along a sampled path at fractional step s (linear interpolation)."""
    s = clamp(s, 0, len(path) - 1); i = min(int(s), len(path) - 2); k = s - i
    return path[i] * (1 - k) + path[i + 1] * k

def sub(path, s, tail):
    """Points from step s - tail to s (the visible trail)."""
    s0 = max(0.0, s - tail); ks = np.linspace(s0, s, max(2, int((s - s0) * 2) + 2))
    return np.array([at(path, k) for k in ks])

def surface():
    s = skia.Surface(W, H)
    with s as c: c.clear(argb(BG))
    return s
