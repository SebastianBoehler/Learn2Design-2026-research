"""Chapters 7-10: schematic terrain (walking, methods), measured waterfall, recap."""
import math, functools
import numpy as np
import skia
from core import *
import data as D
from base import *
from g3d import *
from s3d import *
from ch3d import TE, cam_spline, mkcam, draw_batch, lab3, dot3, poly3, out_back
import terrain as TR

# ---------------------------------------------------------------- schematic paths (deterministic)
@functools.lru_cache(maxsize=None)
def P_(name):
    if name == 'g_main': return TR.descend((0.05, 0.92), steps=70, lr=0.010, seed=1)
    if name == 'g_dip': return TR.descend((0.88, 0.92), steps=70, lr=0.010, seed=2)
    if name == 'g_deep': return TR.descend((0.85, -0.85), steps=90, lr=0.010, seed=3)
    if name == 'g_plat': return TR.descend((-0.12, 0.62), steps=60, lr=0.004, seed=4)
    if name == 'adam': return TR.descend((0.30, 0.95), steps=80, lr=0.010, seed=5)
    if name.startswith('n'):
        k = int(name[1:]); rng = np.random.default_rng(100 + k)
        st = np.array(TR.PL) + rng.normal(0, 0.22, 2) * [1.0, 0.8]
        st[0] = max(st[0], TR.wall_x(st[1]) + 0.05)
        return TR.descend(tuple(st), steps=60, lr=0.008, seed=10 + k)
    if name == 'case6out':
        base = TR.descend((0.62, -0.62), steps=60, lr=0.010, seed=9)
        p = base[-1]; out = [p.copy()]
        rng = np.random.default_rng(9)
        for k in range(40):
            p = p + np.array([-0.02, 0.016]) + rng.normal(0, 0.006, 2); out.append(p.copy())
        return np.array(out)
    if name.startswith('r'):   # restarts
        k = int(name[1:]); rng = np.random.default_rng(300 + k)
        st = rng.uniform([-0.6, -0.2], [0.2, 0.95])
        st[0] = max(st[0], TR.wall_x(st[1]) + 0.05)
        return TR.descend(tuple(st), steps=60, lr=0.010, seed=30 + k)
    raise KeyError(name)

def shake_path(k):
    rng = np.random.default_rng(500 + k)
    p = np.array(P_(f'n{k}')[-1]); out = [p.copy()]
    for i in range(30):
        p = p + rng.normal(0, 0.035, 2); p = np.clip(p, -0.97, 0.97); p[0] = max(p[0], TR.wall_x(p[1]) + 0.02); out.append(p.copy())
    return np.array(out)

def head(path, k):
    n = len(path); f = clamp(k) * (n - 1); i = int(min(f, n - 2)); r = f - i
    return path[i] * (1 - r) + path[i + 1] * r

def sub_path(path, k):
    n = len(path); f = clamp(k) * (n - 1); i = int(min(f, n - 2))
    return np.r_[path[:i + 1], [head(path, k)]]

def ter_keys7():
    return [(CH_START[7], -30, 40, 5.0, 0, 0, 0.05), (S('g3'), -55, 42, 5.0, 0, 0, 0.05),
            (S('g4') + 1.0, -110, 36, 4.9, 0, 0, 0.05), (S('g5') + 1.0, -150, 44, 5.0, 0, 0, 0.05),
            (S('g6'), -175, 46, 5.4, 0, 0, 0.05), (CH_END[7], -230, 44, 5.4, 0, 0, 0.05)]
def ter_keys8():
    return [(CH_START[8], -10, 46, 5.1, 0, 0, 0.05), (S('h3'), -30, 44, 5.1, 0, 0, 0.05),
            (S('h5'), -65, 40, 4.8, 0, 0, 0.05), (S('h6') + 2, -100, 40, 4.9, 0, 0, 0.05),
            (S('t8'), -140, 42, 5.0, 0, 0, 0.05), (CH_END[8], -170, 42, 5.1, 0, 0, 0.05)]
def ter_keys10():
    return [(S('j3') - 1, -20, 44, 5.2, 0, 0, 0.05), (S('j5'), -80, 40, 5.0, 0, 0, 0.05), (CH_END[10], -130, 40, 5.2, 0, 0, 0.05)]

def ter_cam(t, keys, cx=1280):
    az, el, dist, tgt = cam_spline(t, keys)
    return mkcam(az, el, dist * 1.40, tgt, cx=cx, cy=590)

def draw_terrain(c, t, cam, overlay=None, rise=1.0, walls=1.0, a=1.0):
    te = TE()
    img = te.tex_with(overlay)
    b = Batch(); te.add_mesh(b, rise=rise, alpha=a); te.add_walls(b, k=walls * rise, fence=walls * rise)
    if a < 1:
        for k in range(len(b.C)): b.C[k] = b.C[k] * np.array([1, 1, 1, a])
    draw_batch(c, cam, b, img, te.atlas.shape)
    if walls * rise > 0.5:
        Y = 0.9; X = TR.wall_x(Y)
        lab3(c, cam, (X, Y, te.hw(np.array(X), np.array(Y)) + 0.32), 'POWER WALL', a * clamp(walls * rise * 2 - 1), size=14, rgb=STONE, align='center')
    return te

