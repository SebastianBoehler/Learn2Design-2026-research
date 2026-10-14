#!/usr/bin/env python3
"""Style frames for the next pass: Fireship humour + 3Blue1Brown clarity + Apple taste + academic rigour.
Concept stills only (not the film). Writes out/style/A..G.png and out/style/sheet.png."""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'studio'))
os.chdir(os.path.join(HERE, '..'))
import numpy as np
import skia
from core import *
import data as D
from parts import glyph, layout_cells
from film import vignette
from ch3d import mkcam, lab3, dot3
from ch3d_b import draw_terrain
import terrain as TR

W, H = 1920, 1080
MX = 110
GOLD = hexc('#E8C468')
_TF = skia.Typeface.MakeFromFile(FONT_FILES['sans'])

def _weight(w):
    VP = skia.FontArguments.VariationPosition
    tag = (ord('w') << 24) | (ord('g') << 16) | (ord('h') << 8) | ord('t')
    fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(tag, float(w))])))
    return _TF.makeClone(fa)
HEAVY, SEMI = _weight(860), _weight(620)

def heavy(c, s, x, y, size, rgb=PAPER, rot=0.0, tf=HEAVY, align='left', a=1.0):
    f = skia.Font(tf, size); w = f.measureText(s)
    c.save(); c.translate(x - (w if align == 'right' else w / 2 if align == 'center' else 0), y); c.rotate(rot)
    c.drawString(s, 0, 0, f, fill(rgb, a)); c.restore()
    return w

def sticker(c, s, x, y, rot=-4, bg=SIGNAL, fg=INK, size=30):
    f = skia.Font(HEAVY, size); w = f.measureText(s)
    c.save(); c.translate(x, y); c.rotate(rot)
    c.drawRoundRect(skia.Rect.MakeXYWH(-18, -size - 10, w + 36, size + 30), 10, 10, fill(bg))
    c.drawString(s, 0, 0, f, fill(fg)); c.restore()

def subtitle(c, s):
    text(c, s, W / 2, H - 92, 'sans', 30, PAPER, alpha=0.94, align='center')

def new():
    s = skia.Surface(W, H); return s

def save(s, name):
    os.makedirs('out/style', exist_ok=True)
    p = f'out/style/{name}.png'; s.makeImageSnapshot().save(p, skia.kPNG); return p

def interferometer(c, x0, y0, sc=1.0, a=1.0):
    bs = (x0 + 220 * sc, y0)
    rect(c, x0 - 40 * sc, y0 - 18 * sc, 70 * sc, 36 * sc, PAPER, a=a, sw=2)
    line(c, x0 + 30 * sc, y0, x0 + 520 * sc, y0, PAPER, 2, a, dash=(10, 8))
    line(c, bs[0], y0, bs[0], y0 - 330 * sc, PAPER, 2, a, dash=(10, 8))
    line(c, bs[0] - 22 * sc, y0 + 22 * sc, bs[0] + 22 * sc, y0 - 22 * sc, PAPER, 3, a)
    line(c, x0 + 520 * sc, y0 - 40 * sc, x0 + 520 * sc, y0 + 40 * sc, PAPER, 5, a)
    line(c, bs[0] - 40 * sc, y0 - 330 * sc, bs[0] + 40 * sc, y0 - 330 * sc, PAPER, 5, a)
    line(c, bs[0], y0, bs[0], y0 + 130 * sc, PAPER, 2, a, dash=(10, 8))
    circle(c, bs[0], y0 + 150 * sc, 20 * sc, PAPER, a=a, w=2)

# ------------------------------------------------------------------ A · Fireship cold open
def frame_A():
    s = new()
    with s as c:
        c.clear(argb(INK)); vignette(c)
        text(c, 'THE LEARN2DESIGN CHALLENGE, IN ONE BREATH', MX, 200, 'mono', 20, STONE, tracking=3)
        for i, (w_, col) in enumerate((('200 knobs.', PAPER), ('4 hours.', PAPER), ('0 hints.', SIGNAL))):
            heavy(c, w_, MX, 380 + i * 170, 156, col, rot=-1.5 + i * 0.8)
        poly(c, [(MX, 735), (MX + 200, 742), (MX + 420, 731), (MX + 560, 740)], SIGNAL, 6, 1.0)
        interferometer(c, 1150, 640, 1.05)
        sticker(c, "it's mirrors all the way down", 1180, 300, rot=4)
        poly(c, [(1520, 330), (1560, 380), (1575, 425)], SIGNAL, 3)
        subtitle(c, 'Your job: write the algorithm that tunes them. Blind. Ten unseen layouts. Go.')
    return save(s, 'A-fireship-cold-open')

