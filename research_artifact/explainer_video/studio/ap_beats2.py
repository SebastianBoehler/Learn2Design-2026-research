"""Approach explainer, beats 6, 7, 9, 11, 12, 13: the insight, the library, the commit, the result, after the deadline
(embargoed), the recap. Beats 5, 8 and 10 are the tested scenes in ex_scenes. Same signature as ap_beats1."""
import math
import numpy as np
import skia
from core import text, argb, mix, path_of, lerp, clamp, ph, out_cubic, out_expo, inout_cubic, \
    INK, PAPER, STONE, HAIR, SIGNAL, OURS
import ap_script as S
import ex_curve as E, ex_scenes as X, ex_flat as F, ex_hud as U
from ap_beats1 import pen, fillp, headline, dial

W, H = 1920, 1080

def bar(c, x, y, w, frac, a=1.0, rgb=OURS, h=12):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h / 2, h / 2), fillp(HAIR, a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, max(h, w * clamp(frac)), h), h / 2, h / 2), fillp(rgb, a))

# ---------------------------------------------------------------- 6. the insight: the start matters more than the walk
def b_insight(c, lt, dur, T0):
    i2 = S.local('i2', T0)
    k = out_cubic(ph(lt, 0.3, 0.6)) * (1 - ph(lt, i2 - 0.2, 0.5))           # the 4-hour run, first 15 minutes marked
    x0, w = 360, 1200
    text(c, 'One four-hour run', x0, 170, 'sans', 36, STONE, alpha=k)
    bar(c, x0, 200, w, out_cubic(ph(lt, 0.4, 1.4)), k, HAIR)
    kk = out_cubic(ph(lt, 1.6, 0.5)) * (1 - ph(lt, i2 - 0.2, 0.5))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0, 200, w * 15 / 240 * kk, 12), 6, 6), fillp(SIGNAL, kk))
    text(c, 'The gap opened in the first 15 minutes', x0, 268, 'serif', 48, PAPER, alpha=kk)
    path, _ = E.trap(); deep = E.roll(5.25, 90, lr=0.006, mu=0.8)
    st = X.State(view=X.FULL, deep=1.0)
    st.balls.append((E.TRAP, 0.0, OURS, 0.55, 14, False))
    f = ph(lt, i2, 0.45)
    if f > 0: st.balls.append((E.at(deep, (lt - i2 - 0.45) * 30) if f >= 1 else deep[0], (1 - f ** 2) * 0.9 if f < 1 else 0, OURS, 1.0, 14, False))
    P = F.scene(c, st, X.FULL); U.axis_hint(c)
    if lt > i2 + 1.4:
        U.pointer(c, P, E.TRAP, 'Same walk, shallow start', lt, i2 + 1.4)
        U.pointer(c, P, E.DEEP, 'Same walk, deep start', lt, i2 + 1.8)

# ---------------------------------------------------------------- 7. the library: recipes for a new kitchen
PARTS = (('Laser', SIGNAL), ('Mirrors', OURS), ('Lengths', PAPER), ('Squeezer', STONE))

def card(c, x, y, w, h, a=1.0, seed=0, rows=True):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h * 0.08, h * 0.08), fillp(mix(INK, (255, 255, 255), 0.6), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h * 0.08, h * 0.08), pen(HAIR, 1.5, a))
    if rows:
        rng = np.random.default_rng(seed)
        for i, (_, rgb) in enumerate(PARTS):
            yy = y + h * (0.2 + 0.2 * i); c.drawRect(skia.Rect.MakeXYWH(x + w * 0.12, yy, w * 0.76 * rng.uniform(0.3, 1), h * 0.08), fillp(rgb, 0.8 * a))

