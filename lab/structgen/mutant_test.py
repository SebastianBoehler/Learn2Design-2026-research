"""Causal test of the light-mass mechanism on retained endpoints (GPU job).

Plateau endpoints (loss > 0.35): unmutated vs all suspended masses set light
(0.05 kg), half of them light, light plus doubled laser power. Deep endpoints
(loss < 0): unmutated vs all masses heavy (150 kg) and vs light. Every arm runs the
same batched Adam in N's sigmoid space; the best feasible loss is recorded at fixed
steps. Endpoints come from a library JSON (lab.structgen.library, any loss range).

    python -m lab.structgen.mutant_test --library L.json --steps 1500 --out result.json
"""
from __future__ import annotations

import argparse
import json
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

LIGHT, HEAVY, FLOOR = 0.05, 150.0, 0.01


def hr_masses(keys, x, threshold=0.99):
    """Indices of suspension masses whose mirror reflectivity exceeds threshold."""
    index = {k: i for i, k in enumerate(keys)}
    out = []
    for i, k in enumerate(keys):
        if k.endswith("|'mass'") and k.split('|')[0].strip("'").endswith('sus'):
            r = index.get(f"'{k.split('|')[0].strip(chr(39))[:-3]}'|'reflectivity'")
            if r is not None and x[r] > threshold:
                out.append(i)
    return np.array(out, dtype=int)


def arms_hr(loss, x, keys, prop):
    """v2 arms: only high-reflectivity mirrors go to the 0.01 kg floor (deep designs pin
    exactly those); deep endpoints get the reverse intervention on the same mirrors."""
    hr = hr_masses(keys, x)
    pi = np.flatnonzero(prop == 'power')
    out = [('control', x)]
    if loss > 0.35:
        light = x.copy()
        light[hr] = FLOOR
        power = light.copy()
        power[pi] = np.minimum(200.0, 2 * power[pi] + 5)
        out += [('light_hr', light), ('light_hr_power', power)]
    elif loss < 0:
        heavy = x.copy()
        heavy[hr] = HEAVY
        out += [('heavy_hr', heavy)]
    return out


def arms_for(loss, x, prop, rng):
    mi = np.flatnonzero(prop == 'mass')
    pi = np.flatnonzero(prop == 'power')
    out = [('control', x)]
    light = x.copy()
    light[mi] = LIGHT
    if loss > 0.35:
        half = x.copy()
        half[rng.choice(mi, len(mi) // 2, replace=False)] = LIGHT
        power = light.copy()
        power[pi] = np.minimum(200.0, 2 * power[pi] + 5)
        out += [('light', light), ('half', half), ('light_power', power)]
    elif loss < 0:
        heavy = x.copy()
        heavy[mi] = HEAVY
        out += [('heavy', heavy), ('light', light)]
    return out


def run_topology(topology, entries, steps, rng, lr=0.2, arm_set='v1', chunk=6):
    import jax
    import jax.numpy as jnp
    from dfbench.problems import UIFOProblem
    p = UIFOProblem(size=3, topology=topology)
    keys = [f"{repr(a[0])}|{repr(a[1])}" for a in p.optimization_pairs]
    prop = np.array([k.split('|')[-1].strip("'") if not k.startswith('[') else 'length' for k in keys])
    lo, hi = np.asarray(p.bounds[0], float), np.asarray(p.bounds[1], float)
    labels, X = [], []
    for e in entries:
        x = np.clip(np.array([e['kv'][k] for k in keys], float), lo, hi)
        arms = arms_for(e['loss'], x, prop, rng) if arm_set == 'v1' else arms_hr(e['loss'], x, keys, prop)
        for name, v in arms:
            labels.append(dict(source=e['source'], start_loss=e['loss'], arm=name))
            u = np.clip((v - lo) / (hi - lo), 1e-12, 1 - 1e-12)
            X.append(np.log(u / (1 - u)))
    if not X:
        return []

    def merit(z):
        loss, aux = p.objective_function_aux(lo + (hi - lo) * jax.nn.sigmoid(z))
        return loss, (aux['sensitivity_loss'], aux['is_feasible'])
    vg = jax.jit(jax.vmap(jax.value_and_grad(merit, has_aux=True)))
    Z = np.array(X)
    m1, m2 = np.zeros_like(Z), np.zeros_like(Z)
    best = np.full(len(Z), np.inf)
    marks = {1, 50, 200, 500, steps}
    trace = defaultdict(dict)
    t0 = time.time()
    for k in range(1, steps + 1):
        parts = [vg(jnp.asarray(Z[i:i + chunk])) for i in range(0, len(Z), chunk)]  # 40 GB A100: <= 6
        sl = np.concatenate([np.asarray(q[0][1][0]) for q in parts])
        feas = np.concatenate([np.asarray(q[0][1][1]) for q in parts]) > 0
        g = np.concatenate([np.asarray(q[1]) for q in parts])
        best = np.where(feas & np.isfinite(sl) & (sl < best), sl, best)
        g = np.nan_to_num(np.asarray(g, float))
        g *= np.minimum(1.0, 1.0 / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-12))
        m1 = 0.9 * m1 + 0.1 * g
        m2 = 0.999 * m2 + 0.001 * g * g
        rate = lr * (0.1 + 0.9 * (1 - k / steps))
        Z = Z - rate * (m1 / (1 - 0.9 ** k)) / (np.sqrt(m2 / (1 - 0.999 ** k)) + 1e-8)
        if k in marks:
            for i in range(len(Z)):
                trace[i][k] = None if not np.isfinite(best[i]) else float(best[i])
            print(topology, k, f'{time.time() - t0:.0f}s', flush=True)
    return [dict(topology=topology, **labels[i], best=trace[i]) for i in range(len(Z))]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--library', type=Path, required=True)
    parser.add_argument('--steps', type=int, default=1500)
    parser.add_argument('--per-topology', type=int, default=3)
    parser.add_argument('--arms', choices=('v1', 'hr'), default='v1')
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    entries = json.loads(args.library.read_text())['entries']
    by = defaultdict(lambda: {'deep': [], 'plateau': []})
    for e in sorted(entries, key=lambda e: e['loss']):
        if e['loss'] < 0:
            by[e['topology']]['deep'].append(e)
        elif e['loss'] > 0.35:
            by[e['topology']]['plateau'].append(e)
    rng = np.random.default_rng(20261008)
    rows = []
    for topology, groups in sorted(by.items()):
        chosen = groups['deep'][: args.per_topology] + groups['plateau'][-args.per_topology:]
        rows += run_topology(topology, chosen, args.steps, rng, arm_set=args.arms)
        args.out.write_text(json.dumps(dict(rows=rows), indent=1))


if __name__ == '__main__':
    main()
