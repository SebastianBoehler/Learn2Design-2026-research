"""Figure 3: the four pipeline stages as 1D loss curves (2x2), one SVG of 275 x 200 mm.

Rebuilt from the approved preview (the original figs2d_a1.py was lost). Each curve is the loss
along one parameter axis: shallow valleys plus one narrow deep well.
"""
import math
from common import *

W, H = 275, 221
OX2, OY2 = 139.6, 124.3          # offsets of the right column and the second row
XA, XB, YF = 1.27, 127.5, 86.3   # curve span and bottom of the grey fill (first panel)
MINS = [18.3, 49.6, 112.2]       # shallow-valley minima
WELL = 85.6


def f(x):
    w = 6.0 if x < WELL else 9.3
    return 41.0 + 7.5*math.cos(2*math.pi*(x - 18.3)/31.3) + 34.4*math.exp(-((x - WELL)/w)**2)


def cx(c, stage2=False):
    """preview crop x (2x zoom of the 30 px offset crop) -> panel-local mm"""
    return (c/2 - 14)/1.969 - (OX2 if stage2 else 0)


def seg(x0, x1, ox, oy, n=80):
    return [(ox + x0 + (x1 - x0)*i/n, oy + f(x0 + (x1 - x0)*i/n)) for i in range(n + 1)]


def ground(ox, oy):
    pts = seg(XA, XB, ox, oy, 400)
    return (polygon(pts + [(ox + XB, oy + YF), (ox + XA, oy + YF)], "url(#fade)")
            + poly(pts, "#4a4a4a", 0.75))


def badge(x, y, n, r=3.6):
    return circle(x, y, r, ACC) + t(x, y + 2.05, str(n), 5.6, "#fff", "middle", 700)


def head(ox, oy, n, name):
    return badge(ox + 3.0, oy + 7.6, n) + t(ox + 11.9, oy + 10.2, name, 8.6, INK, weight=700)


def odot(x, ox, oy, c=ACC, r=1.5):
    return circle(ox + x, oy + f(x), r, "#fff", c, 0.55)


def fdot(x, ox, oy, c=ACC, r=1.35):
    return circle(ox + x, oy + f(x), r, c, "#fff" if c == ACCP else "none", 0.3)


def stopped(x, ox, oy):
    return otimes(ox + x, oy + f(x) - 0.2, 1.45)


def p_transfer(ox=0, oy=0):
    b = [ground(ox, oy), head(ox, oy, 1, "Transfer")]
    cards = [55.1, 70.4, 86.0, 101.5, 117.0]
    for i, x in enumerate(cards):
        b.append(card(ox + x, oy + 3.3, 11.4, 9.9, G1, crossed=(i == 4)))
    starts = [47, 73, 99, 133, 162, 190, 232, 263, 297, 332, 392, 427, 457]
    for c, tgt in zip(cards[:4], [232, 297, 392, 457]):
        x0, y0 = ox + c + 5.7, oy + 13.6
        x1 = ox + cx(tgt); y1 = oy + f(cx(tgt)) - 2.2
        b.append(f'<path d="M{x0:.2f},{y0:.2f} Q{x0 + 0.1*(x1 - x0):.2f},{(y0 + y1)/2 + 6:.2f} {x1:.2f},{y1:.2f}" fill="none" '
                 f'stroke="{G1}" stroke-width="0.4" stroke-dasharray="1.1,0.8" marker-end="url(#ah)"/>')
    b += [odot(cx(c), ox, oy) for c in starts]
    y = oy + 94
    b.append(circle(ox + 2.6, y - 2.2, 1.4, "#fff", ACC, 0.5))
    b.append(t(ox + 5.6, y, "transferred start", FSS, ACC, weight=600))
    b.append(card(ox + 58.0, y - 5.6, 7.6, 6.6, G1, crossed=True))
    b.append(t(ox + 68.0, y, "same family: skipped", FSS, TX))
    return "".join(b)


