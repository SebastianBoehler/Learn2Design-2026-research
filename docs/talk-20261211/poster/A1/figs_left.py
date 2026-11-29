"""Figures 1 and 2 (task, transplant + resonance). Coordinates in mm, measured from the approved preview."""
import math
from common import *

W = 275


# ---------- Figure 1: the task ----------------------------------------------------------
def fig_task():
    H = 90
    b = [t(2, 6.5, "a  Fixed topology (one of many)", FS, INK, weight=600)]
    b.append(grid(9.4, 21.5, 27.1, 18.2, INK, 1.05, G2))
    b.append(line(92.4, 24.1, 99.5, 32.2, INK, 0.5))
    b.append(t(100.8, 38.2, "≈200", FSS, INK, weight=600)); b.append(t(100.8, 45.1, "settings", FSS, INK, weight=600))
    legend = [("laser", "laser"), ("mirror", "mirror"), ("bs", "beamsplitter"),
              ("sqz", "squeezer"), ("det", "detector"), ("space", "space")]
    for i, (k, s) in enumerate(legend):
        r, c = divmod(i, 3)
        gx = [6.4, 49.3, 92.7][c]; y = 78 + r*10.2
        b.append(glyph(k, gx, y - 2.3, INK, 0.75)); b.append(t([12.7, 56.4, 100.8][c], y, s, FSS, TX))
    X0, X1, Y0, Y1 = 158, 269.7, 17, 68.7
    b.append(t(149.6, 6.5, "b  Loss vs. a reference design", FS, INK, weight=600))
    b.append(line(X0, Y1, X1, Y1, G1, 0.5)); b.append(line(X0, Y0, X0, Y1, G1, 0.5))
    ref, ours = [], []
    for i in range(121):
        u = i/120; x = X0 + u*(X1 - X0)
        r = 57 - (170 if u < 0.455 else 125)*(u - 0.455)**2   # strain-noise bucket (y grows downward)
        d = 9.2*math.exp(-((u - 0.52)/(0.24 if u < 0.52 else 0.2))**2)
        ref.append((x, r)); ours.append((x, r + d))
    b.append(polygon(ref + ours[::-1], ACCL))
    b.append(poly(ours, ACC, 1.1))
    b.append(poly(ref, BLU, 0.9, extra='stroke-dasharray="2.2,1.3"'))
    for i in range(50):
        x = X0 + 1.5 + i*(X1 - X0 - 3)/49
        b.append(line(x, Y1, x, Y1 - 1.3, G2, 0.3))
    b.append(t(213, 25, "Voyager reference", FSS, BLU, "middle", 600))
    b.append(t(213, 32.5, "ours (lower = better)", FSS, ACC, "middle", 600))
    b.append(t(213, 76.3, "frequency, 20 Hz–5 kHz", FSS, TX, "middle"))
    b.append(vlabel(155.4, 42.4, "strain noise"))
    b.append(t(149.6, 88.2, "power limit: ≤ 3.5 MW per surface", FSS, INK, weight=600))
    return svg(W, H, "".join(b))


# ---------- Figure 2: transplant + resonance ----------------------------------------------
def fig_idea():
    H = 82
    b = [t(2, 6.5, "a  Transfer a solved design", FS, INK, weight=600)]
    for dx, dy in [(8, 7), (4, 3.5), (0, 0)]:
        b.append(f'<rect x="{3.6+dx}" y="{14.9+dy}" width="48" height="33" rx="1.5" fill="#fff" stroke="{G1}" stroke-width="0.5"/>')
    b.append(grid(9.9, 21.7, 11.7, 10.8, INK, 0.55, G3, 0.35))
    b.append(t(3.6, 63.6, "library: 800 entries", FSS, TX))
    b.append(line(61.5, 33.2, 109, 33.2, G1, 0.6, 'marker-end="url(#ah)"'))
    b.append(t(85.5, 28.2, "copy by position", FSS, TX, "middle"))
    b.append(f'<rect x="113.5" y="15.6" width="54.5" height="36.1" rx="1.5" fill="#fff" stroke="{INK}" stroke-width="0.6"/>')
    b.append(grid(120, 22.5, 13.5, 11.45, ACC, 0.62, G3, 0.35))
    b.append(t(140.7, 57.5, "new topology", FSS, INK, "middle", 600))
    b.append(f'<rect x="79" y="64.4" width="22.5" height="15.2" fill="#fff" stroke="{G1}" stroke-width="0.5"/>')
    b.append(line(79, 64.4, 101.5, 79.6, G1, 0.5)); b.append(line(101.5, 64.4, 79, 79.6, G1, 0.5))
    b.append(t(105.4, 69.5, "same family:", FSS, TX)); b.append(t(105.4, 77.1, "skipped", FSS, TX))
    b.append(t(177.5, 6.5, "b  Tunings sit on resonance", FS, INK, weight=600))
    X0, X1, Y1 = 182.8, 269.7, 63.6
    xm = 226.5
    b.append(line(X0, Y1, X1, Y1, G1, 0.5)); b.append(line(X0, 25, X0, Y1, G1, 0.5))

    def curve(x):
        u = (x - X0)/(X1 - X0)
        base = 31.6 - 2.3*math.cos(2*math.pi*(u - 0.15)/0.7)
        return base + (Y1 - 1.8 - base)*math.exp(-(abs(x - xm)/0.55)**1.3)
    b.append(poly([(X0 + i*(X1-X0)/600, curve(X0 + i*(X1-X0)/600)) for i in range(601)], INK, 0.8))
    b.append(circle(xm, Y1 - 1.8, 1.9, ACC))
    b.append(line(xm + 1.8, Y1 - 3.4, 238.5, 52.0, ACC, 0.5))
    b.append(t(239.2, 42.8, "transfer:", FSS, ACC, weight=600)); b.append(t(239.2, 49.7, "in the lock", FSS, ACC, weight=600))
    for lab, x, an in [("−90°", X0 + 0.5, "middle"), ("k·180°", xm, "middle"), ("+90°", X1, "end")]:
        b.append(t(x, 72.0, lab, FSS, TX, an))
    b.append(t(xm - 0.5, 80.3, "mirror tuning (lock < 0.1° wide)", FSS, TX, "middle"))
    b.append(vlabel(179.0, 45.0, "loss"))
    return svg(W, H, "".join(b))
