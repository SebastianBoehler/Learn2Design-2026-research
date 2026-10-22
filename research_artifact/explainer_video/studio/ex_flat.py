"""Approach explainer, direction A: the flat diagram. Ink curve on paper, soft ground, deep pockets tinted SIGNAL,
balls in OURS. Renders an ex_scenes.State."""
import math
import numpy as np
import skia
from core import argb, mix, path_of, lerp, clamp, INK, PAPER, STONE, HAIR, SIGNAL, OURS
import ex_curve as E
import ex_hud as U

W, H = 1920, 1080
RECT = (170, 260, 1780, 930)
DEEP_LEVEL = -0.6

def mapper(view, rect=RECT):
    x0, x1, y0, y1 = view; rx0, ry0, rx1, ry1 = rect
    def P(x, lift=0.0):
        y = E.L(x) + lift
        return rx0 + (x - x0) / (x1 - x0) * (rx1 - rx0), ry1 - (y - y0) / (y1 - y0) * (ry1 - ry0)
    def XY(x, y):
        return rx0 + (x - x0) / (x1 - x0) * (rx1 - rx0), ry1 - (y - y0) / (y1 - y0) * (ry1 - ry0)
    return P, XY

def stroke(rgb, w, a):
    p = skia.Paint(AntiAlias=True, Color=argb(rgb, a), StrokeWidth=w); p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p

def curve_pts(XY, xa, xb, n=900):
    xs = np.linspace(xa, xb, n); sx, sy = XY(xs, E.L(xs)); return xs, np.c_[sx, sy]

def on_curve(P, x, lift, r):
    """Ball centre: on the curve point, pushed out along the screen normal by its radius."""
    ax, ay = P(x - 0.004); bx, by = P(x + 0.004); tx, ty = bx - ax, by - ay; n = math.hypot(tx, ty) or 1
    nx, ny = ty / n, -tx / n
    if ny > 0: nx, ny = -nx, -ny
    px, py = P(x, lift); return px + nx * r, py + ny * r, nx, ny

def scene(c, st, view, rect=RECT, rscale=1.0):
    P, XY = mapper(view, rect)
    xa = max(view[0], E.X0); xb = min(view[1], E.X1); xr = lerp(xa, xb, st.draw)
    if xr <= xa + 1e-3: return P
    xs, pts = curve_pts(XY, xa, xr)
    ground = path_of(np.r_[pts, [[pts[-1][0], H + 50], [pts[0][0], H + 50]]], close=True)
    g = skia.GradientShader.MakeLinear([skia.Point(0, rect[1]), skia.Point(0, H)], [argb(mix(INK, HAIR, 0.7)), argb(INK)])
    c.drawPath(ground, skia.Paint(AntiAlias=True, Shader=g))
    if st.deep > 0:                                                       # deep pockets: tinted below a level line
        lev = XY(0, DEEP_LEVEL)[1]; below = E.L(xs) < DEEP_LEVEL
        for seg in np.split(np.arange(len(xs))[below], np.where(np.diff(np.arange(len(xs))[below]) > 1)[0] + 1):
            if len(seg) < 2: continue
            q = pts[seg]; c.drawPath(path_of(np.r_[q, [[q[-1][0], lev], [q[0][0], lev]]], close=True),
                                     skia.Paint(AntiAlias=True, Color=argb(SIGNAL, 0.22 * st.deep)))
    for ra, rb, a in st.ruts:
        _, q = curve_pts(XY, ra, rb, 120); c.drawPath(path_of(q), stroke(OURS, 12 * rscale, a))
    c.drawPath(path_of(pts), stroke(PAPER, 4, 1.0))
    for x0, x1, rgb, a in st.arcs:
        (ax, ay), (bx, by) = P(x0), P(x1); hgt = abs(bx - ax) * 0.45
        pa = skia.Path(); pa.moveTo(ax, ay - 18 * rscale); pa.quadTo((ax + bx) / 2, min(ay, by) - hgt - 30 * rscale, bx, by - 18 * rscale)
        sp = stroke(rgb, 3, a); sp.setPathEffect(skia.DashPathEffect.Make([2, 9], 0)); c.drawPath(pa, sp)
    balls = st.balls
    piles = {}; ppu = abs(P(1.0)[0] - P(0.0)[0])
    for x, lift, rgb, a, r, hollow in sorted(balls, key=lambda b: round(b[0], 1)):   # stable: list order sets pile order
        r *= rscale
        cx, cy, nx, ny = on_curve(P, x, lift, r)
        if len(balls) > 1 and lift == 0:                     # a crowded basin: a small stacked pile
            key = round(x * ppu / (1.5 * r))
            if key not in piles:                                             # narrow pits hold a single file
                curv = abs(float(E.dL(x + 1e-3) - E.dL(x - 1e-3)) / 2e-3); piles[key] = [0, cx, cy, 1 if curv > 20 else 3]
            pl = piles[key]; nc = pl[3]; row, col = divmod(pl[0], nc); pl[0] += 1
            cx = pl[1] + ((col - (nc - 1) / 2) * 2.05 + (row % 2) * 0.5 * (nc > 1)) * r; cy = pl[2] - row * 1.95 * r
        if hollow: c.drawCircle(cx, cy, r, stroke(rgb, 2, a)); continue
        c.drawCircle(cx, cy, r, skia.Paint(AntiAlias=True, Color=argb(rgb, a)))
        c.drawCircle(cx, cy, r, stroke(mix(rgb, PAPER, 0.35), 1.5, 0.6 * a))
    return P

def lens(c, st):
    cx, cy, R, view, k = st.lens
    if k <= 0: return
    R *= k; P0, _ = mapper(st.view)
    bx, by = P0(E.DEEP)
    c.drawLine(bx, by - 10, cx - R * 0.7, cy + R * 0.7, stroke(STONE, 2, 0.8 * k))
    c.save(); pth = skia.Path(); pth.addCircle(cx, cy, R); c.clipPath(pth, doAntiAlias=True)
    c.drawRect(skia.Rect.MakeXYWH(cx - R, cy - R, 2 * R, 2 * R), skia.Paint(Color=argb(INK)))
    scene(c, st, view, (cx - R * 0.9, cy - R * 0.75, cx + R * 0.9, cy + R * 0.8), rscale=1.8)
    c.restore(); c.drawCircle(cx, cy, R, stroke(PAPER, 4, k))

def render(st, t):
    s = skia.Surface(W, H)
    with s as c:
        c.clear(argb(INK))
        P = scene(c, st, st.view)
        if st.lens: lens(c, st)
        U.axis_hint(c)
        for f in st.hud: f(c, P)
        U.caption(c, st.caption)
    return s.makeImageSnapshot()
