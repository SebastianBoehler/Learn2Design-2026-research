"""SCHEMATIC map used in Ch3/Ch5/Ch7: a 2-D slice drawn as ridge-lines, with bound fences
(square edge = parameter bounds) and a power-wall curtain (infeasible side hatched).
Floor depths are pinned to MEASURED values: plateau +0.447 (C80), deep valley -0.569 (C80)."""
import math
import numpy as np
from core import *
import data as D

PL = (-0.42, 0.30)         # N plateau (back-left, against the wall)
VA = (0.40, -0.32)         # deep valley (front-right, behind a ridge)
DIP = (0.58, 0.58)         # a shallow local dip (plain Adam lands here)

def wall_x(y):             # power wall: x < wall_x(y) is infeasible
    return -0.80 + 0.10 * y + 0.10 * y ** 2

def base(x, y):
    r = 1.55 + 0.20 * np.sin(3.1 * x + 1.2) * np.cos(2.6 * y - 0.4) + 0.12 * np.sin(6.3 * x - 4.1 * y + 0.7) \
        + 0.06 * np.sin(11.0 * x + 7.0 * y) + 0.25 * (np.maximum(np.abs(x), np.abs(y)) ** 6) + 0.30 * y
    return r

def h(x, y):
    x = np.asarray(x, float); y = np.asarray(y, float)
    b = base(x, y)
    # plateau: broad, flat-bottomed, floor tilts slightly down toward the wall
    rp = np.hypot((x - PL[0]) / 0.42, (y - PL[1]) / 0.36)
    wp = np.exp(-rp ** 4)
    floor_p = D.MID_N + 0.05 * (x - PL[0])
    # deep valley: narrow, steep
    rv = np.hypot((x - VA[0]) / 0.26, (y - VA[1]) / 0.22)
    wv = np.exp(-rv ** 2.2)
    # local dip
    rd = np.hypot((x - DIP[0]) / 0.16, (y - DIP[1]) / 0.16)
    wd = np.exp(-rd ** 2)
    z = b * (1 - wp) + floor_p * wp
    z = z * (1 - wv) + D.MID_C6 * wv
    z = z * (1 - 0.8 * wd) + 1.05 * 0.8 * wd
    # beyond the wall the ground keeps falling (tempting, not allowed)
    inf = np.clip((wall_x(y) - x) / 0.25, 0, 1)
    z = z - 0.55 * inf
    return z

class Cam:
    def __init__(self, yaw, pitch, dist, cx, cy, F, zs=0.30):
        self.yaw, self.pitch, self.dist, self.cx, self.cy, self.F, self.zs = yaw, pitch, dist, cx, cy, F, zs
    def proj(self, x, y, z):
        x = np.asarray(x, float); y = np.asarray(y, float)
        cy_, sy_ = math.cos(self.yaw), math.sin(self.yaw)
        x1 = x * cy_ - y * sy_; y1 = x * sy_ + y * cy_
        zz = (np.asarray(z, float) - 0.5) * self.zs
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        Y = y1 * sp + zz * cp
        Z = y1 * cp - zz * sp + self.dist
        return self.cx + self.F * x1 / Z, self.cy - self.F * Y / Z

def pt(cam, x, y, lift=0.0):
    sx, sy = cam.proj(np.array([x]), np.array([y]), h(np.array([x]), np.array([y])) + lift)
    return float(sx[0]), float(sy[0])

NR, NP = 58, 150