def tex_path(c, uvf, path, rgb=PAPER, w=6.0, a=1.0, dash=None):
    if len(path) < 2: return
    uv = uvf(path)
    poly(c, uv, INK, w + 4, a * 0.6, dash=dash)
    poly(c, uv, rgb, w, a, dash=dash)

def walker(c, cam, te, xy, a, rgb=PAPER, r=8):
    P = np.array([[xy[0], xy[1], float(te.hw(np.array(xy[0]), np.array(xy[1]))) + 0.02]])
    v = visible(cam, P, te.hw)[0]
    dot3(c, cam, P[0], a * max(v, 0.35), r=r, rgb=rgb)
    return P[0]

def grad_arrow(c, cam, te, xy, a, L=0.16):
    e = 1e-3; x, y = xy
    gx = (TR.h(x + e, y) - TR.h(x - e, y)) / (2 * e); gy = (TR.h(x, y + e) - TR.h(x, y - e)) / (2 * e)
    g = -np.array([float(gx), float(gy)]); g = g / (np.linalg.norm(g) + 1e-9)
    pts = np.array([np.array(xy) + g * L * s for s in np.linspace(0, 1, 12)])
    P = path3(te.hw, pts, lift=0.02)
    poly3(c, cam, P, PAPER, 3, a)
    sx, sy, _ = cam.project(P[-2:])
    d = np.array([sx[1] - sx[0], sy[1] - sy[0]]); d /= np.linalg.norm(d) + 1e-9
    nrm = np.array([-d[1], d[0]])
    tip = np.array([sx[1], sy[1]])
    c.drawPath(path_of([tip + d * 6, tip - d * 10 + nrm * 7, tip - d * 10 - nrm * 7], close=True), fill(PAPER, a))
    lab3(c, cam, tuple(P[-1]), 'DOWNHILL', a, size=14, rgb=PAPER, dx=12, dy=-6)

