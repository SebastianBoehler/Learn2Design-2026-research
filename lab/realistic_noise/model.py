"""Strain response, quantum and laser noise and per-mirror displacement response in differometor (Oct 21).

The competition signal is a strain on every space (horizontal +h, vertical -h, `differometor.setups.uifo`).
Here every space gets its own signal node with phase 0 and an amplitude that is an extra optimised
parameter, so one build yields the complex detector response t_s(f) to a unit strain on each space s
(length change delta L = L_s). The GW response is sum_s sign_s t_s (checked against dfbench). A suspended
optic moved by x along its normal lengthens the spaces on one side by x and shortens those on the other:

    g_M(f) = c_M * (sum_A t_s / L_s - sum_B t_s / L_s)     (c = 1 for mirrors, cos 45 deg for beamsplitters)

Side A is the mirror's left port / the beamsplitter's left+top ports (differometor's port packing). This
coupling includes radiation-pressure dynamics: a force on a free mass and a surface displacement of the
same free-mass amplitude give the same optical output. Approximation: the space modulation is
distributed along the space while a mirror moves at its end (phase error <= 2 pi f L / c, 0.4 rad for
4 km at 5 kHz).

Extra optimised parameters also set every mirror/beamsplitter `loss` (reflectivity keeps differometor's
(1-loss) normalisation), all free masses and all squeezer dB. A vacuum row (squeezers 0 dB, rigid masses)
gives the shot-noise level used for finite photodetector efficiency.
"""

from __future__ import annotations

import numpy as np
import jax
import jax.numpy as jnp

from lab.realistic_noise.signals import responses, rhs

jax.config.update("jax_enable_x64", True)

try:  # differometor-fast (sparse, verified <= 1e-9 relative on these topologies) when on PYTHONPATH
    from differometor_fast.simulate import fast_simulate

    def simulate(**kw):
        return fast_simulate(allow_unverified=True, **kw)
except ImportError:  # plain differometor: exact but ~50x slower on CPU
    from differometor.simulate import simulate

BS_COS = float(np.cos(np.radians(45.0)))
RIGID = 1e9
FLOOR = 1e-20  # dfbench DEFAULT_SIGNAL_FLOOR


def _flat(pairs):
    out = []
    for pr in pairs:
        out += [tuple(q) for q in pr] if isinstance(pr[0], (list, tuple)) else [tuple(pr)]
    return out


def _nodes(S, kind):
    return [n for n, d in S.nodes(data=True) if d["component"] == kind]


class _Built:
    """One setup built with base pairs + named extra (component, property) parameters."""

    def __init__(self, S, base_pairs, extra, freqs, homodyne):
        from differometor.simulate import run_build_step

        self.n_base, self.extra = len(base_pairs), extra
        self.pos = {e: self.n_base + i for i, e in enumerate(extra)}
        pairs = list(base_pairs) + [list(e) for e in extra]
        self.arrays, *self.meta = run_build_step(S, [("f", "frequency")], freqs, pairs)
        self.homodyne = homodyne
        self.run = jax.jit(jax.vmap(self._one))
        self.rows = None  # signal rows of the space signals, located on first use

    def _one(self, xfull):
        from differometor.components import signal_detector

        c, s, n = simulate(**{**self.arrays, "optimized_parameters": xfull})
        sd = signal_detector(c, s)[self.meta[0]]
        return ((sd[0] - sd[1]) if self.homodyne else sd[0]), jnp.abs(n)