def p_audition(ox=OX2, oy=0):
    b = [ground(ox, oy), head(ox, oy, 2, "Audition")]
    s2 = lambda c: cx(c, True)
    for x0, lab, n, dl, col, wt in [(189.7, "20 steps", 3, 3.2, G2, 400), (227.8, "+30", 3, 5.0, G2, 400),
                                    (249.4, "+40", 2, 7.0, ACC, 600)]:
        b.append(t(x0, oy + 9.6, lab, FSS, col if col == ACC else TX, weight=wt))
        for k in range(n):
            b.append(line(x0 + k*(dl + 1.2), oy + 15.8, x0 + k*(dl + 1.2) + dl, oy + 15.8, col, 1.1))
    greys = [(598, 0), (625, 0), (683, 1), (713, 1), (742, 1), (812, 2), (1052, 2)]
    to_min = [MINS[0], MINS[0], MINS[1], MINS[1], MINS[1], MINS[2], MINS[2]]
    for (c, _), m in zip(greys, to_min):
        x = s2(c); m2 = m
        b.append(poly(seg(min(x, m2), max(x, m2), ox, oy, 30), "#bdbdbd", 1.3))
    for x in MINS:
        b.append(stopped(x, ox, oy))
    b += [odot(s2(c), ox, oy, "#b5b5b5") for c, _ in greys]
    for c in (848, 975):
        x = s2(c)
        b.append(poly(seg(min(x, WELL), max(x, WELL), ox, oy, 60), ACC, 1.3))
    b += [odot(s2(c), ox, oy) for c in (848, 882, 942, 975)]
    b.append(circle(ox + WELL, oy + f(WELL) - 0.3, 1.9, ACC))
    b.append(t(ox + WELL + 4.2, oy + 79.2, "survivor", FSS, ACC, weight=600))
    b.append(otimes(ox + 2.9, oy + 91.8, 1.6))
    b.append(t(ox + 6.2, oy + 94, "stopped: stuck in a shallow basin", FSS, TX))
    return "".join(b)


def p_refine(ox=0, oy=OY2):
    b = [ground(ox, oy), head(ox, oy, 3, "Refine")]
    b.append(t(ox + 69.6, oy + 10.2, "fresh donor", FSS, TX))
    b.append(card(ox + 108.4, oy + 4.3, 10.9, 7.6, INK))
    b.append(f'<path d="M{ox+113.8:.2f},{oy+11.9:.2f} C{ox+112:.2f},{oy+40:.2f} {ox+100:.2f},{oy+55:.2f} {ox+cx(380):.2f},{oy+f(cx(380))-1.5:.2f}" '
             f'fill="none" stroke="{G1}" stroke-width="0.4" stroke-dasharray="1.1,0.8"/>')
    b.append(stopped(MINS[0], ox, oy))
    chains = [(120, 142, [(128, ACCP)]), (195, 258, [(200, ACC), (213, ACCP), (235, ACCP), (250, ACC)]),
              (335, 388, [(347, ACC), (376, ACC), (362, ACCP)]), (450, 500, [(455, ACC), (472, ACCP), (482, ACCP), (493, ACC)])]
    for c0, c1, dots in chains:
        b.append(poly(seg(cx(c0), cx(c1), ox, oy, 50), ACC, 1.2))
        b += [fdot(cx(c), ox, oy, col) for c, col in dots]
    y = oy + 94.2
    b.append(t(ox + 1.3, y, "16 chains:", FSS, TX))
    b.append(circle(ox + 37.8, y - 2.3, 1.7, ACC)); b.append(t(ox + 39.9, y, "8 +", FSS, TX))
    b.append(circle(ox + 54.3, y - 2.3, 1.7, ACCP, ACC, 0.3)); b.append(t(ox + 56.9, y, "8", FSS, TX))
    b.append(otimes(ox + 70.8, y - 2.3, 1.6))
    b.append(t(ox + 74.4, y, "weak → replaced", FSS, TX))
    return "".join(b)


def p_commit(ox=OX2, oy=OY2):
    b = [ground(ox, oy), head(ox, oy, 4, "Commit")]
    b.append(t(269.2, oy + 10.2, "from 33%: ≤ 2 chains", FSS, ACC, "end", 600))
    for x in MINS:
        b.append(stopped(x, ox, oy))
    s2 = lambda c: cx(c, True)
    b.append(poly(seg(s2(875), s2(950), ox, oy, 120), ACC, 1.4))
    b += [fdot(s2(c), ox, oy, ACC, 1.25) for c in (875, 887, 896, 903, 920, 928, 940, 950)]
    b.append(circle(ox + WELL, oy + f(WELL), 0.9, "#fff", G1, 0.4))
    b.append(t(ox + 1.3, oy + 94.2, "at 75%: copy of best, step → 0.002", FSS, ACC, weight=600))
    return "".join(b)


def chevron(x, y):
    return poly([(x - 1.3, y - 3.4), (x + 1.3, y), (x - 1.3, y + 3.4)], G1, 0.55)


def fig_pipeline():
    body = p_transfer() + p_audition() + p_refine() + p_commit() + chevron(134.3, 55.9) + chevron(134.3, OY2 + 55.1)
    return svg(W, H, body)
