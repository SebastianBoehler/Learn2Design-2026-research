"""Chapter 12 inserts: where the direction comes from. One nudge -> a slope; slopes for every knob -> one arrow;
why a random direction is nearly useless in 200 dimensions. Worked toys (MATH), not campaign data."""
import math
import numpy as np
import skia
from core import *
from base import *
from parts import arrow, heavy, sticker, GOLD
import descent_math as M

def fr(t, cid, a, b, ease=lin):
    """Phase of a scene beat measured in fractions of a cue's length, so the beat follows the voice."""
    d = max(E(cid) - S(cid), 1.0)
    return ease(clamp(((t - S(cid)) / d - a) / (b - a)))

def spotlight(c, cx, cy, r):
    p = skia.Path(); p.addCircle(cx, cy, r)
    c.save(); c.clipPath(p, doAntiAlias=True)

# ======================================================================== 12 · blindfolded: one nudge, one slope
PX0, PX1, PY1, SC = 780, 1790, 770, 430

def X1(u): return lerp(PX0 + 20, PX1 - 20, u)
def Y1(v): return PY1 - v * SC

def nudge(c, t):
    a = win(t, S('x12d') - 0.2, S('x12f') - 0.3)
    inB = t >= S('x12e') - 0.05
    uA = 0.18
    fn = fr(t, 'x12d', 0.38, 0.62, inout_cubic)
    fe = fr(t, 'x12e', 0.16, 0.86, inout_cubic) if inB else 0.0
    u = lerp(uA, 0.93, fe) if inB else uA
    px, py = X1(u), Y1(M.f1(u))
    full = fr(t, 'x12e', 0.88, 1.0, out_cubic) if inB else 0.0
    line(c, PX0, PY1 + 6, PX1, PY1 + 6, HAIR, 1.5, a)
    text(c, 'one knob  →', PX1, PY1 + 40, 'mono', 20, STONE, alpha=a, align='right', tracking=1)
    text(c, 'loss', PX0 - 10, 372, 'mono', 20, STONE, alpha=a, align='right', tracking=1)
    uu = np.linspace(0, 1, 200); pts = np.c_[X1(uu), Y1(M.f1(uu))]
    if full > 0: poly(c, pts, STONE, 3, a * full)
    for q in np.linspace(0.04, 0.96, 10):               # everything outside the spotlight is unknown
        if abs(X1(q) - px) > 130:
            text(c, '?', X1(q), Y1(M.f1(q)) + 10, 'serifm', 40, STONE, alpha=a * 0.45 * (1 - full), align='center')
    R = 118
    spotlight(c, px, py, R)
    c.drawRect(skia.Rect.MakeLTRB(px - R, py - R, px + R, py + R), fill(INK, 0.85 * a))
    poly(c, pts, PAPER, 4, a)
    if inB and fe > 0.02:                                # tangent = the slope, drawn through the point
        sl = -SC * M.df1(u) / (PX1 - PX0 - 40)
        dx = 140; line(c, px - dx, py - sl * dx, px + dx, py + sl * dx, OURS, 3.6, a)
    c.restore()
    circle(c, px, py, R, PAPER, a=a * 0.55, w=1.6)
    if fn > 0 and not inB:                               # the nudge: run, then rise
        x2, y2 = X1(uA + M.NUDGE * fn), Y1(M.f1(uA + M.NUDGE * fn))
        line(c, px, py, x2, py, STONE, 2.4, a); line(c, x2, py, x2, y2, OURS, 3.4, a)
        circle(c, x2, y2, 7, OURS, a=a)
    circle(c, px, py, 10, PAPER, a=a)
    if not inB:
        d_loss = M.f1(uA + M.NUDGE) - M.f1(uA)
        k1 = out_cubic(ph(t, S('x12d') + 0.6, 0.4)); k2 = fr(t, 'x12d', 0.58, 0.7, out_cubic)
        text(c, 'nudge the knob', MX, 480, 'mono', 22, STONE, alpha=a * k1, tracking=1)
        text(c, f'+{M.NUDGE:.3f}', MX, 540, 'monol', 64, PAPER, alpha=a * k1)
        text(c, 'and the loss moves', MX, 620, 'mono', 22, STONE, alpha=a * k2, tracking=1)
        text(c, fmt_signed(d_loss, 3), MX, 680, 'monol', 64, OURS, alpha=a * k2)
        cue_head(c, t, 'x12d', ['Blindfolded.'], size=60, y=250)
    else:
        sl_ = M.df1(u)
        k = out_cubic(ph(t, S('x12e') + 0.2, 0.5))
        text(c, 'slope = change in loss / change in knob', MX, 450, 'mono', 22, STONE, alpha=a * k, tracking=1)
        text(c, fmt_signed(sl_, 2), MX, 560, 'monol', 110, OURS, alpha=a * k)
        hint = 'flat: stay here' if abs(sl_) < 0.12 else ('uphill ahead: turn the knob down' if sl_ > 0 else 'downhill ahead: turn the knob up')
        text(c, hint, MX, 630, 'sans', 30, PAPER, alpha=a * k)
        L = 0 if abs(sl_) < 0.12 else -np.sign(sl_) * (30 + 60 * min(abs(sl_), 2.0))
        if abs(L) > 1: arrow(c, px, PY1 + 78, px + L, PY1 + 78, OURS, 5, a, head=16)
        else: circle(c, px, PY1 + 78, 8, OURS, a=a)
        text(c, 'the part it never sees', PX0 + 40, 372, 'mono', 20, STONE, alpha=a * full, tracking=1)
        cue_head(c, t, 'x12e', ['One slope', 'per knob.'], size=60, y=250)

