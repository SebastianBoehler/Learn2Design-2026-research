"""Chapter 12-13 inserts, part 2: learning rate, the canyon (momentum), a broken slope (measured), three ways to get a direction."""
import math
import numpy as np
import skia
from core import *
from base import *
from parts import arrow, heavy, GOLD
import descent_math as M
from ch_descent import fr

# ======================================================================== 12 · how far to step
def rate(c, t):
    a = win(t, S('x12h') - 0.2, S('x12i') - 0.3)
    k = out_cubic(ph(t, S('x12h') + 0.5, 0.5))
    x = MX
    for s_, col in (('new = old −', PAPER), ('rate', OURS), ('×', PAPER), ('slope', GOLD)):
        x += text(c, s_, x, 520, 'mono', 34, col, alpha=a * k) + 18
    text(c, 'the learning rate', MX, 570, 'sans', 28, OURS, alpha=a * k)
    ks = fr(t, 'x12h', 0.20, 0.92)
    for i, (name, lr, n) in enumerate(M.LR_CASES):
        x0, y0, w, h = 700 + i * 380, 340, 350, 360
        def X(u): return x0 + (u + 1.25) / 2.5 * w
        def Y(v): return y0 + h - v / 1.6 * h
        rect(c, x0, y0, w, h, HAIR, a=a, sw=1.2)
        uu = np.linspace(-1.25, 1.25, 120); poly(c, np.c_[X(uu), Y(uu ** 2)], STONE, 2.6, a)
        it = M.lr_run(lr, n); m = int(round(ks * n))
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, y0, w, h))
        pts = np.c_[X(it[:m + 1]), Y(it[:m + 1] ** 2)]
        if m > 0: poly(c, pts, OURS, 3, a)
        for j, q in enumerate(pts): circle(c, q[0], q[1], 8 if j == 0 else 6, PAPER if j == 0 else OURS, a=a)
        c.restore()
        text(c, name, x0 + w / 2, y0 - 22, 'sans', 28, PAPER, alpha=a, align='center')
        note = {0: f'still {abs(it[-1]):.2f} away', 1: 'overshoots, grows', 2: f'lands in {n} steps'}[i]
        text(c, note, x0 + w / 2, y0 + h + 40, 'mono', 19, STONE, alpha=a * (ks > 0.6), align='center', tracking=1)
    cue_head(c, t, 'x12h', ['Step size.'], size=60, y=250)

# ======================================================================== 12 · the canyon: zigzag vs glide
def canyon(c, t):
    a = win(t, S('x12i') - 0.2, S('g3') - 0.3)
    ks = fr(t, 'x12i', 0.14, 0.88)
    n = int(round(ks * 40))
    for i, (path, title, sub, col) in enumerate(((M.CANYON_GD, 'plain steps', 'zigzags across the walls', PAPER),
                                                 (M.CANYON_MOM, 'with momentum', 'a heavy ball: glides', OURS))):
        x0, y0, w, h = 700 + i * 580, 380, 530, 340
        cx, cy, sc = x0 + w / 2, y0 + h / 2, 78
        def Q(p): return (cx + sc * p[0], cy - sc * p[1])
        rect(c, x0, y0, w, h, HAIR, a=a, sw=1.2)
        c.save(); c.clipRect(skia.Rect.MakeXYWH(x0, y0, w, h))
        for m_ in (0.08, 0.25, 0.55, 1.0, 1.8):
            L = m_ * M.LC(M.PC0)
            rw, rs = sc * math.sqrt(2 * L / 0.02), sc * math.sqrt(2 * L / 1.0)
            c.save(); c.translate(cx, cy); c.rotate(18)
            c.drawOval(skia.Rect.MakeLTRB(-rw, -rs, rw, rs), stroke(HAIR, 1.6, a)); c.restore()
        pts = np.array([Q(p) for p in path[:n + 1]])
        if n > 0: poly(c, pts, col, 3, a)
        for j, q in enumerate(pts): circle(c, q[0], q[1], 7 if j in (0, n) else 3.6, PAPER if j == 0 else col, a=a)
        c.restore()
        text(c, title, x0, y0 - 22, 'sans', 28, PAPER, alpha=a)
        text(c, f'step {n}', x0 + w, y0 - 22, 'mono', 20, STONE, alpha=a, align='right', tracking=1)
        text(c, sub, x0, y0 + h + 40, 'mono', 19, STONE, alpha=a, tracking=1)
    text(c, 'start', 700 + 265 + 78 * M.PC0[0] + 12, 380 + 170 - 78 * M.PC0[1] + 4, 'mono', 17, STONE, alpha=a, tracking=1)
    text(c, 'Adam also gives every knob its own step size', 700, 800, 'mono', 19, OURS, alpha=a * fr(t, 'x12i', 0.78, 0.95, out_cubic), tracking=1)
    cue_head(c, t, 'x12i', ['The canyon.'], size=60, y=250)

