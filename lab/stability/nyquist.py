"""Closed-loop stability of suspended masses coupled by K(f): Nyquist count on the real frequency axis.

Each mass is a pendulum, chi_i(s) = 1 / (m_i (s^2 + (w_p/Q + G_i) s + w_p^2)), with optional local velocity
damping rate G_i (control). The characteristic function

    P(s) = det(chi(s)^-1 - K(s)) = det(chi^-1) * D(s),   D = det(I - chi K),

is analytic in the closed right half-plane (rigid passive optics are stable; chi^-1 is a polynomial) and
behaves as prod(m) s^(2n) at infinity. The argument principle on the imaginary axis plus the large arc
gives the number of unstable closed-loop poles

    Z = n - (1/pi) * Delta_{W=0..inf} arg P(iW) = -(1/pi) * Delta_{W=0..inf} arg D(iW),

using P(-iW) = conj P(iW) and Delta arg det(chi^-1) = n*pi (all pendulums damped). D(0) is real; D(0) < 0
means an odd number of real positive roots, i.e. a static (negative-rigidity) instability. The rest of
the unstable poles come in complex pairs: dynamic (anti-damped) instabilities.
With w_p -> 0 the pendulum becomes differometor's free mass; w_p = 2 pi 1 Hz is the physical default.
"""

from __future__ import annotations

import numpy as np


def chi(f, m, fp=1.0, Q=1e4, G=0.0):
    """Pendulum susceptibility (len f, n) in m/N; e^{+iWt} convention, s = iW."""
    W, wp = 2 * np.pi * np.asarray(f, complex)[:, None], 2 * np.pi * fp
    G = np.broadcast_to(np.asarray(G, float), np.shape(m))
    return 1.0 / (np.asarray(m)[None, :] * (wp**2 - W**2 + 1j * W * (wp / Q + G[None, :])))


def det_d(K, ch):
    """D = det(I - chi K) per frequency, as (phase, log|D|)."""
    n = K.shape[1]
    sign, logabs = np.linalg.slogdet(np.eye(n)[None] - ch[:, :, None] * K)
    return np.angle(sign), logabs


class KCache:
    """Memoised K(f) per growth-rate shift sigma (so control variants and subsets reuse the solves)."""

    def __init__(self, coupling, keep=None, max_points=20000):
        self.cp, self.keep, self.max_points = coupling, keep, max_points
        self.store = {}  # sigma (1/s) -> {f: K(f)}

    @property
    def f(self):
        return np.array(sorted(self.store.get(0.0, {})))

    @property
    def K(self):
        return self.get(self.f)

    def get(self, f, sigma=0.0):
        """K at s = sigma + i 2 pi f (f real); sigma > 0 uses the analytic continuation."""
        f = np.asarray(f, float)
        if sum(map(len, self.store.values())) > self.max_points:  # bound memory: keep the current line only
            self.store = {k: v for k, v in self.store.items() if k == sigma}
        d = self.store.setdefault(sigma, {})
        new = np.array([x for x in np.unique(f) if x not in d])
        if len(new):
            Kn, _ = self.cp(new - 1j * sigma / (2 * np.pi))
            if self.keep is not None:
                Kn = Kn[:, self.keep][:, :, self.keep]
            d.update(zip(new.tolist(), Kn))
        return np.stack([d[x] for x in f.tolist()])


SIGMA0 = 0.01  # 1/s: default Nyquist line Re s = SIGMA0 (instabilities slower than a 100 s e-fold ignored)


def _phase(kc, f, m, fp, Q, G, sigma):
    """arg and log| | of P~ = D * prod (s^2 + g s + wp^2) / (s + a)^2 at s = sigma + i 2 pi f.

    P~ has the closed-loop poles as zeros and no near-axis poles from the pendulum factor, and
    Delta_{f=0..inf} arg P~ = -pi Z exactly (Z = zeros with Re s > sigma)."""
    ph, la = det_d(kc.get(f, sigma), chi(f - 1j * sigma / (2 * np.pi), m, fp, Q, G))
    s = sigma + 2j * np.pi * np.asarray(f)[:, None]
    wp, a = 2 * np.pi * fp, 2 * np.pi * 10 * fp + 1.0
    g = wp / Q + np.broadcast_to(np.asarray(G, float), np.shape(m))[None, :]
    poly = np.sum(np.log((s**2 + g * s + wp**2) / (s + a) ** 2), axis=1)
    return np.angle(np.exp(1j * (ph + poly.imag))), la + poly.real