# ======================================================================== 12 · stack the slopes into one arrow
MC, MS = (1300, 570), 125

def W2S(p): return (MC[0] + MS * p[0], MC[1] - MS * p[1])

def stack(c, t):
    a = win(t, S('x12f') - 0.2, S('x12r') - 0.3)
    g = M.g2(M.P0); gn = float(np.linalg.norm(g)); GS = 150 / gn
    P = np.array(W2S(M.P0))
    lam = [1.0, 0.30]; ang = [32, 122]
    for i, m in enumerate((0.06, 0.16, 0.32, 0.6, 1.0)):
        L = m * M.L2(M.P0)
        k = out_cubic(ph(t, S('x12f') + 0.1 + i * 0.12, 0.5))
        c.save(); c.translate(*MC); c.rotate(-32)
        r1, r2 = MS * math.sqrt(2 * L / lam[0]), MS * math.sqrt(2 * L / lam[1])
        c.drawOval(skia.Rect.MakeLTRB(-r1, -r2, r1, r2), stroke(HAIR if i < 4 else STONE, 1.8, a * k))
        c.restore()
    # the lowest ground sits in the middle
    circle(c, MC[0], MC[1], 7, OURS, a=a); text(c, 'lowest loss', MC[0] + 14, MC[1] + 30, 'mono', 18, OURS, alpha=a, tracking=1)
    circle(c, P[0], P[1], 11, PAPER, a=a)
    gx, gy = g[0] * GS, -g[1] * GS                        # screen offsets of the two slope components
    k1 = fr(t, 'x12f', 0.16, 0.30, out_cubic); k2 = fr(t, 'x12f', 0.32, 0.46, out_cubic)
    k3 = fr(t, 'x12f', 0.50, 0.64, out_cubic); k4 = fr(t, 'x12f', 0.66, 0.78, out_cubic)
    if k1 > 0: arrow(c, P[0], P[1], P[0] + gx * k1, P[1], STONE, 3.4, a, head=12)
    if k2 > 0: arrow(c, P[0] + gx, P[1], P[0] + gx, P[1] + gy * k2, STONE, 3.4, a, head=12)
    if k3 > 0:
        ux, uy = gx / math.hypot(gx, gy), gy / math.hypot(gx, gy)       # unit arrow on screen
        tx, ty = -uy, ux                                                # contour tangent: perpendicular to the arrow
        line(c, P[0] - tx * 70, P[1] - ty * 70, P[0] + tx * 70, P[1] + ty * 70, STONE, 2, a * k3, dash=(7, 6))
        q = 18
        poly(c, [(P[0] + ux * q, P[1] + uy * q), (P[0] + (ux + tx) * q, P[1] + (uy + ty) * q), (P[0] + tx * q, P[1] + ty * q)], STONE, 2, a * k3)
        arrow(c, P[0], P[1], P[0] + gx * k3, P[1] + gy * k3, PAPER, 5, a, head=18)
        text(c, 'uphill', P[0] + gx - 10, P[1] + gy - 22, 'mono', 20, PAPER, alpha=a * k3, tracking=1)
    if k4 > 0:
        st = M.bowl_path()[1]; S1 = np.array(W2S(st))
        arrow(c, P[0], P[1], P[0] + (S1[0] - P[0]) * k4, P[1] + (S1[1] - P[1]) * k4, OURS, 5, a, head=18)
        text(c, 'step: the opposite way', (P[0] + S1[0]) / 2 + 36, (P[1] + S1[1]) / 2 + 10, 'mono', 21, OURS, alpha=a * k4, tracking=1)
    kp = fr(t, 'x12f', 0.80, 1.0, inout_cubic)
    if kp > 0:
        path = np.array([W2S(p) for p in M.bowl_path()]); poly(c, path, OURS, 3.2, a, upto=kp)
        for q in path[:1 + int(kp * 7)]: circle(c, q[0], q[1], 6, OURS, a=a)
    # the numbers behind the arrow
    rows = [('knob 1', g[0]), ('knob 2', g[1])]
    text(c, 'ask every knob', MX, 470, 'mono', 22, STONE, alpha=a * (k1 > 0), tracking=1)
    for i, (nm, v) in enumerate(rows):
        kk = (k1, k2)[i]
        text(c, nm, MX, 530 + i * 56, 'mono', 26, STONE, alpha=a * (kk > 0), tracking=1)
        text(c, fmt_signed(v, 2), MX + 190, 530 + i * 56, 'monol', 40, PAPER, alpha=a * kk)
    text(c, '+ 198 more', MX, 530 + 2 * 56, 'mono', 26, STONE, alpha=a * k3, tracking=1)
    text(c, '200 numbers · one arrow', MX, 700, 'sans', 30, PAPER, alpha=a * k3)
    cue_head(c, t, 'x12f', ['Stack them.'], size=60, y=250)