# ======================================================================== 12 · a broken slope (MEASURED: gradient-DE diagnosis)
def broken(c, t):
    a = win(t, S('x12w') - 0.2, S('g6') - 0.3)
    rng = np.random.default_rng(12)
    g = rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 90)
    bad = rng.permutation(200)[:168]                          # 84 % of the entries
    rank = np.full(200, 10 ** 6); rank[bad] = np.arange(168)   # order in which entries turn into "not a number"
    x0, x1, yz = 800, 1780, 560; bw = (x1 - x0) / 200
    kb = fr(t, 'x12w', 0.05, 0.22, out_cubic); kn = fr(t, 'x12w', 0.30, 0.70, inout_cubic)
    nbad = int(168 * kn)
    for i in range(200):
        xx = x0 + i * bw
        if rank[i] < nbad:
            r_ = 5; cxx = xx + bw * 0.35
            line(c, cxx - r_, yz - r_, cxx + r_, yz + r_, STONE, 1.6, a); line(c, cxx - r_, yz + r_, cxx + r_, yz - r_, STONE, 1.6, a)
        else:
            h = g[i] * 120 * kb
            rect(c, xx, yz - h if h > 0 else yz, bw * 0.7, abs(h), OURS, a=a * 0.9)
    line(c, x0, yz, x1, yz, HAIR, 1.2, a)
    text(c, '200 slopes at one step', x0, 380, 'mono', 20, STONE, alpha=a * kb, tracking=1)
    text(c, '×  = not a number', x1, 380, 'mono', 20, STONE, alpha=a * (kn > 0), align='right', tracking=1)
    heavy(c, f'{84.0 * kn:.0f}%', MX, 520, 150, PAPER, a=a * (kn > 0))
    text(c, 'of the slope entries', MX, 580, 'sans', 28, STONE, alpha=a * (kn > 0.3))
    text(c, 'were not a number', MX, 618, 'sans', 28, STONE, alpha=a * (kn > 0.3))
    k4 = fr(t, 'x12w', 0.74, 0.90, out_cubic)
    text(c, 'after one hour, the median run had 14 of 16', MX, 690, 'mono', 21, PAPER, alpha=a * k4, tracking=1)
    text(c, 'walkers exactly where they started', MX, 722, 'mono', 21, PAPER, alpha=a * k4, tracking=1)
    text(c, 'gradient-DE runs S2 and S3 · retained diagnosis, Oct 6', x0, 790, 'mono', 18, STONE, alpha=a * k4, tracking=1)
    cue_head(c, t, 'x12w', ['Blind spot.'], size=60, y=250)

# ======================================================================== 13 · three ways to get a direction
def directions(c, t):
    a = win(t, S('x13a') - 0.2, S('h1') - 0.3)
    cue_head(c, t, 'x13a', ['Where does the direction', 'come from?'], size=60, y=250)
    dv = np.array([-0.8, 0.6]); rng = np.random.default_rng(3)
    R = 112
    cols = [('Calculate', 'gradient · Adam', 0.22), ('Try and keep', 'random search · evolution', 0.46),
            ('Estimate', 'reinforcement learning', 0.70)]
    for i, (name, who, f0) in enumerate(cols):
        cx, cy = 380 + i * 580, 530
        k = fr(t, 'x13a', f0, f0 + 0.12, out_cubic)
        if k <= 0: continue
        circle(c, cx, cy, R + 20, HAIR, a=a * k, w=1.4)
        if i == 0:
            arrow(c, cx, cy, cx + dv[0] * R * k, cy + dv[1] * R * k, OURS, 6, a, head=20)
        elif i == 1:
            angs = np.linspace(0, 2 * math.pi, 10, endpoint=False) + 0.3
            best = int(np.argmax([math.cos(th - math.atan2(-dv[1], dv[0])) for th in angs]))
            for j, th in enumerate(angs):
                p = (cx + R * 0.9 * math.cos(th), cy - R * 0.9 * math.sin(th))
                circle(c, p[0], p[1], 9 if j == best else 6, OURS if j == best else STONE, a=a * k)
            pb = (cx + R * 0.9 * math.cos(angs[best]), cy - R * 0.9 * math.sin(angs[best]))
            line(c, cx, cy, pb[0], pb[1], OURS, 3.4, a * k)
        else:
            for j in range(14):
                th = math.atan2(-dv[1], dv[0]) + rng.normal(0, 0.55); r_ = R * rng.uniform(0.45, 0.95)
                p = (cx + r_ * math.cos(th), cy - r_ * math.sin(th))
                line(c, cx, cy, p[0], p[1], STONE, 1.2, a * k * 0.8); circle(c, p[0], p[1], 3 + 6 * abs(math.cos(th - math.atan2(-dv[1], dv[0]))), STONE, a=a * k)
            arrow(c, cx, cy, cx + dv[0] * R * k, cy + dv[1] * R * k, OURS, 4, a, head=16)
        circle(c, cx, cy, 9, PAPER, a=a * k)
        heavy(c, name, cx, 712, 42, PAPER, align='center', a=a * k)
        text(c, who, cx, 752, 'mono', 21, OURS, alpha=a * k, align='center', tracking=1)
    kf = fr(t, 'x13a', 0.88, 1.0, out_cubic)
    text(c, 'only the first gets the direction exactly; the others pay in simulations', W / 2, 806, 'mono', 21, STONE, alpha=a * kf, align='center', tracking=1)