# ------------------------------------------------------------------ B · 3Blue1Brown colour-linked equation
def frame_B():
    s = new()
    with s as c:
        c.clear(argb(INK)); vignette(c)
        u = np.linspace(0, 1, 120)
        def X(v): return lerp(520, 1400, v)
        def Y(v): return lerp(400, 90, v)
        voy = 0.25 + 1.6 * (u - 0.55) ** 2 + 0.5 * np.exp(-u * 7)
        ours = voy + 0.22 * np.sin(u * 6 + 0.4) + 0.12
        poly(c, np.c_[X(u), Y(voy * 0.45)], GOLD, 3, 1.0, dash=(10, 8))
        poly(c, np.c_[X(u), Y(ours * 0.45)], OURS, 3.4, 1.0)
        text(c, 'S(f)', X(1) + 18, Y(ours[-1] * 0.45) + 8, 'serifi', 40, OURS)
        text(c, 'S', X(1) + 18, Y(voy[-1] * 0.45) + 52, 'serifi', 40, GOLD)
        text(c, 'Voyager', X(1) + 42, Y(voy[-1] * 0.45) + 62, 'serifi', 24, GOLD)
        # the equation, every symbol coloured like the object it names
        y = 600; x = 360
        parts = [('L', 'serifi', PAPER, 96), (' = ', 'serif', STONE, 96), ('⟨', 'serif', PAPER, 110), (' log', 'serif', PAPER, 96),
                 ('10', 'serif', PAPER, 52), (' ( ', 'serif', STONE, 96), ('S(f)', 'serifi', OURS, 96), (' / ', 'serif', STONE, 96),
                 ('S', 'serifi', GOLD, 96), ('V', 'serifi', GOLD, 52), ('(f)', 'serifi', GOLD, 96), (' )', 'serif', STONE, 96),
                 (' ⟩', 'serif', PAPER, 110), ('f', 'serifi', PAPER, 52), (' + P', 'serifi', SIGNAL, 96)]
        xs = {}
        for s_, fam, col, size in parts:
            dy = 24 if size == 52 else 0
            xs[s_] = x
            if s_.strip() in ('⟨', '⟩'):   # the serif has no angle brackets: draw them
                sgn = 1 if s_.strip() == '⟨' else -1
                bx = x + (30 if sgn > 0 else 14)
                poly(c, [(bx + sgn * 18, y - 80), (bx - sgn * 4, y - 30), (bx + sgn * 18, y + 20)], PAPER, 3.2)
                x += 50; continue
            x += text(c, s_, x, y + dy, fam, size, col)
        # annotations, 3B1B-style braces + plain words
        def note(x0, x1, words, col, yb=640):
            poly(c, [(x0, yb), (x0, yb + 14), (x1, yb + 14), (x1, yb)], col, 1.6)
            text(c, words, (x0 + x1) / 2, yb + 56, 'sans', 26, col, align='center')
        note(xs['⟨'], xs['f'] + 30, 'average over 50 frequencies', PAPER, yb=660)
        note(xs[' log'] + 20, xs['10'] + 50, 'factors of ten', STONE, yb=760)
        note(xs[' + P'] + 40, xs[' + P'] + 150, 'power penalty', SIGNAL, yb=660)
        text(c, 'one design  →  one number  ·  lower is better', W / 2, 920, 'mono', 22, STONE, align='center', tracking=2)
        subtitle(c, 'Same colour, same thing: the blue curve is S(f), the gold one is Voyager.')
    return save(s, 'B-3b1b-equation')