def b_library(c, lt, dur, T0):
    b2 = S.local('b2', T0); out = inout_cubic(ph(lt, b2 - 0.5, 0.6))
    if out < 1:                                                            # 800 cards: 40 x 20
        n = int(800 * out_cubic(ph(lt, 0.3, 2.4)))
        for i in range(n):
            q, r = divmod(i, 40); card(c, 250 + r * 36, 300 + q * 30, 30, 24, 1 - out, i)
        headline(c, f'{n} deep designs', lt, 0.3, y=170)
        text(c, 'from 237 earlier layouts', W / 2, 250, 'sans', 40, STONE, alpha=ph(lt, 2.4, 0.4) * (1 - out), align='center')
    b3 = S.local('b3', T0); out2 = inout_cubic(ph(lt, b3 - 0.4, 0.6))
    if lt >= b2 - 0.2 and out2 < 1:
        a = ph(lt, b2 - 0.2, 0.4) * (1 - out2); cx, cy = 520, 560
        card(c, cx - 170, cy - 230, 340, 460, a, 7)
        text(c, 'Recipe', cx, cy - 260, 'serif', 56, PAPER, alpha=a, align='center')
        for i, (lab, rgb) in enumerate(PARTS):
            text(c, lab, cx - 130, cy - 230 + 460 * (0.2 + 0.2 * i) - 10, 'sans', 26, STONE, alpha=a)
        nodes = ((1250, 420, 'Laser', SIGNAL), (1480, 420, 'Mirrors', OURS), (1250, 700, 'Lengths', PAPER), (1480, 700, 'Mirrors', OURS), (1700, 560, 'Filter', None))
        text(c, 'New kitchen', 1470, 300, 'serif', 56, PAPER, alpha=a, align='center')
        for j, (x, y, lab, rgb) in enumerate(nodes):                       # the new layout: parts keyed by kind
            c.drawCircle(x, y, 58, pen(rgb or STONE, 3, a)); text(c, lab, x, y + 100, 'sans', 30, STONE, alpha=a, align='center')
        for j, (x, y, lab, rgb) in enumerate(nodes):                       # each part takes the donor's matching value
            k = out_cubic(ph(lt, b2 + 0.8 + 0.45 * j, 0.7))
            if k <= 0: continue
            if rgb is None:
                text(c, 'median', x, y + 10, 'sans', 30, STONE, alpha=k, align='center'); continue
            i = [p[0] for p in PARTS].index(lab); sy = cy - 230 + 460 * (0.24 + 0.2 * i)
            pth = skia.Path(); pth.moveTo(cx + 170, sy); pth.cubicTo(cx + 420, sy, x - 260, y, x - 60, y)
            p = pen(rgb, 3, a * 0.8)
            if k < 1: p.setPathEffect(skia.TrimPathEffect.Make(0, k))
            c.drawPath(pth, p)
            c.drawCircle(x, y, 58 * k * 0.6, fillp(rgb, 0.85 * a))
    if lt >= b3 - 0.2:                                                     # the recipes become the balls, on a new landscape
        a = ph(lt, b3 - 0.2, 0.5)
        c.saveLayerAlpha(None, int(255 * a))
        P = F.scene(c, X.State(view=X.FULL, draw=out_cubic(ph(lt, b3, 1.6))), X.FULL); U.axis_hint(c)
        text(c, 'New layout: a landscape we have never seen', W / 2, 190, 'serif', 64, PAPER, align='center')
        for j, x in enumerate((2.95, 5.47, 3.3, 7.25, 5.62, 3.62)):
            f = ph(lt, b3 + 2.2 + 0.55 * j, 0.9)
            if f <= 0: continue
            bx, by = P(x); r = 13; m = out_cubic(clamp((f - 0.3) / 0.5))       # card -> ball while it falls
            y = lerp(120, by - r, f ** 2); w = lerp(60, 2 * r, m); h = lerp(80, 2 * r, m)
            col = mix((255, 255, 255), OURS, m)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - w / 2, y - h / 2, w, h), lerp(6, r, m), lerp(6, r, m)), fillp(col))
            if m < 1: c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - w / 2, y - h / 2, w, h), 6, 6), pen(HAIR, 1.5, 1 - m))
        c.restore()

