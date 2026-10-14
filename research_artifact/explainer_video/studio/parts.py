"""Shared 2-D parts for chapters 10-13: 3x3 layout glyphs, chart frames. SCHEMATIC unless fed measured values."""
import math
import numpy as np
import skia
from core import *

def layout_cells(seed, lasers=2, fill=0.7):
    """Deterministic 3x3 layout: 0 empty, 1 mirror, 2 laser, 3 splitter, 4 detector."""
    rng = np.random.default_rng(seed)
    cells = [0] * 9
    order = list(rng.permutation(9))
    for i in order[:lasers]: cells[i] = 2
    for i in order[lasers:]:
        cells[i] = int(rng.choice([1, 1, 3, 4])) if rng.random() < fill else 0
    return cells

def glyph(c, x, y, s, cells, a=1.0, rot=0.0, rgb=PAPER, sealed=0.0, lit=None):
    """3x3 layout glyph centred at (x, y), cell pitch s, rotated by rot degrees (quarter turns are exact symmetries)."""
    if a <= 0: return
    c.save(); c.translate(x, y); c.rotate(rot)
    q = s * 0.84
    for k, typ in enumerate(cells):
        i, j = divmod(k, 3)
        cx, cy = (j - 1) * s, (i - 1) * s
        r = skia.Rect.MakeXYWH(cx - q / 2, cy - q / 2, q, q)
        hl = lit is not None and k in lit
        c.drawRoundRect(r, q * 0.12, q * 0.12, fill(INK, a * 0.9))
        c.drawRoundRect(r, q * 0.12, q * 0.12, stroke(PAPER if hl else HAIR if typ == 0 else STONE, 2.2 if hl else 1.2, a))
        u = q * 0.30
        if typ == 1:   # mirror
            line(c, cx - u, cy + u, cx + u, cy - u, rgb, 3.0, a)
        elif typ == 2:  # laser
            circle(c, cx, cy, q * 0.17, rgb, a=a)
            line(c, cx + q * 0.17, cy, cx + q * 0.40, cy, rgb, 1.6, a * 0.8)
        elif typ == 3:  # splitter
            line(c, cx - u, cy - u, cx + u, cy + u, rgb, 1.6, a)
            line(c, cx - u, cy + u, cx + u, cy - u, rgb, 1.0, a * 0.5)
        elif typ == 4:  # squeezer / detector
            circle(c, cx, cy, q * 0.20, rgb, a=a, w=1.6)
    if sealed > 0:
        R = skia.Rect.MakeXYWH(-1.5 * s - 6, -1.5 * s - 6, 3 * s + 12, 3 * s + 12)
        c.drawRoundRect(R, 10, 10, stroke(PAPER, 3.0, a * sealed))
    c.restore()

def axis_y(c, x0, x1, Y, vals, a, fmt='{:+.1f}', zero_label='0 = VOYAGER'):
    for v in vals:
        line(c, x0, Y(v), x1, Y(v), HAIR, 1, a)
        text(c, fmt.format(v) if v else '0', x0 - 14, Y(v) + 5, 'mono', 14, STONE, alpha=a, align='right', tracking=1)
    line(c, x0, Y(0), x1, Y(0), STONE, 1.2, a, dash=(6, 6))
    if zero_label: text(c, zero_label, x1 + 12, Y(0) + 5, 'mono', 14, STONE, alpha=a, tracking=1)

def panel(c, x0, y0, x1, y1, a):
    rect(c, x0, y0, x1 - x0, y1 - y0, INK, a=0.86 * a)

def dotc(v):
    return SIGNAL if v < 0 else PAPER

def spread(ys, gap=26):
    """End-label de-collision: keep order, push labels apart by at least gap px."""
    idx = sorted(range(len(ys)), key=lambda i: ys[i]); out = list(ys)
    for _ in range(40):
        moved = False
        for a_, b_ in zip(idx, idx[1:]):
            d = out[b_] - out[a_]
            if d < gap:
                m = (gap - d) / 2; out[a_] -= m; out[b_] += m; moved = True
        if not moved: break
    return out