# ------------------------------------------------------------------ C · Expectation vs reality (measured)
def frame_C():
    s = new()
    with s as c:
        c.clear(argb(INK)); vignette(c)
        line(c, W / 2, 150, W / 2, 900, HAIR, 2)
        heavy(c, 'EXPECTATION', W / 4, 210, 64, STONE, align='center')
        heavy(c, 'REALITY', 3 * W / 4, 210, 64, PAPER, align='center')
        u = np.linspace(-1, 1, 100)
        poly(c, np.c_[W / 4 + u * 330, 660 - 280 * u ** 2], PAPER, 3)
        uu = np.linspace(-0.72, 0, 20)
        poly(c, np.c_[W / 4 + uu * 330, 660 - 280 * uu ** 2 - 22], STONE, 2, dash=(8, 8))
        circle(c, W / 4 - 0.72 * 330, 660 - 280 * 0.72 ** 2 - 18, 16, PAPER)
        text(c, 'a smooth bowl. roll downhill. done.', W / 4, 820, 'sans', 28, STONE, align='center')
        fam = [('reflectivity', 'rel1e-6:reflectivity'), ('tuning', 'rel1e-6:tuning'), ('length', 'rel1e-6:length'),
               ('mass', 'rel1e-6:mass'), ('laser power', 'rel1e-6:power'), ('squeeze level', 'rel1e-6:db')]
        base = D.SIM_BASE
        x0 = 1130; y0 = 330
        text(c, f'one knob family × 1.000001  ·  start {base:+.2f}', x0, y0 - 40, 'mono', 18, STONE, tracking=1)
        for i, (nm, key) in enumerate(fam):
            v = D.FAM.get(key, base); d = v - base
            y = y0 + i * 72
            text(c, nm, x0, y + 30, 'sans', 28, PAPER)
            w_ = 40 + 380 * min(d / 4.85, 1.0)
            if d > 1e-4:
                rect(c, x0 + 230, y + 4, w_, 34, SIGNAL if d > 1 else PAPER)
                text(c, f'{v:+.2f}', x0 + 250 + w_, y + 32, 'mono', 26, SIGNAL if d > 1 else PAPER)
            else:
                text(c, 'no change', x0 + 230, y + 30, 'mono', 22, STONE)
        sticker(c, 'one millionth.', 1440, 790, rot=-3, size=34)
        subtitle(c, 'Nudge every mirror by a millionth and the loss jumps from −0.30 to +4.52. Nudge every mass: nothing.')
    return save(s, 'C-expectation-vs-reality')

# ------------------------------------------------------------------ D · Apple-style reveal
def slab(c, cx, cy, sz, cells, a=1.0, lift=0.0):
    """Isometric extruded 3x3 tile with soft top light."""
    def iso(x, y, z): return (cx + (x - y) * sz * 0.87, cy + (x + y) * sz * 0.5 - z * sz)
    top = [iso(-1.5, -1.5, lift), iso(1.5, -1.5, lift), iso(1.5, 1.5, lift), iso(-1.5, 1.5, lift)]
    th = 0.22
    for face, col in (([iso(1.5, -1.5, lift), iso(1.5, 1.5, lift), iso(1.5, 1.5, lift - th), iso(1.5, -1.5, lift - th)], (46, 45, 41)),
                      ([iso(-1.5, 1.5, lift), iso(1.5, 1.5, lift), iso(1.5, 1.5, lift - th), iso(-1.5, 1.5, lift - th)], (30, 30, 27))):
        c.drawPath(path_of(face, close=True), fill(col, a))
    g = skia.GradientShader.MakeLinear([skia.Point(*top[0]), skia.Point(*top[2])], [argb((74, 72, 66), a), argb((40, 39, 35), a)])
    c.drawPath(path_of(top, close=True), skia.Paint(Shader=g, AntiAlias=True))
    for k, typ in enumerate(cells):
        i, j = divmod(k, 3)
        q = [iso(j - 1.5 + 0.08, i - 1.5 + 0.08, lift), iso(j - 0.5 - 0.08, i - 1.5 + 0.08, lift), iso(j - 0.5 - 0.08, i - 0.5 - 0.08, lift), iso(j - 1.5 + 0.08, i - 0.5 - 0.08, lift)]
        c.drawPath(path_of(q, close=True), stroke(PAPER if typ else HAIR, 1.2, a * (0.8 if typ else 0.5)))
        if typ == 2:
            m = np.mean(q, 0); circle(c, m[0], m[1], sz * 0.12, SIGNAL, a=a)

def frame_D():
    s = new()
    with s as c:
        c.clear(argb((6, 6, 5)))
        g = skia.GradientShader.MakeRadial(skia.Point(W / 2, 420), 620, [argb((40, 38, 33)), argb((6, 6, 5))])
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))
        text(c, 'One more thing.', W / 2, 120, 'serif', 40, STONE, align='center')
        for k in range(5):
            slab(c, W / 2, 470, 70, layout_cells(7 + k * 3, lasers=2), a=0.35 + 0.13 * k, lift=k * 0.42)
        text(c, 'The Library.', W / 2, 760, 'serif', 128, PAPER, align='center')
        cols = [(f'{D.Q["library_entries"]}', 'deep designs'), ('×4', 'free quarter turns'), (f'{D.Q["median_first_lock_min"]:.0f} min', 'median time to lock')]
        for i, (big, small) in enumerate(cols):
            x = W / 2 + (i - 1) * 380
            text(c, big, x, 880, 'monol', 56, PAPER, align='center')
            text(c, small, x, 925, 'sans', 24, STONE, align='center')
    return save(s, 'D-apple-reveal')

