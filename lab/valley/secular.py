"""Symmetric diagonal-plus-rank-one eigensolver with local deflation."""
from __future__ import annotations

import ctypes as ct
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=1)
def _dlaed4():
    # SciPy's LAPACK Cython capsule supplies the platform-independent C ABI
    # (32-bit Fortran integers). DLAED4 returns root-relative pole differences.
    from scipy.linalg import cython_lapack

    capsule = cython_lapack.__pyx_capi__["dlaed4"]
    get_name = ct.pythonapi.PyCapsule_GetName
    get_name.argtypes, get_name.restype = [ct.py_object], ct.c_char_p
    get_pointer = ct.pythonapi.PyCapsule_GetPointer
    get_pointer.argtypes, get_pointer.restype = [ct.py_object, ct.c_char_p], ct.c_void_p
    intp, doublep = ct.POINTER(ct.c_int), ct.POINTER(ct.c_double)
    signature = ct.CFUNCTYPE(None, intp, intp, doublep, doublep, doublep, doublep, doublep, intp)
    return signature(get_pointer(capsule, get_name(capsule)))


def _deflate(poles, weights, rho):
    """Deflate negligible rows and rotate unresolved neighboring poles."""
    basis = np.eye(len(poles))
    poles, weights = poles.copy(), weights.copy()
    tolerance = 8 * np.finfo(float).eps * np.maximum(np.abs(poles), 1e-12)
    live = []
    for i, weight in enumerate(weights):
        if rho * abs(weight) <= tolerance[i]:
            continue
        if live:
            j = live[-1]
            size = np.hypot(weights[j], weights[i])
            c, s = weights[j] / size, weights[i] / size
            gap = poles[i] - poles[j]
            if abs(gap * c * s) <= min(tolerance[i], tolerance[j]):
                basis[:, [j, i]] = basis[:, [j, i]] @ np.array([[c, -s], [s, c]])
                poles[j], poles[i] = poles[j] + s * s * gap, poles[i] - s * s * gap
                weights[j], weights[i] = size, 0.
                continue
        live.append(i)
    active = np.array(live, dtype=int)
    return poles, weights, basis, active, np.setdiff1d(np.arange(len(poles)), active)


FALLBACKS = {"dlaed4_bisection": 0, "dense_eigh": 0}


def _bisect_root(poles, weights, rho, j):
    """Root j of 1 + rho * sum(w_i^2 / (d_i - x)) by bisection, measured from the nearer pole as DLAED4 does.

    Used only when DLAED4 reports non-convergence (INFO > 0). Requires rho > 0, ||w|| = 1 and ascending poles; the
    root lies in (d_j, d_j+1), or in (d_n, d_n + rho) for the last one. Returns the root and d - root."""
    n = len(poles)
    if j < n - 1:
        half = (poles[j + 1] - poles[j]) / 2
        offset = poles - poles[j]
        upper = 1 + rho * np.sum(weights ** 2 / (offset - half)) <= 0
        origin, lo, hi = (j + 1, -half, 0.) if upper else (j, 0., half)
    else:
        origin, lo, hi = j, 0., rho
    offset = poles - poles[origin]
    for _ in range(2100):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if 1 + rho * np.sum(weights ** 2 / (offset - mid)) > 0:
            hi = mid
        else:
            lo = mid
    mid = (lo + hi) / 2
    return poles[origin] + mid, offset - mid


def _roots(poles, weights, rho):
    n = len(poles)
    if n == 1:
        return poles + rho * weights ** 2, np.ones((1, 1))
    norm = np.linalg.norm(weights)
    weights = weights / norm
    rho_c, n_c = ct.c_double(rho * norm ** 2), ct.c_int(n)
    doublep = ct.POINTER(ct.c_double)
    d_ptr, w_ptr = poles.ctypes.data_as(doublep), weights.ctypes.data_as(doublep)
    shifted = np.empty((n, n), order="F")
    values = np.empty(n)
    solve = _dlaed4()
    for j in range(n):
        index, value, info = ct.c_int(j + 1), ct.c_double(), ct.c_int()
        solve(ct.byref(n_c), ct.byref(index), d_ptr, w_ptr,
              shifted[:, j].ctypes.data_as(doublep), ct.byref(rho_c), ct.byref(value), ct.byref(info))
        if info.value != 0:
            FALLBACKS["dlaed4_bisection"] += 1
            values[j], shifted[:, j] = _bisect_root(poles, weights, rho * norm ** 2, j)
        else:
            values[j] = value.value

    if n == 2:
        # DLAED4 uses DLAED5, which returns normalized eigenvectors for n=2.
        return values, shifted
    # Reconstruct the weights from the computed root differences (LAPACK's
    # DLAED9 identity). Original weights divided by rounded roots can lose
    # orthogonality when two roots nearly coincide.
    gaps = poles[:, None] - poles[None, :]
    np.fill_diagonal(gaps, 1.)
    with np.errstate(divide="raise", invalid="raise"):
        log_weights = .5 * (np.log(np.abs(shifted)).sum(axis=1) - np.log(np.abs(gaps)).sum(axis=1))
        log_vectors = log_weights[:, None] - np.log(np.abs(shifted))
    log_vectors -= log_vectors.max(axis=0)
    vectors = np.sign(weights[:, None]) * np.sign(shifted) * np.exp(log_vectors)
    vectors /= np.linalg.norm(vectors, axis=0)
    return values, vectors


def rank_one_eigh(poles, vector, sigma, method="secular"):
    """Return ascending eigenvalues and eigenvectors of diag(poles)+sigma*z*z.T."""
    poles = np.asarray(poles, dtype=np.float64)
    vector = np.asarray(vector, dtype=np.float64)
    if method == "fresh":
        return np.linalg.eigh(np.diag(poles) + sigma * np.outer(vector, vector))
    if method != "secular":
        raise ValueError(f"unknown eigen-update {method!r}")
    norm = np.linalg.norm(vector)
    if not norm or not sigma:
        return poles.copy(), np.eye(len(poles))
    if sigma < 0:
        values, vectors = rank_one_eigh(-poles[::-1], vector[::-1], -sigma)
        return -values[::-1], vectors[::-1, ::-1]
    d, w, basis, active, inactive = _deflate(poles, vector / norm, sigma * norm ** 2)
    if not active.size:
        return d, basis

    if np.any(np.diff(d[active]) <= 0):  # DLAED4 and the bisection both need strictly ascending poles
        FALLBACKS["dense_eigh"] += 1
        return np.linalg.eigh(np.diag(poles) + sigma * np.outer(vector, vector))
    values, vectors = _roots(d[active], w[active], sigma * norm ** 2)
    if not (np.isfinite(values).all() and np.isfinite(vectors).all()):
        FALLBACKS["dense_eigh"] += 1
        return np.linalg.eigh(np.diag(poles) + sigma * np.outer(vector, vector))
    full_values = np.concatenate((values, d[inactive]))
    full_vectors = np.column_stack((basis[:, active] @ vectors, basis[:, inactive]))
    order = np.argsort(full_values, kind="stable")
    return full_values[order], full_vectors[:, order]
