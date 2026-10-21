"""Ball-game trailer, part 3: tasteful overlays (round counter, budget bar, badges). Inter type, sentence case, only labels that carry information."""
import math
import numpy as np
import skia
from core import text, text_width, argb, mix, clamp, lerp, ph, out_cubic, out_expo, inout_cubic, out_quart
from arcade_world import W, H, BG, CYAN, ORANGE, PINK, DIM, WHITE, TEXT
from core import STONE, HAIR

SOFT = STONE

def pill(c, x, y, w, h, rgb, a=1.0, fill_a=0.14):
    r = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h / 2, h / 2)
    c.drawRRect(r, skia.Paint(AntiAlias=True, Color=argb(rgb, fill_a * a)))
    p = skia.Paint(AntiAlias=True, Color=argb(rgb, 0.9 * a), StrokeWidth=2); p.setStyle(skia.Paint.kStroke_Style)
    c.drawRRect(r, p)

def headline(c, s, x, y, t, t0, t1=None, size=84, rgb=TEXT, align='center', family='serif'):
    """Rise in, drop out. Returns visibility 0..1."""
    k = out_expo(ph(t, t0, 0.5)); ko = inout_cubic(ph(t, t1, 0.35)) if t1 is not None else 0.0
    a = k * (1 - ko)
    if a <= 0.01: return 0.0
    text(c, s, x, y + (1 - k) * 34 + ko * -20, family, size, rgb, alpha=a, align=align)
    return a

def card(c, lines, t, t0, t1, size=120, sub=None):
    """Full-frame title card over a darkened frame (the cold-open gag)."""
    a = out_cubic(ph(t, t0, 0.25)) * (1 - out_cubic(ph(t, t1 - 0.25, 0.25)))
    if a <= 0: return
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(BG, 0.94 * a)))
    for i, s in enumerate(lines):
        k = out_expo(ph(t, t0 + 0.08 + i * 0.25, 0.5))
        text(c, s, W / 2, H / 2 + 20 + (i - (len(lines) - 1) / 2) * size * 1.1 + (1 - k) * 30, 'serif', size, TEXT, alpha=a * k, align='center')
    if sub: text(c, sub, W / 2, H / 2 + size * 0.6 + 90, 'sans', 34, SOFT, alpha=a, align='center')

def counter(c, seq, shown, x, y, t, t0, size=52):
    """'219 → 96 → 32 → 16': numbers already reached are bright, the current one glows cyan."""
    a = out_cubic(ph(t, t0, 0.3))
    if a <= 0: return
    xx = x
    for i, n in enumerate(seq):
        on = i <= shown
        col = CYAN if i == shown else TEXT if on else HAIR
        xx += text(c, str(n), xx, y, 'serif', size, col, alpha=a)
        if i < len(seq) - 1:
            xx += 18; xx += text(c, '→', xx, y - 4, 'sans', size * 0.7, SOFT if on else HAIR, alpha=a) + 18

def budget_bar(c, frac, t, t0, marks=(), x=360, y=92, w=1200, h=10, label='Budget'):
    """Run budget as a thin bar with marks at commit (33 %) and annealing (75 %)."""
    a = out_cubic(ph(t, t0, 0.3))
    if a <= 0: return
    text(c, label, x, y - 22, 'sans', 30, SOFT, alpha=a)
    text(c, f'{int(round(frac * 100))} %', x + w, y - 22, 'serif', 40, TEXT, alpha=a, align='right')
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), h / 2, h / 2), skia.Paint(AntiAlias=True, Color=argb(HAIR, a)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w * clamp(frac), h), h / 2, h / 2), skia.Paint(AntiAlias=True, Color=argb(CYAN, a)))
    for m, name in marks:
        hit = frac >= m - 1e-3
        mx = x + w * m
        c.drawRect(skia.Rect.MakeXYWH(mx - 1.5, y - 8, 3, h + 16), skia.Paint(Color=argb(ORANGE if hit else SOFT, a)))
        text(c, name, mx, y + h + 44, 'sans', 30, ORANGE if hit else SOFT, alpha=a, align='center')

def step_bar(c, label, val, x, y, rgb, a=1.0, w=360):
    if a <= 0.01: return
    text(c, label, x, y, 'sans', 32, rgb, alpha=a)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 18, w, 12), 6, 6), skia.Paint(AntiAlias=True, Color=argb(HAIR, a)))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + 18, max(12, w * clamp(val)), 12), 6, 6), skia.Paint(AntiAlias=True, Color=argb(rgb, a)))

