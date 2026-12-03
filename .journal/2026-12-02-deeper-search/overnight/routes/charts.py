"""DX1 coordinate charts (docs/research/2026-11-30-dx1-protocol.md): internal coordinates y <-> bounded x.

  sig   the official Objective chart: x = lb + span * sigmoid(y). Saturated coordinates have ~zero gradient.
  box   y in [0, 1], projected (clipped) after every step, so a coordinate on its bound keeps a gradient:
          reflectivity, db           x = lb + span * y
          tuning, angle              x = lb + span * (y mod 1)       (wrapped, never clipped)
          mass, length               x = exp(log lb + y * log(ub / lb))
          power (laser)              x = ub * 10**(-POWER_DECADES * (1 - y))  (>= 2e-8 W; 0 maps to y = 0)
  lbox  as box, but reflectivities in a clipped logit: x = sigmoid(ZL * (2y - 1)), ZL = 36 (R in [2e-16, 1 - 2e-16]),
        so 1 - R and R are resolved on a log scale (cavity finesse) while the box projection keeps a gradient;
        mirror tunings (component name 'm*', exactly 180-deg periodic) in S2fTC's chart: deviation from the nearest
        180-deg multiple, t = D0 * sinh(w), D0 = 1e-10 deg, |w| <= asinh(90 / D0); a step changes the detuning by a
        relative amount, so resonance locks (widths << 1 deg) survive. Other tunings stay linear and wrapped.
  The chart only changes how the optimiser moves; every logged design is a bounded x inside the official box.
"""
from __future__ import annotations

import numpy as np

CHARTS = ("sig", "box", "lbox")
ZL = 36.0
CENTER_SIGMA = 0.3
D0 = 1e-10
WMAX = float(np.arcsinh(90.0 / D0))
POWER_DECADES = 10.0
KIND_IDS = {"lin": 0, "wrap": 1, "log": 2, "pow": 3, "logit": 4, "sinh": 5}


def prop_of(pair) -> str:
    """Property name; grouped inter-cell lengths come as a list of [space, 'length'] pairs."""
    last = pair[-1]
    if isinstance(last, (list, tuple)):
        return str(last[-1])
    return str(last)


def kinds(pairs) -> np.ndarray:
    out = []
    for p in pairs:
        k = prop_of(p)
        if k in ("tuning", "angle"):
            out.append(KIND_IDS["wrap"])
        elif k in ("mass", "length"):
            out.append(KIND_IDS["log"])
        elif k == "power":
            out.append(KIND_IDS["pow"])
        else:
            out.append(KIND_IDS["lin"])
    return np.array(out, dtype=int)