# ======================================================================== CH 7
def ch7(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('g1') - 0.4, None)
    cam = ter_cam(t, ter_keys7())
    rise = out_cubic(ph(t, S('g1') - 0.3, 2.0))
    dim = out_cubic(ph(t, S('g6') - 0.1, 0.6)) * (1 - out_cubic(ph(t, S('t7') - 0.2, 0.6)))
    km = ph(t, S('g2') + 0.2, (E('g2') - S('g2')) + 0.4) if t >= S('g2') else 0.0
    kd = ph(t, S('g3') + 1.6, 3.2) if t >= S('g3') else 0.0
    kg = ph(t, S('g4') + 0.3, 3.0) if t >= S('g4') else 0.0
    kp = ph(t, S('g5') + 0.2, 3.5) if t >= S('g5') else 0.0
    def ov(cc, uvf):
        if km > 0: tex_path(cc, uvf, sub_path(P_('g_main'), km))
        if kd > 0: tex_path(cc, uvf, sub_path(P_('g_dip'), kd))
        if kg > 0: tex_path(cc, uvf, sub_path(P_('g_deep'), kg), rgb=SIGNAL if kg > 0.95 else PAPER)
        if kp > 0: tex_path(cc, uvf, sub_path(P_('g_plat'), kp), w=5)
        if t >= S('g5'):   # plateau highlight ring
            k = out_cubic(ph(t, S('g5'), 0.8))
            ctr = uvf(np.array([TR.PL]))[0]
            pth = skia.Path(); pth.addOval(skia.Rect.MakeXYWH(ctr[0] - 330, ctr[1] - 290, 660, 580))
            cc.drawPath(pth, stroke(PAPER, 4, 0.8 * k, dash=(18, 14)))
    te = draw_terrain(c, t, cam, ov, rise=rise, a=a * (1 - 0.7 * dim))
    if rise > 0.98:
        lab3(c, cam, (0.95, -0.98, te.zfloor), 'SCHEMATIC TERRAIN · MADE-UP SURFACE', a * (1 - dim) * 0.9, size=13, rgb=STONE, align='right', knock=False)
    wa = a * (1 - dim)
    if t < S('g3'):
        xy = head(P_('g_main'), km)
        walker(c, cam, te, xy, wa)
        if t < S('g2') + 0.6: grad_arrow(c, cam, te, xy, wa * out_cubic(ph(t, S('g1') + 1.5, 0.5)))
    if kd > 0 or (t >= S('g3') and t < S('g4') + 4):
        xy = head(P_('g_dip'), kd); P = walker(c, cam, te, xy, wa * win(t, S('g3') + 1.4, None))
        if kd >= 1:
            sx, sy = cam.p2(*P)
            circle(c, sx, sy, 26 + 4 * math.sin(t * 4), PAPER, a=wa * 0.8, w=1.6)
            lab3(c, cam, tuple(P), 'STUCK · UPHILL EVERY WAY', wa * win(t, S('g3') + 4.6, S('g4') + 3), size=14, dx=30)
    if kg > 0:
        xy = head(P_('g_deep'), kg); P = walker(c, cam, te, xy, wa, rgb=SIGNAL if kg > 0.95 else PAPER)
        if kg >= 1: lab3(c, cam, tuple(P), 'DEEP BASIN', wa * win(t, S('g4') + 3.2, S('g6')), size=14, rgb=SIGNAL, dx=16)
    if kp > 0:
        xy = head(P_('g_plat'), kp); P = walker(c, cam, te, xy, wa)
        lab3(c, cam, (TR.PL[0], TR.PL[1], te.hw(np.array(TR.PL[0]), np.array(TR.PL[1])) + 0.05), 'PLATEAU', wa * win(t, S('g5') + 0.6, S('g6')), size=14, align='center', dy=-30)
    # g6 / g7 overlays (MEASURED)
    if dim > 0 and (t < S('g7') or D.LINE):
        bx0, by0, bx1, by1 = 860, 230, 1780, 700
        if t < S('g7'):
            oa = dim * win(t, S('g6'), S('g7') - 0.3)
            fam = [('reflectivity', D.FAM.get('rel1e-6:reflectivity')), ('tuning', D.FAM.get('rel1e-6:tuning')),
                   ('length', D.FAM.get('rel1e-6:length')), ('mass', D.FAM.get('rel1e-6:mass')),
                   ('laser power', D.FAM.get('rel1e-6:power')), ('squeeze level', D.FAM.get('rel1e-6:db')), ('squeeze angle', D.FAM.get('rel1e-6:angle'))]
            text(c, 'EVERY KNOB OF ONE FAMILY × (1 + 0.000001) · CASE 6', bx0, by0, 'mono', 16, STONE, alpha=oa, tracking=1)
            text(c, f'start: loss {D.SIM_BASE:+.3f}', bx0, by0 + 34, 'mono', 16, STONE, alpha=oa, tracking=1)
            for k, (nm, v) in enumerate(fam):
                y = by0 + 90 + k * 56
                kk = out_cubic(ph(t, S('g6') + 0.6 + k * 0.25, 0.5))
                text(c, nm.upper(), bx0, y + 20, 'mono', 17, PAPER, alpha=oa * kk, tracking=1)
                dv = v - D.SIM_BASE
                wbar = min(dv / 5.0, 1) * 560 * kk
                rect(c, bx0 + 230, y, max(wbar, 2), 26, PAPER if dv > 0.01 else STONE, a=oa * kk)
                text(c, f'{v:+.3f}' if dv > 0.01 else 'no change', bx0 + 240 + max(wbar, 2), y + 20, 'mono', 16, PAPER if dv > 0.01 else STONE, alpha=oa * kk, tracking=1)
        else:
            oa = dim * win(t, S('g7'), S('t7') - 0.2)
            L_ = sorted(D.LINE)
            ts = np.array([p[0] for p in L_]); ls = np.array([p[1] for p in L_])
            lo, hi = min(-0.1, ls.min() - 0.1), ls.max() + 0.2
            def X(v): return lerp(bx0 + 40, bx1 - 40, (v - ts.min()) / (ts.max() - ts.min()))
            def Y(v): return lerp(by1 - 30, by0 + 60, (v - lo) / (hi - lo))
            line(c, bx0 + 40, by1 - 30, bx1 - 40, by1 - 30, STONE, 1.2, oa)
            text(c, 'STRAIGHT LINE BETWEEN TWO REAL DESIGNS · SAME LAYOUT (CASE 5) · EACH DOT = 1 SIMULATION', bx0, by0, 'mono', 15, STONE, alpha=oa, tracking=1)
            k = out_cubic(ph(t, S('g7') + 0.4, 2.0))
            poly(c, np.c_[X(ts), Y(ls)], PAPER, 2.4, oa, upto=k)
            for tv, lv, fz in L_:
                if (tv - ts.min()) / (ts.max() - ts.min()) <= k + 1e-3:
                    if fz: circle(c, X(tv), Y(lv), 5, SIGNAL if lv < 0 else PAPER, a=oa)
                    else: circle(c, X(tv), Y(lv), 5.5, STONE, a=oa, w=1.6)
            la = [p for p in L_ if p[0] == 0.0][0][1]; lc = [p for p in L_ if p[0] == 1.0][0][1]
            for tv, lv, nm in ((0.0, la, 'N DESIGN'), (1.0, lc, 'BETTER DESIGN')):
                text(c, f'{nm} {lv:+.3f}', X(tv), Y(lv) + 36, 'mono', 15, PAPER, alpha=oa, tracking=1, align='center')
            pk = max(L_, key=lambda p: p[1])
            text(c, f'RIDGE {pk[1]:+.2f}', X(pk[0]), Y(pk[1]) - 16, 'mono', 15, PAPER, alpha=oa * clamp(k * 2 - 1), tracking=1, align='center')
    # text column
    if t < S('g2') - 0.05:
        cue_head(c, t, 'g1', ['Walk downhill,', 'blind.'])
        term(c, t, 'gradient', 'the slope under your feet: which way is downhill, and how steep', S('g1') + 2.6, S('g2') - 0.3)
        bkey = 'SCHMAP'
    elif t < S('g3') - 0.05:
        cue_head(c, t, 'g2', ['Step, simulate,', 'repeat.'])
        bkey = 'SCHMAP'
    elif t < S('g4') - 0.05:
        cue_head(c, t, 'g3', ['The start', 'decides the end.'])
        term(c, t, 'local minimum', 'low ground where every direction leads uphill', S('g3') + 3.6, S('g4') - 0.3)
        bkey = 'SCHMAP'
    elif t < S('g5') - 0.05:
        cue_head(c, t, 'g4', ['Another start:', 'a deep basin.'])
        term(c, t, 'basin', 'a low region a walker settles into', S('g4') + 1.4, S('g5') - 0.3)
        bkey = 'SCHMAP'
    elif t < S('g6') - 0.05:
        cue_head(c, t, 'g5', ['Plateaus give', 'no direction.'])
        term(c, t, 'plateau', 'wide, nearly flat ground: little slope to follow', S('g5') + 1.2, S('g6') - 0.3)
        bkey = 'SCHMAP'
    elif t < S('g7') - 0.05:
        cue_head(c, t, 'g6', ['Cliffs and', 'flats.'])
        bkey = 'FAM'
    else:
        cue_head(c, t, 'g7', ['Ridges between', 'good designs.'], hold_to=S('t7'))
        bkey = 'LINE'
    ka = takeaway(c, t, 7)
    badge(c, bkey, a * (1 - ka))

