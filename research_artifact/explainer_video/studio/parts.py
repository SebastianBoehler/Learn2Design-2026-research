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

# ---------------------------------------------------------------- heavy type + stickers (Fireship beats)
GOLD = hexc('#B7861A' if DAYMODE else '#E8C468')   # third accent, only inside equations / two-curve comparisons
_TF = skia.Typeface.MakeFromFile(FONT_FILES['sans'])

def _weight(w):
    VP = skia.FontArguments.VariationPosition
    tag = (ord('w') << 24) | (ord('g') << 16) | (ord('h') << 8) | ord('t')
    fa = skia.FontArguments(); fa.setVariationDesignPosition(VP(VP.Coordinates([VP.Coordinate(tag, float(w))])))
    return _TF.makeClone(fa)
HEAVY, SEMI = _weight(860), _weight(620)

def heavy(c, s, x, y, size, rgb=PAPER, rot=0.0, tf=None, align='left', a=1.0, scale=1.0):
    if a <= 0 or not s: return 0.0
    f = skia.Font(tf or HEAVY, size); w = f.measureText(s)
    ox = w if align == 'right' else w / 2 if align == 'center' else 0
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    c.drawString(s, -ox, 0, f, fill(rgb, a)); c.restore()
    return w

def sticker(c, s, x, y, rot=-4, bg=SIGNAL, fg=INK, size=30, k=1.0):
    """A slapped-on label: springs in with k (0..1)."""
    if k <= 0: return
    f = skia.Font(HEAVY, size); w = f.measureText(s)
    sc = spring(k) if k < 1 else 1.0
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    c.drawRoundRect(skia.Rect.MakeXYWH(-18, -size - 10, w + 36, size + 30), 10, 10, fill(bg))
    c.drawString(s, 0, 0, f, fill(fg)); c.restore()

def arrow(c, x0, y0, x1, y1, rgb=PAPER, w=2.4, a=1.0, head=12):
    line(c, x0, y0, x1, y1, rgb, w, a)
    d = np.array([x1 - x0, y1 - y0], float); n = np.linalg.norm(d)
    if n < 1e-6 or a <= 0: return
    d /= n; nr = np.array([-d[1], d[0]])
    tip = np.array([x1, y1])
    c.drawPath(path_of([tip, tip - d * head + nr * head * 0.55, tip - d * head - nr * head * 0.55], close=True), fill(rgb, a))
