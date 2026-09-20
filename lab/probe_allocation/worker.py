"""One exiting probe or timed arm, bound to immutable deployment bytes."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import traceback
import numpy as np
from dfbench import Objective
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.public_panel.evidence import runtime_gate
from lab.public_reference.screen_audit import install,retain,verify_arrays
from .protocol import NOMINAL
from .variants import load


def endpoint(trace,seconds):
    return min((loss for entry in trace if entry['seconds']<=seconds
        for loss,feasible in zip(entry['losses'],entry['feasible'],strict=True)
        if feasible and loss is not None),default=None)


def run(root,index,lane,probe=False,policy=None):
    from .identity import verify
    source = verify(root)
    identity = json.loads((root/'science/identity.json').read_text())
    if (identity['job_id']!=os.environ['SLURM_JOB_ID'] or identity['source_sha256']!=source
            or identity['user']!='gfh527' or identity['cluster']!='galvani'):
        raise ValueError('allocation identity differs')
    case = json.loads((root/'assignments'/f'{index}.json').read_text())[lane]
    directory = root/'blocks'/str(index)/lane
    directory.mkdir(parents=True,exist_ok=True)
    runtime = collect_runtime_provenance()
    runtime_gate(runtime)
    algorithm = (load if policy is None else policy.load)(root/'package/assets/rank4_compatible.py',case['method'])
    row = dict(source=source,assignment=case,method=case['method'],lane=lane,index=index,
        job_id=identity['job_id'],runtime=runtime,algorithm_source=algorithm.module.source_fork,
        nominal_seconds=NOMINAL,entry_eval_count=0)

    class TimedObjective(Objective):
        @property
        def budget_exceeded(self):
            return super().budget_exceeded or self.time_elapsed>=case['stop_seconds']

        def start_logging(self,*args,**kwargs):
            row['scoring_started_at'] = datetime.now(timezone.utc).isoformat()
            result = super().start_logging(*args,**kwargs)
            frozen(directory/'scored-start.json',dict(source=source,assignment=case,
                job_id=identity['job_id'],started_at=row['scoring_started_at']))
            return result

    objective,_,base = prepare(case['topology_seed'],case['optimizer_seed'],
        case['proposal_seed'],NOMINAL,objective_factory=TimedObjective)
    row['identity'] = base
    prior_path = 'lab/probe_allocation/prior.json' if policy is None else policy.PRIOR_PATH
    fresh_seeds = (401,402,403,404) if policy is None else policy.FRESH_SEEDS
    prior = json.loads((root/'repo'/prior_path).read_text())
    if case['topology_seed'] in fresh_seeds and base['base_hash'] in prior['base_hashes']:
        raise ValueError('fresh base overlaps historical evidence')
    row['corpus'] = corpus_probe(objective,algorithm)
    if probe:
        if index==0 and lane=='a':
            from .identity import freshness
            (freshness if policy is None else policy.freshness)(root,algorithm)
        row['probe_pid'] = os.getpid()
        frozen(directory/'probe.json',row)
        return
    before = json.loads((directory/'probe.json').read_text())
    if any(before[key]!=row[key] for key in ('source','identity','runtime','algorithm_source','assignment')):
        raise ValueError('probe/scored identity differs')
    frozen(directory/'pre-evaluation.json',row)
    output = directory/'result.json'
    if policy is not None:
        policy.instrument(algorithm,output,row)
    install(algorithm,output,row)
    try:
        algorithm.optimize(objective,random_seed=case['optimizer_seed'])
        from lab.public_reference.phases import mechanism_failures
        if mechanism_failures(algorithm.phase_log):
            raise ValueError('algorithm reported phase failure')
        row.update(status='success',scored_seconds=float(objective.time_elapsed),
            eval_count=int(objective.eval_count),phase_log=algorithm.phase_log,
            correction_age=algorithm.correction_age.report())
        row['trace'] = [dict(seconds=float(seconds),
            losses=[float(value) if np.isfinite(value) else None for value in np.asarray(losses).reshape(-1)],
            feasible=[bool(value) for value in np.asarray(feasible).reshape(-1)])
            for seconds,losses,feasible in zip(objective.time_steps,objective.loss_history,
                objective.is_feasible_history,strict=True)]
        row['checkpoints'] = {str(seconds):endpoint(row['trace'],seconds)
            for seconds in sorted(set((600,2700,7200,11520,case['stop_seconds'])))}
        row['loss'] = endpoint(row['trace'],case['stop_seconds'])
        if not case['stop_seconds']<=row['scored_seconds']<=case['stop_seconds']+30:
            raise ValueError('scored duration differs')
        if row['trace'][-1]['seconds']<case['stop_seconds']-30:
            raise ValueError('trace ended early')
        row['screen_validation'] = verify_arrays(row,output,row['algorithm_source']['original_sha256'])
        if (row['screen_audit']['screens'][0]['arrays']['candidates']['shape'][0]!=1024
                or row['screen_audit']['selected_starts']['arrays']['candidates']['shape'][0]!=16):
            raise ValueError('search populations differ')
        if case['method'] in (('R','C','U') if policy is None else policy.REFINED_METHODS):
            details = dict(algorithm.refinement_evidence)
            arrays = {name:details.pop(name) for name in ('best_x','best_merit')}
            details['retained'] = retain(directory/'refinement.npz',arrays)
            if details['evaluated_points']!=1536 or len(arrays['best_x'])!=64:
                raise ValueError('probe allocation budget differs')
            row['refinement'] = details
    except BaseException:
        row.update(status='failed',error=traceback.format_exc())
        raise
    finally:
        frozen(output,row)
    frozen(directory/'validated.json',dict(source=source,loss=row['loss'],
        result_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),assignment=case,
        refinement=row.get('refinement'),scored_seconds=row['scored_seconds'],
        **({} if policy is None else policy.validation_summary(row))))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--root',type=Path,required=True)
    parser.add_argument('--index',type=int,required=True)
    parser.add_argument('--lane',choices=('a','b'),required=True)
    parser.add_argument('--probe',action='store_true')
    run(**vars(parser.parse_args()))