# ======================================================================== CH 8
LEDGER = [
    ('h1', 'Random search', '4.8', 'organizers’ baseline'),
    ('h2', 'Adam · one walker', '1.1', 'organizers’ baseline'),
    ('h4', 'N · donors + 16 walkers', '0.179', 'ours, Round 2'),
    ('h5', 'Polishers (quasi-Newton, Newton)', 'gain 0.001–0.016', 'vs Adam’s own 0.03–0.08'),
    ('h6', 'Shakers (unfreeze, even steps)', '+0.064 · +3.7', 'worse than N'),
    ('h7', 'Population · restarts', '1.43–3.17 · −0.011', 'no real gain'),
]
def ledger(c, t, a):
    y0 = 450
    text(c, 'MEASURED SCORES  ·  LOWER IS BETTER', MX, y0 - 34, 'mono', 15, STONE, alpha=a * out_cubic(ph(t, S('h1'), 0.4)), tracking=1)
    cur = cue_at(t)
    for k, (cid, nm, v, note) in enumerate(LEDGER):
        kk = out_cubic(ph(t, S(cid) + 0.3, 0.4))
        if kk <= 0: continue
        active = cur == cid
        y = y0 + k * 52
        col = PAPER if active else STONE
        text(c, nm, MX, y + (1 - kk) * 8, 'sans', 21, col, alpha=a * kk)
        text(c, v, MX + 590, y + (1 - kk) * 8, 'mono', 20, col, alpha=a * kk, align='right', tracking=1)
        text(c, note, MX, y + 22 + (1 - kk) * 8, 'mono', 12, STONE, alpha=a * kk * 0.85, tracking=1)