def draw_map(c, cam, rise=1.0, alpha=1.0, fill_frac=None, grid_n=24, show_wall=1.0, show_fence=1.0,
             signal=1.0, dimk=0.0, bottom=1200):
    """rise: 0..1 relief build; fill_frac: if not None, grid-fill mode (0..1 of grid points simulated)."""
    if fill_frac is not None:
        return draw_grid_fill(c, cam, fill_frac, grid_n, alpha)
    ys = np.linspace(1.0, -1.0, NR)
    xs = np.linspace(-1.0, 1.0, NP)
    for ri, y in enumerate(ys):
        frac = ri / (NR - 1)
        rk = inout_cubic(clamp((rise - (1 - frac) * 0.4) / 0.6))
        if rk <= 0: continue
        yy = np.full_like(xs, y)
        z = h(xs, yy) * rk + 0.5 * (1 - rk)
        sx, sy = cam.proj(xs, yy, z)
        pts = np.c_[sx, sy]
        c.drawPath(path_of(np.vstack([pts, [[sx[-1], bottom], [sx[0], bottom]]]), close=True), fill(INK, 1))
        da = lerp(0.30, 0.92, frac) * alpha * (1 - 0.65 * dimk)
        infeas = xs < wall_x(y)
        # feasible part
        fe = np.where(~infeas)[0]
        if len(fe) > 1:
            # height-tinted ridge-line: low ground brighter (hypsometric emphasis)
            q = np.round(np.clip((z - 0.2) / 1.6, 0, 1) * 5).astype(int)
            i0 = fe[0]
            while i0 < NP - 1:
                i1 = i0
                while i1 + 1 < NP and q[i1 + 1] == q[i0]: i1 += 1
                aa = da * lerp(1.0, 0.42, q[i0] / 5)
                poly(c, pts[i0:min(i1 + 2, NP)], PAPER, 1.25, aa)
                i0 = i1 + 1
        ie = np.where(infeas)[0]
        if len(ie) > 1:
            poly(c, pts[:ie[-1] + 2], STONE, 1.0, da * 0.55 * show_wall + da * (1 - show_wall), dash=(3, 5) if show_wall > 0.5 else None)
        if signal > 0 and rk > 0.6:
            below = (z < 0) & ~infeas
            if below.any():
                idx = np.where(below)[0]
                for r in np.split(idx, np.where(np.diff(idx) > 1)[0] + 1):
                    if len(r) < 2: continue
                    a, b = max(r[0] - 1, 0), min(r[-1] + 1, NP - 1)
                    poly(c, pts[a:b + 1], SIGNAL, 1.8, lerp(0.5, 1.0, frac) * alpha * signal * (1 - 0.4 * dimk) * clamp((rk - 0.6) / 0.4))
    if show_fence > 0: draw_fence(c, cam, show_fence * alpha)
    if show_wall > 0: draw_wall(c, cam, show_wall * alpha)

def draw_fence(c, cam, a):
    """Parameter bounds as a fence: posts + rail along the square edge (near edges drawn last)."""
    edge = []
    n = 26
    for s in np.linspace(-1, 1, n):
        edge += [(s, 1.0), (1.0, s), (-1.0, s), (s, -1.0)]
    # rails
    for side in [((-1, 1), (1, 1)), ((-1, 1), (-1, -1)), ((1, 1), (1, -1)), ((-1, -1), (1, -1))]:
        (x0, y0), (x1, y1) = side
        ts = np.linspace(0, 1, 60)
        X = x0 + (x1 - x0) * ts; Y = y0 + (y1 - y0) * ts
        top = h(X, Y) + 0.42
        sx, sy = cam.proj(X, Y, top)
        poly(c, np.c_[sx, sy], STONE, 1.6, a * 0.9)
    for (x, y) in edge:
        z0 = float(h(np.array([x]), np.array([y]))[0])
        x0, y0 = cam.proj(np.array([x]), np.array([y]), np.array([z0]))
        x1, y1 = cam.proj(np.array([x]), np.array([y]), np.array([z0 + 0.42]))
        line(c, float(x0[0]), float(y0[0]), float(x1[0]), float(y1[0]), STONE, 1.4, a * 0.85)

