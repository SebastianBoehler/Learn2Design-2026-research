"""Topology atlas for the interactive paper: recompute every endpoint-library design on CPU.

Reads the frozen L package library (335 designs), rebuilds each design from its stored
parameters, recomputes the loss and per-element carrier power, and writes atlas.json.
Read-only with respect to all raw data; no cloud or scheduler access.

    .venv/bin/python docs/explainer/interactive-paper/build_atlas.py [--workers 8]
"""
import argparse
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
LIBRARY = ROOT / 'run_data/day-review-20261011/variants/malL-c2-lib335/package/assets/endpoint_library.json'
OUT = Path(__file__).resolve().parent / 'atlas.json'


def key(pair):
    """Library key for one optimization pair; coupled spaces are stored by their first two members."""
    members = pair if isinstance(pair[0], (list, tuple)) else [pair]
    if len(members) == 1:
        return f"'{members[0][0]}'|'{members[0][1]}'"
    return '|'.join(str([m[0], m[1]]) for m in members[:2])


def trace_topology(job):
    """Recompute all library designs that share one topology string (one JIT compile each).

    Quarter-turn entries keep their donor's seed but store the rotated topology string,
    so the grid is rebuilt from the string, never from the seed."""
    import jax
    import jax.numpy as jnp
    import numpy as np
    from dfbench.problems import UIFOProblem
    from differometor.simulate import simulate

    topology, entries = job
    problem = UIFOProblem(size=3, n_frequencies=50, topology=topology)
    pairs = problem.optimization_pairs
    keys = [key(p) for p in pairs]
    names = {int(v): k for k, v in problem._q_metadata[4].items()}
    arrays = problem._q_arrays
    objective = jax.jit(problem.objective_function_aux)
    carrier = jax.jit(lambda x: jnp.abs(jnp.reshape(simulate(**{**arrays, 'optimized_parameters': x})[0], (-1,))) ** 2 / 2.0)
    out = []
    for index, entry in entries:
        kv = entry['kv']
        record = dict(id=index, seed=int(entry['topology_seed']), topology=topology,
                      loss=round(float(entry['loss']), 5), source=entry['source'])
        missing = [k for k in keys if k not in kv]
        if missing:
            out.append(dict(record, recomputed=None, feasible=None, missing=missing[:3], params=parse(kv)))
            continue
        x = jnp.asarray([kv[k] for k in keys], dtype=float)
        loss, aux = objective(x)
        power = np.asarray(carrier(x))
        element = {}
        for i, value in enumerate(power):
            if i in names:
                comp = names[i].split('.')[0]
                element[comp] = max(element.get(comp, 0.0), float(value))
        out.append(dict(
            record, recomputed=round(float(loss), 5), feasible=bool(aux['is_feasible']),
            power_kw={k: round(v / 1e3, 1) for k, v in element.items() if v > 1e3}, params=parse(kv)))
    return out


def parse(kv):
    """Library key/value pairs as {component: {property: value}}."""
    params = {}
    for k, v in kv.items():
        if k.startswith('['):
            comp, prop = re.findall(r"'([^']+)'", k)[:2]
        else:
            comp, prop = (s.strip("'") for s in k.split('|'))
        params.setdefault(comp, {})[prop] = round(float(v), 6)
    return params


def safe_trace(job):
    """One failing topology must not stop the atlas; its designs keep stored values only."""
    try:
        return trace_topology(job)
    except Exception as error:  # noqa: BLE001 - recorded per design in atlas.json
        return [dict(id=i, seed=int(e['topology_seed']), topology=job[0], loss=round(float(e['loss']), 5),
                     source=e['source'], recomputed=None, feasible=None, error=repr(error)[:200],
                     params=parse(e['kv'])) for i, e in job[1]]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--workers', type=int, default=8)
    args = parser.parse_args()
    entries = json.loads(LIBRARY.read_text())['entries']
    groups = {}
    for i, e in enumerate(entries):
        groups.setdefault(e['topology'], []).append((i, e))
    jobs = sorted(groups.items(), key=lambda kv: -len(kv[1]))
    designs = []
    with ProcessPoolExecutor(args.workers) as pool:
        for n, result in enumerate(pool.map(safe_trace, jobs), 1):
            designs.extend(result)
            print(f'{n}/{len(jobs)} topologies', flush=True)
    designs.sort(key=lambda d: d['loss'])
    done = [d for d in designs if d['recomputed'] is not None]
    worst = max(abs(d['loss'] - d['recomputed']) for d in done)
    OUT.write_text(json.dumps(dict(
        library=str(LIBRARY.relative_to(ROOT)), designs=len(designs), recomputed=len(done),
        topologies=len(groups), seeds=len({d['seed'] for d in designs}),
        max_abs_recompute_error=worst, entries=designs), separators=(',', ':')))
    print(f'wrote {OUT} ({len(done)}/{len(designs)} recomputed, max |loss - recomputed| = {worst:.2e})')


if __name__ == '__main__':
    main()
