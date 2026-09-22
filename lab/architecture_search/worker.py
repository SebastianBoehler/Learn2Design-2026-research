"""One public-API architecture arm, with full trial and control provenance."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
from types import SimpleNamespace
import numpy as np
from lab.campaigns.durable_artifacts import write_json_durable_no_clobber as frozen
from lab.campaigns.runtime_provenance import collect_runtime_provenance
from lab.campaigns.runtime_provenance_v2 import collect_runtime_provenance_v2
from lab.public_panel.evidence import runtime_gate
from lab.parallel_context import prepare
from lab.public_panel.context import corpus_probe
from lab.public_reference.screen_audit import retain
from .protocol import assignment
from .evaluation import Evaluator,BudgetDone
from .initialization import build,controls,matched


def curve(obj):
    return [dict(seconds=float(t),losses=[float(x) if np.isfinite(x) else None for x in np.asarray(loss).reshape(-1)],
        feasible=np.asarray(flag).astype(bool).reshape(-1).tolist()) for t,loss,flag in
        zip(obj.time_steps,obj.loss_history,obj.is_feasible_history,strict=True)]


def run(root,index):
    from .bootstrap import prepare as setup
    source=setup(root);sys.path.insert(0,str(root/'dependencies'))
    from dfbench import Objective
    case=assignment(index);allocation=f'lane-{index}'
    ident=json.loads((root/allocation/'identity.json').read_text())
    expected=dict(source_sha256=source,job_id=os.environ['SLURM_JOB_ID'],cluster='galvani',user='gfh527',account='gehler')
    if any(ident[k]!=v for k,v in expected.items()):raise ValueError('allocation differs')
    directory=root/'arms'/str(index);directory.mkdir(parents=True,exist_ok=False,mode=0o700)
    runtime=collect_runtime_provenance();runtime_gate(runtime)
    row=dict(source=source,assignment=case,allocation=ident,runtime=runtime,full_runtime=collect_runtime_provenance_v2(),method=case['method'])
    class LoggedObjective(Objective):
        def start_logging(self,*args,**kwargs):
            if self.eval_count!=0:raise ValueError('preclock evaluations')
            value=super().start_logging(*args,**kwargs)
            frozen(directory/'scored-start.json',dict(source=source,assignment=case,entry_eval_count=int(self.eval_count),at=datetime.now(timezone.utc).isoformat()))
            return value
    obj=None;evaluator=None
    try:
        obj,_,base=prepare(case['topology_seed'],case['optimizer_seed'],case['proposal_seed'],case['seconds'],objective_factory=LoggedObjective)
        control=controls(root)[str(case['topology_seed'])]
        if base!=control['identity']:raise ValueError('historical control identity differs')
        alg,module=build(root/'package/assets/rank4_compatible.py',directory,row)
        row.update(identity=base,corpus=corpus_probe(obj,SimpleNamespace(module=module)),entry_eval_count=int(obj.eval_count),
                   native_reference=dict(source=control['source'],result_sha256=control['result_sha256'],loss=control['loss']))
        frozen(directory/'pre-evaluation.json',row)
        starts,candidates,merits=alg.optimize(obj,random_seed=case['optimizer_seed'])
        row['selected_starts']=retain(directory/'selected-starts.npz',dict(candidates=starts))
        row['initialization_phases']=alg.phase_log
        matched(row,control)
        frozen(directory/'initialization-validated.json',dict(source=source,assignment=case,initial_screen=row['initial_screen'],selected_starts=row['selected_starts'],seconds=float(obj.time_elapsed)))
        evaluator=Evaluator(obj,directory)
        from . import quasi_newton,basin_portfolio
        solver=quasi_newton if case['method']=='QN' else basin_portfolio
        try:solver.run(evaluator,starts,candidates,merits,np.random.default_rng(case['proposal_seed']))
        except BudgetDone:
            if not obj.budget_exceeded:raise ValueError('premature budget termination')
        row['search_evidence']=evaluator.close();evaluator=None
        trace=curve(obj);frozen(directory/'curve.json',trace)
        best=min((loss for event in trace if event['seconds']<=14400 for loss,flag in
                  zip(event['losses'],event['feasible'],strict=True) if flag and loss is not None),default=None)
        if best is None or trace[-1]['seconds']<14370 or not 14400<=obj.time_elapsed<=14430:
            raise ValueError('incomplete four-hour feasible result')
        row.update(status='success',loss=best,eval_count=int(obj.eval_count),scored_seconds=float(obj.time_elapsed))
    except BaseException:
        row.update(status='failed',error=traceback.format_exc());raise
    finally:
        if evaluator is not None:row['search_evidence']=evaluator.close()
        if obj is not None and not (directory/'curve.json').exists():frozen(directory/'curve.json',curve(obj))
        row['files']={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in directory.iterdir() if p.is_file()}
        row['ended_at']=datetime.now(timezone.utc).isoformat();frozen(directory/'result.json',row)
    frozen(directory/'validated.json',dict(source=source,assignment=case,result_sha256=hashlib.sha256((directory/'result.json').read_bytes()).hexdigest()))
    return row


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--index',type=int,required=True)
    run(**vars(p.parse_args()))
