"""Radiation-pressure coupling matrix K(f) between all suspended masses of a differometor setup.

differometor's signal system contains, per free mass, a force row F and a displacement row z:
fields -> F (radiation pressure), F -> z (susceptibility entry e = s1 * chi_free), z -> fields
(phase modulation). Eliminating every optical variable (Schur complement) leaves, at each real
sideband frequency f,

    S(f) = [[I, X], [E, I]],   det S = det(I - E X),   E = diag(e),

so X is the open-loop force-per-displacement of the rigid optics in differometor's scaling. With
chi_free = -1/(m W^2) (W = 2 pi f) the physical coupling is K = (e / chi_free) X  [N/m, F = K z], and
K is convention-free: K(0) < 0 is a restoring (positive-rigidity) optical spring. Only real f is used,
so nothing is analytically continued (the failure mode of lab/mechanism/stability.py).

Time convention: differometor's space factor is exp(-i W L / c) (Finesse's e^{+iWt}), so the Laplace
variable is s = i W on the upper sideband.
"""

from __future__ import annotations

import numpy as np
import jax
import jax.numpy as jnp
from jax import lax, vmap

from differometor.components import FUNCTIONS
from differometor.simulate import LINKING_FUNCTIONS, expand_parameters, update

jax.config.update("jax_enable_x64", True)


def mass_slots(setup, signal_offset):
    """[(mass node, target component, F index, z index)] in differometor's build order."""
    out, pos = [], 0
    for n, d in setup.nodes(data=True):
        c = d["component"]
        if c == "free_mass":
            out.append((n, d["target"], signal_offset + pos, signal_offset + pos + 1))
            pos += 2
        elif c == "signal":
            pos += 1
    return out


def _parameters(a, x):
    p = a["parameters"]
    if len(a["optimized_parameter_indices"]):
        p = p.at[[0], a["optimized_parameter_indices"]].set(jnp.asarray(x)[a["optimized_value_indices"]])
    out = vmap(lambda i, v: lax.switch(i, LINKING_FUNCTIONS, v))(
        a["linking_function_indices"], p[0, a["linked_indices"]]
    )
    return p.at[[0], a["indices_to_link"]].set(out)


def carrier(a, x, refine=3):
    """Carrier field vector (dense LU + iterative refinement) and the relative residual."""
    p = _parameters(a, x)
    cm = jax.jit(update)(
        p[0],
        a["carrier_matrix"],
        a["carrier_function_input_indices"],
        a["carrier_output_indices"],
        a["carrier_matrix_indices"],
        a["carrier_function_indices"],
    )
    A, b = np.asarray(cm[:, :-1]), np.asarray(cm[:, -1])
    c = np.linalg.solve(A, b)
    for _ in range(refine):
        c = c + np.linalg.solve(A, b - A @ c)
    return c, float(np.linalg.norm(A @ c - b) / max(np.linalg.norm(b), 1e-300))


def make_signal_matrix(a, x, c):
    """Jitted f (K,) real -> signal matrices (K, N, N) with the carrier c placed."""
    p = _parameters(a, x)
    c = jnp.asarray(c)
    i0, i1 = a["signal_carrier_placing_indices"]
    sci = a["signal_carrier_indices"].flatten()

    @jax.jit
    def build(f):
        vals = jnp.broadcast_to(f.astype(complex), (a["signal_changing_parameter_indices"].shape[0], f.shape[0]))
        ps = expand_parameters(p.astype(complex), a["signal_changing_parameter_indices"], vals)
        sm = vmap(update, in_axes=(0, None, None, None, None, None))(
            ps,
            a["signal_matrix"].astype(complex),
            a["signal_function_input_indices"],
            a["signal_output_indices"],
            a["signal_matrix_indices"],
            a["signal_function_indices"],
        )
        sm = sm.at[:, i0, i1].set(-sm[:, i0, i1] * c[sci])
        n = c.shape[0]  # differometor's sideband conjugation rules (simulate.simulate)
        for r, k in (
            (slice(n, 2 * n), slice(n, 2 * n)),
            (slice(2 * n, None), slice(0, n)),
            (slice(n, 2 * n), slice(2 * n, None)),
        ):
            sm = sm.at[:, r, k].set(jnp.conj(sm[:, r, k]))
        return sm[:, :, :-1]

    return build


