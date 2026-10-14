"""Chapters 5-10: landscapes in 3D."""
import math, functools, json, os
import numpy as np
import skia
from core import *
import data as D
from base import *
from g3d import *
from s3d import *
import terrain as TR

STAGE = (540, 96, 1920, 1080)

@functools.lru_cache(maxsize=1)
def SL(): return Slice()
@functools.lru_cache(maxsize=1)
def TE(): return Terrain()

# ---------------------------------------------------------------- camera spline
def cam_spline(t, keys, drift=0.0, t_drift=None):
    """keys: [(time, az, el, dist, tx, ty, tz)] -> Camera params via cubic Hermite (continuous velocity)."""
    ts = [k[0] for k in keys]
    if t <= ts[0]: v = np.array(keys[0][1:], float)
    elif t >= ts[-1]: v = np.array(keys[-1][1:], float)
    else:
        i = max(j for j in range(len(ts)) if ts[j] <= t)
        P = [np.array(k[1:], float) for k in keys]
        t0, t1 = ts[i], ts[i + 1]; h = t1 - t0; u = (t - t0) / h
        def tan(j):
            if j == 0 or j == len(ts) - 1: return np.zeros_like(P[0])
            return (P[j + 1] - P[j - 1]) / (ts[j + 1] - ts[j - 1]) * 0.8
        m0, m1 = tan(i) * h, tan(i + 1) * h
        h00 = 2 * u ** 3 - 3 * u ** 2 + 1; h10 = u ** 3 - 2 * u ** 2 + u; h01 = -2 * u ** 3 + 3 * u ** 2; h11 = u ** 3 - u ** 2
        v = h00 * P[i] + h10 * m0 + h01 * P[i + 1] + h11 * m1
    az, el, dist, tx, ty, tz = v
    if t_drift is not None and t > t_drift:
        x = t - t_drift
        az += drift * (x - 1.5 * (1 - math.exp(-x / 1.5)))   # smooth start
    return az, el, dist, (tx, ty, tz)

def mkcam(az, el, dist, tgt, cx=1250, cy=600, fov=26):
    return Camera(az, el, dist, target=tgt, fov=fov, cx=cx, cy=cy)

def draw_batch(c, cam, b, img, shape):
    fix_white(b, shape)
    stage(c, STAGE, lambda cc, ox, oy, k: b.draw(cc, cam, img, ox, oy, k))

def lab3(c, cam, P, s, a, size=17, rgb=PAPER, align='left', dx=10, dy=-10, knock=True, family='mono'):
    if a <= 0: return
    x, y = cam.p2(*P)
    w = text_width(s, family, size, 1.0)
    xx = x + dx if align == 'left' else (x - w - dx if align == 'right' else x - w / 2)
    if knock: rect(c, xx - 6, y + dy - size - 2, w + 12, size + 12, INK, a=0.78 * a)
    text(c, s, xx, y + dy, family, size, rgb, alpha=a, tracking=1.0)

def dot3(c, cam, P, a, r=4.5, rgb=PAPER, ring=False):
    if a <= 0: return
    x, y = cam.p2(*P)
    if ring: circle(c, x, y, r, rgb, a=a, w=1.8)
    else:
        circle(c, x, y, r + 1.6, INK, a=a * 0.9); circle(c, x, y, r, rgb, a=a)

def poly3(c, cam, P, rgb, w, a, upto=1.0, dash=None):
    P = np.asarray(P)
    if len(P) < 2 or a <= 0: return
    sx, sy, _ = cam.project(P)
    poly(c, np.c_[sx, sy], rgb, w, a, upto=upto, dash=dash)

