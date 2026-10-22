"""Approach explainer, overlays: few, quiet, Inter, sentence case. Each carries one piece of information."""
import math
import skia
from core import text, text_width, argb, clamp, lerp, ph, out_cubic, out_expo, inout_cubic, INK, PAPER, STONE, HAIR, SIGNAL, OURS

W, H = 1920, 1080

def rise(t, t0, d=0.45): return out_expo(ph(t, t0, d))

def counter_big(c, s, t, t0):
    k = rise(t, t0)
    text(c, s, 140, 190 + (1 - k) * 26, 'serif', 92, PAPER, alpha=k)

def pointer(c, P, x, s, t, t0):
    """A thin leader line from a label down to a spot on the curve."""
    k = out_cubic(ph(t, t0, 0.5))
    if k <= 0: return
    bx, by = P(x, 0.0); ty = 330
    p = skia.Paint(AntiAlias=True, Color=argb(PAPER, 0.7 * k), StrokeWidth=2); p.setStyle(skia.Paint.kStroke_Style)
    c.drawLine(bx, ty + 14, bx, lerp(ty + 14, by - 26, k), p)
    text(c, s, bx, ty, 'sans', 40, PAPER, alpha=k, align='center')

def bracket(c, seq, shown, t, t0, x=W / 2, y=170):
    """219 → 96 → 32 → 16, centred; reached numbers ink, the current one in OURS, the rest hairline."""
    k = rise(t, t0)
    if k <= 0: return
    parts = []
    for i, n in enumerate(seq):
        parts.append((str(n), 'serif', 84, OURS if i == shown else PAPER if i < shown else HAIR))
        if i < len(seq) - 1: parts.append(('→', 'sans', 56, STONE if i < shown else HAIR))
    w = sum(text_width(s, f, z) for s, f, z, _ in parts) + 30 * (len(parts) - 1)
    xx = x - w / 2
    for s, f, z, col in parts:
        xx += text(c, s, xx, y + (1 - k) * 24 + (-6 if s == '→' else 0), f, z, col, alpha=k) + 30

def legend(c, items, t, t0, x=140, y=150):
    k = rise(t, t0)
    for i, (rgb, s) in enumerate(items):
        yy = y + i * 64 + (1 - k) * 20
        c.drawCircle(x + 14, yy - 14, 14, skia.Paint(AntiAlias=True, Color=argb(rgb, k)))
        text(c, s, x + 44, yy, 'sans', 44, PAPER, alpha=k)

def tags(c, P, xs, t, t0):
    legend(c, ((OURS, 'Leader'), (SIGNAL, 'Annealing copy')), t, t0)

def stride_bars(c, a, b, t, t0, x=140, y=880, w=420):
    """Step size of each ball as a bar: the leader's stays, the copy's shrinks to nothing."""
    k = rise(t, t0)
    if k <= 0: return
    text(c, 'Step size', x, y - 30, 'sans', 34, STONE, alpha=k)
    for i, (v, rgb) in enumerate(((a, OURS), (b, SIGNAL))):
        yy = y + i * 34
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, yy, w, 12), 6, 6), skia.Paint(AntiAlias=True, Color=argb(HAIR, k)))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, yy, max(12, w * clamp(v)), 12), 6, 6), skia.Paint(AntiAlias=True, Color=argb(rgb, k)))

def verdict(c, t, t0, x=900, y=190):
    k = rise(t, t0)
    text(c, 'Copy deeper in 12 of 13 runs', x, y + (1 - k) * 20, 'serif', 56, PAPER, alpha=k, align='center')
    k2 = rise(t, t0 + 0.4)
    text(c, 'by 0.007 on average', x, y + 56 + (1 - k2) * 20, 'sans', 38, STONE, alpha=k2, align='center')

def caption(c, s, a=1.0):
    """Scratch narration line (stands in for the voice in the test cut)."""
    if s: text(c, s, W / 2, H - 70, 'sans', 40, STONE, alpha=a, align='center')

def axis_hint(c, x=70, y0=330, y1=820, a=1.0):
    """Vocabulary on the left edge: up is worse, down is better (lower loss)."""
    p = skia.Paint(AntiAlias=True, Color=argb(STONE, 0.8 * a), StrokeWidth=2); p.setStyle(skia.Paint.kStroke_Style)
    c.drawLine(x, y0, x, y1, p); c.drawLine(x - 9, y1 - 14, x, y1, p); c.drawLine(x + 9, y1 - 14, x, y1, p)
    text(c, 'worse', x, y0 - 18, 'sans', 30, STONE, alpha=a, align='center')
    text(c, 'better', x, y1 + 44, 'sans', 30, STONE, alpha=a, align='center')