def make_sparse_values(a, x, c):
    """Same matrix as make_signal_matrix, but only the structural nonzeros: (rows, cols, jitted f -> values).

    Avoids building (K, N, N) dense arrays per frequency; equality with the dense build is tested."""
    p = _parameters(a, x)
    c = jnp.asarray(c)
    N, n = a["signal_matrix"].shape[0], c.shape[0]
    base = np.asarray(a["signal_matrix"])[:, :-1]
    mr, mc = (np.asarray(v) % np.array([N, N + 1])[j] for j, v in enumerate(a["signal_matrix_indices"]))
    ok = mc < N  # drop right-hand-side column entries
    pat = np.zeros((N, N), bool)
    pat[base != 0] = True
    pat[mr[ok], mc[ok]] = True
    i0, i1 = (np.asarray(v) % np.array([N, N + 1])[j] for j, v in enumerate(a["signal_carrier_placing_indices"]))
    sci = np.asarray(a["signal_carrier_indices"]).flatten()
    okp = i1 < N
    i0, i1, sci = i0[okp], i1[okp], sci[okp]
    pat[i0, i1] = True
    rows, cols = np.nonzero(pat)
    pos = -np.ones((N, N), int)
    pos[rows, cols] = np.arange(len(rows))
    k_set = pos[mr[ok], mc[ok]]
    k_pl = pos[i0, i1]
    conj = (
        ((rows >= n) & (rows < 2 * n) & (cols >= n) & (cols < 2 * n))
        | ((rows >= 2 * n) & (cols < n))
        | ((rows >= n) & (rows < 2 * n) & (cols >= 2 * n))
    )
    b0 = jnp.asarray(base[rows, cols].astype(complex))
    fi, fo = a["signal_function_input_indices"], a["signal_output_indices"]
    fidx = a["signal_function_indices"]

    keep = np.ones(len(k_set), bool)  # duplicate writes: keep the one jax's dense scatter keeps
    ks, cnt = np.unique(k_set, return_counts=True)
    if np.any(cnt > 1):
        f_t = jnp.asarray([3.3, 517.0])
        M = np.asarray(make_signal_matrix(a, x, c)(f_t))
        vals = jnp.broadcast_to(f_t.astype(complex), (a["signal_changing_parameter_indices"].shape[0], 2))
        ps = expand_parameters(p.astype(complex), a["signal_changing_parameter_indices"], vals)
        outs = np.asarray(
            vmap(lambda pf: vmap(lambda i, v: lax.switch(i, FUNCTIONS, v))(fidx, pf[fi])[fo[0], fo[1]])(ps)
        )[:, ok]
        for k in ks[cnt > 1]:
            w = np.where(k_set == k)[0]
            if k in set(k_pl.tolist()) or bool(conj[k]):
                raise NotImplementedError("duplicate write on a carrier-placed or conjugated entry")
            hit = [j for j in w if np.allclose(outs[:, j], M[:, rows[k], cols[k]])]
            keep[w] = False
            keep[hit[-1] if hit else w[-1]] = True
    k_set_kept = k_set[keep]

    def raw(pf):
        out = vmap(lambda i, v: lax.switch(i, FUNCTIONS, v))(fidx, pf[fi])[fo[0], fo[1]]
        v = b0.at[k_set_kept].set(out[ok][keep])
        return v.at[k_pl].set(-v[k_pl] * c[sci])

    def one(pf, pfc):
        # lower-sideband blocks are conj(F(f)) on real f; their analytic continuation is conj(F(conj f))
        return jnp.where(conj, jnp.conj(raw(pfc)), raw(pf))

    def expand(f):
        vals = jnp.broadcast_to(f.astype(complex), (a["signal_changing_parameter_indices"].shape[0], f.shape[0]))
        return expand_parameters(p.astype(complex), a["signal_changing_parameter_indices"], vals)

    @jax.jit
    def values(f):
        """f real, or complex f = -i s / 2 pi for the continuation to Laplace s."""
        return vmap(one)(expand(f), expand(jnp.conj(f)))

    return rows, cols, values