# ======================================================================== 12 · why not just guess a direction?
HX0, HW = 1180, 600

def randomdir(c, t):
    a = win(t, S('x12r') - 0.2, S('x12a') - 0.3)
    cx, cy, R = 870, 560, 150
    rng = np.random.default_rng(7); ang = rng.uniform(0, 2 * math.pi, 28); down = math.radians(38)
    ks = fr(t, 'x12r', 0.04, 0.26, out_cubic)
    circle(c, cx, cy, R + 14, HAIR, a=a, w=1.4)
    for k_, th in enumerate(ang):
        al = math.cos(th - down)
        col, w = (OURS, 3.4) if al > 0.5 else (STONE, 1.8) if al > 0 else (HAIR, 1.4)
        kk = out_cubic(clamp(ks * 1.6 - k_ / 28 * 0.6))
        line(c, cx, cy, cx + R * kk * math.cos(th), cy - R * kk * math.sin(th), col, w, a)
    arrow(c, cx, cy, cx + (R + 24) * ks * math.cos(down), cy - (R + 24) * ks * math.sin(down), PAPER, 5, a * (ks > 0), head=18)
    circle(c, cx, cy, 8, PAPER, a=a)
    text(c, '2 knobs: many guesses help', cx, cy + R + 60, 'mono', 20, STONE, alpha=a * ks, align='center', tracking=1)
    kv = fr(t, 'x12r', 0.28, 0.40, out_cubic)
    line(c, HX0 + HW, 296, HX0 + HW, 752, PAPER, 1.6, a * kv, dash=(8, 8))
    text(c, 'the gradient: 1.0', HX0 + HW, 282, 'mono', 19, PAPER, alpha=a * kv, align='right', tracking=1)
    for i, n in enumerate((2, 20, 200)):
        base = 400 + i * 175; kr = fr(t, 'x12r', 0.30 + i * 0.16, 0.44 + i * 0.16, out_cubic)
        if kr <= 0: continue
        h = M.ALIGN_HIST[n]; bw = HW / len(h)
        for j, v in enumerate(h):
            hh = 86 * v / h.max() * kr
            rect(c, HX0 + j * bw + 1, base - hh, bw - 2, hh, OURS if abs(M.BINS[j] + 0.025) <= M.ALIGN_STD[n] else STONE, a=a * 0.9)
        line(c, HX0, base, HX0 + HW, base, HAIR, 1.4, a)
        text(c, f'{n} knobs', HX0, base - 96, 'mono', 21, PAPER, alpha=a * kr, tracking=1)
        text(c, f'typical alignment {M.ALIGN_STD[n]:.2f}', HX0 + HW / 2, base + 30, 'mono', 19, OURS, alpha=a * kr, align='center', tracking=1)
    for xx, s_, al in ((HX0, 'backwards', 'left'), (HX0 + HW / 2, 'sideways', 'center'), (HX0 + HW, 'downhill', 'right')):
        text(c, s_, xx, 816, 'mono', 18, STONE, alpha=a * kv, align=al, tracking=1)
    sticker(c, 'about 1 in 14', 1200, 735, rot=-4, size=28, k=fr(t, 'x12r', 0.82, 0.95) * a)
    cue_head(c, t, 'x12r', ['Why not guess?'], size=60, y=250)