class Model:
    """Three modulation setups (space, laser amplitude, laser frequency) of one design topology."""

    def __init__(self, setups, base_pairs, freqs, homodyne):
        from differometor.setups import Setup

        S0, S1, S2 = (Setup.from_data(s.to_data()) for s in setups)
        self.freqs = np.asarray(freqs).squeeze()
        self.base_pairs = base_pairs
        self.members = [
            (c, q, j) for j, pr in enumerate(base_pairs) for c, q in (pr if isinstance(pr[0], (list, tuple)) else [pr])
        ]
        in_base = set(_flat(base_pairs))
        lengths = {f"{u}_{v}": float(d["properties"].get("length", 1.0)) for u, v, d in S0.edges(data=True)}
        sig = {
            d["target"]: (n, float(d["properties"].get("phase", 0.0)))
            for n, d in S0.nodes(data=True)
            if d["component"] == "signal" and d["target"] in lengths
        }
        self.spaces = list(sig)
        self.sign = np.array([1.0 if abs(sig[s][1]) < 90 else -1.0 for s in self.spaces])
        self.L0 = np.array([lengths[s] for s in self.spaces])
        for s in self.spaces:
            S0.nodes[sig[s][0]]["properties"]["phase"] = 0.0
        self.mirrors = self._sides(S0)
        self.fixed_mass = {
            n[:-3]: float(d["properties"].get("mass", 1.0))
            for n, d in S0.nodes(data=True)
            if d["component"] == "free_mass"
        }
        built = []
        for k, S in enumerate((S0, S1, S2)):
            ex = [(sig[s][0], "amplitude") for s in self.spaces] if k == 0 else []
            ex += [(n, "loss") for n in _nodes(S, "mirror") + _nodes(S, "beamsplitter") if "bhbs" not in n]
            ex += [(n, q) for n in _nodes(S, "free_mass") for q in ("mass",) if (n, q) not in in_base]
            ex += [(n, "db") for n in _nodes(S, "squeezer") if (n, "db") not in in_base]
            built.append(_Built(S, base_pairs, ex, freqs, homodyne))
        self.b = built

    def _sides(self, S):
        kind = {n: d["component"] for n, d in S.nodes(data=True)}
        optic = [d["target"] for n, d in S.nodes(data=True) if d["component"] == "free_mass"]
        sides = {o: ([], []) for o in optic}
        for u, v, d in S.edges(data=True):
            name = f"{u}_{v}"
            if name not in self.spaces:
                continue
            for node, port in ((u, d.get("source_port", "right")), (v, d.get("target_port", "left"))):
                if node in sides:
                    sides[node][0 if port in ("left", "top") else 1].append(self.spaces.index(name))
        return [dict(name=o, kind=kind[o], A=a, B=b) for o, (a, b) in sides.items()]

    # ---- parameter vectors -------------------------------------------------------------------
    def _vec(self, b, x, amps=None, loss=5e-6, sq_db=None, rigid=False):
        v = np.zeros(b.n_base + len(b.extra))
        v[: b.n_base] = x
        for (c, q), j in b.pos.items():
            if q == "amplitude":
                v[j] = amps[self._amp_index[c]] if amps is not None else 0.0
            elif q == "loss":
                v[j] = loss
            elif q == "mass":
                v[j] = self.fixed_mass[c[:-3]]
            elif q == "db":
                v[j] = self._fixed_db.get(c, 0.0)
        if sq_db is not None or rigid:
            for (c, q), j in list(b.pos.items()) + [((c, q), j) for c, q, j in self.members]:
                if q == "db" and sq_db is not None:
                    v[j] = sq_db(v[j])
                if q == "mass" and rigid:
                    v[j] = RIGID
        return v

    def lengths(self, x):
        L = self.L0.copy()
        for c, q, j in self.members:
            if q == "length" and c in self.spaces:
                L[self.spaces.index(c)] = float(x[j])
        return L

    def masses(self, x):
        m = dict(self.fixed_mass)
        for c, q, j in self.members:
            if q == "mass":
                m[c[:-3]] = float(x[j])
        return m

    # ---- evaluation --------------------------------------------------------------------------
    def evaluate(self, x, loss=5e-6, sq_db=None):
        """Space responses t (n_s, F), GW signal, quantum noise, vacuum level and laser-noise terms."""
        b0 = self.b[0]
        n = len(self.spaces)
        if b0.rows is None:  # signal DOFs are numbered in setup node order, like self.spaces
            r = np.abs(
                np.asarray(rhs(b0.arrays, jnp.asarray(self._vec(b0, x, amps=np.arange(1, n + 1), loss=loss))))[0]
            )
            nz = np.nonzero(r)[0]
            assert len(nz) == n and np.allclose(r[nz], np.arange(1, n + 1)), "signal rows not in space order"
            b0.rows = nz
            b0.resp = jax.jit(lambda v: responses(b0.arrays, v, b0.rows, b0.meta[0], b0.homodyne))
        t = np.asarray(b0.resp(jnp.asarray(self._vec(b0, x, loss=loss))))
        rows = [
            self._vec(b0, x, amps=self.sign, loss=loss, sq_db=sq_db),
            self._vec(b0, x, amps=self.sign, loss=loss, sq_db=lambda d: 0.0, rigid=True),
        ]
        _, noise = (np.asarray(v) for v in b0.run(jnp.asarray(np.array(rows))))
        T = np.abs(self.sign @ t)
        ta = np.abs(np.asarray(self.b[1].run(jnp.asarray(self._vec(self.b[1], x, loss=loss, sq_db=sq_db)[None]))[0])[0])
        tf = np.abs(np.asarray(self.b[2].run(jnp.asarray(self._vec(self.b[2], x, loss=loss, sq_db=sq_db)[None]))[0])[0])
        return dict(t=t, T=np.maximum(T, FLOOR), q=noise[0], vac=noise[1], a=ta * 4e-9, f=tf * self.freqs * 1e-8)

    def mirror_gain(self, t, x):
        """|g_M(f)| (detector units per metre of displacement) per suspended optic."""
        L = self.lengths(x)
        out = {}
        for m in self.mirrors:
            c = BS_COS if m["kind"] == "beamsplitter" else 1.0
            g = np.zeros(t.shape[1], complex)
            for i in m["A"]:  # zero-length spaces (source/readout couplings) carry no strain response
                g += t[i] / L[i] if L[i] > 0 else 0.0
            for i in m["B"]:
                g -= t[i] / L[i] if L[i] > 0 else 0.0
            out[m["name"]] = c * np.abs(g)
        return out

    def adjacent_length(self, x):
        L = self.lengths(x)
        return {m["name"]: float(max([L[i] for i in m["A"] + m["B"]] or [0.0])) for m in self.mirrors}


def _finish(model, S0):
    sig_of = {d["target"]: n for n, d in S0.nodes(data=True) if d["component"] == "signal"}
    model._amp_index = {sig_of[s]: i for i, s in enumerate(model.spaces)}
    model._fixed_db = {
        n: float(d["properties"].get("db", 0.0)) for n, d in S0.nodes(data=True) if d["component"] == "squeezer"
    }
    return model


def for_problem(problem):
    m = Model(problem._setup, problem.optimization_pairs, problem._frequencies, bool(problem._homodyne))
    return _finish(m, problem._setup[0])


def for_voyager(freqs):
    from differometor.setups import voyager

    setups = [voyager(mode=k)[0] for k in ("space_modulation", "amplitude_modulation", "frequency_modulation")]
    m = Model(setups, [], freqs, True)
    return _finish(m, setups[0])