def _count(kc, m, fp, Q, G, f0, fmax, n0, tol, max_refine, min_rel, sigma, shift=0.0):
    f = np.geomspace(f0, fmax, n0) * (1 + shift * (np.r_[0, np.ones(n0 - 2), 0]))
    step = max(sigma, 1e-6) / (2 * np.pi) / 4  # resolve features of width ~sigma near the pendulum
    nd = int(min(2.7 * fp / step, 20000))
    f = np.unique(np.r_[f, np.linspace(0.3 * fp, 3 * fp, nd)]) if nd > 10 else f
    ph, la = _phase(kc, f, m, fp, Q, G, sigma)
    for _ in range(max_refine):
        dph = np.abs(np.angle(np.exp(1j * np.diff(ph))))
        bad = np.where(((dph > tol) | (np.abs(np.diff(la)) > 0.5)) & (np.diff(f) > min_rel * f[1:]))[0]
        if not len(bad):
            break
        mids = np.sqrt(f[bad] * f[bad + 1])
        mp, ml = _phase(kc, mids, m, fp, Q, G, sigma)
        f, ph, la = np.insert(f, bad + 1, mids), np.insert(ph, bad + 1, mp), np.insert(la, bad + 1, ml)
    steps = np.angle(np.exp(1j * np.diff(ph)))
    return -np.sum(steps) / np.pi, f, ph, la, int(np.sum(np.abs(steps) > tol))


def count(
    kc,
    m,
    fp=1.0,
    Q=1e4,
    G=0.0,
    f0=None,
    fmax=None,
    n0=1500,
    tol=0.3,
    max_refine=40,
    min_rel=1e-12,
    sigma=SIGMA0,
    max_doublings=3,
):
    """Number Z of closed-loop poles with Re s > sigma, by phase unwrapping of P~(sigma + i 2 pi f).

    The count is repeated on a grid with twice the points (offset) until two successive counts agree
    (`converged`), which guards against 2 pi aliasing of unsampled near-line features.
    Returns dict(Z, Z_raw, static, unresolved, converged, fmax, points, f, phase, logabs)."""
    m = np.asarray(m, float)
    f0 = f0 or min(1e-3, 1e-3 * fp)  # P~ at s = sigma must be sampled well below the pendulum resonance
    if fmax is None:
        fmax = auto_fmax(kc, m, fp)
    args = (kc, m, fp, Q, G, f0, fmax)
    Z, f, ph, la, unres = _count(*args, n0, tol, max_refine, min_rel, sigma)
    converged = False
    for k in range(max_doublings):
        Z2, f2, ph2, la2, unres2 = _count(
            *args, n0 * 2 ** (k + 1), tol, max_refine, min_rel, sigma, shift=1e-3 / (k + 1)
        )
        if round(Z2) == round(Z):
            converged = True
            break
        Z, f, ph, la, unres = Z2, f2, ph2, la2, unres2
    P0 = np.exp(la[0]) * np.cos(ph[0])
    return dict(
        Z=int(round(Z)),
        Z_raw=float(Z),
        static=bool(P0 < 0),
        D0_phase=float(ph[0]),
        unresolved=unres,
        converged=converged,
        fmax=float(fmax),
        points=len(f),
        f=f,
        phase=ph,
        logabs=la,
    )


def auto_fmax(kc, m, fp=1.0, lo=1e-3, hi=1e8, n=400, small=1e-3):
    """Smallest f beyond which the loop gain bound max|K| * n / (m_min W^2) stays below `small`."""
    f = np.geomspace(lo, hi, n)
    K = kc.get(f)
    kmax = np.max(np.abs(K)) * K.shape[1]
    W = np.sqrt(kmax / (np.min(m) * small))
    return float(min(max(W / (2 * np.pi), 10 * fp, 1e3), hi))


def involved(kc, m, base, **kw):
    """Masses whose removal (made rigid) lowers the unstable count: [(index, Z without it)]."""
    out = []
    for j in range(len(m)):
        keep = np.r_[0:j, j + 1 : len(m)]
        sub = _Sub(kc, keep)
        r = count(sub, np.asarray(m)[keep], **kw)
        if r["Z"] < base:
            out.append((j, r["Z"]))
    return out


class _Sub:
    """View of a KCache restricted to a subset of masses."""

    def __init__(self, kc, keep):
        self.kc, self.keep = kc, np.asarray(keep)

    def get(self, f, sigma=0.0):
        return self.kc.get(f, sigma)[np.ix_(np.arange(len(f)), self.keep, self.keep)]


def max_growth(kc, m, Z, fp=1.0, Q=1e4, fmax=None, hi=None, iters=14):
    """Largest growth rate (1/s) by bisection on sigma with Z(sigma) > 0, and Z at decade shifts."""
    if Z <= 0:
        return dict(max_growth=0.0, z_at={})
    m = np.asarray(m, float)
    hi = hi or 2 * np.pi * (fmax or 1e5)
    z_at = {}
    for sg in (0.1, 1.0, 10.0, 100.0, 1e3, 1e4):
        if sg < hi:
            z_at[sg] = count(kc, m, fp, Q, fmax=fmax, sigma=sg)["Z"]
    lo = max([s for s, z in z_at.items() if z > 0], default=SIGMA0)
    up = min([s for s, z in z_at.items() if z == 0], default=hi)
    for _ in range(iters):
        mid = np.sqrt(max(lo, 1e-3) * up)
        if count(kc, m, fp, Q, fmax=fmax, sigma=mid, max_doublings=1)["Z"] > 0:
            lo = mid
        else:
            up = mid
        if up / max(lo, 1e-3) < 1.3:
            break
    return dict(max_growth=float(np.sqrt(max(lo, 1e-3) * up)), z_at={str(k): v for k, v in z_at.items()})
