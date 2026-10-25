"""Ruggedness dial, the world: the rg_land toy drawn with the arcade trailer's surface and balls (house look: contour
shading, OURS balls, SIGNAL only in the deepest ground). Infeasible ground (beat 'walls') is hatched and raised."""
import functools
import numpy as np
import skia
from core import argb, mix, clamp, lerp, INK, PAPER, STONE, HAIR, SIGNAL, OURS
from g3d import Camera, height_texture, img_of
import arcade_world as AW
import rg_land as L

ZS = 0.45
STEPS = 500

def P(**kw): return dict(L.DEF, **kw)
def key(p): return tuple(sorted((k, round(float(v), 4)) for k, v in p.items()))
def blend(a, b, k):
    """Parameter morph; sym and c2 blend too (sym is drawn as a cross-fade by the caller)."""
    return {n: lerp(a.get(n, L.DEF.get(n, 1.0)), b.get(n, L.DEF.get(n, 1.0)), k) for n in set(a) | set(b)}

@functools.lru_cache(64)
def zbest(k): return L.best(dict(k))

def cam(az=-12.0, el=38.0, dist=5.6, cx=960, cy=560, tx=0.0, ty=0.15):
    return Camera(az, el, dist, target=(tx, ty, -0.08), fov=30.0, cx=cx, cy=cy)

def tex(p, tw=1000):
    th = int(tw * L.EXT[1] / L.EXT[0])
    UU, VV = np.meshgrid(np.linspace(-L.EXT[0], L.EXT[0], tw), np.linspace(L.EXT[1], -L.EXT[1], th))
    Z = L.h(UU, VV, p); zb = Z[~L.infeasible(UU, VV, p)].min() if p['walls'] > 0 else Z.min()
    t = height_texture(Z - zb - 0.06 - 0.1 * min(1, 2 * p['osc']), -0.6, 2.4, 0.1, 0.5, line_w=1.3, tint_full=0.07, tint_max=0.7).astype(float)
    bad = L.infeasible(UU, VV, p)
    if bad.any():                                                    # over the cap: darker, finely hatched, fenced in ink
        hatch = (np.add.outer(np.arange(th), np.arange(tw)) % 11) < 2
        col = np.where(hatch[..., None], np.array(mix(STONE, PAPER, 0.25)), np.array(mix(HAIR, STONE, 0.45)))
        t[..., :3] = np.where(bad[..., None], col, t[..., :3])
        grow = bad.copy()
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10: grow |= np.roll(np.roll(bad, dy, 0), dx, 1)
        t[..., :3] = np.where((grow & ~bad)[..., None], np.array(PAPER), t[..., :3])
    t = np.concatenate([t, np.full((8, tw, 4), 255.0)], 0).astype(np.uint8)
    return img_of(t), tw, th

def surface(c, cm, p, alpha=1.0, nx=170, ny=108):
    k = ('rg',) + key(p)
    AW._TEX.clear(); AW._TEX[k] = tex(p)
    AW.wire(c, cm, nx=nx, ny=ny, alpha=alpha, hfun=lambda x, y: L.h(x, y, p), ext=L.EXT, zs=ZS, key=k)

@functools.lru_cache(32)
def paths(k, n, seed):
    """(STEPS+1, n, 2) descent paths of n cold starts on landscape k; plus the success mask."""
    p = dict(k); Q = L.descend(L.starts(n, seed), p, STEPS, keep=True)
    z = L.h(Q[-1, :, 0], Q[-1, :, 1], p)
    ok = (z <= zbest(k) + 0.02) & ~L.infeasible(Q[-1, :, 0], Q[-1, :, 1], p)
    return Q, ok

def visible(cm, X, p):
    """1 where the ray from X to the eye clears the surface (balls behind ridges are hidden)."""
    tau = np.linspace(0.02, 0.9, 30)
    Q = X[:, None, :] + (cm.eye[None, None, :] - X[:, None, :]) * tau[None, :, None]
    x, y, z = Q[..., 0], Q[..., 1], Q[..., 2]
    inside = (np.abs(x) <= L.EXT[0]) & (np.abs(y) <= L.EXT[1])
    hz = L.h(np.clip(x, -L.EXT[0], L.EXT[0]), np.clip(y, -L.EXT[1], L.EXT[1]), p) * ZS
    return np.where((inside & (hz > z + 0.01)).any(1), 0.0, 1.0)

def drop(c, cm, p, u, n=60, seed=1, a=1.0, r=8.0):
    """Balls fall in (first 12 % of u), then descend; u in [0, 1]. Returns the success share once settled."""
    Q, ok = paths(key(p), n, seed)
    fall = clamp(u / 0.12); s = (clamp((u - 0.12) / 0.88) ** 0.55) * STEPS
    i = min(int(s), STEPS - 1); f = s - i; xy = Q[i] * (1 - f) + Q[i + 1] * f
    lift = 0.022 + (1 - fall) ** 2 * 0.35
    z = L.h(xy[:, 0], xy[:, 1], p) * ZS + lift
    X = np.c_[xy, z]; sx, sy, _ = cm.project(X); vis = visible(cm, X, p) if fall >= 1 else np.ones(n)
    for j in np.argsort(-cm.project(X)[2]):
        AW.ball(c, sx[j], sy[j], OURS, a * (0.25 + 0.75 * vis[j]) * min(1, fall * 3), r)
    return float(ok.mean()) if u >= 0.98 else None, ok

def mark(c, cm, xy, p, rgb=SIGNAL, a=1.0, r=26):
    """A ring on the ground at xy (the best basin, a twin)."""
    z = L.h(xy[0], xy[1], p) * ZS + 0.01; sx, sy = cm.p2(xy[0], xy[1], float(z))
    pt = skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=3); pt.setStyle(skia.Paint.kStroke_Style)
    c.drawOval(skia.Rect.MakeXYWH(sx - r, sy - r * 0.55, 2 * r, 1.1 * r), pt)
    return sx, sy

@functools.lru_cache(16)
def argbest(k):
    p = dict(k); X, Y = np.meshgrid(np.linspace(-1.6, 1.6, 641), np.linspace(-1, 1, 401))
    Z = L.h(X, Y, p) + 9 * L.infeasible(X, Y, p); i = np.argmin(Z)
    q = L.descend(np.array([[X.ravel()[i], Y.ravel()[i]]]), p, 300)[0]
    return float(q[0]), float(q[1])