class Chart:
    def __init__(self, name, pairs, lb, ub):
        if name not in CHARTS:
            raise ValueError(f"chart {name!r} not in {CHARTS}")
        self.name = name
        self.lb, self.ub = np.asarray(lb, np.float64), np.asarray(ub, np.float64)
        self.kind = kinds(pairs)
        if name == "lbox":
            refl = np.array([prop_of(p) == "reflectivity" for p in pairs], bool)
            tun = np.array([prop_of(p) == "tuning" and str(p[0]).startswith("m") for p in pairs], bool)
            self.kind = np.where(refl, KIND_IDS["logit"], np.where(tun, KIND_IDS["sinh"], self.kind))
        if np.any(self.lb[self.kind == KIND_IDS["log"]] <= 0):
            raise ValueError("log coordinates need lb > 0")

    # ---- numpy -----------------------------------------------------------
    def to_x(self, y, xp=np):
        lb, ub, k = self.lb, self.ub, self.kind
        span = ub - lb
        if self.name == "sig":
            return lb + span / (1.0 + xp.exp(-y))
        yc = xp.clip(y, 0.0, 1.0)
        lin = lb + span * yc
        wrap = lb + span * (y - xp.floor(y))
        with np.errstate(divide="ignore", invalid="ignore"):
            loglb, logr = np.log(np.where(k == 2, lb, 1.0)), np.log(np.where(k == 2, ub / lb, 1.0))
        logx = xp.exp(loglb + yc * logr)
        powx = ub * 10.0 ** (-POWER_DECADES * (1.0 - yc))
        lgt = lb + span / (1.0 + xp.exp(-ZL * (2.0 * yc - 1.0)))
        snh = D0 * xp.sinh(xp.clip(y, -WMAX, WMAX))
        out = xp.where(k == 0, lin, xp.where(k == 1, wrap, xp.where(k == 2, logx, xp.where(k == 3, powx, lgt))))
        return xp.where(k == 5, snh, out)

    def from_x(self, x):
        x = np.asarray(x, np.float64)
        lb, ub, k = self.lb, self.ub, self.kind
        span = ub - lb
        if self.name == "sig":
            u = np.clip((x - lb) / span, 1e-15, 1 - 1e-15)
            return np.log(u) - np.log1p(-u)
        y = (x - lb) / span
        with np.errstate(divide="ignore", invalid="ignore"):
            ylog = np.log(np.maximum(x, lb) / lb) / np.log(ub / lb)
            ypow = 1.0 + np.log10(np.maximum(x, 1e-300) / ub) / POWER_DECADES
            u = np.clip((x - lb) / span, 1e-300, 1.0)
            ylgt = 0.5 * (1.0 + (np.log(u) - np.log1p(-np.minimum(u, 1 - 1e-16))) / ZL)
        y = np.where(k == 2, ylog, np.where(k == 3, ypow, np.where(k == 4, ylgt, y)))
        y = np.clip(np.nan_to_num(y, nan=0.0), 0.0, 1.0)
        dev = x - 180.0 * np.round(x / 180.0)
        return np.where(k == 5, np.arcsinh(dev / D0), y)

    def project(self, y, xp=np):
        """Box chart: clip non-wrapped coordinates to [0, 1], wrap periodic ones into [0, 1)."""
        if self.name == "sig":
            return y
        out = xp.where(self.kind == 1, y - xp.floor(y), xp.clip(y, 0.0, 1.0))
        return xp.where(self.kind == 5, xp.clip(y, -WMAX, WMAX), out)

    def sample(self, rng, rows, mode="uniform"):
        """Random starts in internal coordinates. 'xuniform': uniform x in the official box. 'uniform': uniform y in the box chart (log-uniform masses,
        lengths, powers); for 'sig' the same x mapped back. 'bimodal': reflectivities pushed to a bound
        (half near 1, a quarter near 0), masses and lengths biased high."""
        n = len(self.lb)
        if mode == "center":  # official chart around z = 0 (midpoints, tunings 0), spread CENTER_SIGMA
            x = self.lb + (self.ub - self.lb) / (1.0 + np.exp(-CENTER_SIGMA * rng.standard_normal((rows, n))))
            return self.from_x(x) if self.name != "sig" else Chart.from_x(self, x)
        if mode == "xuniform":  # uniform in the bounded x box (dfbench random_params_bounded)
            return self.from_x(self.lb + (self.ub - self.lb) * rng.random((rows, n)))
        y = rng.random((rows, n))
        if mode == "bimodal":
            refl = (self.kind == 0) & (self.ub == 1.0) & (self.lb == 0.0)
            pick = rng.random((rows, n))
            hi = 1.0 - 10.0 ** rng.uniform(-6, -1, (rows, n))
            lo = 10.0 ** rng.uniform(-6, -1, (rows, n))
            y = np.where(refl & (pick < 0.5), hi, np.where(refl & (pick < 0.75), lo, y))
            heavy = self.kind == 2
            y = np.where(heavy & (rng.random((rows, n)) < 0.6), 1.0 - 0.05 * rng.random((rows, n)), y)
        elif mode != "uniform":
            raise ValueError(mode)
        if self.name != "sig":
            return self.from_x(Chart.__new__(Chart)._as_box(self).to_x(y)) if self.name == "lbox" else y
        box = Chart.__new__(Chart)
        box.name, box.lb, box.ub, box.kind = "box", self.lb, self.ub, self.kind
        return self.from_x(box.to_x(y))

    def _as_box(self, other):
        self.name, self.lb, self.ub = "box", other.lb, other.ub
        self.kind = np.where(other.kind == KIND_IDS["logit"], KIND_IDS["lin"],
                             np.where(other.kind == KIND_IDS["sinh"], KIND_IDS["wrap"], other.kind))
        return self
