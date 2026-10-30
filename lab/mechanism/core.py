"""Mechanism probes for 3x3 UIFO designs inside differometor's model (Oct 20, post-competition).

One jitted, vmapped function evaluates a batch of bounded parameter vectors and returns, per row:
loss terms, the per-frequency log10(S/S_ref) split into quantum / laser-amplitude / laser-frequency
parts, the detector signal transfer and quantum noise ASD, and the maximum carrier power per optical
component. Ablation rows (component made transparent, mass made rigid, source switched off) are
built from the problem's optimization pairs, so every probe is an exact evaluation of a modified
design, not a linearisation. Solves use differometor-fast (verified against plain differometor to
<=1e-9 relative on these topologies); `plain_loss` re-checks the unmodified design with the plain core.
"""

from __future__ import annotations

import numpy as np
import jax
import jax.numpy as jnp

jax.config.update("jax_enable_x64", True)

HARD, SOFT, DET = 3.5e6, 2e3, None  # W; read from the problem at runtime (power_thresholds)
RIGID_MASS = 1e9  # kg: removes the mechanical response (radiation pressure, optical springs)
_KIND = {"mirror": "mirror", "beamsplitter": "bs", "directional_beamsplitter": "dbs"}


def build_problem(topology_seed: int, band: str | None = None):
    """Plain dfbench UIFOProblem on the broadband grid or on a GraviTune band grid."""
    if band:
        from differometor_fast.grids import make_uifo_problem
        from differometor_fast.uifo import resolve_grid

        return make_uifo_problem(resolve_grid(band), size=3, topology_seed=int(topology_seed))
    from dfbench.problems import UIFOProblem

    return UIFOProblem(size=3, topology_seed=int(topology_seed))


def _members(pair):
    return list(pair) if isinstance(pair[0], (list, tuple)) else [pair]


def pair_index(problem) -> dict:
    """(component, property) -> index into the bounded vector (coupled pairs share one index)."""
    out = {}
    for i, pr in enumerate(problem.optimization_pairs):
        for c, q in _members(pr):
            out[(c, q)] = i
    return out


def components(problem):
    """Optical components in build order per type: [(name, kind, n_ports)], plus metadata index lists."""
    setup = problem._setup[0]
    det, mir, bs, iso = (np.asarray(m) for m in problem._q_metadata[:4])
    names = {k: [n for n, d in setup.nodes(data=True) if d["component"] == k] for k in _KIND}
    per = {
        "mirror": (mir, names["mirror"]),
        "beamsplitter": (bs, names["beamsplitter"]),
        "directional_beamsplitter": (iso, names["directional_beamsplitter"]),
    }
    comps, slices = [], []
    for kind, (idx, nm) in per.items():
        if not nm:
            continue
        k = len(idx) // len(nm)
        for j, n in enumerate(nm):
            comps.append((n, _KIND[kind], k))
            slices.append(idx[j * k : (j + 1) * k])
    return comps, slices


def spaces(problem, x):
    """Spaces with their actual length and the carrier-port indices of both travelling directions."""
    idx, pti = pair_index(problem), problem._q_metadata[4]
    out = []
    for u, v, d in problem._setup[0].edges(data=True):
        name = f"{u}_{v}"
        j = idx.get((name, "length"))
        a, b = pti.get(f"{u}.{d.get('source_port')}.out"), pti.get(f"{v}.{d.get('target_port')}.out")
        if a is None or b is None:
            continue
        out.append(
            dict(
                name=name,
                length=float(x[j]) if j is not None else float(d["properties"]["length"]),
                ports=[int(a), int(b)],
            )
        )
    return out


