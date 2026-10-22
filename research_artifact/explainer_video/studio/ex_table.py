"""Approach explainer, direction B: the tabletop model. The same 1-D landscape extruded into a clay slab seen from a
low camera, with glossy marbles and soft shadows; the front face keeps the ink profile so it still reads as a diagram.
Renders an ex_scenes.State."""
import math, functools
import numpy as np
import skia
from core import argb, mix, path_of, lerp, clamp, INK, PAPER, STONE, HAIR, SIGNAL, OURS
from g3d import Camera, Batch, LIGHT, img_of
import ex_curve as E
import ex_hud as U

W, H = 1920, 1080
WD, HD, DEPTH = 3.4, 1.05, 0.42             # world width and height of the viewed window; half depth of the slab
CLAY = np.array([0.93, 0.91, 0.86]); SIG = np.array(SIGNAL) / 255
_WHITE = img_of(np.full((4, 4, 4), 255, np.uint8))

def maps(view):
    """Any view window becomes the same tabletop-sized model (like the flat diagram's fixed frame)."""
    x0, x1, y0, y1 = view
    return (lambda x: (np.asarray(x, float) - (x0 + x1) / 2) / (x1 - x0) * WD,
            lambda y: (np.asarray(y, float) - (y0 + y1) / 2) / (y1 - y0) * HD)

def camera(rect=(170, 230, 1780, 900), az=-9.0, el=16.0, fov=26.0):
    focal = 540 / math.tan(math.radians(fov) / 2); dist = focal * WD / (rect[2] - rect[0]) * 1.05
    cx, cy = (rect[0] + rect[2]) / 2, (rect[1] + rect[3]) / 2 + 20
    return Camera(az, el, dist, target=(0.0, 0.0, 0.0), fov=fov, cx=cx, cy=cy), focal / dist

def slab(c, cam, view, deep, X, Z):
    xa = max(view[0], E.X0); xb = min(view[1], E.X1)
    xs = np.linspace(xa, xb, 520); z = Z(E.L(xs)); zf = Z(view[2]) - 0.25; n = len(xs)
    b = Batch()
    # top surface: two rows (back, front), Lambert-shaded by the slope
    V = np.r_[np.c_[X(xs), np.full(n, DEPTH), z], np.c_[X(xs), np.full(n, -DEPTH), z]]
    dz = np.gradient(z, X(xs)); N = np.c_[-dz, np.zeros(n), np.ones(n)]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    lam = np.clip(0.55 + 0.5 * (N @ LIGHT), 0, 1.05)
    tint = (np.clip((-0.6 - E.L(xs)) / 0.25, 0, 1) * 0.55 * deep)[:, None]
    col = (CLAY * (1 - tint) + SIG * tint) * lam[:, None]
    i = np.arange(n - 1); T = np.r_[np.c_[i, i + 1, i + 1 + n], np.c_[i, i + 1 + n, i + n]]
    b.add(V, T, np.zeros((2 * n, 2)), np.c_[np.r_[col, col], np.ones(2 * n)])
    # front face: the cut section
    Vf = np.r_[np.c_[X(xs), np.full(n, -DEPTH), z], np.c_[X(xs), np.full(n, -DEPTH), np.full(n, zf)]]
    b.add(Vf, T, np.zeros((2 * n, 2)), np.tile([0.84, 0.81, 0.75, 1.0], (2 * n, 1)))
    # soft drop shadow on the table
    sx, sy, _ = cam.project(np.c_[[X(xa), X(xb), X(xb), X(xa)], [-DEPTH, -DEPTH, DEPTH, DEPTH], [zf] * 4])
    c.drawPath(path_of(np.c_[sx + 30, sy + 26], close=True),
               skia.Paint(AntiAlias=True, Color=argb(PAPER, 0.16), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26)))
    b.draw(c, cam, _WHITE, 0, 0, 1)
    fx, fy, _ = cam.project(np.c_[X(xs), np.full(n, -DEPTH), z])           # ink profile on the front edge
    p = skia.Paint(AntiAlias=True, Color=argb(PAPER, 0.85), StrokeWidth=2.5); p.setStyle(skia.Paint.kStroke_Style)
    c.drawPath(path_of(np.c_[fx, fy]), p)

def proj(cam, wx, y, z):
    sx, sy, _ = cam.project(np.array([[float(wx), y, float(z)]])); return float(sx[0]), float(sy[0])

