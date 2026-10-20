"""Passive coherent-light floor of the UIFO metric from stored optical energy (Mizuno bound).

For lossless passive optics with coherent light (no squeezing, no ponderomotive or other active
gain) the band integral of 1/S_h is fixed by sum_i P_i L_i (Mizuno 1995; form used in
.journal/day-review-20261011/handoff-research/physics-limits.md):

    int df / S_h(f) <= w0 * E / (2 hbar c),   E = sum over strain-sensing spaces of P * L.

The metric is the mean over the grid of log10(ASD / ASD_ref). Minimising sum_k ln S_k subject to
sum_k df_k / S_k = I gives S_k = N df_k / I (df_k = grid cell width), the best any passive coherent
design with that stored energy can do on that grid. A design below this floor needs gain the
passive bound excludes: correlations from radiation pressure (ponderomotive squeezing) or
carrier-pumped optomechanical amplification.
"""
from __future__ import annotations

import numpy as np

HBAR, C_LIGHT, LAMBDA = 1.054571817e-34, 299792458.0, 1064e-9  # differometor uses 1064 nm
W0 = 2 * np.pi * C_LIGHT / LAMBDA


def cell_widths(freqs):
    lf = np.log(np.asarray(freqs, float))
    edges = np.exp(np.r_[1.5 * lf[0] - 0.5 * lf[1], 0.5 * (lf[1:] + lf[:-1]), 1.5 * lf[-1] - 0.5 * lf[-2]])
    return np.diff(edges)


def coherent_floor(freqs, target_asd, energy):
    """Best passive coherent metric value for stored energy `energy` [W m] on this grid."""
    integral = W0 * energy / (2 * HBAR * C_LIGHT)
    df = cell_widths(freqs)
    psd = len(df) * df / integral
    return float(np.mean(0.5 * np.log10(psd / np.asarray(target_asd, float) ** 2)))


def stored_energy(spaces, port_power, min_length=0.0):
    """sum L * (P_forward + P_backward) / 2 over spaces (a Fabry-Perot arm gives P_circ * L)."""
    pp = np.asarray(port_power, float)
    return float(sum(s["length"] * 0.5 * (pp[s["ports"][0]] + pp[s["ports"][1]])
                     for s in spaces if s["length"] >= min_length))
