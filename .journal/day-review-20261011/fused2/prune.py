"""Exact in-template pruning for UIFOProblem (Oct 19 pruning study).

A pruned component keeps its place in the template graph; only its optics and its power constraint change:

  merge  mirror/beamsplitter: reflectivity 0, loss 0 -> an identity two-port; the two spaces become one path
         (what a "removed mirror" means when light still has to pass through).
  dump   mirror/beamsplitter: reflectivity 0, loss 1 -> a perfect absorber with vacuum at both faces; equal
         to deleting the node and its spaces, leaving open (vacuum) ports on both neighbours
         (GraviTune's simplification).

Pruned reflectivity parameters are removed from the build, so the parameter vector keeps the template length
(warm starts and runners are unchanged) and the pruned entries become dead. `constraints=False` keeps the
pruned components' power constraints; `optics=False` keeps their template optics (mechanism separation):

  Pruned(p, merge=S)                    full pruning: optics + constraints lifted
  Pruned(p, merge=S, optics=False)      constraint lifting only (template optics, 5 ppm loss, R from x)
  Pruned(p, merge=S, constraints=False) loss/optics removal only (constraints kept)

    from prune import Pruned, transparent_set
    pp = Pruned(UIFOProblem(size=3, topology_seed=s), merge=transparent_set(p, x))
    loss, aux = pp.objective_function_aux(x)
"""
from __future__ import annotations

import copy

import jax.numpy as jnp
import numpy as np
from differometor.simulate import run_build_step, simulate
from differometor.utils import calculate_powers, calculate_sensitivities

OPTICS = {'merge': dict(reflectivity=0.0, loss=0.0), 'dump': dict(reflectivity=0.0, loss=1.0)}


def reflectivities(problem, x) -> dict:
    """{component: reflectivity} of a bounded parameter vector."""
    return {q[0]: float(v) for q, v in zip(problem.optimization_pairs, np.asarray(x))
            if not isinstance(q[0], list) and q[1] == 'reflectivity'}


def transparent_set(problem, x, tol=1e-6) -> set:
    """Mirrors/beamsplitters the design leaves transparent (reflectivity <= tol)."""
    return {n for n, r in reflectivities(problem, x).items() if r <= tol}


def component_of(port_name: str) -> str:
    return port_name.split('.')[0]


class Pruned:
    """Objective of `problem` with components pruned in place (see module docstring).

    Mutates `problem` (rebuilt arrays, new jitted objective); build a fresh UIFOProblem per pruning."""

    def __init__(self, problem, merge=(), dump=(), optics=True, constraints=True):
        self.problem, p = problem, problem
        self.ops = {**{n: 'merge' for n in merge}, **{n: 'dump' for n in dump}}
        lossy = {n for n, d in p._setup[0].nodes(data=True) if 'loss' in d.get('properties', {})}
        unknown = set(self.ops) - lossy
        if unknown:
            raise ValueError(f'not a mirror/beamsplitter: {sorted(unknown)}')
        self.optics, self.constraints = optics, constraints
        full = list(p._optimization_pairs)
        if optics:
            drop = {(n, 'reflectivity') for n in self.ops}
            keep = [i for i, q in enumerate(full) if isinstance(q[0], list) or tuple(q) not in drop]
            setups = [copy.deepcopy(s) for s in p._setup]
            for s in setups:
                for n, op in self.ops.items():
                    s.nodes[n]['properties'].update(OPTICS[op])
        else:
            keep, setups = list(range(len(full))), p._setup
        self.keep = np.asarray(keep)
        pairs = [full[i] for i in keep]
        for attr, s in zip(('_q', '_ampl', '_freq'), setups):
            arrays, *meta = run_build_step(s, [('f', 'frequency')], p._frequencies, pairs)
            setattr(p, attr + '_arrays', arrays)
            setattr(p, attr + '_metadata', meta)
        self.power_meta = self._power_meta(p._q_metadata)
        p._eval_core = self._eval_core
        p._build_objective_function()
        self.objective_function = p.objective_function
        self.objective_function_aux = p.objective_function_aux

    def _power_meta(self, meta):
        """q metadata with the pruned components' ports removed from the power groups."""
        det, mir, bs, iso, port_to_index = meta
        if not self.constraints:
            return meta
        name = {v: component_of(k) for k, v in port_to_index.items()}
        # ports are packed per component (mirror 4, beamsplitter 8); drop whole components
        mir = np.asarray(mir)[[name.get(int(i)) not in self.ops for i in np.asarray(mir)]]
        bs = np.asarray(bs)[[name.get(int(i)) not in self.ops for i in np.asarray(bs)]]
        return (det, jnp.asarray(mir, dtype=int), jnp.asarray(bs, dtype=int), iso, port_to_index)

    def _eval_core(self, x):
        p = self.problem
        x = jnp.asarray(x)[self.keep]
        q = simulate(**{**p._q_arrays, 'optimized_parameters': x})
        a = simulate(**{**p._ampl_arrays, 'optimized_parameters': x})
        f = simulate(**{**p._freq_arrays, 'optimized_parameters': x})
        results = [(*q, *p._q_metadata), (*a, *p._ampl_metadata), (*f, *p._freq_metadata)]
        sens = calculate_sensitivities(results, p._sensitivity_function, p._frequencies, p._homodyne,
                                       p._signal_floor)
        powers = calculate_powers(q[0], *self.power_meta[:4])
        loss, penalty, violations = p._calculate_loss(sens, p._target_sensitivities, powers)
        return powers, loss, penalty, violations


def power_report(problem, x, components=None) -> dict:
    """{component: (hard, soft) carrier power in W} from the template build (unpruned)."""
    q = simulate(**{**problem._q_arrays, 'optimized_parameters': jnp.asarray(x)})
    from differometor.components import power_detector
    pw = np.asarray(power_detector(q[0])).ravel() if np.ndim(power_detector(q[0])) > 1 else np.asarray(
        power_detector(q[0]))
    port_to_index = problem._q_metadata[4]
    out = {}
    for k, v in port_to_index.items():
        c = component_of(k)
        if components is not None and c not in components:
            continue
        side = k.split('.')[1]
        out.setdefault(c, {}).setdefault(side, []).append(float(pw[v]))
    rep = {}
    for c, sides in out.items():
        a = max(sides.get('left', [0]) + sides.get('top', [0]))
        b = max(sides.get('right', [0]) + sides.get('bottom', [0]))
        rep[c] = (max(a, b), min(a, b))
    return rep