# ---------------------------------------------------------------- 9. commit at 33 %
def b_commit(c, lt, dur, T0):
    tc = 0.42 * dur; k = out_cubic(ph(lt, tc, 0.6))
    st = X.State(view=X.FULL, deep=1.0)
    paths, cut = E.audition(); surv = np.where(cut == 3)[0]
    for j, i in enumerate(surv):
        keep = j < 2
        st.balls.append((paths[i, -1], 0.0, OURS if keep or k < 1 else STONE, 1.0 if keep else 1 - 0.85 * k, 11, (not keep) and k > 0.5))
    P = F.scene(c, st, X.FULL); U.axis_hint(c)
    text(c, 'Budget', 360, 170, 'sans', 36, STONE); bar(c, 360, 190, 1200, lerp(0.12, 0.33, out_cubic(clamp(lt / tc))))
    for m, lab in ((0.33, 'Commit'), (0.75, 'Split')):
        hit = m <= lerp(0.12, 0.33, clamp(lt / tc)) + 1e-3
        c.drawRect(skia.Rect.MakeXYWH(360 + 1200 * m - 1.5, 178, 3, 36), fillp(SIGNAL if hit else STONE))
        text(c, lab, 360 + 1200 * m, 258, 'sans', 32, SIGNAL if hit else STONE, align='center')
    if k > 0:
        bx, by = P(E.DEEP)
        for d in (0.0, 0.25):
            q = ph(lt, tc + d, 0.8)
            if 0 < q < 1: c.drawCircle(bx, by - 22, lerp(20, 120, out_cubic(q)), pen(OURS, 3, 1 - q))
        U.pointer(c, P, E.DEEP, 'Two lineages, fresh momentum', lt, tc + 0.4)

# ---------------------------------------------------------------- 11. does it work (measured, paired by layout)
PANEL7 = ((0.3395, 0.1701), (0.3178, -0.2185), (0.1523, 0.1048), (-0.0607, 0.1948), (0.2963, 0.0587),
          (0.0670, -0.1597), (-0.1524, -0.1628), (0.1601, 0.0195))       # report figures.py PANEL7: loss at 4 h

def b_result(c, lt, dur, T0):
    x0, x1, y0, y1 = 700, 1220, 310, 800; Y = lambda v: y1 - (v + 0.3) / 0.7 * (y1 - y0)
    c.drawLine(x0 - 120, Y(0), x1 + 120, Y(0), pen(HAIR, 2))
    text(c, '0', x0 - 140, Y(0) + 10, 'sans', 30, STONE, align='right')
    for x, lab in ((x0, 'Refine one incumbent'), (x1, 'Library + audition')):
        text(c, lab, x, y1 + 70, 'serif', 44, PAPER, align='center')
    for i, (a, b) in enumerate(PANEL7):
        k1 = out_cubic(ph(lt, 0.4 + 0.12 * i, 0.4)); k2 = out_cubic(ph(lt, 1.6 + 0.2 * i, 0.6))
        c.drawCircle(x0, Y(a), 12, fillp(STONE, k1))
        if k2 > 0:
            better = b < a
            c.drawLine(x0, Y(a), lerp(x0, x1, k2), lerp(Y(a), Y(b), k2), pen(OURS if better else STONE, 3, 0.8))
            if k2 >= 1: c.drawCircle(x1, Y(b), 12, fillp(OURS if better else STONE))
    k = out_cubic(ph(lt, 3.8, 0.5))
    for x, v in ((x0, np.mean([p[0] for p in PANEL7])), (x1, np.mean([p[1] for p in PANEL7]))):
        c.drawLine(x - 60, Y(v), x + 60, Y(v), pen(PAPER, 5, k, False)); text(c, f'{v:+.3f}', x + 80, Y(v) + 12, 'sans', 32, PAPER, alpha=k)
    headline(c, 'Better on 7 of 8 new layouts', lt, 4.4)
    text(c, 'Loss after 4 h, lower is better · paired by layout', W / 2, 250, 'sans', 32, STONE, alpha=ph(lt, 4.8, 0.4), align='center')

