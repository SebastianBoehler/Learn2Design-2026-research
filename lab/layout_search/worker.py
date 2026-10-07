"""One isolated, public-Objective research arm with durable designs and runtime."""
import argparse
import json
import os
from pathlib import Path
import socket
import time

import numpy as np

from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber
from lab.r3_replay.seeds import R3_SEEDS
from .algorithm import LayoutSearch


def save(path, row):
    temp = path.with_suffix('.tmp')
    with temp.open('w') as stream:
        json.dump(row, stream, allow_nan=False)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temp, path)


def run(method, case, seconds, out):
    from jax import config
    config.update('jax_enable_x64', True)
    from dfbench import Objective
    from dfbench.problems import UIFOProblem
    out.parent.mkdir(parents=True, exist_ok=True)
    topology_seed, optimizer_seed = R3_SEEDS[case]
    runtime = collect_runtime_provenance_v2()
    expected = {'dfbench': '0.3.3', 'differometor': '0.0.5', 'jax': '0.9.0.1'}
    for name, version in expected.items():
        if runtime['packages'][name]['version'] != version:
            raise RuntimeError(f'{name} runtime version differs')
    if runtime['jax']['default_backend'] != 'gpu':
        raise RuntimeError('scientific lane requires GPU')
    write_json_durable_no_clobber(out.parent / 'runtime.json', dict(
        runtime=runtime, job_id=os.environ['SLURM_JOB_ID'], node=socket.gethostname(),
        source_sha256=os.environ['LAYOUT_SOURCE_SHA256'], topology_seed=topology_seed,
        optimizer_seed=optimizer_seed, method=method, seconds=seconds,
        slurm={k: os.environ.get(k) for k in ('SLURM_CLUSTER_NAME', 'SLURM_JOB_ACCOUNT',
               'SLURM_JOB_PARTITION', 'SLURM_CPUS_PER_TASK', 'SLURM_MEM_PER_NODE')},
        started_unix=time.time()))
    # The harness constructs the problem; the algorithm sees only Objective.
    problem = UIFOProblem(size=3, topology_seed=topology_seed)
    obj = Objective(problem, max_time=seconds, verbose=0,
                    save=['is_feasible', 'batched_loss', 'batched_is_feasible'])
    algorithm = LayoutSearch(method, checkpoint=lambda row: save(out.parent / 'best.json', row))
    row = algorithm.optimize(obj, random_seed=optimizer_seed)
    row.update(case=case + 1, topology_seed=topology_seed, optimizer_seed=optimizer_seed,
               budget_seconds=seconds, elapsed_seconds=float(obj.time_elapsed),
               eval_count=int(obj.eval_count), source_sha256=os.environ['LAYOUT_SOURCE_SHA256'])
    if not obj.budget_exceeded or row['eval_count'] == 0:
        raise RuntimeError('arm did not complete its measured horizon')
    # Preserve all logged values/feasibility/times for independent score reconstruction.
    np.savez_compressed(out.parent / 'evaluations.npz',
                        losses=np.asarray(obj.loss_history),
                        feasible=np.asarray(obj.is_feasible_history), times=np.asarray(obj.time_steps))
    write_json_durable_no_clobber(out, row)
    return row


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--method', required=True)
    p.add_argument('--case', type=int, required=True)
    p.add_argument('--seconds', type=float, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(run(a.method, a.case, a.seconds, a.out)))


if __name__ == '__main__':
    main()