# ------------------------------------------------------------------ E · academic figure plate (paper mode)
def frame_E():
    s = new()
    with s as c:
        c.clear(argb(PAPER))
        heavy(c, 'Figure 3', MX, 150, 34, INK, tf=SEMI)
        text(c, '|  Locking early predicts the final score.', MX + 150, 150, 'serif', 38, INK)
        # panel a: lock buckets
        heavy(c, 'a', MX, 250, 30, INK, tf=SEMI)
        x0, y0, x1, y1 = 200, 300, 860, 700
        def Ya(v): return lerp(y0, y1, -v / 0.42)
        line(c, x0, Ya(0), x1, Ya(0), INK, 1.4)
        for v in (-0.1, -0.2, -0.3, -0.4):
            line(c, x0, Ya(v), x1, Ya(v), (200, 194, 182), 1)
            text(c, f'{v:+.1f}', x0 - 14, Ya(v) + 6, 'monor', 18, (90, 88, 82), align='right')
        for i, (lab, n, v) in enumerate(D.Q['lock_buckets']):
            x = lerp(x0 + 110, x1 - 110, i / 2)
            rect(c, x - 70, Ya(0), 140, Ya(v) - Ya(0), SIGNAL if i == 0 else (120, 116, 108))
            text(c, f'{v:+.3f}', x, Ya(v) + 30, 'monor', 20, INK, align='center')
            text(c, f'lock {lab}', x, y1 + 40, 'sans', 22, INK, align='center')
            text(c, f'n = {n}', x, y1 + 68, 'monor', 18, (90, 88, 82), align='center')
        text(c, 'final loss at 4 h', x0 - 60, y0 - 20, 'sans', 20, (90, 88, 82))
        # panel b: post-lock slide
        heavy(c, 'b', 1000, 250, 30, INK, tf=SEMI)
        bx0, bx1 = 1080, 1780
        def Xb(m): return lerp(bx0, bx1, math.log(m / 10) / math.log(18))
        def Yb(v): return lerp(y0, y1, -v / 0.36)
        for v in (-0.1, -0.2, -0.3):
            line(c, bx0, Yb(v), bx1, Yb(v), (200, 194, 182), 1)
            text(c, f'{v:+.1f}', bx0 - 14, Yb(v) + 6, 'monor', 18, (90, 88, 82), align='right')
        pts = D.Q['post_lock']
        poly(c, [(Xb(m), Yb(pts[0][1] - 0.05 * math.log2(m / 10))) for m in np.geomspace(10, 180, 30)], (120, 116, 108), 1.6, dash=(6, 6))
        poly(c, [(Xb(m), Yb(v)) for m, v in pts], INK, 2.6)
        for m, v in pts:
            circle(c, Xb(m), Yb(v), 6, SIGNAL)
            text(c, f'+{m}', Xb(m), y1 + 40, 'monor', 18, INK, align='center')
        text(c, 'minutes after the first lock (log scale)', (bx0 + bx1) / 2, y1 + 72, 'sans', 20, (90, 88, 82), align='center')
        cap = ('a, Final loss after 4 h, grouped by when the run first locked onto a donor. b, Median best loss after the lock; '
               'dashed line: −0.05 per doubling of time. 156 local 4 h runs on A100; lower is better.')
        from base import wrap
        for k, l in enumerate(wrap(cap, 'sans', 24, W - 2 * MX)):
            text(c, l, MX, 880 + k * 34, 'sans', 24, (60, 58, 54))
    return save(s, 'E-academic-figure')