# ======================================================================== CH 5 + 6 (measured slice)
def slice_keys():
    return [
        (S('e1') - 1.0, 0, 4, 3.9, 0, 0, 0.06),
        (S('e3') + 0.6, 0, 6, 4.0, 0, 0, 0.06),
        (S('e3') + 4.2, -36, 30, 4.9, 0, 0, 0.0),
        (S('e5') + 0.2, -70, 34, 5.2, 0, 0, 0.0),
        (S('e5') + 2.5, -95, 26, 6.2, 0, 0, 0.0),
        (S('e7') + 1.0, -125, 42, 6.4, 0, 0, 0.0),
        (S('t5') + 0.5, -175, 44, 6.0, 0, 0, 0.0),
        (S('f1') + 0.5, -215, 34, 6.0, 0, 0, 0.0),
        (S('f2') + 1.0, -245, 30, 6.0, 0, 0, 0.0),
        (S('f3') + 1.0, -290, 36, 6.1, 0, 0, 0.0),
        (S('f4') + 0.5, -320, 40, 5.9, 0, 0, 0.0),
        (S('f5') + 0.2, -340, 34, 6.3, 0, 0, 0.0),
        (S('t6') + 0.5, -385, 30, 6.6, 0, 0, 0.0),
        (CH_END[6], -405, 30, 6.6, 0, 0, 0.0),
    ]

def slice_cam(t, kd=1.0, cy=560):
    az, el, dist, tgt = cam_spline(t, slice_keys())
    return mkcam(az, el, dist * kd, tgt, cy=cy)

def slice_axes(c, cam, sl, t, a, ax2=0.0):
    """floor frame + axis ticks/labels."""
    zf = sl.zfloor
    x0, x1 = sl.XR; y0, y1 = sl.YR
    poly3(c, cam, [(x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf), (x0, y0, zf)], HAIR, 1.2, a)
    for d, lb in ((-0.3, '−0.3°'), (-0.1, '−0.1°'), (-0.03, '−0.03°'), (0.0, '0'), (0.03, '+0.03°'), (float(sl.dhi), '+0.09°')):
        x = float(sl.X(d))
        poly3(c, cam, [(x, y0, zf), (x, y0 - 0.05, zf)], STONE, 1.2, a)
        lab3(c, cam, (x, y0 - 0.08, zf), lb, a * 0.9, size=14, rgb=STONE, align='center', dy=22, knock=False)
    lab3(c, cam, (0.0, y0 - 0.25, zf), 'KNOB 1 · MIRROR TUNING (°, STRETCHED NEAR 0)', a, size=15, rgb=PAPER, align='center', dy=40, knock=False)
    if ax2 > 0:
        for s in (0.5, 0.8, 1.0, 1.2):
            y = float(sl.Y(s))
            poly3(c, cam, [(x1, y, zf), (x1 + 0.05, y, zf)], STONE, 1.2, a * ax2)
            lab3(c, cam, (x1 + 0.07, y, zf), f'×{s:g}', a * ax2 * 0.9, size=14, rgb=STONE, dx=4, dy=5, knock=False)
        lab3(c, cam, (x1 + 0.1, y1 + 0.12, zf), 'KNOB 2 · ALL LASERS ×', a * ax2, size=15, rgb=PAPER, dy=0, knock=False)
    # vertical loss axis at back-left corner
    xa, ya = x0, y1
    poly3(c, cam, [(xa, ya, zf), (xa, ya, sl.ztop)], STONE, 1.2, a)
    for v in (-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3):
        if sl.zdisp(v) > sl.ztop: continue
        lab3(c, cam, (xa, ya, sl.zdisp(v)), f'{v:+.1f}' if v else '0', a * 0.9, size=13, rgb=STONE, align='right', dx=8, dy=5, knock=False)
    lab3(c, cam, (xa, ya, sl.ztop), '', a * 0.9, size=13, rgb=STONE, align='right', dx=8, dy=5, knock=False)
    lab3(c, cam, (xa, ya, sl.ztop + 0.06), 'LOSS  (HIGHER = WORSE)', a, size=14, rgb=PAPER, align='center', dy=-4, knock=False)

def row_pts(sl, s=1.0):
    i = list(sl.S).index(s)
    return [(float(sl.X(d)), float(sl.Y(s)), float(sl.zdisp(sl.L[i, j])), d, sl.L[i, j]) for j, d in enumerate(sl.D)]