# ---------------------------------------------------------------- 12. after the deadline (EMBARGOED: full cut only)
def b_after(c, lt, dur, T0):
    p2 = S.local('p2', T0); out = inout_cubic(ph(lt, p2 - 0.4, 0.5))
    if out < 1:                                                            # same clock, many more evaluations
        a = 1 - out
        for j, (lab, n, rgb) in enumerate((('Reference simulator', 1, STONE), ('Exact solver, 13–21× faster', 16, OURS))):
            y = 470 + j * 190; text(c, lab, 260, y - 30, 'sans', 38, PAPER, alpha=a)
            fill_ = clamp((lt - 0.6) / 4.0)
            for i in range(int(fill_ * 24 * n)):
                c.drawRect(skia.Rect.MakeXYWH(260 + i * 1400 / (24 * n), y, max(2.0, 1400 / (24 * n) * 0.55), 50), fillp(rgb, a))
        headline(c, 'Same clock, many more steps', lt, 0.4)
    if lt >= p2 - 0.2:                                                     # 26 bands, each its own landscape
        a = ph(lt, p2 - 0.2, 0.4); done = 0
        for k in range(26):
            r, q = divmod(k, 7); off = 1.0 if r == 3 else 0
            x0 = 230 + (q + off) * 210; y0 = 300 + r * 160
            rng = np.random.default_rng(300 + k); sh = rng.uniform(0, 8); deepx = rng.uniform(1.5, 6.5)
            xs = np.linspace(0, 8, 120); ys = E.L((xs + sh) % 8) * 0.5 - 1.1 * np.exp(-(xs - deepx) ** 2 / 0.08)
            pts = np.c_[x0 + xs / 8 * 180, y0 + 60 - ys * 40]
            c.drawPath(path_of(pts), pen(PAPER, 2, a))
            f = ph(lt, p2 + 0.6 + 0.14 * k, 0.4)
            if f > 0:
                yb = y0 + 60 - (float(np.interp(deepx, xs, ys)) * 40) - 9
                c.drawCircle(x0 + deepx / 8 * 180, lerp(y0 - 30, yb, f ** 2), 9, fillp(OURS, a)); done += f >= 1
        headline(c, f'{done} of 26 frequency bands deeper than GraviTune’s best', lt, p2, size=64)
        text(c, 'Preliminary', W / 2, 250, 'sans', 36, STONE, alpha=ph(lt, p2 + 4.5, 0.4), align='center')

# ---------------------------------------------------------------- 13. recap (tabletop hero shot)
def b_recap(c, lt, dur, T0):
    import ex_table as TB
    e1 = S.local('e2', T0); d = S.CUE_T.get('e2', (0, 3.0))[1]
    headline(c, 'The method in three moves', lt, S.local('e1', T0), y=190, size=76)
    shots = ((X.audition, 2.6, 'Drop wide.'), (X.audition, 14.0, 'Keep the deep ones.'), (X.leader_copy, 14.0, 'Go to the bottom.'))
    for j, (fn, t, lab) in enumerate(shots):
        k = out_cubic(ph(lt, e1 + j * d / 3 - 0.2, 0.5))
        if k <= 0: continue
        x0 = 60 + j * 610; st = fn(t); st.hud = []; st.caption = ''; st.lens = None
        c.saveLayerAlpha(None, int(255 * k))
        TB.scene(c, st, st.view, (x0, 260, x0 + 580, 720), rscale=0.65 if j < 2 else 1.0)
        text(c, lab, x0 + 290, 820, 'serif', 64, PAPER, align='center')
        c.restore()
    text(c, 'Learn2Design 2026 · donor transplants and committed refinement', W / 2, 900, 'sans', 34, STONE, alpha=ph(lt, e1 + d + 0.4, 0.5), align='center')
