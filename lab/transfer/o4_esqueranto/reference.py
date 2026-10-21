"""Independent NumPy/SciPy evaluation of the template (no esQueranto code).

Dense per-mode Fock tensor with cutoff L per mode. Coherent amplitudes analytically;
single-mode squeezing by `scipy.linalg.expm` of the generator in a larger truncation
(cropped); beam splitters exactly, by expanding the creation-operator substitution
a+ -> t a+ + r b+, b+ -> -r* a+ + t b+ (t = cos theta, r = sin theta e^{i phi}) on each
photon-number block; phase shifts diagonally; heralding by slicing. Used by the fidelity
gate to check esQueranto's heralded state and probability (and the photon cutoff).
"""

from __future__ import annotations

from functools import lru_cache
from math import comb, factorial, sqrt

import numpy as np
from scipy.linalg import expm

from .objective import Template


def coherent(alpha: complex, levels: int) -> np.ndarray:
    n = np.arange(levels)
    lg = np.array([0.0] + list(np.cumsum(np.log(np.arange(1, levels)))))
    mag = np.exp(-abs(alpha) ** 2 / 2 + n * np.log(max(abs(alpha), 1e-300)) - lg / 2)
    out = mag * np.exp(1j * n * np.angle(alpha))
    if abs(alpha) == 0:
        out = np.zeros(levels, complex)
        out[0] = 1.0
    return out


def squeeze_op(r: float, phi: float, levels: int, pad: int = 60) -> np.ndarray:
    big = levels + pad
    a = np.diag(np.sqrt(np.arange(1, big)), 1).astype(complex)
    ad = a.conj().T
    gen = 0.5 * r * (np.exp(-1j * phi) * a @ a - np.exp(1j * phi) * ad @ ad)
    return expm(gen)[:levels, :levels]


@lru_cache(maxsize=None)
def _poly_index(n_total: int):
    return [(k, n_total - k) for k in range(n_total + 1)]


def bs_block(theta: float, phi: float, total: int) -> np.ndarray:
    """U[(n', m'), (n, m)] on the n + m = total block (row/col index = first-mode count)."""
    t, r = np.cos(theta), np.sin(theta) * np.exp(1j * phi)
    out = np.zeros((total + 1, total + 1), complex)
    for n in range(total + 1):
        m = total - n
        # (t a+ + r b+)^n (-r* a+ + t b+)^m |0> / sqrt(n! m!)
        for i in range(n + 1):
            ci = comb(n, i) * t**i * r ** (n - i)          # a+^i b+^(n-i)
            for j in range(m + 1):
                cj = comb(m, j) * (-np.conj(r)) ** j * t ** (m - j)  # a+^j b+^(m-j)
                na = i + j
                out[na, n] += ci * cj * sqrt(factorial(na) * factorial(total - na))
        out[:, n] /= sqrt(factorial(n) * factorial(m))
    return out


def apply_single(psi: np.ndarray, mode: int, op: np.ndarray) -> np.ndarray:
    return np.moveaxis(np.tensordot(op, psi, axes=([1], [mode])), 0, mode)


def apply_bs(psi: np.ndarray, a: int, b: int, theta: float, phi: float) -> np.ndarray:
    levels = psi.shape[a]
    x = np.moveaxis(psi, (a, b), (0, 1))
    out = np.zeros_like(x)
    for total in range(2 * levels - 1):
        u = bs_block(theta, phi, total)
        ns = [n for n in range(total + 1) if n < levels and total - n < levels]
        if not ns:
            continue
        vec = np.stack([x[n, total - n] for n in ns])
        sub = u[np.ix_(ns, ns)]
        new = np.tensordot(sub, vec, axes=([1], [0]))
        for k, n in enumerate(ns):
            out[n, total - n] = new[k]
    return np.moveaxis(out, (0, 1), (a, b))


def heralded(tpl: Template, x: np.ndarray, pattern: tuple[int, ...], levels: int = 26):
    """(normalised mode-0 state on 0..levels-1, herald probability) by dense simulation."""
    vals = dict(zip(tpl.names, np.asarray(tpl.project(np.asarray(x)))))
    modes = []
    for m in range(tpl.modes):
        v = np.zeros(levels, complex)
        v[0] = 1.0
        if tpl.displaced:
            v = coherent(vals[f"amp{m}"] * np.exp(1j * vals[f"aph{m}"]), levels)
        modes.append(squeeze_op(vals[f"r{m}"], vals[f"sph{m}"], levels) @ v)
    psi = modes[0]
    for v in modes[1:]:
        psi = np.multiply.outer(psi, v)
    for k, (a, b) in enumerate(tpl.splitters):
        psi = apply_bs(psi, a, b, vals[f"t{k}"], vals[f"p{k}"])
    psi = apply_single(psi, 0, np.diag(np.exp(1j * vals["out"] * np.arange(levels))))
    cond = psi[(slice(None),) + tuple(pattern)]
    prob = float(np.vdot(cond, cond).real)
    return cond / np.sqrt(prob), prob


def fidelity(state: np.ndarray, target: np.ndarray) -> float:
    n = min(len(state), len(target))
    t = np.zeros(len(state), complex)
    t[:n] = target[:n]
    if len(target) > n and np.linalg.norm(target[n:]) > 0:
        raise ValueError("target support exceeds the reference cutoff")
    amp = np.vdot(t, state)
    return float(abs(amp) ** 2 / (np.vdot(t, t).real * np.vdot(state, state).real))
