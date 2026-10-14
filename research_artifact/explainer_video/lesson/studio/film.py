"""frame(t) -> skia.Image. Pure function of time. 16:9 only."""
import skia
from core import *
from base import *
from timeline import chapter_at
from ch2d import ch1, ch2, ch3, ch4
from ch3d import ch5, ch6
from ch3d_b import ch7, ch8, ch9, ch10
CH = {1: ch1, 2: ch2, 3: ch3, 4: ch4, 5: ch5, 6: ch6, 7: ch7, 8: ch8, 9: ch9, 10: ch10}

def frame(t, fmt='wide'):
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(argb(INK))
        CH[chapter_at(t)](c, t)
        chrome(c, t)
        question_tag(c, t)
    return surf.makeImageSnapshot()