def ch8(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('h1') - 0.4, None)
    cam = ter_cam(t, ter_keys8())
    te = TE()
    rng = np.random.default_rng(42)
    rnd = rng.uniform(-0.95, 0.95, (70, 2))
    rnd = np.array([p for p in rnd if np.hypot(*(p - np.array(TR.VA))) > 0.3])[:56]
    k_adam = ph(t, S('h2') + 0.3, 2.8) if t >= S('h2') else 0.0
    k_drop = out_cubic(ph(t, S('h3') + 2.6, 1.2)) if t >= S('h3') else 0.0
    k_n = ph(t, S('h3') + 4.2, 3.6) if t >= S('h3') else 0.0
    k_sh = ph(t, S('h6') + 0.2, 3.0) if t >= S('h6') else 0.0
    k_out = ph(t, S('h6') + 2.4, 2.6) if t >= S('h6') else 0.0
    k_r = ph(t, S('h7') + 0.2, 2.2) if t >= S('h7') else 0.0
    def ov(cc, uvf):
        if k_adam > 0: tex_path(cc, uvf, sub_path(P_('adam'), k_adam), w=5)
        if k_n > 0:
            for i in range(16): tex_path(cc, uvf, sub_path(P_(f'n{i}'), k_n), w=3.5, a=0.9)
        if k_sh > 0:
            for i in range(0, 16, 2): tex_path(cc, uvf, sub_path(shake_path(i), k_sh), w=3, a=0.75, dash=(10, 8))
        if k_out > 0: tex_path(cc, uvf, sub_path(P_('case6out'), k_out), rgb=SIGNAL, w=4, dash=(12, 8))
        if k_r > 0:
            for i in range(4): tex_path(cc, uvf, sub_path(P_(f'r{i}'), k_r), w=3.5, a=0.8)
    draw_terrain(c, t, cam, ov, a=a)
    # h1 random rain (persist faintly)
    if t >= S('h1'):
        n = int(count(t, S('h1') + 0.3, 2.4, len(rnd)))
        fa = a * (1 - 0.6 * out_cubic(ph(t, S('h2'), 0.6)))
        P = path3(te.hw, rnd[:n], lift=0.015)
        vis = visible(cam, P, te.hw) if n else []
        for i in range(n):
            inf = rnd[i][0] < TR.wall_x(rnd[i][1])
            x, y = cam.p2(*P[i])
            if inf:
                line(c, x - 4, y - 4, x + 4, y + 4, STONE, 1.4, fa * vis[i]); line(c, x - 4, y + 4, x + 4, y - 4, STONE, 1.4, fa * vis[i])
            else: circle(c, x, y, 3.4, PAPER, a=fa * vis[i])
    if k_adam > 0 and t < S('h3') + 2: walker(c, cam, te, head(P_('adam'), k_adam), a * win(t, S('h2'), S('h3') + 1.6))
    # h3 donors fall
    if t >= S('h3') + 2.4:
        for i in range(16):
            st = P_(f'n{i}')[0]
            zt = float(te.hw(np.array(st[0]), np.array(st[1])))
            dk = out_cubic(ph(t, S('h3') + 2.6 + i * 0.04, 0.8))
            xy = head(P_(f'n{i}'), k_n) if k_n > 0 else st
            if k_sh > 0 and i % 2 == 0: xy = head(shake_path(i), k_sh)
            z = float(te.hw(np.array(xy[0]), np.array(xy[1]))) + 0.02 + (1 - dk) * 0.8
            P = np.array([[xy[0], xy[1], z]])
            v = visible(cam, P, te.hw)[0] if dk >= 1 else 1.0
            dot3(c, cam, P[0], a * dk * max(v, 0.35), r=5)
    if t >= S('h4') + 0.8:
        lab3(c, cam, (TR.PL[0], TR.PL[1], te.hw(np.array(TR.PL[0]), np.array(TR.PL[1])) + 0.06), 'N SETTLES HERE · PLATEAU', a * win(t, S('h4') + 0.8, S('h6')), size=14, align='center', dy=-34)
    if t >= S('h5'):   # polish micro-loops
        pa = a * win(t, S('h5') + 0.2, S('h6') + 0.4)
        for i in range(0, 16, 3):
            ctr = P_(f'n{i}')[-1]
            ang = np.linspace(0, 2 * np.pi, 24) + t * 3
            pts = ctr + 0.018 * np.c_[np.cos(ang), np.sin(ang)]
            poly3(c, cam, path3(te.hw, pts, lift=0.02), PAPER, 1.4, pa)
    if k_out > 0:
        P = walker(c, cam, te, head(P_('case6out'), k_out), a, rgb=SIGNAL, r=6)
        lab3(c, cam, tuple(P), 'CASE 6: −0.305 → ≈ +0.1', a * win(t, S('h6') + 3.0, S('h7')), size=14, rgb=PAPER, dx=14)
    if t >= S('h7'):   # population cloud
        prng = np.random.default_rng(77)
        cloud = np.array(TR.PL) + prng.normal(0, 0.28, (40, 2))
        cloud = np.clip(cloud, -0.97, 0.97)
        ca = a * win(t, S('h7') + 0.1, S('t8') + 0.5)
        P = path3(te.hw, cloud, lift=0.015); vis = visible(cam, P, te.hw)
        for i in range(40):
            x, y = cam.p2(*P[i])
            if i % 6: line(c, x - 4, y - 4, x + 4, y + 4, STONE, 1.3, ca * vis[i]); line(c, x - 4, y + 4, x + 4, y - 4, STONE, 1.3, ca * vis[i])
            else: circle(c, x, y, 3.4, PAPER, a=ca * vis[i])
    if t >= S('t8') - 0.3:   # untouched deep basin
        za = float(te.hw(np.array(TR.VA[0]), np.array(TR.VA[1])))
        sx, sy = cam.p2(TR.VA[0], TR.VA[1], za)
        k = out_cubic(ph(t, S('t8') - 0.3, 0.6))
        circle(c, sx, sy, 30 + 5 * math.sin(t * 3), SIGNAL, a=a * k * 0.9, w=2)
        lab3(c, cam, (TR.VA[0], TR.VA[1], za), 'DEEP BASIN · NOT REACHED', a * k, size=14, rgb=SIGNAL, dx=40, dy=-10)
    ledger(c, t, a * (1 - 0.0))
    heads = {'h1': ['Random', 'search.'], 'h2': ['One walker:', 'Adam.'], 'h3': ['N: start from', 'donors.'], 'h4': ['Nearest basin,', 'fast.'],
             'h5': ['Polish', 'in place.'], 'h6': ['Shake', 'things loose.'], 'h7': ['Populations,', 'restarts.']}
    cur = cue_at(t)
    if cur in heads:
        cue_head(c, t, cur, heads[cur], size=56, y=250, hold_to=S('t8') if cur == 'h7' else None)
    if cur == 'h3': term(c, t, 'donor', 'a good design borrowed from a library of ~30,000, used as a start', S('h3') + 2.2, S('h4') - 0.3, y=860)
    ka = takeaway(c, t, 8)
    badge(c, 'MAPSC', a * (1 - ka))

