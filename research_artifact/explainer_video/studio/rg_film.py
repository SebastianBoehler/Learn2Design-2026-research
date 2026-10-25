"""Ruggedness dial: one frame per time t (house light look, captions = the voice lines)."""
import numpy as np
import skia
from core import text, text_width, argb, mix, clamp, INK, PAPER, STONE, HAIR
import rg_script as S
import rg_beats as B, rg_dial as D

W, H = 1920, 1080
DRAW = {'bowl': B.b_bowl, 'waves': B.b_waves, 'sharp': B.b_sharp, 'walls': B.b_walls, 'switch': B.b_switch,
        'over': B.b_over, 'sym': B.b_sym, 'dial': D.b_dial, 'twist': D.b_twist}
_BG = None

def background(c):
    global _BG
    if _BG is None:
        _BG = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W * 0.5, H * 0.42), W * 0.78,
                         [argb(mix(INK, (255, 255, 255), 0.45)), argb(INK), argb(mix(INK, HAIR, 0.5))], [0, 0.6, 1]))
    c.drawRect(skia.Rect.MakeWH(W, H), _BG)

def wrap(s, n=68):
    out, line = [], ''
    for w in s.split():
        if len(line) + len(w) + 1 > n and line: out.append(line); line = w
        else: line = (line + ' ' + w).strip()
    return out + [line] if line else out

def captions(c, t):
    s, frac = S.caption_at(t)
    if not s: return
    rows = wrap(s); pages = [rows[i:i + 2] for i in range(0, len(rows), 2)]   # two-line pages, timed by length
    w_ = np.cumsum([sum(len(r) for r in pg) for pg in pages]); lines = pages[int(np.searchsorted(w_ / w_[-1], frac, side='right'))]
    w = max(text_width(ln, 'sans', 40) for ln in lines) + 60; h = 50 * len(lines) + 26
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(W / 2 - w / 2, H - 52 - 50 * len(lines) + 4, w, h), 18, 18),
                skia.Paint(AntiAlias=True, Color=argb(INK, 0.82)))
    for i, ln in enumerate(lines):
        text(c, ln, W / 2, H - 52 - (len(lines) - 1 - i) * 50, 'sans', 40, mix(PAPER, STONE, 0.25), align='center')

def frame(t, scale=1, captions_on=True):
    b, lt, dur, T0 = S.beat_at(t)
    s = skia.Surface(int(W * scale), int(H * scale))
    with s as c:
        c.scale(scale, scale); c.clear(argb(INK)); background(c)
        DRAW[b](c, lt, dur, T0)
        f = min(clamp(lt / 0.3), clamp((dur - lt) / 0.3)) if t > 0.3 else 1.0     # a short dip to paper between beats
        if f < 1: c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=argb(INK, 1 - f)))
        if captions_on: captions(c, t)
    return s.makeImageSnapshot()