class Coupling:
    """K(f) for one design: call with real f (Hz, 1-D) -> (K (len f, n, n) in N/m, e/chi_free scale)."""

    def __init__(self, arrays, x, setup, masses):
        self.a, self.x = arrays, np.asarray(x, np.float64)
        n_sys = arrays["signal_matrix"].shape[0] - _signal_size(setup)
        self.slots = mass_slots(setup, n_sys)
        self.names = [s[1] for s in self.slots]
        self.m = np.array([masses[s[0]] for s in self.slots], float)
        self.F = np.array([s[2] for s in self.slots])
        self.z = np.array([s[3] for s in self.slots])
        mech = np.r_[self.F, self.z]
        N = arrays["signal_matrix"].shape[0]
        self.opt = np.setdiff1d(np.arange(N), mech)
        self.c, self.carrier_residual = carrier(arrays, self.x)
        self.rows, self.cols, self._vals = make_sparse_values(arrays, self.x, self.c)
        perm = np.r_[self.opt, self.F, self.z]
        inv = np.empty(N, int)
        inv[perm] = np.arange(N)
        r, c = inv[self.rows], inv[self.cols]
        no, n = len(self.opt), len(self.F)
        self.no, self.n = no, n
        # block membership of every structural nonzero (A: optics, B: z -> optics, C: optics -> F,
        # Mfz: z -> F directly, E: F -> z), and a fixed CSC layout for A
        from scipy.sparse import csc_matrix

        sel = lambda rr, cc: np.where(rr & cc)[0]
        iA = sel(r < no, c < no)
        tA = csc_matrix((np.arange(1, len(iA) + 1, dtype=float), (r[iA], c[iA])), shape=(no, no))
        self.iA, self.A_indices, self.A_indptr = iA[tA.data.astype(int) - 1], tA.indices, tA.indptr
        self.iB = sel(r < no, c >= no + n)
        self.rB, self.cB = r[self.iB], c[self.iB] - no - n
        self.iC = sel((r >= no) & (r < no + n), c < no)
        self.rC, self.cC = r[self.iC] - no, c[self.iC]
        self.iM = sel((r >= no) & (r < no + n), c >= no + n)
        self.rM, self.cM = r[self.iM] - no, c[self.iM] - no - n
        iE = sel(r >= no + n, (c >= no) & (c < no + n))
        self.iE = iE[np.argsort(r[iE])]
        assert np.array_equal(c[self.iE] - no, r[self.iE] - no - n), "E must be diagonal"
        self.max_residual = 0.0

    def __call__(self, f, chunk=16, refine=1):
        from scipy.sparse import csc_matrix
        from scipy.sparse.linalg import splu

        f = np.asarray(f, complex)
        Ks, scales = [], []
        no, n = self.no, self.n
        for i in range(0, len(f), chunk):
            blk = f[i : i + chunk]
            k = len(blk)
            V = np.asarray(self._vals(jnp.asarray(np.r_[blk, np.repeat(blk[-1:], chunk - k)])))[:k]
            for j in range(k):
                v, fj = V[j], blk[j]
                A = csc_matrix((v[self.iA], self.A_indices, self.A_indptr), shape=(no, no))
                for k_try in range(3):  # exactly singular at this f (lossless cavity on resonance): nudge f
                    try:
                        lu = splu(A)
                        break
                    except RuntimeError:
                        fj = fj * (1 + 1e-9 * 10**k_try)
                        v = np.asarray(self._vals(jnp.full(chunk, fj)))[0]
                        A = csc_matrix((v[self.iA], self.A_indices, self.A_indptr), shape=(no, no))
                else:
                    lu = splu(A)
                B = np.zeros((no, n), complex)
                B[self.rB, self.cB] = v[self.iB]
                C = np.zeros((n, no), complex)
                C[self.rC, self.cC] = v[self.iC]
                Mfz = np.zeros((n, n), complex)
                Mfz[self.rM, self.cM] = v[self.iM]
                Y = lu.solve(B)
                for _ in range(refine):
                    R = B - A @ Y
                    Y = Y + lu.solve(R)
                res = np.linalg.norm(R) / max(np.linalg.norm(B), 1e-300)  # residual before last step
                self.max_residual = max(self.max_residual, float(res))
                X = Mfz - C @ Y  # S_Fz
                e = v[self.iE]  # S_zF diagonal (z_i row, F_i column)
                chi = -1.0 / (self.m * (2 * np.pi * fj) ** 2)
                s1 = e / chi  # differometor sign/scale constant per mass
                Ks.append(s1[:, None] * X)
                scales.append(s1)
        return np.array(Ks), np.array(scales)


def _signal_size(setup):
    return sum(
        2 if d["component"] == "free_mass" else 1
        for _, d in setup.nodes(data=True)
        if d["component"] in ("free_mass", "signal")
    )