# ======================================================================== CH 9 (MEASURED waterfall)
def ch9(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('i1') - 0.4, None)
    keys = [(S('i1') - 1, -25, 26, 5.0, 0, 0, 0.0), (S('i2') + 1, -55, 30, 5.0, 0, 0, 0.0), (S('i3'), -75, 28, 5.1, 0, 0, 0.0),
            (S('i4'), -95, 24, 5.2, 0, 0, 0.0), (CH_END[9], -140, 26, 5.2, 0, 0, 0.0)]
    az, el, dist, tgt = cam_spline(t, keys)
    cam = mkcam(az, el, dist * 1.22, tgt, cx=1270, cy=560)
    dimk = out_cubic(ph(t, S('i3') + 0.2, 0.6))
    wa = a * (1 - 0.75 * dimk - 0.17 * (out_cubic(ph(t, S('i4'), 0.6)) if t >= S('i4') else 0))
    ZS_ = 0.42
    def X(f): return lerp(-1.0, 1.0, (np.log10(f) - math.log10(20)) / (math.log10(5000) - math.log10(20)))
    xs = X(D.FREQ)
    curves = [(k, D.PLATEAU[k]) for k in range(len(D.PLATEAU))]
    nP = len(curves)
    ys = {k: lerp(0.85, -0.45, k / (nP - 1)) for k in range(nP)}
    yc6 = -0.85
    # zero plane (Voyager)
    zp = np.array([[-1, -1, 0], [1, -1, 0], [1, 1, 0], [-1, 1, 0]], float)
    sx, sy, _ = cam.project(zp)
    c.drawPath(path_of(np.c_[sx, sy], close=True), fill(PAPER, 0.05 * wa))
    poly(c, np.c_[sx, sy][[0, 1, 2, 3, 0]], STONE, 1.0, wa, dash=(6, 6))
    lab3(c, cam, (1, 1, 0), '0 = VOYAGER', wa, size=14, rgb=STONE, dx=10, knock=False)
    # mid band marker (>= 190 Hz) on the plane edge
    xm = X(190.0)
    poly3(c, cam, [(xm, -1, 0), (xm, 1, 0)], STONE, 1.2, wa, dash=(3, 5))
    lab3(c, cam, (xm, -1, 0), '190 Hz', wa, size=13, rgb=STONE, align='center', dy=24, knock=False)
    for f, lab in ((20, '20 Hz'), (5000, '5 kHz')):
        lab3(c, cam, (X(f), -1, 0), lab, wa, size=13, rgb=STONE, align='center', dy=24, knock=False)
    items = [(ys[k], cv, False, k) for k, cv in curves]
    if t >= S('i2'): items.append((yc6, D.CASE6, True, 99))
    items.sort(key=lambda r: -cam.project(np.array([[0, r[0], 0]]))[2][0])
    for y, cv, is6, k in items:
        kk = out_cubic(ph(t, (S('i2') + 0.3) if is6 else (S('i1') + 0.1 + 0.07 * k), 0.8))
        if kk <= 0: continue
        z = cv * ZS_ * kk
        tp = np.c_[xs, np.full(50, y), z]; bp = np.c_[xs, np.full(50, y), np.zeros(50)]
        tx, ty, _ = cam.project(tp); bx, by, _ = cam.project(bp)
        poly_ = np.r_[np.c_[tx, ty], np.c_[bx, by][::-1]]
        c.drawPath(path_of(poly_, close=True), fill(INK, 0.80 * wa))
        if is6:
            neg = cv < 0
            c.drawPath(path_of(poly_, close=True), fill(SIGNAL, 0.16 * wa))
            poly(c, np.c_[tx, ty], SIGNAL, 2.6, wa)
        else:
            c.drawPath(path_of(poly_, close=True), fill(PAPER, 0.06 * wa))
            poly(c, np.c_[tx, ty], PAPER, 1.5, wa * 0.9)
    if t >= S('i1') + 1.0:
        lab3(c, cam, (1.0, ys[0], float(D.PLATEAU[0][-1]) * ZS_), '11 TYPICAL N DESIGNS', wa * win(t, S('i1') + 1.0, None), size=14, dx=12)
    if t >= S('i2') + 1.2:
        lab3(c, cam, (1.0, yc6, float(D.CASE6[-1]) * ZS_), 'CASE 6 · DEEP BASIN', wa * win(t, S('i2') + 1.2, None), size=14, rgb=SIGNAL, dx=12)
    # left column numbers
    if t < S('i3') - 0.05:
        bignum(c, fmt_signed(D.MID_N), MX, 560, t, S('i1') + 1.6, None, size=96)
        sub(c, 'typical N · average above 190 Hz', MX, 600, t, S('i1') + 1.8, None, size=24)
        if t >= S('i2'):
            bignum(c, fmt_signed(D.MID_C6), MX, 700, t, S('i2') + 1.0, None, size=96, rgb=SIGNAL)
            sub(c, 'case 6 · average above 190 Hz', MX, 740, t, S('i2') + 1.2, None, size=24)
    # i3 brackets
    if t >= S('i3') and t < S('i4'):
        ba = a * win(t, S('i3') + 0.1, S('i4') - 0.3)
        y0 = 260; sc_ = 300
        def Yb(v): return y0 + (0.5 - v) * sc_
        bx = 1150
        line(c, bx, Yb(D.MID_N), bx, Yb(D.MID_C6), PAPER, 3, ba, upto=out_cubic(ph(t, S('i3') + 0.3, 0.8)))
        for v in (D.MID_N, D.MID_C6): line(c, bx - 14, Yb(v), bx + 14, Yb(v), PAPER, 2, ba)
        text(c, f'GAP {D.GAP:.2f}', bx + 30, (Yb(D.MID_N) + Yb(D.MID_C6)) / 2 + 8, 'mono', 26, PAPER, alpha=ba, tracking=1)
        text(c, '= 10× quieter', bx + 30, (Yb(D.MID_N) + Yb(D.MID_C6)) / 2 + 42, 'mono', 18, STONE, alpha=ba, tracking=1)
        text(c, f'TYPICAL N {D.MID_N:+.3f}', bx - 24, Yb(D.MID_N) + 6, 'mono', 16, PAPER, alpha=ba, tracking=1, align='right')
        text(c, f'CASE 6 {D.MID_C6:+.3f}', bx - 24, Yb(D.MID_C6) + 6, 'mono', 16, SIGNAL, alpha=ba, tracking=1, align='right')
        bx2 = 1520; ks = out_cubic(ph(t, S('i3') + 2.6, 0.8))
        line(c, bx2, Yb(D.MID_N), bx2, Yb(D.MID_N - D.SQUEEZE_CEIL * ks), STONE, 3, ba)
        for v in (D.MID_N, D.MID_N - D.SQUEEZE_CEIL * ks): line(c, bx2 - 14, Yb(v), bx2 + 14, Yb(v), STONE, 2, ba)
        text(c, f'PERFECT SQUEEZING ≤ {D.SQUEEZE_CEIL:.2f}', bx2 + 30, Yb(D.MID_N - 0.25) + 8, 'mono', 18, STONE, alpha=ba * ks, tracking=1)
        text(c, 'polishing cannot close the gap', bx2 + 30, Yb(D.MID_N - 0.25) + 36, 'mono', 14, STONE, alpha=ba * ks, tracking=1)
    # i4 race
    if t >= S('i4') and t < S('i5'):
        ra = a * win(t, S('i4') + 0.1, S('i5') - 0.3)
        x0, y0, x1, y1 = 900, 260, 1700, 680
        def Xr(m): return lerp(x0, x1, (m - 15) / 45)
        def Yr_(v): return lerp(y1, y0, (v + 0.45) / 1.0)
        rect(c, x0 - 70, y0 - 70, x1 - x0 + 290, y1 - y0 + 130, INK, a=0.85 * ra)
        for v in (0.5, -0.4):
            line(c, x0 - 10, Yr_(v), x1, Yr_(v), HAIR, 1, ra)
            text(c, f'{v:+.1f}', x0 - 18, Yr_(v) + 5, 'mono', 14, STONE, alpha=ra, align='right', tracking=1)
        text(c, 'LOWER = BETTER', x0 - 18, y1 + 30, 'mono', 14, STONE, alpha=ra, align='right', tracking=1)
        line(c, x0, Yr_(0), x1, Yr_(0), STONE, 1.2, ra, dash=(6, 6))
        text(c, '0 = VOYAGER', x1 + 12, Yr_(0) - 8, 'mono', 14, STONE, alpha=ra, tracking=1)
        for m in (15, 30, 60):
            text(c, f'{m} min', Xr(m), y1 + 30, 'mono', 15, STONE, alpha=ra, align='center', tracking=1)
        for k, (nm, vals) in enumerate(D.RACE.items()):
            kk = out_cubic(ph(t, S('i4') + 0.3 + k * 0.4, 1.0))
            pts = [(Xr(m), Yr_(v)) for m, v in zip((15, 30, 60), vals)]
            col = PAPER if nm == 'N (ours)' else STONE
            poly(c, pts, col, 2.4, ra, upto=kk)
            for (xx, yy), v in zip(pts, vals):
                circle(c, xx, yy, 5, SIGNAL if v < 0 else col, a=ra * kk)
            text(c, f'{nm.upper()}  {vals[-1]:+.2f}', pts[-1][0] + 14, pts[-1][1] + (14 if nm == 'Rank 2' else 5), 'mono', 15, col, alpha=ra * kk, tracking=1)
        text(c, 'MEAN BEST LOSS AFTER 15 / 30 / 60 MIN (OFFICIAL CHECKPOINTS)', x0, y0 - 30, 'mono', 14, STONE, alpha=ra, tracking=1)
    if t >= S('i5'):
        ra = a * win(t, S('i5') + 0.1, None)
        for k, (rd, sc, rk, of) in enumerate((('ROUND 2', f'{D.R2["score"]:.6f}', D.R2['rank'], D.R2['of']), ('ROUND 3', f'{D.R3["score"]:.3f}', D.R3['rank'], D.R3['of']))):
            kk = out_cubic(ph(t, S('i5') + 0.2 + k * 2.6, 0.5))
            x = 900 + k * 420; y = 300
            rect(c, x, y, 380, 260, PAPER, a=ra * kk, sw=1.4)
            text(c, rd, x + 24, y + 44, 'mono', 18, STONE, alpha=ra * kk, tracking=2)
            text(c, sc, x + 24, y + 130, 'monol', 56, PAPER, alpha=ra * kk)
            text(c, f'rank {rk} of {of}', x + 24, y + 200, 'mono', 24, PAPER, alpha=ra * kk, tracking=1)
    heads = {'i1': ['Pitch by pitch:', 'a plateau.'], 'i2': ['One design', 'went deep.'], 'i3': ['Not polish:', 'a different basin.'],
             'i4': ['Decided', 'early.'], 'i5': ['Where we', 'stand.']}
    cur = cue_at(t)
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('t9') if cur == 'i5' else None)
    bkey = {'i1': 'MEAS', 'i2': 'MEAS', 'i3': 'MEAS', 'i4': 'OFF', 'i5': 'OFF'}.get(cur, 'OFF')
    ka = takeaway(c, t, 9)
    badge(c, bkey, a * (1 - ka))

