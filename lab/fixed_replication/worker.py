"""One exact four-hour arm with loss, proposal, source and runtime evidence."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import numpy as np
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.public_panel.evidence import runtime_gate
from lab.public_reference.phases import mechanism_failures
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from .protocol import assignment, CMA_VERSION


def run(root,index,allocation):
    from .bootstrap import prepare as setup
    source=setup(root)
    sys.path.insert(0,str(root/'dependencies'))
    import cma
    if cma.__version__!=CMA_VERSION:raise ValueError('CMA dependency drift')
    from lab.cma_population.policy import build
    from dfbench import Objective
    case=assignment(index)
    identity=json.loads((root/allocation/'identity.json').read_text())
    expected=dict(source_sha256=source,job_id=os.environ['SLURM_JOB_ID'],cluster='galvani',user='gfh527',account='gehler')
    if any(identity[k]!=v for k,v in expected.items()):raise ValueError('allocation identity differs')
    directory=root/'arms'/str(index);directory.mkdir(parents=True,exist_ok=False,mode=0o700)
    runtime=collect_runtime_provenance();runtime_gate(runtime)
    row=dict(source=source,assignment=case,allocation=identity,runtime=runtime,
             full_runtime=collect_runtime_provenance_v2(),method=case['method'],cma_version=cma.__version__)

    class LoggedObjective(Objective):
        def start_logging(self,*args,**kwargs):
            value=super().start_logging(*args,**kwargs)
            frozen(directory/'scored-start.json',dict(at=datetime.now(timezone.utc).isoformat(),
                source=source,entry_eval_count=int(self.eval_count),assignment=case))
            return value

    obj=None
    try:
        obj,_,base=prepare(case['topology_seed'],case['optimizer_seed'],case['proposal_seed'],
                           case['seconds'],objective_factory=LoggedObjective)
        prior=json.loads((root/'repo/lab/fixed_replication/prior.json').read_text())
        if base['base_hash'] in prior['base_hashes'] or obj.problem_spec['params']['topology'] in prior['topologies']:
            raise ValueError('new topology collides with historical case')
        fresh=json.loads((root/'freshness.json').read_text())
        expected_base=fresh['cases'][str(case['topology_seed'])]['identity']['base_hash']
        if fresh['source']!=source or base['base_hash']!=expected_base:raise ValueError('frozen base mismatch')
        alg=build(root/'package/assets/rank4_compatible.py',case['method'],directory,row,case['proposal_seed'])
        row.update(identity=base,corpus=corpus_probe(obj,alg),entry_eval_count=int(obj.eval_count))
        frozen(directory/'pre-evaluation.json',row)
        alg.optimize(obj,random_seed=case['optimizer_seed'])
        if mechanism_failures(alg.phase_log):raise ValueError('native search phase failure')
        trace=[dict(seconds=float(t),losses=[float(x) if np.isfinite(x) else None for x in np.asarray(loss).reshape(-1)],
            feasible=np.asarray(flag).astype(bool).reshape(-1).tolist())
            for t,loss,flag in zip(obj.time_steps,obj.loss_history,obj.is_feasible_history,strict=True)]
        frozen(directory/'curve.json',trace)
        best=min((loss for event in trace if event['seconds']<=14400
            for loss,flag in zip(event['losses'],event['feasible'],strict=True) if flag and loss is not None),default=None)
        if best is None or trace[-1]['seconds']<14370 or not 14400<=obj.time_elapsed<=14430:
            raise ValueError('incomplete four-hour feasible result')
        row.update(status='success',loss=best,eval_count=int(obj.eval_count),scored_seconds=float(obj.time_elapsed),
                   phase_log=alg.phase_log,correction_age=alg.correction_age.report())
    except BaseException:
        row.update(status='failed',error=traceback.format_exc())
        raise
    finally:
        if obj is not None and not (directory/'curve.json').exists():
            partial=[dict(seconds=float(t),losses=[float(x) if np.isfinite(x) else None for x in np.asarray(loss).reshape(-1)],
                feasible=np.asarray(flag).astype(bool).reshape(-1).tolist())
                for t,loss,flag in zip(obj.time_steps,obj.loss_history,obj.is_feasible_history,strict=True)]
            frozen(directory/'curve.json',partial)
        row['files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir() if p.is_file()}
        row['ended_at']=datetime.now(timezone.utc).isoformat()
        frozen(directory/'result.json',row)
    frozen(directory/'validated.json',dict(source=source,assignment=case,
        result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))
    return row


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True)
    p.add_argument('--index',type=int,required=True);p.add_argument('--allocation',required=True)
    run(**vars(p.parse_args()))