# ------------------------------------------------------------------ F · honest humour: the speedrun
def frame_F():
    s = new()
    with s as c:
        c.clear(argb(INK)); vignette(c)
        heavy(c, 'ROUND 3 SPEEDRUN', MX, 230, 96, PAPER)
        sticker(c, 'any%*', MX + 30 + heavy(c, '', 0, 0, 96) + skia.Font(HEAVY, 96).measureText('ROUND 3 SPEEDRUN'), 200, rot=6, size=40)
        text(c, '00:30:00', MX, 420, 'monol', 120, PAPER)
        text(c, 'when the winner was already below Voyager', MX, 470, 'sans', 28, STONE)
        x0, x1, yz = 960, 1800, 640
        bw = (x1 - x0) / len(D.BOARD)
        for b in D.BOARD:
            v = max(min(b['loss'], 1.0), -1.0); ours = b['id'] == 's_boehler'
            x = x0 + (b['rank'] - 0.5) * bw
            y0_, y1_ = sorted((yz, yz - v * 220))
            rect(c, x - bw * 0.36, y0_, bw * 0.72, max(y1_ - y0_, 1), OURS if ours else SIGNAL if v < 0 else STONE, a=1 if ours or v < 0 else 0.45)
        xo = x0 + (D.OURS_R3['rank'] - 0.5) * bw; x3 = x0 + 2.5 * bw
        arc = [(lerp(xo, x3, k), yz - 60 - 160 * math.sin(math.pi * k)) for k in np.linspace(0, 1, 30)]
        poly(c, arc, OURS, 3, dash=(10, 8))
        c.drawPath(path_of([(x3 - 12, yz - 78), (x3, yz - 56), (x3 + 14, yz - 76)]), stroke(OURS, 3))
        heavy(c, '17 → 3', (xo + x3) / 2, yz - 240, 54, OURS, align='center')
        text(c, '* local A100 re-run of the same 10 layouts. Not an official score. Please don’t @ us.', MX, 930, 'mono', 22, STONE, tracking=1)
        subtitle(c, 'Same ten layouts, our library build: minus zero point three one. That would have been third.')
    return save(s, 'F-honest-speedrun')

# ------------------------------------------------------------------ G · 3B1B magnifier on the plateau
def frame_G():
    s = new()
    with s as c:
        c.clear(argb(INK)); vignette(c)
        cam = mkcam(-40, 44, 5.0 * 1.4, (0, 0, 0.05), cx=1180, cy=600)
        te = draw_terrain(c, 0.0, cam, None)
        P = (TR.PL[0] + 0.05, TR.PL[1], float(te.hw(np.array(TR.PL[0] + 0.05), np.array(TR.PL[1]))) + 0.02)
        dot3(c, cam, P, 1.0, r=9)
        px, py = cam.p2(*P)
        mx_, my_, R = 560, 470, 190
        line(c, px, py, mx_ + R * 0.7, my_ + R * 0.7, PAPER, 1.4, 0.8)
        circle(c, mx_, my_, R, INK, a=0.95); circle(c, mx_, my_, R, PAPER, a=1, w=3)
        circle(c, mx_, my_ - 10, 16, PAPER)
        line(c, mx_ + 18, my_ - 10, mx_ + 30, my_ - 10, OURS, 3)
        text(c, 'the whole gradient ↑', mx_, my_ + 50, 'mono', 20, OURS, align='center')
        text(c, '×10,000 zoom', mx_, my_ + R - 30, 'mono', 18, STONE, align='center')
        c.drawRoundRect(skia.Rect.MakeXYWH(px + 30, py - 150, 330, 90), 40, 40, fill(PAPER))
        text(c, 'which way is down?', px + 195, py - 95, 'serifi', 36, INK, align='center')
        heavy(c, 'The plateau.', MX, 220, 72, PAPER)
        text(c, 'wide, flat, and quietly expensive', MX, 270, 'sans', 28, STONE)
        subtitle(c, 'On a plateau the slope is almost zero, so every step is a guess.')
    return save(s, 'G-3b1b-plateau-magnifier')

def sheet(paths, out):
    imgs = [skia.Image.open(p) for p in paths]
    tw, th, pad = 960, 540, 12
    rows = (len(imgs) + 1) // 2
    s = skia.Surface(2 * tw + 3 * pad, rows * (th + pad) + pad)
    with s as c:
        c.clear(argb((40, 40, 38)))
        for k, im in enumerate(imgs):
            r, q = divmod(k, 2)
            c.drawImageRect(im, skia.Rect.MakeXYWH(pad + q * (tw + pad), pad + r * (th + pad), tw, th),
                            skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear))
    s.makeImageSnapshot().save(out, skia.kPNG); return out

if __name__ == '__main__':
    ps = [f() for f in (frame_A, frame_B, frame_C, frame_D, frame_E, frame_F, frame_G)]
    print('\n'.join(ps)); print(sheet(ps, 'out/style/sheet.png'))
