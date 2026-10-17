"""frame(t) -> skia.Image. Pure function of time. 16:9 only."""
import skia
from core import *
from base import *
from timeline import chapter_at
from ch2d import ch1, ch2, ch3, ch4
from ch3d import ch5, ch6
from ch3d_b import ch7, ch8, ch9
from ch_lib import ch10, ch11
from ch_now import ch12, ch13
from ch_phys import cold, ligo, challenge, waves, grains, push, cavity, squeeze
from ch_search import equation, huge, autodiff, magnifier, expectation, reveal, speedrun
from ch_descent import nudge, stack, randomdir
from ch_descent2 import rate, canyon, broken, directions
from timeline import S

# v2 chapters -> segments (first cue, scene). A scene runs from its first cue until the next segment starts.
SEG = {0: [('o1', cold)], 1: [('a1', ch1), ('x1a', ligo)], 2: [('x2a', challenge)],
       3: [('x3a', waves), ('b1', ch2), ('x3c', waves)], 4: [('x4a', grains)], 5: [('x5a', push)], 6: [('x6a', cavity)], 7: [('x7a', squeeze)],
       8: [('b4', ch2)], 9: [('c1', ch3), ('d1', ch4), ('x9b', equation), ('d5', ch4)], 10: [('x10a', huge)],
       11: [('e1', ch5), ('f1', ch6)],
       12: [('g1', ch7), ('x12d', nudge), ('x12f', stack), ('x12r', randomdir), ('x12a', autodiff), ('g2', ch7), ('x12h', rate), ('x12i', canyon),
            ('g3', ch7), ('x12c', magnifier), ('x12w', broken), ('g6', expectation), ('g7', ch7)],
       13: [('x13a', directions), ('h1', ch8)], 14: [('i1', ch9)], 15: [('x15a', reveal), ('k1', ch10)], 16: [('l1', ch11), ('x16a', speedrun)],
       17: [('m1', ch12)], 18: [('n1', ch13)]}

def scene(c, t):
    ch = chapter_at(t)
    if in_recap(t): recap_card(c, t); return
    if in_title(t): title_card(c, t); return
    fn = SEG[ch][0][1]
    for cid, f in SEG[ch]:
        if t >= S(cid) - 0.35: fn = f
    fn(c, t)

_VIG = None

def vignette(c):
    global _VIG
    if _VIG is None:
        _VIG = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W * 0.56, H * 0.46), W * 0.72,
                          [argb((252, 250, 245) if DAYMODE else (24, 24, 21)), argb(INK), argb((231, 226, 214) if DAYMODE else (5, 5, 4))], [0.0, 0.55, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), _VIG)

def frame(t, fmt='wide', chrome_on=True, captions_on=True):
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(argb(INK))
        vignette(c)
        scene(c, t)
        if chrome_on:
            chrome(c, t)
            question_tag(c, t)
        if captions_on: caption(c, t)
        flush_late(c)
    return surf.makeImageSnapshot()