# ======================================================================== CH 10
def ch10(c, t):
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    a = win(t, S('j1') - 0.4, None)
    if t < S('j3') - 0.2:
        la = a * win(t, S('j1') - 0.3, S('j3') - 0.5)
        # big ladder, steps light with the voice
        n_lit = 4 if t < S('j2') else 9
        nl = int(clamp((t - S('j1')) / (E('j1') - S('j1')) * 4 + 0.999, 0, 4)) if t < S('j2') else 4 + int(clamp((t - S('j2')) / (E('j2') - S('j2')) * 5 + 0.999, 0, 5))
        for i in range(1, 10):
            x = MX + 40 + (i - 1) * 186; y = 900 - i * 66
            lit = i <= nl
            col = PAPER if lit else HAIR
            line(c, x, y, x + 178, y, col, 3 if lit else 1.4, la)
            line(c, x, y, x, y + 66, HAIR, 1, la)
            text(c, f'{i:02d}', x, y - 16, 'mono', 15, col if lit else STONE, alpha=la, tracking=1)
            ws = wrap(SHORT[i], 'sans', 21, 172)
            for k, l in enumerate(ws): text(c, l, x + 2, y + 28 + k * 24, 'sans', 21, col if lit else STONE, alpha=la)
        cue_head(c, t, 'j1' if t < S('j2') - 0.05 else 'j2', ['Climb back', 'up the ladder.'], size=60, y=250, hold_to=S('j3') - 0.2)
        badge(c, None)
        return
    cam = ter_cam(t, ter_keys10())
    te = TE()
    rng = np.random.default_rng(2026)
    ring = rng.uniform(-0.92, 0.92, (28, 2))
    ring = np.array([p if p[0] > TR.wall_x(p[1]) + 0.05 else np.array([TR.wall_x(p[1]) + 0.1, p[1]]) for p in ring])
    deep = TR.descend((0.78, -0.62), steps=60, lr=0.010, seed=11)
    kd = ph(t, S('j3') + 2.4, 3.0)
    def ov(cc, uvf):
        if kd > 0: tex_path(cc, uvf, sub_path(deep, kd), rgb=SIGNAL if kd > 0.9 else PAPER, w=5)
    ea = a * (1 - out_cubic(ph(t, S('t10') - 0.4, 0.8)))
    draw_terrain(c, t, cam, ov, a=ea)
    n = int(count(t, S('j3') + 0.4, 1.8, len(ring)))
    P = path3(te.hw, ring[:n], lift=0.02); vis = visible(cam, P, te.hw) if n else []
    for i in range(n): dot3(c, cam, P[i], ea * max(vis[i], 0.3), r=4.2)
    if kd > 0: walker(c, cam, te, head(deep, kd), ea, rgb=SIGNAL if kd > 0.9 else PAPER)
    if t < S('j4') - 0.05:
        cue_head(c, t, 'j3', ['The lever:', 'the start.'], size=60)
        badge(c, 'SCHMAP', ea)
    elif t < S('j5') - 0.05:
        cue_head(c, t, 'j4', ['Wider starts', 'already help.'], size=60)
        ba = a * win(t, S('j4') + 0.2, S('j5') - 0.3)
        rows = [("N's own 16 starts", D.STARTS['own'], STONE), ('wider pool of starts', D.STARTS['pool'], PAPER), ('N after the full 4 h', D.STARTS['n4h'], STONE)]
        text(c, 'BEST LOSS AFTER 200 STEPS · MEAN OF 5 CASES · SHORTER IS BETTER', MX, 470, 'mono', 14, STONE, alpha=ba, tracking=1)
        for k, (nm, v, col) in enumerate(rows):
            kk = out_cubic(ph(t, S('j4') + 0.4 + k * 0.3, 0.6))
            y = 510 + k * 64
            text(c, nm, MX, y + 18, 'sans', 21, col, alpha=ba * kk)
            rect(c, MX + 260, y, 360 * v / 0.6 * kk, 26, col, a=ba * kk)
            text(c, f'{v:.3f}', MX + 270 + 360 * v / 0.6 * kk, y + 20, 'mono', 17, col, alpha=ba * kk, tracking=1)
        badge(c, 'REPO', ba)
    elif t < S('t10') - 0.05:
        cue_head(c, t, 'j5', ['15 October 2026', 'Anywhere on Earth.'], size=60)
        sub(c, 'final submission deadline', MX, 470, t, S('j5') + 0.5, S('t10') - 0.3, size=26)
        badge(c, 'RULE', a)
    else:
        k = out_expo(ph(t, S('t10') - 0.1, 0.8))
        headline(c, ['Find the deep basin first,', 'by starting smarter.'], MX, 470, t, S('t10') - 0.05, None, size=84)
        ladder(c, 10, t, S('t10') + 0.4, x0=MX, y_base=990, step_w=166, step_h=34, a=a * out_cubic(ph(t, S('t10') + 0.4, 0.6)), size=16, anim=True)
        text(c, 'LEARN2DESIGN · A LESSON FROM ZERO', W - MX, 1010, 'mono', 15, STONE, alpha=a * out_cubic(ph(t, S('t10') + 1.6, 0.6)), align='right', tracking=2)