def make_probe(problem, engine: str = "fast"):
    """Batch probe: X (B, n) bounded -> dict of arrays (see module docstring)."""
    from differometor.utils import calculate_sensitivities, calculate_powers
    from differometor.components import power_detector

    if engine == "fast":
        from differometor_fast.simulate import fast_simulate as sim

        sim_kw = dict(allow_unverified=True)
    else:
        from differometor.simulate import simulate as sim

        sim_kw = {}
    p = problem
    comps, slices = components(p)
    width = max(len(s) for s in slices)
    edge = lambda s: np.pad(s, (0, width - len(s)), mode="edge")
    pad = np.array([edge(s) for s in slices])
    # side A = first half of the ports (mirror: left; bs: left+top), side B = second half
    pad_a = np.array([edge(s[: len(s) // 2]) for s in slices])
    pad_b = np.array([edge(s[len(s) // 2 :]) for s in slices])
    is_dbs = jnp.asarray([k == "dbs" for _, k, _ in comps])
    freqs, target = p._frequencies, p._target_sensitivities

    parts = {
        "q": lambda n, w, f: jnp.abs(n[0]) / w[0],
        "a": lambda n, w, f: w[1] * 4e-9 / w[0],
        "f": lambda n, w, f: (w[2].T * f).T * 1e-8 / w[0],
        "signal": lambda n, w, f: w[0] + 0 * jnp.abs(n[0]),
        "qnoise": lambda n, w, f: jnp.abs(n[0]) + 0 * w[0],
    }

    def one(x):
        runs = []
        for arrays, meta in (
            (p._q_arrays, p._q_metadata),
            (p._ampl_arrays, p._ampl_metadata),
            (p._freq_arrays, p._freq_metadata),
        ):
            c, s, n = sim(**{**arrays, "optimized_parameters": x}, **sim_kw)
            runs.append((c, s, n, *meta))
        out = {
            k: calculate_sensitivities(runs, fn, freqs, p._homodyne, p._signal_floor).squeeze()
            for k, fn in parts.items()
        }
        sens = calculate_sensitivities(runs, p._sensitivity_function, freqs, p._homodyne, p._signal_floor)
        powers = calculate_powers(runs[0][0], *p._q_metadata)
        loss, penalty, _ = p._calculate_loss(sens, target, powers)
        ref = jnp.asarray(target).squeeze()
        out = {k: (jnp.log10(v / ref) if k in "qaf" else v) for k, v in out.items()}
        out["total"] = jnp.log10(sens.squeeze() / ref)
        cp = power_detector(runs[0][0]).squeeze()
        out["comp_power"] = jnp.max(cp[pad], axis=1)
        out["port_power"] = cp
        # constraint side: min of the two side maxima for mirrors/bs (soft side), all ports for dbs
        half = jnp.minimum(jnp.max(cp[pad_a], axis=1), jnp.max(cp[pad_b], axis=1))
        out["comp_soft"] = jnp.where(is_dbs, out["comp_power"], half)
        out["loss"], out["penalty"] = jnp.squeeze(loss), jnp.squeeze(penalty)
        hard, soft, det = (q.squeeze() for q in powers)
        out["feasible"] = (
            jnp.all(hard <= p.power_thresholds["hard"])
            & jnp.all(soft <= p.power_thresholds["soft"])
            & jnp.all(det <= p.power_thresholds["detector"])
        )
        return out

    fb = jax.jit(jax.vmap(one))

    def run(X, chunk=24):
        X = np.atleast_2d(np.asarray(X, np.float64))
        res = []
        for i in range(0, len(X), chunk):
            blk = X[i : i + chunk]
            m = len(blk)
            if m < chunk:  # keep one compiled shape
                blk = np.concatenate([blk, np.repeat(blk[-1:], chunk - m, 0)])
            o = jax.device_get(fb(jnp.asarray(blk)))
            res.append({k: np.asarray(v)[:m] for k, v in o.items()})
        return {k: np.concatenate([r[k] for r in res]) for k in res[0]}

    return run


def ablations(problem, x):
    """Named modified copies of x: transparent component, rigid mass, source off, all rigid."""
    idx = pair_index(problem)
    x = np.asarray(x, np.float64)
    rows, labels = [x.copy()], [("base", "base", "")]
    comps, _ = components(problem)
    for name, kind, _ in comps:
        j = idx.get((name, "reflectivity"))
        if j is not None:
            y = x.copy()
            y[j] = 1e-12
            rows.append(y)
            labels.append(("transparent", name, kind))
    masses = [(c, j) for (c, q), j in idx.items() if q == "mass"]
    for c, j in masses:
        y = x.copy()
        y[j] = RIGID_MASS
        rows.append(y)
        labels.append(("rigid", c[:-3] if c.endswith("sus") else c, "mass"))
    for (c, q), j in idx.items():
        if q in ("power", "db"):
            y = x.copy()
            y[j] = 0.0
            rows.append(y)
            labels.append(("off", c, q))
    y = x.copy()
    for _, j in masses:
        y[j] = RIGID_MASS
    rows.append(y)
    labels.append(("rigid", "ALL", "mass"))
    light = [j for _, j in masses if x[j] < 1.0]
    heavy = [j for _, j in masses if x[j] >= 1.0]
    for tag, js in (("LIGHT", light), ("HEAVY", heavy)):
        y = x.copy()
        y[js] = RIGID_MASS
        rows.append(y)
        labels.append(("rigid", tag, "mass"))
    return np.array(rows), labels
