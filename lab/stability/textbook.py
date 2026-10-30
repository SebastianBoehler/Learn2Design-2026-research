"""Independent textbook model of a detuned Fabry-Perot optical spring (rigid ITM, free ETM).

Intracavity field A just after the ITM, one-way delay T = L/c, round-trip factor g = r1 r2 e^{-i Phi}.
Linearising A(t) = g A(t - 2T) e^{-2ik x(t - T)} + t1 E about the carrier A0 and using x real gives

    K(s) = -(1 + R2)/c * 2ik P_c * e^{-2sT} [ g / (1 - g e^{-2sT}) - g* / (1 - g* e^{-2sT}) ],

with P_c = |A0|^2 = T1 P_in / |1 - g|^2 (exact in the delay; no single-pole approximation). K is analytic
in s, so its unstable closed-loop roots are counted here with a 2-D argument-principle contour and
polished with Newton, independently of differometor and of the real-axis Nyquist construction.
"""

from __future__ import annotations

import numpy as np

C, LAM = 299792458.0, 1064e-9
K_WAVE = 2 * np.pi / LAM


def fp_spring(s, R1, R2, L, P_in, phi):
    T1, T = 1 - R1 - 5e-6, L / C
    g = np.sqrt(R1 * R2) * np.exp(-1j * phi)
    Pc = T1 * P_in / abs(1 - g) ** 2
    e = np.exp(-2 * s * T)
    return -(1 + R2) / C * 2j * K_WAVE * Pc * e * (g / (1 - g * e) - np.conj(g) / (1 - np.conj(g) * e)), Pc


def char(s, m, fp, Q, **kw):
    wp = 2 * np.pi * fp
    return m * (s**2 + wp / Q * s + wp**2) - fp_spring(s, **kw)[0]


def rhp_roots(m, fp, Q, smax, n=4000, **kw):
    """Roots of char(s) in the box 0 < Re s < smax, |Im s| < smax: (count by contour, Newton-polished roots)."""
    eps = 1e-9 * smax
    xs, ys = np.linspace(eps, smax, n), np.linspace(-smax, smax, 2 * n)
    path = np.r_[xs - 1j * smax, smax + 1j * ys, xs[::-1] + 1j * smax, eps + 1j * ys[::-1]]
    v = char(path, m, fp, Q, **kw)
    N = int(round(np.sum(np.angle(v[1:] / v[:-1])) / (2 * np.pi)))
    roots = []
    for z0 in (np.linspace(eps, smax, 40)[:, None] + 1j * np.linspace(-smax, smax, 81)[None, :]).ravel():
        z = z0
        for _ in range(60):
            h = 1e-7 * max(abs(z), 1.0)
            fz = char(z, m, fp, Q, **kw)
            d = (char(z + h, m, fp, Q, **kw) - char(z - h, m, fp, Q, **kw)) / (2 * h)
            z = z - fz / d
        if (
            abs(char(z, m, fp, Q, **kw)) < 1e-6 * m * max(abs(z) ** 2, 1)
            and 0 < z.real < smax
            and abs(z.imag) < smax
            and not any(abs(z - r) < 1e-6 * max(abs(z), 1) for r in roots)
        ):
            roots.append(z)
    return N, sorted(roots, key=lambda z: -z.real)