def badge(c, s, sub, x, y, t, t0, rgb=ORANGE):
    """Achievement badge: pops with a spring, holds."""
    k = out_quart(ph(t, t0, 0.35))
    if k <= 0: return
    s_ = 0.85 + 0.15 * k + 0.06 * math.sin(clamp((t - t0) / 0.35) * math.pi)
    c.save(); c.translate(x, y); c.scale(s_, s_)
    w = text_width(s, 'serif', 56) + 80
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-w / 2 - 20, -82, w + 40, 190), 28, 28), skia.Paint(AntiAlias=True, Color=argb(BG, 0.9 * k)))
    pill(c, -w / 2, -62, w, 92, rgb, a=k, fill_a=0.10)
    text(c, s, 0, 0, 'serif', 56, TEXT, alpha=k, align='center')
    if sub: text(c, sub, 0, 82, 'sans', 32, SOFT, alpha=k, align='center')
    c.restore()

def ring(c, x, y, t, t0, rgb, r0=10, r1=90, dur=0.7):
    """Expanding ring (fresh momentum, split, pickup)."""
    k = ph(t, t0, dur)
    if k <= 0 or k >= 1: return
    p = skia.Paint(AntiAlias=True, Color=argb(rgb, (1 - k) ** 1.5), StrokeWidth=4 * (1 - k) + 1); p.setStyle(skia.Paint.kStroke_Style)
    c.drawCircle(x, y, lerp(r0, r1, out_cubic(k)), p)

def flash(c, t, t0, dur=0.35, a=0.55):
    a *= 0.5
    k = ph(t, t0, dur)
    if 0 < k < 1: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(WHITE, a * (1 - k) ** 2)))

def library(c, t, t0, n=40, y=118, a=1.0):
    """The library: a shelf of solved designs (glowing cartridges) the balls drop from."""
    k = out_cubic(ph(t, t0, 0.5)) * a
    if k <= 0: return
    w, gap = 26, 12; x0 = W / 2 - (n * (w + gap) - gap) / 2
    for i in range(n):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + i * (w + gap), y, w, 34), 5, 5),
                    skia.Paint(AntiAlias=True, Color=argb(CYAN, k * (0.35 + 0.25 * (i % 3 == 0)))))
    text(c, 'Library of designs we had already solved', W / 2, y - 22, 'sans', 32, SOFT, alpha=k, align='center')

def speed_lines(c, t, k, cx=W / 2, cy=H / 2, n=36):
    """Radial streaks for the speed power-up."""
    if k <= 0.01: return
    rng = np.random.default_rng(5)
    p = skia.Paint(AntiAlias=True, StrokeWidth=2); p.setStyle(skia.Paint.kStroke_Style)
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi); sp = rng.uniform(0.6, 1.4); ph_ = rng.uniform(0, 1)
        r0 = ((t * sp * 1.8 + ph_) % 1.0) * 1200 + 120; r1 = r0 + 140 * sp
        p.setColor(argb(CYAN, 0.18 * k))
        c.drawLine(cx + r0 * math.cos(ang), cy + r0 * math.sin(ang), cx + r1 * math.cos(ang), cy + r1 * math.sin(ang), p)

def token(c, x, y, t, s, a=1.0):
    """Spinning pickup token with its label."""
    if a <= 0.01: return
    sq = abs(math.cos(t * 3.0)) * 0.8 + 0.2
    c.save(); c.translate(x, y + 8 * math.sin(t * 4)); c.scale(sq, 1)
    c.drawCircle(0, 0, 56, skia.Paint(AntiAlias=True, Color=argb(CYAN, a)))
    p = skia.Paint(AntiAlias=True, Color=argb(TEXT, 0.25 * a), StrokeWidth=3); p.setStyle(skia.Paint.kStroke_Style)
    c.drawCircle(0, 0, 56, p); c.restore()
    bolt = [(8, -34), (-14, 4), (0, 4), (-8, 34), (14, -4), (0, -4)]
    c.save(); c.translate(x, y + 8 * math.sin(t * 4)); c.scale(sq, 1)
    pth = skia.Path(); pth.moveTo(*bolt[0]); [pth.lineTo(*q) for q in bolt[1:]]; pth.close()
    c.drawPath(pth, skia.Paint(AntiAlias=True, Color=argb(WHITE, a))); c.restore()
    text(c, s, x, y + 130, 'serif', 64, TEXT, alpha=a, align='center')