def draw_wall(c, cam, a, height=0.55):
    """Power wall: translucent curtain with vertical hatching along x = wall_x(y)."""
    Y = np.linspace(-1, 1, 70); X = wall_x(Y)
    zb = h(X, Y)
    bx, by = cam.proj(X, Y, zb); tx, ty = cam.proj(X, Y, zb + height)
    poly_pts = np.vstack([np.c_[bx, by], np.c_[tx, ty][::-1]])
    c.drawPath(path_of(poly_pts, close=True), fill(SIGNAL, 0.0 + 0.05 * a) if False else fill(STONE, 0.07 * a))
    for i in range(0, 70, 3):
        line(c, bx[i], by[i], tx[i], ty[i], STONE, 1.0, a * 0.45)
    poly(c, np.c_[tx, ty], PAPER, 1.6, a * 0.8)
    poly(c, np.c_[bx, by], PAPER, 1.2, a * 0.5)

def draw_grid_fill(c, cam, frac, n, alpha):
    """Ch3: each grid point = one simulation. Points appear in scan order; finished rows join as ridge-lines."""
    xs = np.linspace(-1, 1, n); ys = np.linspace(1, -1, n)
    total = n * n; done = frac * total
    for i, y in enumerate(ys):
        row_done = clamp(done - i * n, 0, n)
        if row_done <= 0: break
        z = h(xs, np.full(n, y))
        sx, sy = cam.proj(xs, np.full(n, y), z)
        if row_done >= n:
            # occlusion + ridge-line for completed rows
            fine = np.linspace(-1, 1, NP)
            zf = h(fine, np.full(NP, y)); fx, fy = cam.proj(fine, np.full(NP, y), zf)
            pts = np.c_[fx, fy]
            c.drawPath(path_of(np.vstack([pts, [[fx[-1], 1200], [fx[0], 1200]]]), close=True), fill(INK, 0.85))
            poly(c, pts, PAPER, 1.2, alpha * lerp(0.35, 0.9, i / (n - 1)))
            below = zf < 0
            if below.any():
                idx = np.where(below)[0]
                poly(c, pts[max(idx[0] - 1, 0):idx[-1] + 2], SIGNAL, 1.8, alpha)
        m = int(math.floor(row_done))
        for j in range(m):
            circle(c, sx[j], sy[j], 2.6, PAPER, a=alpha * 0.95)
        if m < n:  # newest point: stem rising
            j = m; k = row_done - m
            bx, byy = cam.proj(np.array([xs[j]]), np.array([y]), np.array([float(z[j]) - 0.8]))
            tx, ty = cam.proj(np.array([xs[j]]), np.array([y]), np.array([lerp(float(z[j]) - 0.8, float(z[j]), k)]))
            line(c, float(bx[0]), float(byy[0]), float(tx[0]), float(ty[0]), PAPER, 1.4, alpha)
            circle(c, float(tx[0]), float(ty[0]), 5, PAPER, a=alpha)

def path_screen(cam, xy, lift=0.04):
    xy = np.asarray(xy, float)
    sx, sy = cam.proj(xy[:, 0], xy[:, 1], h(xy[:, 0], xy[:, 1]) + lift)
    return np.c_[sx, sy]

def descend(start, steps=80, lr=0.012, noise=0.0, seed=0, stop_wall=True, clip=True):
    """SCHEMATIC gradient-descent path on h (finite-difference gradient)."""
    rng = np.random.default_rng(seed)
    p = np.array(start, float); out = [p.copy()]
    for k in range(steps):
        e = 1e-3
        gx = (h(p[0] + e, p[1]) - h(p[0] - e, p[1])) / (2 * e)
        gy = (h(p[0], p[1] + e) - h(p[0], p[1] - e)) / (2 * e)
        g = np.array([float(gx), float(gy)])
        step = -lr * g / (np.linalg.norm(g) + 0.4) * 3
        step += noise * rng.normal(size=2)
        q = p + step
        if stop_wall and q[0] < wall_x(q[1]) + 0.01: q[0] = wall_x(q[1]) + 0.01
        if clip: q = np.clip(q, -0.985, 0.985)
        p = q; out.append(p.copy())
    return np.array(out)
