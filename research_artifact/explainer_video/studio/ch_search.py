"""Acts III-IV inserts (v2): colour-linked equation, 10^200, gradients for free, plateau magnifier,
expectation vs reality (measured), the library reveal, the honest speedrun."""
import math
import numpy as np
import skia
from core import *
import data as D
from base import *
from parts import glyph, layout_cells, heavy, sticker, arrow, GOLD, SEMI
from ch3d import dot3, lab3
from ch3d_b import ch7, ter_cam, ter_keys7
import terrain as TR

def scrim(c, a, x0=0, x1=W):
    rect(c, x0, 0, x1 - x0, H, INK, a=0.82 * a)

# ======================================================================== 9 · the loss in one line (3B1B colour links)
def equation(c, t):
    a = win(t, S('x9b') - 0.2, S('d5') - 0.3)
    u = np.linspace(0, 1, 120)
    def X(v): return lerp(560, 1400, v)
    def Y(v): return lerp(380, 120, v)
    voy = 0.25 + 1.6 * (u - 0.55) ** 2 + 0.5 * np.exp(-u * 7)
    ours = voy + 0.22 * np.sin(u * 6 + 0.4) + 0.12
    poly(c, np.c_[X(u), Y(voy * 0.45)], GOLD, 3, a, dash=(10, 8), upto=out_cubic(ph(t, S('x9b'), 0.8)))
    poly(c, np.c_[X(u), Y(ours * 0.45)], OURS, 3.4, a, upto=out_cubic(ph(t, S('x9b') + 0.2, 0.8)))
    text(c, 'S(f)', X(1) + 18, Y(ours[-1] * 0.45) + 8, 'serifi', 40, OURS, alpha=a)
    text(c, 'S', X(1) + 18, Y(voy[-1] * 0.45) + 52, 'serifi', 40, GOLD, alpha=a)
    text(c, 'Voyager', X(1) + 42, Y(voy[-1] * 0.45) + 62, 'serifi', 24, GOLD, alpha=a)
    y = 620; x = 380
    parts = [('L', 'serifi', PAPER, 96), (' = ', 'serifm', STONE, 96), ('<', None, PAPER, 96), (' log', 'serifm', PAPER, 96),
             ('10', 'serifm', PAPER, 52), (' ( ', 'serifm', STONE, 96), ('S(f)', 'serifi', OURS, 96), (' / ', 'serifm', STONE, 96),
             ('S', 'serifi', GOLD, 96), ('V', 'serifi', GOLD, 52), ('(f)', 'serifi', GOLD, 96), (' )', 'serifm', STONE, 96),
             ('>', None, PAPER, 96), ('f', 'serifi', PAPER, 52), (' + P', 'serifi', SIGNAL, 96)]
    xs = {}
    for i, (s_, fam, col, size) in enumerate(parts):
        k = out_expo(ph(t, S('x9b') + 0.6 + i * 0.07, 0.4))
        dy = 24 if size == 52 else 0
        xs[s_] = x
        if fam is None:                          # angle brackets, drawn (the serif has none)
            sg = 1 if s_ == '<' else -1; bx = x + (30 if sg > 0 else 14)
            poly(c, [(bx + sg * 18, y - 80), (bx - sg * 4, y - 30), (bx + sg * 18, y + 20)], col, 3.2, a * k)
            x += 50; continue
        x += text(c, s_, x, y + dy + (1 - k) * 20, fam, size, col, alpha=a * k)
    kn = out_cubic(ph(t, S('x9b') + 2.2, 0.6))
    def note(x0, x1, words, col, yb):
        poly(c, [(x0, yb), (x0, yb + 14), (x1, yb + 14), (x1, yb)], col, 1.6, a * kn)
        text(c, words, (x0 + x1) / 2, yb + 56, 'sans', 26, col, alpha=a * kn, align='center')
    note(xs['<'], xs['f'] + 30, 'average over 50 frequencies', PAPER, 680)
    note(xs[' log'] + 20, xs['10'] + 50, 'factors of ten', STONE, 780)
    note(xs[' + P'] + 40, xs[' + P'] + 150, 'power penalty', SIGNAL, 680)
    cue_head(c, t, 'x9b', ['One line.'], size=60, y=250)

