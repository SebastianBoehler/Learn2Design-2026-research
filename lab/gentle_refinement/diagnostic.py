"""Bounded equal-start replay, without continuing into main search."""
from datetime import datetime,timezone
import hashlib
import json
import os
import time
import numpy as np
from . import policy
from .protocol import PERTURBATION


class Finished(Exception):
    pass


def selected_starts(best,merits,bounds):
    order = np.argsort(merits)[:64]
    normalized = (best[order]-np.asarray(bounds[0]))/(np.asarray(bounds[1])-np.asarray(bounds[0]))
    chosen = [0]
    distances = np.linalg.norm(normalized-normalized[0],axis=1)
    while len(chosen)<16:
        index = int(np.argmax(distances))
        chosen.append(index)
        distances = np.minimum(distances,np.linalg.norm(normalized-normalized[index],axis=1))
    return best[order[np.asarray(chosen)]]


def run(root,lane):
    from lab.parallel_context import prepare
    from lab.probe_allocation.identity import verify
    from lab.public_reference.screen_audit import retain
    from lab.campaigns.runtime_provenance import collect_runtime_provenance
    from lab.public_panel.evidence import runtime_gate
    from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
    source = verify(root)
    directory = root/'blocks/0'/lane
    probe = json.loads((directory/'probe.json').read_text())
    case = probe['assignment']
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    algorithm = policy.load(root/'package/assets/rank4_compatible.py',case['method'])
    from dfbench import Objective

    class TimedObjective(Objective):
        @property
        def budget_exceeded(self):
            return super().budget_exceeded or self.time_elapsed>=3600

        def start_logging(self,*args,**kwargs):
            result = super().start_logging(*args,**kwargs)
            frozen(directory/'scored-start.json',dict(source=source,assignment=case,
                started_at=datetime.now(timezone.utc).isoformat(),job_id=probe['job_id']))
            return result

    objective,_,identity = prepare(406,150102,150102,14400,objective_factory=TimedObjective)
    if (probe['source']!=source or probe['identity']!=identity or probe['runtime']!=runtime
            or probe['job_id']!=os.environ['SLURM_JOB_ID']
            or probe['algorithm_source']!=algorithm.module.source_fork):
        raise ValueError('diagnostic probe mismatch')
    if algorithm.inner.screen_diverse!=64 or algorithm.inner.screen_fp or algorithm.inner.n_chains!=16:
        raise ValueError('diagnostic selection contract differs')
    frozen(directory/'pre-evaluation.json',dict(source=source,assignment=case,identity=identity,
        runtime=runtime,algorithm_source=algorithm.module.source_fork,entry_eval_count=objective.eval_count,
        job_id=probe['job_id'],pid=os.getpid(),cuda_visible_devices=os.environ['CUDA_VISIBLE_DEVICES']))
    original = policy.refine
    records = []

    def replay(inner,obj,candidates,merits,chunk_size,method):
        import jax.numpy as jnp
        gradient_call = type(inner)._chunked_vg_aux
        for repeat in range(3):
            calls = 0
            finite = True
            prefix = None
            trajectory = []
            statistics = []
            applied = 0.

            def measured(*args,**kwargs):
                nonlocal calls,finite,prefix,applied
                result = gradient_call(*args,**kwargs)
                losses,gradient,feasible,penalty = result
                array = np.asarray(gradient)
                trajectory.append(np.asarray(args[1]).copy())
                finite = finite and bool(np.isfinite(array).all())
                calls += 1
                statistics.append(dict(feasible=int(np.count_nonzero(np.asarray(feasible))),
                    finite_gradients=int(np.count_nonzero(np.isfinite(array))),gradient_elements=array.size,
                    best_merit=float(np.min(np.where(np.asarray(feasible),np.asarray(losses),
                        1000+np.asarray(penalty))))))
                if calls==1:
                    prefix = retain(directory/f'prefix-{repeat}.npz',
                        dict(candidates=np.asarray(args[1]),gradients=array,losses=np.asarray(losses)))
                    if repeat==2:
                        signs = np.where(np.arange(array.size).reshape(array.shape)%2,1.,-1.)
                        perturbation = signs*(PERTURBATION*np.linalg.norm(array)/np.sqrt(array.size))
                        gradient = gradient+jnp.asarray(perturbation)
                        applied = float(np.linalg.norm(np.asarray(gradient)-array)/np.linalg.norm(array))
                return losses,gradient,feasible,penalty

            type(inner)._chunked_vg_aux = staticmethod(measured)
            started = time.monotonic()
            try:
                best,best_merit,_ = original(inner,obj,candidates,merits,chunk_size,method)
            finally:
                type(inner)._chunked_vg_aux = staticmethod(gradient_call)
            details = inner.refinement_evidence
            _,_,feasible,_ = gradient_call(obj,best,chunk_size)
            records.append(dict(seconds=time.monotonic()-started,finite=finite,calls=calls,
                applied_perturbation=applied,step_statistics=statistics,
                feasible=int(np.count_nonzero(np.asarray(feasible))),prefix=prefix,
                points=details['evaluated_points'],before=details['before'],
                arrays=retain(directory/f'replay-{repeat}.npz',dict(best_x=best,
                    best_merit=best_merit,trajectory=np.stack(trajectory),
                    selected_starts=selected_starts(best,best_merit,obj.bounds)))))
        raise Finished()

    policy.refine = replay
    try:
        algorithm.optimize(objective,random_seed=150102)
        raise ValueError('diagnostic interception absent')
    except Finished:
        pass
    finally:
        policy.refine = original
    arrays = [np.load(directory/f'replay-{repeat}.npz')['best_x'] for repeat in range(3)]
    rms = lambda delta: float(np.sqrt(np.mean(delta*delta)))
    row = dict(source=source,assignment=case,identity=identity,runtime=runtime,
        records=records,noise=rms(arrays[1]-arrays[0]),response=rms(arrays[2]-arrays[0]),
        elapsed=float(objective.time_elapsed),perturbation=PERTURBATION)
    frozen(directory/'result.json',row)
    frozen(directory/'validated.json',dict(**row,
        result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))
