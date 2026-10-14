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
CH = {1: ch1, 2: ch2, 3: ch3, 4: ch4, 5: ch5, 6: ch6, 7: ch7, 8: ch8, 9: ch9, 10: ch10, 11: ch11, 12: ch12, 13: ch13}
_VIG = None

def vignette(c):
    global _VIG
    if _VIG is None:
        _VIG = skia.Paint(Shader=skia.GradientShader.MakeRadial(skia.Point(W * 0.56, H * 0.46), W * 0.72,
                          [argb((24, 24, 21)), argb(INK), argb((5, 5, 4))], [0.0, 0.55, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), _VIG)

def frame(t, fmt='wide', chrome_on=True, captions_on=True):
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(argb(INK))
        vignette(c)
        CH[chapter_at(t)](c, t)
        if chrome_on:
            chrome(c, t)
            question_tag(c, t)
        if captions_on: caption(c, t)
        flush_late(c)
    return surf.makeImageSnapshot()