# ======================================================================== 10 · ten to the two hundred
def huge(c, t):
    a = win(t, S('x10a') - 0.3, None)
    cur = cue_at(t)
    if t < S('x10b'):
        ka = a * win(t, S('x10a'), S('x10b') - 0.3)
        for i in range(10):
            k = out_cubic(ph(t, S('x10a') + 0.3 + i * 0.06, 0.4))
            circle(c, 920 + i * 44, 330, 12, PAPER, a=ka * k)
        text(c, '1 knob · 10 designs', 920, 280, 'mono', 22, STONE, alpha=ka, tracking=1)
        k2 = ph(t, S('x10a') + 2.2, 1.2)
        n2 = int(100 * out_cubic(k2))
        for j in range(n2):
            q, r_ = divmod(j, 10)
            circle(c, 920 + r_ * 44, 450 + q * 34, 10, PAPER, a=ka * 0.85)
        text(c, '2 knobs · 100 designs', 920, 420, 'mono', 22, STONE, alpha=ka * (k2 > 0), tracking=1)
    elif t < S('x10c'):
        kb = a * win(t, S('x10b'), S('x10c') - 0.3)
        n = int(count(t, S('x10b') + 0.2, 2.4, 200))
        s = '1' + '0' * n
        for i in range(0, len(s), 40):
            text(c, s[i:i + 40], 880, 300 + (i // 40) * 46, 'mono', 34, PAPER, alpha=kb, tracking=2)
        text(c, 'designs with 200 knobs', 880, 260, 'mono', 20, STONE, alpha=kb, tracking=2)
        ka2 = out_cubic(ph(t, S('x10b') + 3.0, 0.6))
        s2 = '1' + '0' * 80
        for i in range(0, len(s2), 40):
            text(c, s2[i:i + 40], 880, 640 + (i // 40) * 40, 'mono', 30, GOLD, alpha=kb * ka2, tracking=2)
        text(c, 'atoms in the observable universe (~)', 880, 610, 'mono', 20, GOLD, alpha=kb * ka2, tracking=2)
    elif t < S('x10d'):
        kc = a * win(t, S('x10c'), S('x10d') - 0.3)
        v = int(count(t, S('x10c') + 0.3, 2.2, D.R3_EVALS))
        text(c, f'{v:,}', 1320, 500, 'monol', 150, PAPER, alpha=kc, align='center')
        text(c, 'simulations in one 4-hour run  ·  our official round-3 average', 1320, 570, 'sans', 28, STONE, alpha=kc, align='center')
    else:
        kd = a * win(t, S('x10d'), None)
        k = out_expo(ph(t, S('x10d') + 0.2, 0.6))
        text(c, '1 guess per', 1320, 360, 'serif', 64, STONE, alpha=kd * k, align='center')
        heavy(c, '10¹⁹⁵', 1320, 560, 200, PAPER, align='center', a=kd * k, scale=lerp(1.3, 1.0, k))
        text(c, 'designs', 1320, 640, 'serif', 64, STONE, alpha=kd * k, align='center')
        sticker(c, 'no pressure', 1500, 780, rot=-4, k=ph(t, S('x10d') + 1.8, 0.6) * kd)
    heads = {'x10a': ['Count the', 'designs.'], 'x10b': ['Ten to the', 'two hundred.'], 'x10c': ['Our budget.'], 'x10d': ['The odds.']}
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60, hold_to=S('x10t') if cur == 'x10d' else None)
    takeaway(c, t)

# ======================================================================== 12 · gradients for free (over the dimmed terrain)
def autodiff(c, t):
    ch7(c, t)
    a = win(t, S('x12a') - 0.2, S('g2') - 0.3)
    scrim(c, a, 800)
    rng = np.random.default_rng(12)
    g = rng.normal(0, 1, 200) * np.exp(-np.arange(200) / 90)
    x0, x1, yz = 880, 1780, 520
    bw = (x1 - x0) / 200
    if t < S('x12b'):
        k = ph(t, S('x12a') + 0.3, 3.0)
        n = int(200 * k)
        for i in range(n):
            rect(c, x0 + i * bw, yz - g[i] * 120 if g[i] > 0 else yz, bw * 0.7, abs(g[i]) * 120, PAPER, a=a * 0.8)
        if n < 200: line(c, x0 + n * bw, 300, x0 + n * bw, 740, SIGNAL, 2, a)
        text(c, 'one knob at a time', x0, 280, 'mono', 22, STONE, alpha=a, tracking=1)
        text(c, f'{n} simulations', x1, 800, 'mono', 30, SIGNAL, alpha=a, align='right', tracking=1)
    else:
        k = out_cubic(ph(t, S('x12b') + 0.4, 0.5))
        for i in range(200):
            h = g[i] * 120 * k
            rect(c, x0 + i * bw, yz - h if h > 0 else yz, bw * 0.7, abs(h), OURS, a=a * 0.9)
        text(c, 'all 200 slopes from one run', x0, 280, 'mono', 22, OURS, alpha=a, tracking=1)
        text(c, '≈ 2 simulations', x1, 800, 'mono', 30, OURS, alpha=a, align='right', tracking=1)
        sticker(c, 'for free*', 1500, 380, rot=-5, k=ph(t, S('x12b') + 1.2, 0.6) * a)
        text(c, '* almost: differentiating costs about one extra run', x0, 860, 'mono', 18, STONE, alpha=a * out_cubic(ph(t, S('x12b') + 2.0, 0.5)), tracking=1)
    heads = {'x12a': ['The slow way.'], 'x12b': ['The free', 'lunch.']}
    cur = cue_at(t)
    if cur in heads: cue_head(c, t, cur, heads[cur], size=60)
    if cur == 'x12b': term(c, t, 'autodiff', 'the simulator computes its own slopes as it runs', S('x12b') + 0.8, S('g2') - 0.3, y=470)

def magnifier(c, t):
    ch7(c, t)
    a = win(t, S('x12c') - 0.2, S('g6') - 0.3)
    cam = ter_cam(t, ter_keys7())
    from ch3d import TE
    te = TE()
    xy = (TR.PL[0] + 0.05, TR.PL[1])
    P = (xy[0], xy[1], float(te.hw(np.array(xy[0]), np.array(xy[1]))) + 0.02)
    px, py = cam.p2(*P)
    dot3(c, cam, P, a, r=9)
    k = out_cubic(ph(t, S('x12c') + 0.3, 0.6))
    mx_, my_, R = 540, 430, 160 * k
    line(c, px, py, mx_ + R * 0.7, my_ - R * 0.7, PAPER, 1.4, a * 0.8 * k)
    circle(c, mx_, my_, R, INK, a=0.95 * a); circle(c, mx_, my_, R, PAPER, a=a * k, w=3)
    circle(c, mx_, my_ - 10, 16 * k, PAPER, a=a)
    arrow(c, mx_ + 18, my_ - 10, mx_ + 34, my_ - 10, OURS, 3, a * k, head=6)
    text(c, 'the whole gradient ↑', mx_, my_ + 50, 'mono', 20, OURS, alpha=a * k, align='center')
    text(c, '×10,000 zoom', mx_, my_ + R - 30, 'mono', 18, STONE, alpha=a * k, align='center')
    kb = out_cubic(ph(t, S('x12c') + 2.0, 0.5))
    c.drawRoundRect(skia.Rect.MakeXYWH(px + 30, py - 150, 330, 90), 40, 40, fill(PAPER, a * kb))
    text(c, 'which way is down?', px + 195, py - 95, 'serifi', 36, INK, alpha=a * kb, align='center')
    cue_head(c, t, 'x12c', ['Zoom in.'], size=60, y=250)

def expectation(c, t):
    a = win(t, S('g6') - 0.2, S('g7') - 0.3)
    rect(c, 0, 0, W, H, INK, a=a)
    line(c, W / 2, 180, W / 2, 820, HAIR, 2, a)
    k1 = out_expo(ph(t, S('g6') + 0.1, 0.5)); k2 = out_expo(ph(t, S('g6') + 1.2, 0.5))
    heavy(c, 'EXPECTATION', W / 4, 260, 64, STONE, align='center', a=a * k1)
    heavy(c, 'REALITY', 3 * W / 4, 260, 64, PAPER, align='center', a=a * k2)
    u = np.linspace(-1, 1, 100)
    poly(c, np.c_[W / 4 + u * 330, 700 - 280 * u ** 2], PAPER, 3, a * k1)
    kb = out_cubic(ph(t, S('g6') + 0.4, 1.0)); ub = lerp(-0.72, -0.02, kb)
    circle(c, W / 4 + ub * 330, 700 - 280 * ub ** 2 - 18, 16, PAPER, a=a * k1)
    text(c, 'a smooth bowl. roll downhill. done.', W / 4, 790, 'sans', 28, STONE, alpha=a * k1, align='center')
    fam = [('reflectivity', 'rel1e-6:reflectivity'), ('tuning', 'rel1e-6:tuning'), ('length', 'rel1e-6:length'),
           ('mass', 'rel1e-6:mass'), ('laser power', 'rel1e-6:power'), ('squeeze level', 'rel1e-6:db')]
    base = D.SIM_BASE; x0, y0 = 1130, 380
    text(c, f'one knob family × 1.000001  ·  start {base:+.2f}', x0, y0 - 40, 'mono', 18, STONE, alpha=a * k2, tracking=1)
    for i, (nm, key) in enumerate(fam):
        ki = out_cubic(ph(t, S('g6') + 1.6 + i * 0.35, 0.5))
        v = D.FAM.get(key, base); d = v - base; y = y0 + i * 66
        text(c, nm, x0, y + 30, 'sans', 28, PAPER, alpha=a * ki)
        if d > 1e-4:
            w_ = (40 + 380 * min(d / 4.85, 1.0)) * ki
            rect(c, x0 + 230, y + 4, w_, 34, SIGNAL if d > 1 else PAPER, a=a)
            text(c, f'{v:+.2f}', x0 + 250 + w_, y + 32, 'mono', 26, SIGNAL, alpha=a * ki)
        else:
            text(c, 'no change', x0 + 230, y + 30, 'mono', 22, STONE, alpha=a * ki)
    sticker(c, 'one millionth.', 1440, 820, rot=-3, size=34, k=ph(t, S('g6') + 4.2, 0.6) * a)

# ======================================================================== 15 · "One more thing." the library
def slab(c, cx, cy, sz, cells, a=1.0, lift=0.0):
    def iso(x, y, z): return (cx + (x - y) * sz * 0.87, cy + (x + y) * sz * 0.5 - z * sz)
    top = [iso(-1.5, -1.5, lift), iso(1.5, -1.5, lift), iso(1.5, 1.5, lift), iso(-1.5, 1.5, lift)]
    th = 0.22
    s1, s2, g1, g2 = ((206, 202, 193), (186, 182, 173), (248, 246, 241), (226, 222, 213)) if DAYMODE else ((46, 45, 41), (30, 30, 27), (74, 72, 66), (40, 39, 35))
    for face, col in (([iso(1.5, -1.5, lift), iso(1.5, 1.5, lift), iso(1.5, 1.5, lift - th), iso(1.5, -1.5, lift - th)], s1),
                      ([iso(-1.5, 1.5, lift), iso(1.5, 1.5, lift), iso(1.5, 1.5, lift - th), iso(-1.5, 1.5, lift - th)], s2)):
        c.drawPath(path_of(face, close=True), fill(col, a))
    g = skia.GradientShader.MakeLinear([skia.Point(*top[0]), skia.Point(*top[2])], [argb(g1, a), argb(g2, a)])
    c.drawPath(path_of(top, close=True), skia.Paint(Shader=g, AntiAlias=True))
    for k, typ in enumerate(cells):
        i, j = divmod(k, 3)
        q = [iso(j - 1.5 + 0.08, i - 1.5 + 0.08, lift), iso(j - 0.5 - 0.08, i - 1.5 + 0.08, lift), iso(j - 0.5 - 0.08, i - 0.5 - 0.08, lift), iso(j - 1.5 + 0.08, i - 0.5 - 0.08, lift)]
        c.drawPath(path_of(q, close=True), stroke(PAPER if typ else HAIR, 1.2, a * (0.8 if typ else 0.5)))
        if typ == 2:
            m = np.mean(q, 0); circle(c, m[0], m[1], sz * 0.12, SIGNAL, a=a)

def reveal(c, t):
    a = win(t, S('x15a') - 0.2, S('k1') - 0.2)
    bg, glow = ((247, 245, 240), (255, 255, 255)) if DAYMODE else ((6, 6, 5), (40, 38, 33))
    rect(c, 0, 0, W, H, bg, a=a)
    g = skia.GradientShader.MakeRadial(skia.Point(W / 2, 420), 620, [argb(glow, a), argb(bg, 0.0)])
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
    text(c, 'One more thing.', W / 2, 160, 'serif', 46, STONE, alpha=a * out_cubic(ph(t, S('x15a'), 0.6)), align='center')
    for k in range(5):
        kk = out_expo(ph(t, S('x15a') + 0.8 + k * 0.18, 0.6))
        slab(c, W / 2, 500 + (1 - kk) * 60, 70, layout_cells(7 + k * 3, lasers=2), a=a * kk * (0.35 + 0.13 * k), lift=k * 0.42)
    kt = out_expo(ph(t, S('x15a') + 1.8, 0.8))
    text(c, 'The Library.', W / 2, 790 + (1 - kt) * 30, 'serif', 128, PAPER, alpha=a * kt, align='center')
    cols = [(f'{D.Q["library_entries"]}', 'deep designs'), ('×4', 'free quarter turns'), (f'{D.Q["median_first_lock_min"]:.0f} min', 'median time to lock')]
    for i, (big, small) in enumerate(cols):
        k = out_cubic(ph(t, S('x15a') + 2.4 + i * 0.25, 0.5))
        x = W / 2 + (i - 1) * 380
        text(c, big, x, 900, 'monol', 56, PAPER, alpha=a * k, align='center')
        text(c, small, x, 945, 'sans', 24, STONE, alpha=a * k, align='center')

# ======================================================================== 16 · the honest speedrun
def speedrun(c, t):
    a = win(t, S('x16a') - 0.2, None)
    k1 = out_expo(ph(t, S('x16a') + 0.1, 0.5))
    w = heavy(c, 'ROUND 3 SPEEDRUN', MX, 250, 96, PAPER, a=a * k1)
    sticker(c, 'any%*', MX + w + 40, 230, rot=6, size=40, k=ph(t, S('x16a') + 0.6, 0.6) * a)
    secs = int(1800 * out_cubic(ph(t, S('x16a') + 0.5, 1.6)))
    text(c, f'00:{secs // 60:02d}:{secs % 60:02d}', MX, 440, 'monol', 120, PAPER, alpha=a)
    text(c, 'by then the winner was already below Voyager', MX, 490, 'sans', 28, STONE, alpha=a)
    x0, x1, yz = 960, 1800, 660
    bw = (x1 - x0) / len(D.BOARD)
    for b in D.BOARD:
        v = max(min(b['loss'], 1.0), -1.0); ours = b['id'] == 's_boehler'
        x = x0 + (b['rank'] - 0.5) * bw
        y0_, y1_ = sorted((yz, yz - v * 220))
        rect(c, x - bw * 0.36, y0_, bw * 0.72, max(y1_ - y0_, 1), OURS if ours else SIGNAL if v < 0 else STONE, a=a * (1 if ours or v < 0 else 0.45))
    xo = x0 + (D.OURS_R3['rank'] - 0.5) * bw; x3 = x0 + 2.5 * bw
    ka = out_cubic(ph(t, S('x16a') + 1.4, 1.2))
    arc = [(lerp(xo, x3, q), yz - 60 - 160 * math.sin(math.pi * q)) for q in np.linspace(0, 1, 30)]
    poly(c, arc, OURS, 3, a, dash=(10, 8), upto=ka)
    heavy(c, '17 → 3', (xo + x3) / 2, yz - 250, 54, OURS, align='center', a=a * ka)
    text(c, '* local A100 re-run of the same 10 layouts. Not an official score. Please don’t @ us.', MX, 860, 'mono', 22, STONE,
         alpha=a * out_cubic(ph(t, S('x16a') + 2.4, 0.6)), tracking=1)
    takeaway(c, t)
