"""DX1 structured starts (docs/research/2026-11-30-dx1-protocol.md, PB1 lead): resonance-snapped designs.

snap(pairs, lb, ub, rng, rows) -> bounded x (rows, n):
  mirror tunings locked at 0 or 90 deg (resonant / antiresonant), beamsplitter ('center*') tunings at 0 or 45 deg;
  mirror reflectivities at a bound (P(HR, 1 - 10**U(-6,-2)) = 0.55, P(transparent, 10**U(-6,-2)) = 0.3, else
  uniform), beamsplitter reflectivities near 0.5 (0.5 +- 0.1) or at a bound; masses 200 kg (p 0.7) else 10**U(-2,
  2.3); lengths 4 km (p 0.7) else log-uniform; one or two lasers at 200 W, the rest 1e-6 W; squeezing 0 dB.
No circulator-specific structure is used: the start is generic, the resonance locks are what PB1 found cold starts lack.
"""
import numpy as np

from charts import prop_of


def snap(pairs, lb, ub, rng, rows):
    names = [str(p[0]) for p in pairs]
    prop = [prop_of(p) for p in pairs]
    n = len(pairs)
    x = lb + (ub - lb) * rng.random((rows, n))
    las = [i for i in range(n) if prop[i] == "power"]
    for r in range(rows):
        for i in range(n):
            u, bs = rng.random(), names[i].startswith("center")
            if prop[i] == "tuning":
                x[r, i] = (45.0 if bs else 90.0) * rng.integers(0, 2)
            elif prop[i] == "reflectivity":
                if bs and u < 0.6:
                    x[r, i] = 0.5 + 0.1 * rng.uniform(-1, 1)
                elif u < (0.75 if bs else 0.55):
                    x[r, i] = 1 - 10 ** rng.uniform(-6, -2)
                elif u < 0.85:
                    x[r, i] = 10 ** rng.uniform(-6, -2)
            elif prop[i] == "mass":
                x[r, i] = 200.0 if u < 0.7 else 10 ** rng.uniform(-2, np.log10(200))
            elif prop[i] == "length":
                x[r, i] = 4000.0 if u < 0.7 else 10 ** rng.uniform(-1, np.log10(4000))
            elif prop[i] == "db":
                x[r, i] = 0.0
            elif prop[i] == "angle":
                x[r, i] = 0.0
        if las:
            x[r, las] = 1e-6
            on = rng.choice(las, size=min(len(las), int(rng.integers(1, 3))), replace=False)
            x[r, on] = 200.0
    return np.clip(x, lb, ub)
