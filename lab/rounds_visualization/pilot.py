"""Measure local feasibility, cold compilation and two-coordinate value latency."""
from pathlib import Path
import json
import time

import h5py
import jax
jax.config.update('jax_enable_x64', True)
import jax.numpy as jnp
import numpy as np
from dfbench import Objective
from dfbench.problems import UIFOProblem

from .slice_objective import SliceObjective

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT/'run_data/rounds-visualization-preview-20261003'


def donor():
    with h5py.File(ROOT/'dataset/dataset.h5') as h:
        e = h['entries'][0]
        fixed = h['bounded_params'][e['param_offset']:e['param_offset']+e['param_length']]
        meta = dict(index=0, unique_hash=e['unique_hash'].decode(),
                    topology=e['topology_string'].decode(), size=int(e['size']),
                    saved_loss=float(e['loss']), frequencies=len(h['frequency_values']))
    return fixed, meta


def make_objective(seconds, indices=None):
    fixed, meta = donor()
    objective = Objective(UIFOProblem(size=meta['size'], topology=meta['topology'],
        n_frequencies=meta['frequencies']), max_time=seconds,
        save=['batched_loss', 'batched_is_feasible'], verbose=0)
    if indices is None:
        indices = [i for i, pair in enumerate(objective.optimization_pairs)
                   if pair[1] == 'reflectivity'][:2]
    return SliceObjective(objective, fixed, indices), meta


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    if (OUT/'pilot.json').exists():
        raise FileExistsError('retained pilot already exists; use a fresh output directory')
    obj, meta = make_objective(60)
    print('Cold compilation on local CPU; donor',meta,flush=True)
    t = time.perf_counter()
    obj.warmup_value_and_grad_aux()
    warmup = time.perf_counter()-t
    obj.start_logging()
    t = time.perf_counter()
    loss, gradient, aux = obj.objective.value_and_grad_aux(obj.fixed)
    loss.block_until_ready()
    candidates = [i for i, pair in enumerate(obj.objective.optimization_pairs)
                  if pair[1] == 'reflectivity']
    indices = sorted(candidates, key=lambda i: -abs(float(gradient[i])))[:2]
    result = dict(donor=meta, indices=indices,
        pairs=[list(obj.objective.optimization_pairs[i]) for i in indices], warmup_seconds=warmup,
        evaluation_seconds=time.perf_counter()-t, loss=float(loss),
        feasible=bool(aux['is_feasible']), devices=[str(d) for d in jax.devices()],
        gradient=np.asarray(gradient)[indices].tolist(),
        axis_selection='two reflectivities with largest absolute donor gradient')
    (OUT/'pilot.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result),flush=True)
    if abs(float(loss)-meta['saved_loss']) > 1e-5 or not bool(aux['is_feasible']):
        raise ValueError('saved donor does not reproduce as a feasible design')


if __name__ == '__main__':
    main()
