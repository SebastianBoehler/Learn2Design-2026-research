"""Figures 1 and 2 (task, transplant + resonance). Coordinates in mm, measured from the approved preview."""
import json, math, pathlib
from common import *

DESIGN = json.loads((pathlib.Path(__file__).parent / "data/design.json").read_text())

W = 275


# ---------- Figure 1: the task ----------------------------------------------------------
def fig_task():
    H = 90
    b = [t(2, 6.5, "a  Fixed topology (one of many)", FS, INK, weight=600)]
    b.append(grid(9.4, 21.5, 27.1, 18.2, INK, 1.05, BEAM, 0.55))
    b.append(line(92.4, 24.1, 99.5, 32.2, INK, 0.5))
    b.append(t(100.8, 38.2, "≈200", FSS, INK, weight=600)); b.append(t(100.8, 45.1, "settings", FSS, INK, weight=600))
    legend = [(["laser"], "laser"), (["sqz"], "squeezer"), (["det"], "detector"),
              (["mirror"], "mirror"), (["bs", "dbs"], "beamsplitters"), (["space"], "space")]
    for i, (ks, s) in enumerate(legend):
        r, c = divmod(i, 3)
        gx = [5.4, 47.0, 113.0][c]; y = 78 + r*10.2
        for j, k in enumerate(ks):
            b.append(line(gx - 3.4, y - 2.3, gx + 3.4, y - 2.3, BEAM, 0.55) if k == "space"
                     else glyph(k, gx + j*9.0, y - 2.3, INK, 0.75))
        b.append(t(gx + 5.4 + 11.0*(len(ks) - 1), y, s, FSS, TX))
    b += asd_panel()
    b.append(t(149.6, 88.2, "power limit: ≤ 3.5 MW per surface", FSS, INK, weight=600))
    return svg(W, H, "".join(b))


def asd_panel():
    """b: strain ASD of Voyager and of our design (log-log, 20 Hz-5 kHz), from data/design.json."""
    X0, X1, Y0, Y1 = 176.5, 269.7, 13.5, 62.0
    f = DESIGN["freq_hz"]; ours = DESIGN["asd_design"]; ref = DESIGN["asd_voyager"]
    lf0, lf1 = math.log10(20), math.log10(5000); ly0, ly1 = -26.0, -23.4
    X = lambda v: X0 + (math.log10(v) - lf0)/(lf1 - lf0)*(X1 - X0)
    Y = lambda v: Y1 - (math.log10(v) - ly0)/(ly1 - ly0)*(Y1 - Y0)
    b = [t(149.6, 6.5, "b  Strain noise vs. Voyager", FS, INK, weight=600)]
    for e in (-25, -24):
        b.append(line(X0, Y(10**e), X1, Y(10**e), G4, 0.3))
        sup = f"<tspan dy='-2.6' font-size='{FSS*0.72:.2f}'>−{-e}</tspan>"
        b.append(t(X0 - 1.6, Y(10**e) + 2.3, "10" + sup, FSS, TX, "end"))
    for v, s in [(20, "20"), (100, "100"), (1000, "1000"), (5000, "5000")]:
        b.append(line(X(v), Y1, X(v), Y1 + 1.2, G1, 0.4))
        b.append(t(X(v), Y1 + 7.0, s, FSS, TX, "middle"))
    for v in [30, 40, 50, 60, 70, 80, 90, 200, 300, 400, 500, 600, 700, 800, 900, 2000, 3000, 4000]:
        b.append(line(X(v), Y1, X(v), Y1 + 0.7, G1, 0.3))
    pr = [(X(a), Y(c)) for a, c in zip(f, ref)]; po = [(X(a), Y(c)) for a, c in zip(f, ours)]
    b.append(polygon(pr + po[::-1], ACCL))
    b.append(poly(pr, BLU, 0.9))
    b.append(poly(po, ACC, 1.1))
    b.append(line(X0, Y1, X1, Y1, G1, 0.5)); b.append(line(X0, Y0, X0, Y1, G1, 0.5))
    b.append(t(X(170), Y(10**-24.13), "Voyager", FSS, BLU, "middle", 600))
    b.append(t(X(1350), Y(10**-25.68), "ours, loss −0.78", FSS, ACC, "middle", 600))
    b.append(t((X0 + X1)/2, 78.0, "Frequency [Hz]", FSS, TX, "middle"))
    b.append(vlabel(155.4, (Y0 + Y1)/2, "Strain [1/√Hz]"))
    return b


# ---------- Figure 2: transplant + resonance ----------------------------------------------
def fig_idea():
    H = 82
    b = [t(2, 6.5, "a  Transfer a solved design", FS, INK, weight=600)]
    for dx, dy in [(8, 7), (4, 3.5), (0, 0)]:
        b.append(f'<rect x="{3.6+dx}" y="{14.9+dy}" width="48" height="33" rx="1.5" fill="#fff" stroke="{G1}" stroke-width="0.5"/>')
    b.append(grid(9.9, 21.7, 11.7, 10.8, INK, 0.55, BEAM, 0.3))
    b.append(circle(21.6, 21.7, 3.2, "none", ACC, 0.5))
    b.append(t(3.6, 63.6, "library: 800 entries", FSS, TX))
    b.append(line(61.5, 33.2, 109, 33.2, G1, 0.6, 'marker-end="url(#ah)"'))
    b.append(t(85.5, 28.2, "copy settings", FSS, TX, "middle"))
    b.append(f'<rect x="113.5" y="15.6" width="54.5" height="36.1" rx="1.5" fill="#fff" stroke="{ACC}" stroke-width="0.8"/>')
    target = [["sqz", "mirror", "dbs", "mirror"],
              ["laser", "bs", "mirror", "mirror"],
              ["mirror", "mirror", "bs", "det"]]
    b.append(grid(120, 22.5, 13.5, 11.45, ACC, 0.62, BEAM, 0.3, layout=target))
    b.append(circle(133.5, 22.5, 3.2, "none", ACC, 0.5))
    b.append(t(140.7, 57.5, "new topology", FSS, INK, "middle", 600))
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