def marble(c, cam, X, Z, x, y, lift, rgb, a, r_px, ppw, hollow):
    rw = r_px / ppw; zc = Z(float(E.L(x)) + lift) + rw
    cx, cy = proj(cam, X(x), y, zc)
    gx, gy = proj(cam, X(x) + 0.25 * rw, y + 0.2 * rw, Z(float(E.L(x))))      # contact shadow on the surface
    c.drawOval(skia.Rect.MakeXYWH(gx - r_px * 1.1, gy - r_px * 0.35, r_px * 2.2, r_px * 0.7),
               skia.Paint(AntiAlias=True, Color=argb(PAPER, 0.28 * a * clamp(1 - lift * 2)), MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(1.5, r_px * 0.3))))
    if hollow:
        p = skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=2); p.setStyle(skia.Paint.kStroke_Style)
        c.drawCircle(cx, cy, r_px, p); return
    sh = skia.GradientShader.MakeRadial(skia.Point(cx - r_px * 0.35, cy - r_px * 0.4), r_px * 1.5,
                                        [argb(mix(rgb, (255, 255, 255), 0.55), a), argb(rgb, a), argb(mix(rgb, PAPER, 0.45), a)], [0.0, 0.45, 1.0])
    c.drawCircle(cx, cy, r_px, skia.Paint(AntiAlias=True, Shader=sh))
    c.drawCircle(cx - r_px * 0.35, cy - r_px * 0.4, r_px * 0.22, skia.Paint(AntiAlias=True, Color=argb((255, 255, 255), 0.8 * a)))

def scene(c, st, view, rect=(170, 230, 1780, 900), rscale=1.0):
    cam, ppw = camera(rect); X, Z = maps(view)
    slab(c, cam, view, st.deep, X, Z)
    P = lambda x, lift=0.0: proj(cam, X(x), 0.0, Z(float(E.L(x)) + lift))
    stroke = lambda rgb, w, a: skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=w, Style=skia.Paint.kStroke_Style)
    for ra, rb, a in st.ruts:
        xs = np.linspace(ra, rb, 80); q = np.array([P(x, 0.004) for x in xs]); c.drawPath(path_of(q), stroke(OURS, 9 * rscale, a))
    for x0, x1, rgb, a in st.arcs:
        xs = np.linspace(x0, x1, 30); hgt = abs(x1 - x0) * 0.5
        q = np.array([P(x, 0.06 + hgt * math.sin(math.pi * k)) for k, x in zip(np.linspace(0, 1, 30), xs)])
        sp = stroke(rgb, 3, a); sp.setPathEffect(skia.DashPathEffect.Make([2, 9], 0)); c.drawPath(path_of(q), sp)
    piles = {}; order = []
    for x, lift, rgb, a, r, hollow in st.balls:
        r *= rscale; y = 0.0
        if len(st.balls) > 40 and not hollow and lift == 0:                  # crowded basins spread across the slab depth
            key = round(x * 20); k = piles.get(key, 0); piles[key] = k + 1
            row, col = divmod(k, 6); y = ((col - 2.5) * 2.1 * r) / ppw; lift = row * 1.9 * r / ppw / HD * (view[3] - view[2])
        order.append((y, x, lift, rgb, a, r, hollow))
    for y, x, lift, rgb, a, r, hollow in sorted(order, key=lambda o: -o[0]):   # back to front
        marble(c, cam, X, Z, x, y, lift, rgb, a, r, ppw, hollow)
    return P

def lens(c, st):
    cx, cy, R, view, k = st.lens
    if k <= 0: return
    R *= k
    c.save(); pth = skia.Path(); pth.addCircle(cx, cy, R); c.clipPath(pth, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(cx - R, cy - R, 2 * R, 2 * R), skia.Paint(Color=argb(INK)))
    scene(c, st, view, (cx - R * 1.1, cy - R * 0.75, cx + R * 1.1, cy + R * 0.75), rscale=1.6)
    c.restore()
    p = skia.Paint(AntiAlias=True, Color=argb(PAPER, k), StrokeWidth=4); p.setStyle(skia.Paint.kStroke_Style)
    c.drawCircle(cx, cy, R, p)

def render(st, t):
    s = skia.Surface(W, H)
    with s as c:
        c.clear(argb(INK))
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=skia.GradientShader.MakeRadial(
            skia.Point(W * 0.5, H * 0.42), W * 0.75, [argb(mix(INK, (255, 255, 255), 0.5)), argb(INK), argb(mix(INK, HAIR, 0.6))], [0, 0.6, 1])))
        P = scene(c, st, st.view)
        if st.lens: lens(c, st)
        U.axis_hint(c)
        for f in st.hud: f(c, P)
        U.caption(c, st.caption)
    return s.makeImageSnapshot()