def ch5(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    sl = SL(); cam = slice_cam(t)
    a = win(t, S('e1') - 0.4, None)
    kx = out_cubic(ph(t, S('e3') + 0.8, 3.2)) if t >= S('e3') else 0.0          # extrusion
    shrink = out_cubic(ph(t, S('e5') + 0.2, 1.8)) * (1 - out_cubic(ph(t, S('e7') + 1.2, 1.8))) if t >= S('e5') else 0.0
    sc = 1 - 0.62 * shrink
    def xf(V): return V * np.array([sc, sc, sc])
    img, shape = sl.texture(0.0)
    b = Batch()
    if kx > 0: sl.add_mesh(b, kx, xform=xf, alpha=1.0)
    # hedgehog + slice plane (e5-e7)
    hk = out_cubic(ph(t, S('e5') + 0.6, 1.2)) * (1 - inout_cubic(ph(t, S('e7') + 1.0, 1.2))) if t >= S('e5') else 0.0
    pk = out_cubic(ph(t, S('e6') + 0.3, 0.9)) * (1 - inout_cubic(ph(t, S('e7') + 1.0, 1.2))) if t >= S('e6') else 0.0
    if pk > 0:
        R = 1.25
        V = np.array([[-R, -R, 0], [R, -R, 0], [R, R, 0], [-R, R, 0]], float)
        b.add(V, np.array([[0, 1, 2], [0, 2, 3]]), np.zeros((4, 2)), np.tile([0.93, 0.90, 0.85, 0.10 * pk], (4, 1)))
        b.UV[-1] = None
    if b.P: draw_batch(c, cam, b, img, shape)
    if shrink < 0.02: slice_axes(c, cam, sl, t, a * (1 - shrink), ax2=out_cubic(ph(t, S('e3') + 2.5, 0.8)) if t >= S('e3') else 0.0)
    hw = lambda x, y: sl.hw(x / sc, y / sc) * sc
    dom = (sl.XR[0] * sc, sl.XR[1] * sc, sl.YR[0] * sc, sl.YR[1] * sc)
    # Voyager zero line in side view
    if t < S('e3') + 2.0:
        za = a * (1 - out_cubic(ph(t, S('e3') + 0.6, 1.0)))
        poly3(c, cam, [(sl.XR[0], sl.Y(1.0), 0), (sl.XR[1], sl.Y(1.0), 0)], STONE, 1.2, za * out_cubic(ph(t, S('e1') + 0.5, 0.6)), dash=(6, 6))
        lab3(c, cam, (sl.XR[1], sl.Y(1.0), 0), '0 = VOYAGER', za, size=14, rgb=STONE, align='right', dx=-10, dy=-8, knock=False)
    # row dots and line (s = 1.0)
    rp = sorted(row_pts(sl), key=lambda r: r[3])
    P = np.array([[r[0] * sc, r[1] * sc, r[2] * sc + 0.006] for r in rp])
    vis = visible(cam, P, hw, dom) if kx > 0.02 else np.ones(len(P))
    nshow = len(rp) * out_cubic(ph(t, S('e1') + 0.6, 2.6)) if t >= S('e1') else 0
    if t >= S('e2'):
        poly3(c, cam, P, PAPER if kx < 0.5 else PAPER, 2.6, a * (1 - 0.35 * kx), upto=out_cubic(ph(t, S('e2') + 0.2, 1.4)))
    for i, r in enumerate(rp):
        if i + 1 > nshow + 0.999: break
        kk = out_back(ph(t, S('e1') + 0.6 + i * 2.6 / len(rp), 0.3))
        dot3(c, cam, P[i], a * vis[i] * clamp(kk), r=5 * clamp(kk) + 0.1, rgb=SIGNAL if r[4] < 0 else PAPER)
    if t >= S('e2') + 0.8 and shrink < 0.5:
        base = [r for r in rp if r[3] == 0.0][0]
        ka = win(t, S('e2') + 0.8, S('e4') - 0.3)
        lab3(c, cam, (base[0], base[1], base[2]), f'THE DESIGN · {sl.base_loss:+.3f}', ka, size=16, rgb=PAPER, dx=14, dy=-16)
    # all grid dots (e4)
    if t >= S('e4') - 0.1 and shrink < 0.3:
        order = sorted([(abs(s - 1.0), i, j) for i, s in enumerate(sl.S) for j in range(len(sl.D))])
        nn = int(count(t, S('e4'), 2.2, len(order)))
        pts = np.array([[sl.X(sl.D[j]) * sc, sl.Y(sl.S[i]) * sc, sl.zdisp(sl.L[i, j]) * sc + 0.006] for _, i, j in order[:nn]]) if nn else np.zeros((0, 3))
        vv = visible(cam, pts, hw, dom)
        fa = a * (1 - out_cubic(ph(t, S('e5'), 0.6)))
        for k_, (_, i, j) in enumerate(order[:nn]):
            dot3(c, cam, pts[k_], fa * vv[k_], r=3.4, rgb=SIGNAL if sl.L[i, j] < 0 else PAPER)
        bignum(c, f'{nn}', MX, 610, t, S('e4'), S('e5') - 0.2, size=120)
        sub(c, 'simulations · each one a full design', MX, 660, t, S('e4') + 0.3, S('e5') - 0.2, size=26)
    # hedgehog
    if hk > 0:
        rng = np.random.default_rng(184)
        Vd = rng.normal(size=(D.N_PARAMS, 3)); Vd /= np.linalg.norm(Vd, axis=1, keepdims=True)
        Vd[0] = [1, 0, 0]; Vd[1] = [0, 1, 0]
        L_ = 1.25 * hk
        sx0, sy0 = cam.p2(0, 0, 0)
        _, _, zc = cam.project(Vd * L_)
        for k_ in range(D.N_PARAMS - 1, -1, -1):
            hl = k_ < 2
            col = PAPER if hl and pk > 0 else STONE
            al = a * hk * (0.95 if hl else lerp(0.55, 0.18, clamp((zc[k_] - zc.min()) / (np.ptp(zc) + 1e-6))))
            for sgn in (1, -1):
                ex, ey = cam.p2(*(Vd[k_] * L_ * sgn))
                line(c, sx0, sy0, ex, ey, col, 2.6 if (hl and pk > 0) else 1.0, al)
        lab3(c, cam, tuple(Vd[0] * L_ * 1.05), 'KNOB 1', a * pk, size=15, rgb=PAPER)
        lab3(c, cam, tuple(Vd[1] * L_ * 1.05), 'KNOB 2', a * pk, size=15, rgb=PAPER)
    if t >= S('e5') and t < S('e7') + 0.5:
        bignum(c, f'{D.N_PARAMS}', MX, 610, t, S('e5') + 0.6, S('e6') - 0.2, size=120)
        sub(c, 'knobs = 184 directions', MX, 660, t, S('e5') + 0.9, S('e6') - 0.2, size=26)
    # text column
    if t < S('e2') - 0.05:
        cue_head(c, t, 'e1', ['Turn one knob.', 'Simulate each step.'])
        term(c, t, 'simulation', 'one run of the physics model: one design in, one loss out', S('e1') + 2.4, S('e2') - 0.3)
        bkey = 'GRID'
    elif t < S('e3') - 0.05:
        cue_head(c, t, 'e2', ['Join the dots:', 'a line.'])
        bkey = 'GRID'
    elif t < S('e4') - 0.05:
        cue_head(c, t, 'e3', ['Two knobs:', 'a surface.'])
        term(c, t, 'landscape', 'every knob setting, with its loss as the height', S('e3') + 3.6, S('e4') - 0.3)
        bkey = 'GRID'
    elif t < S('e5') - 0.05:
        cue_head(c, t, 'e4', ['Each corner is', 'one simulation.'])
        bkey = 'GRID'
    elif t < S('e6') - 0.05:
        cue_head(c, t, 'e5', ['184 knobs.', '184 directions.'])
        bkey = 'RULE'
    elif t < S('e7') - 0.05:
        cue_head(c, t, 'e6', ['A picture is', 'a slice.'])
        term(c, t, 'slice', 'two directions through one design; every other knob held still', S('e6') + 1.4, S('e7') - 0.3)
        bkey = 'RULE'
    else:
        cue_head(c, t, 'e7', ['Real knobs,', 'two at a time.'], hold_to=S('t5'))
        sub(c, 'no learned latent space  ·  no hidden map', MX, 470, t, S('e7') + 0.6, S('t5') - 0.3, size=24, rgb=STONE, family='mono')
        bkey = 'RULE'
    ka = takeaway(c, t, 5)
    badge(c, bkey if t < S('t5') else 'GRID', a * (1 - ka))
    legend(c, a * (1 - ka) * (out_cubic(ph(t, S('e1') + 1.0, 0.8)) if t >= S('e1') else 0) * (1 - hk))

def out_back(x, s=1.70158):
    x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2

# ---- r3diag ribbons (ch6 f5)
def ribbons_r3(c, cam, t, a, tin):
    cuts = D.POWER_CUT
    n = len(cuts)
    def X(sv): return lerp(-1.0, 1.0, (math.log2(sv) + 2) / 4)
    ZR = 0.16
    rows = []
    for k, cu in enumerate(cuts):
        y = lerp(-0.85, 0.85, k / (n - 1))
        rows.append((y, cu))
    # floor + planes
    zf = -0.1
    poly3(c, cam, [(-1, -0.95, zf), (1, -0.95, zf), (1, 0.95, zf), (-1, 0.95, zf), (-1, -0.95, zf)], HAIR, 1.2, a)
    for sv, lab, col in ((1.0, 'TODAY ×1.0', PAPER), (1.1, '+10 %', STONE)):
        x = X(sv)
        poly3(c, cam, [(x, -0.95, zf), (x, 0.95, zf)], col, 1.4, a, dash=(5, 5))
        lab3(c, cam, (x, -0.95, zf), lab, a, size=14, rgb=col, align='center', dy=26, knock=False)
    for sv in (0.25, 0.5, 2.0, 4.0):
        lab3(c, cam, (X(sv), -0.95, zf), f'×{sv:g}', a * 0.8, size=13, rgb=STONE, align='center', dy=26, knock=False)
    lab3(c, cam, (0.0, -1.15, zf), 'ALL LASERS ×  (log scale)', a, size=15, rgb=PAPER, align='center', dy=40, knock=False)
    # back-to-front by depth
    order = sorted(rows, key=lambda r: -cam.project(np.array([[0, r[0], 0]]))[2][0])
    for k, (y, cu) in enumerate(order):
        kk = out_cubic(ph(t, tin + 0.08 * k, 0.7))
        if kk <= 0: continue
        pts = cu['pts']
        xs = np.array([X(p[0]) for p in pts]); zs = np.array([p[1] for p in pts]) * ZR * kk
        sx, sy, _ = cam.project(np.c_[xs, np.full(len(xs), y), zs])
        bx, by, _ = cam.project(np.c_[xs, np.full(len(xs), y), np.full(len(xs), zf)])
        c.drawPath(path_of(np.r_[np.c_[sx, sy], np.c_[bx, by][::-1]], close=True), fill(INK, 0.86 * a))
        c.drawPath(path_of(np.r_[np.c_[sx, sy], np.c_[bx, by][::-1]], close=True), fill(PAPER, 0.05 * a))
        poly(c, np.c_[sx, sy], PAPER, 1.6, a * kk)
        for (sv, l, feas), xx, yy in zip(pts, sx, sy):
            if feas: circle(c, xx, yy, 3.8, SIGNAL if l < 0 else PAPER, a=a * kk)
            else: circle(c, xx, yy, 4.2, STONE, a=a * kk, w=1.5)
    # vertical loss axis
    poly3(c, cam, [(-1, 0.95, zf), (-1, 0.95, 5 * ZR)], STONE, 1.2, a)
    for v in (0, 2, 4):
        lab3(c, cam, (-1, 0.95, v * ZR), f'{v}', a * 0.8, size=13, rgb=STONE, align='right', dx=8, dy=5, knock=False)
    lab3(c, cam, (-1, 0.95, 5.3 * ZR), 'LOSS', a, size=14, rgb=PAPER, align='center', knock=False)

def grid_val(sl, s, d=0.0):
    return float(sl.L[list(sl.S).index(s), list(sl.D).index(d)]), bool(sl.F[list(sl.S).index(s), list(sl.D).index(d)])

def ch6(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    sl = SL(); cam = slice_cam(t)
    a = win(t, S('f1') - 0.4, None)
    sa = a * (1 - out_cubic(ph(t, S('f5') - 0.1, 0.6)))     # slice visible until f5
    hk = out_cubic(ph(t, S('f3') + 0.6, 1.0)) if t >= S('f3') else 0.0
    if sa > 0.01:
        img, shape = sl.texture(round(hk * 4) / 4)
        b = Batch(); sl.add_mesh(b, 1.0, alpha=1.0)
        ztop = sl.ztop + 0.10
        k2 = out_cubic(ph(t, S('f2') + 0.4, 1.2)) if t >= S('f2') else 0.0
        if k2 > 0:
            ys = np.linspace(sl.YR[0], sl.YR[1], 30); xs = np.full(30, sl.XR[1] + 0.004)
            add_wall(b, shape, xs, ys, np.full(30, sl.zfloor), np.full(30, lerp(sl.zfloor, ztop, k2)), alpha=0.42 * sa)
        k3 = out_cubic(ph(t, S('f3') + 0.4, 1.2)) if t >= S('f3') else 0.0
        if k3 > 0:
            ws = sl.wall_s()
            xs = sl.X(sl.D); ys = sl.Y(ws)
            o = np.argsort(xs); xs, ys = xs[o], ys[o]
            add_wall(b, shape, xs, ys, np.full(len(xs), sl.zfloor), np.full(len(xs), lerp(sl.zfloor, ztop, k3)), alpha=0.42 * sa)
        if sa < 1:
            for k in range(len(b.C)): b.C[k] = b.C[k] * np.array([1, 1, 1, sa])
        draw_batch(c, cam, b, img, shape)
        slice_axes(c, cam, sl, t, sa, ax2=1.0)
        hw = sl.hw; dom = (*sl.XR, *sl.YR)
        if k2 > 0:
            lab3(c, cam, (sl.XR[1], sl.YR[1], ztop), 'TUNING LIMIT · 360°', sa * k2, size=16, rgb=PAPER, align='right', dx=-10, dy=-8)
        if k3 > 0:
            ws = sl.wall_s(); j = int(np.argmin(np.abs(sl.D - 0.0)))
            lab3(c, cam, (float(sl.X(sl.D[j])), float(sl.Y(ws[j])), ztop), 'POWER LIMIT · 3.5 MW', sa * k3, size=16, rgb=PAPER, dy=-8)
        # design marker
        z0 = sl.zdisp(sl.base_loss)
        P0 = np.array([[sl.X(0.0), sl.Y(1.0), z0 + 0.006]])
        v0 = visible(cam, P0, hw, dom)[0]
        dot3(c, cam, P0[0], sa * v0, r=6, rgb=SIGNAL)
        if t >= S('f2') and t < S('f3'):
            lab3(c, cam, tuple(P0[0]), 'THE DESIGN · 359.908°', sa * v0 * win(t, S('f2') + 0.8, S('f3') - 0.2), size=15, dx=14, dy=-14)
        # f4 walk along d = 0
        if t >= S('f4') - 0.1:
            path_s = [s for s in sorted(sl.S) if 0.7 <= s <= 1.1]
            kw = ph(t, S('f4') + 0.4, (E('f4') - S('f4')) - 0.6)
            pos = kw * (len(path_s) - 1)
            i0 = int(min(math.floor(pos), len(path_s) - 2)); fr = pos - i0
            fr = inout_cubic(fr)
            s_now = lerp(path_s[i0], path_s[i0 + 1], fr)
            trail = np.array([[sl.X(0.0), sl.Y(s), sl.zdisp(sl.loss(np.array(0.0), np.array(s))) + 0.01]
                              for s in np.linspace(path_s[0], s_now, 40)])
            poly3(c, cam, trail, PAPER, 2.6, sa)
            Pn = trail[-1]
            dot3(c, cam, Pn, sa, r=7, rgb=PAPER)
            # readout table
            rows = [(s, *grid_val(sl, s)) for s in path_s]
            for k, (s, l, fz) in enumerate(rows):
                kk = out_cubic(ph(t, S('f4') + 0.4 + k / (len(path_s) - 1) * ((E('f4') - S('f4')) - 0.6), 0.25))
                if kk <= 0: continue
                y = 470 + k * 30
                text(c, f'×{s:<5g}', MX, y, 'mono', 18, STONE, alpha=sa * kk, tracking=1)
                text(c, fmt_signed(l), MX + 120, y, 'mono', 18, SIGNAL if l < 0 else PAPER, alpha=sa * kk, tracking=1)
                text(c, 'ok' if fz else 'OVER THE LIMIT', MX + 240, y, 'mono', 15, STONE if fz else PAPER, alpha=sa * kk, tracking=1)
    if t >= S('f5') - 0.2:
        ra = a * out_cubic(ph(t, S('f5') + 0.1, 0.6))
        ribbons_r3(c, slice_cam(t, 1.22, 560), t, ra, S('f5') + 0.2)
        bignum(c, f'{len(D.POWER_CUT)}', MX, 560, t, S('f5') + 0.3, S('t6') - 0.2, size=110)
        sub(c, f'real designs  ·  {D.N_POWER_SIMS} simulations', MX, 610, t, S('f5') + 0.5, S('t6') - 0.2, size=26)
        sub(c, f'+10 % power → {len(D.POWER_CUT)} of {len(D.POWER_CUT)} over the limit', MX, 660, t, S('f5') + 2.4, S('t6') - 0.2, size=26, rgb=PAPER)
    # text
    if t < S('f2') - 0.05:
        cue_head(c, t, 'f1', ['Every knob', 'has a range.'])
        for k, (nm, rg) in enumerate((('reflectivity', '0 … 1'), ('tuning', '−360° … +360°'), ('laser power', '0 … 200 W'), ('length', '0.1 … 4000 m'))):
            kk = out_cubic(ph(t, S('f1') + 1.4 + k * 0.5, 0.4))
            text(c, nm.upper(), MX, 470 + k * 40, 'mono', 18, STONE, alpha=a * kk, tracking=1)
            text(c, rg, MX + 230, 470 + k * 40, 'mono', 18, PAPER, alpha=a * kk, tracking=1)
        term(c, t, 'bound', 'the allowed range of a knob: a wall you cannot walk through', S('f1') + 4.0, S('f2') - 0.3, y=690)
        bkey = 'RULE'
    elif t < S('f3') - 0.05:
        cue_head(c, t, 'f2', ['Each limit', 'is a wall.'])
        sub(c, 'the design sits 0.09° from its tuning wall', MX, 480, t, S('f2') + 1.6, S('f3') - 0.3, size=26)
        bkey = 'GRID'
    elif t < S('f4') - 0.05:
        cue_head(c, t, 'f3', ['The power', 'wall.'])
        sub(c, 'hatched ground: over the limit, penalised', MX, 480, t, S('f3') + 1.6, S('f4') - 0.3, size=26)
        bkey = 'GRID'
    elif t < S('f5') - 0.05:
        cue_head(c, t, 'f4', ['Better, better,', 'wall.'], size=56)
        bkey = 'GRID'
    else:
        cue_head(c, t, 'f5', ['Every design', 'leans on it.'], hold_to=S('t6'))
        bkey = 'MEAS'
    ka = takeaway(c, t, 6)
    badge(c, bkey, a * (1 - ka))
    legend(c, a * (1 - ka))
